"""Check all 31 TIFFs against their NetCDF and, optionally, independent reference TIFFs.

Format conversion must preserve every mask, valid zero and value exactly. The
independent spatial comparison uses fixed numerical envelopes, AND exact masks
and zero classes, rather than requiring two separate overlays to be bitwise
identical. It reports exact differences as well. Nothing is resampled or fixed.
"""
import argparse
from contextlib import ExitStack
import csv
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import netCDF4
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.windows import Window
from grid_netcdf import AREAS, VARIABLES, check_grid
from prepare_counts import geography


def mapping(path):
    """Resolve a complete explicit run mapping relative to the mapping JSON."""
    def unique(pairs):
        if len(pairs) != len(dict(pairs)):
            raise ValueError("Duplicate variable in TIFF mapping")
        return dict(pairs)
    raw = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    files = {k: (path.parent / v).resolve(strict=True) for k, v in raw.items()}
    if set(files) != set(VARIABLES) or len(set(files.values())) != 31:
        raise ValueError("Map each of the 31 variables to a different TIFF")
    return files


def archive_files(root, abbr):
    """Read standard edition TIFFs from their extracted directory or individual original ZIP."""
    names = {k: f"usa{abbr}_{k}{'' if k in AREAS else '_CNT'}.tif" for k in VARIABLES}
    if root.is_file():
        with ZipFile(root) as z:
            entries = z.namelist()
            if any(entries.count("GeoTIFF/"+n) != 1 for n in names.values()):
                raise ValueError("Expected one geography-specific edition member for each variable")
        return {k: f"/vsizip/{root.resolve().as_posix()}/GeoTIFF/{n}" for k,n in names.items()}
    return {k: (root/n).resolve(strict=True) for k,n in names.items()}


def source_totals(path, abbr):
    """Sum canonical counts only after binding the GEOID universe to the geography.

    A temporary SQLite primary-key index bounds memory for large jurisdictions.
    Its ordered identifiers must match the published DHC geography fingerprint.
    """
    counts = {k: 0 for k in VARIABLES if k not in AREAS}
    spec = geography(abbr)
    with TemporaryDirectory(prefix="usgrids_geoid_") as td:
        db = sqlite3.connect(str(Path(td)/"keys.sqlite"))
        try:
            db.execute("CREATE TABLE ids (geoid TEXT PRIMARY KEY) WITHOUT ROWID")
            n = 0
            with path.open(encoding="utf-8-sig", newline="") as f:
                rows = csv.DictReader(f)
                if len(rows.fieldnames or []) != len(set(rows.fieldnames or [])) or not {"GEOID",*counts}.issubset(rows.fieldnames or []):
                    raise ValueError("Missing or duplicate canonical count fields")
                for row in rows:
                    key = row["GEOID"]
                    if len(key) != 15 or not key.isascii() or not key.isdigit() or not key.startswith(spec["state_fips"]):
                        raise ValueError("Canonical GEOID does not identify a block in the requested jurisdiction")
                    db.execute("INSERT INTO ids VALUES (?)",(key,))
                    n += 1
                    for k in counts:
                        if not row[k].isascii() or not row[k].isdigit():
                            raise ValueError("A canonical count is not a nonnegative integer")
                        counts[k] += int(row[k])
            h = hashlib.sha256()
            for (geoid,) in db.execute("SELECT geoid FROM ids ORDER BY geoid"):
                h.update((geoid+"\n").encode("ascii"))
            if n != int(spec["expected_blocks"]) or h.hexdigest() != spec["sorted_geoid_sha256"]:
                raise ValueError("Canonical count GEOIDs do not match the complete requested DHC block universe")
        except sqlite3.IntegrityError:
            raise ValueError("Duplicate canonical GEOID") from None
        finally:
            db.close()
    return counts


def grid_metadata(nc, ref):
    """Verify the candidate's CRS and pixel-center axes against its TOTALPOP affine."""
    t = ref.transform
    if set(nc.variables) != set(VARIABLES) | {"x","y","spatial_ref"}:
        raise ValueError("NetCDF scientific variable set differs")
    crs = nc["spatial_ref"]
    if (crs.grid_mapping_name != "latitude_longitude" or
        CRS.from_wkt(crs.crs_wkt) != ref.crs or ref.crs != CRS.from_epsg(4326) or
        tuple(map(float, crs.GeoTransform.split())) != t.to_gdal()):
        raise ValueError("NetCDF grid mapping or transform differs from the source TIFF")
    for axis, n, start, step, name, units in (
        ("x",ref.width,t.c,t.a,"longitude","degrees_east"),
        ("y",ref.height,t.f,t.e,"latitude","degrees_north")):
        var = nc[axis]
        if var.shape != (n,) or var.dimensions != (axis,) or var.standard_name != name or var.units != units:
            raise ValueError(f"Incorrect {axis} coordinate metadata")
        for i in range(0,n,4096):
            end = min(i+4096,n)
            a = var[i:end]
            if np.ma.getmaskarray(a).any() or not np.array_equal(a, start + step*(np.arange(i,end)+0.5)):
                raise ValueError(f"Incorrect {axis} pixel-center coordinate")


def metrics():
    """Counters and moments accumulated over fixed-size tiles; sums use Float64."""
    return dict(mask_differences=0, zero_class_differences=0, differing_values=0,
                invalid_values=0, common_valid=0, candidate_total=0., comparison_total=0.,
                max_abs=0., sum_abs=0., sum_squares=0., max_cell_area_fraction=0.)


def accumulate(m, a, b, areas=None):
    """Compare classes on their relevant supports; sum each operand on its own mask."""
    am, bm = np.ma.getmaskarray(a), np.ma.getmaskarray(b)
    x, y = a.data, b.data
    both = ~(am | bm)
    for data, mask, key in ((x,am,"candidate_total"),(y,bm,"comparison_total")):
        sel = data[~mask]
        invalid = ~np.isfinite(sel) | (sel < 0)
        m["invalid_values"] += int(invalid.sum())
        m[key] += float(sel[~invalid].sum(dtype=np.float64))
    common = both & np.isfinite(x) & np.isfinite(y)
    m["mask_differences"] += int((am != bm).sum())
    m["common_valid"] += int(common.sum())
    m["zero_class_differences"] += int(((x[common] == 0) != (y[common] == 0)).sum())
    diff = np.zeros(x.shape, dtype=np.float64)
    np.subtract(x,y,out=diff,where=common)
    np.abs(diff,out=diff)
    m["differing_values"] += int(np.count_nonzero(diff))
    m["sum_abs"] += float(diff.sum())
    m["sum_squares"] += float(np.square(diff).sum())
    m["max_abs"] = max(m["max_abs"],float(diff.max(initial=0)))
    if areas is not None:
        m["max_cell_area_fraction"] = max(m["max_cell_area_fraction"],float((diff.max(axis=1)/areas).max()))


def cell_areas(ds):
    """WGS84 ellipsoidal polygon area of one cell per row, in square kilometres."""
    from pyproj import Geod
    geod = Geod(ellps="WGS84")
    t = ds.transform
    values = []
    for row in range(ds.height):
        x0,y0 = t*(0,row); x1,y1 = t*(1,row+1)
        area,_ = geod.polygon_area_perimeter([x0,x1,x1,x0],[y0,y0,y1,y1])
        values.append(abs(area)/1e6)
    result = np.asarray(values)
    if np.any(result <= 0):
        raise ValueError("Reference cell has zero geodesic area")
    return result


def assess(m, kind, source=None):
    """Record exact identity separately from the spatial numerical comparison."""
    n = m["common_valid"]
    m["rmse"] = math.sqrt(m.pop("sum_squares")/max(1,n))
    structure = not (m["mask_differences"] or m["zero_class_differences"] or m["invalid_values"])
    m["exact"] = structure and m["differing_values"] == 0
    if kind == "format":
        m["pass"] = bool(m["exact"] and n)
        m["no_common_valid_cells"] = not n
        return
    residual = abs(m["candidate_total"]-m["comparison_total"])
    if kind == "area":
        total = abs(m["comparison_total"])
        numerical = (residual <= 1e-6*total and m["sum_abs"] <= 1e-6*total and
                     m["rmse"] <= 5e-6 and m["max_abs"] <= .001 and m["max_cell_area_fraction"] <= .005)
    else:
        numerical = (m["max_abs"] <= .01 and m["rmse"] <= .001 and
                     m["sum_abs"]/max(source,1) <= 1e-6 and residual <= max(.01,1e-8*source))
        m["source_total"] = source
        loss = abs(m["candidate_total"]-source)
        m["normal_source_conservation"] = loss <= 1 or loss/max(source,1) <= .0002
        # A loss outside the ordinary envelope requires independent allocation
        # accounting; this reader cannot establish that from the two rasters.
        m["independent_loss_accounting_required"] = not m["normal_source_conservation"]
    m["numerical_pass"] = bool(numerical)
    m["pass"] = bool(n and structure and numerical and not m.get("independent_loss_accounting_required"))


def independent_sources(files, refs):
    """Reject self-comparisons and filesystem aliases; provenance of a distinct copy is the caller's responsibility."""
    if set(refs) != set(VARIABLES):
        raise ValueError("An independent TIFF is required for each of the 31 variables")
    def identity(path):
        value = str(path)
        if value.startswith("/vsizip/"):
            return ("archive-member", value)
        info = Path(path).stat()
        return ("file", info.st_dev, info.st_ino)
    candidates = {identity(x) for x in files.values()}
    reference = {identity(x) for x in refs.values()}
    if candidates & reference or len(reference) != len(VARIABLES):
        raise ValueError("Independent references must be distinct from the candidates and from each other")


def run(files, ncpath, refs=None, totals=None):
    """Read all 31 variables; never load a whole 2-D raster or NetCDF variable."""
    rows = {}
    if refs and totals is None:
        raise ValueError("The independent comparison requires canonical block counts")
    if refs is not None:
        independent_sources(files, refs)
    with rasterio.open(files["TOTALPOP"]) as grid, netCDF4.Dataset(ncpath) as nc:
        grid_metadata(nc,grid)
        for name in VARIABLES:
            with ExitStack() as stack:
                a = stack.enter_context(rasterio.open(files[name]))
                check_grid(grid,a)
                v = nc[name]
                if (v.shape != a.shape or v.dimensions != ("y","x") or v.grid_mapping != "spatial_ref"
                    or v.units != ("square_kilometres" if name in AREAS else "count")
                    or v.dtype != np.dtype("float64") or v.long_name != name):
                    raise ValueError(f"{name}: incorrect NetCDF scientific metadata")
                b = stack.enter_context(rasterio.open(refs[name])) if refs else None
                if b:
                    # check_grid validates the second operand's band count and type.
                    # The candidate was checked above; independently require the comparison
                    # raster to be single-band Float64 as well, before reading band 1.
                    check_grid(a,b)
                areas = cell_areas(b) if b and name in AREAS else None
                row = rows[name] = {"format":metrics()}
                if b:
                    row["reference"] = metrics()
                for i in range(0,a.height,256):
                    h = min(256,a.height-i)
                    for j in range(0,a.width,256):
                        w = Window(j,i,min(256,a.width-j),h)
                        candidate = a.read(1,window=w,masked=True)
                        accumulate(row["format"],candidate,v[w.toslices()])
                        if b:
                            accumulate(row["reference"],candidate,b.read(1,window=w,masked=True),
                                       None if areas is None else areas[i:i+h])
                assess(row["format"],"format")
                if b:
                    assess(row["reference"],"area" if name in AREAS else "count",totals.get(name))
    return {"format_pass":sum(r["format"]["pass"] for r in rows.values()),
            "reference_pass":sum(r["reference"]["pass"] for r in rows.values()) if refs else None,
            "variable_count":len(rows),"variables":rows}


def main():
    """Print numerical evidence as JSON. Scientific or input failures return nonzero."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mapping",type=Path); p.add_argument("netcdf",type=Path)
    p.add_argument("--reference",type=Path,help="Independent edition TIFF directory or geography ZIP")
    p.add_argument("--geography",help="Edition postal abbreviation, e.g. DE")
    p.add_argument("--counts",type=Path,help="Canonical GEOID plus 29 counts, required with --reference")
    a = p.parse_args()
    if bool(a.reference) != bool(a.geography) or bool(a.reference) != bool(a.counts):
        p.error("--reference, --geography, and --counts must be used together")
    try:
        result = run(mapping(a.mapping),a.netcdf,
                     archive_files(a.reference,a.geography.upper()) if a.reference else None,
                     source_totals(a.counts,a.geography) if a.counts else None)
        print(json.dumps(result,indent=2,allow_nan=False))
    except (ValueError, OSError, RuntimeError, KeyError, AttributeError) as e:
        p.exit(2,f"Scientific comparison could not complete: {e}\n")
    return int(result["format_pass"] != 31 or result["reference_pass"] not in (None,31))


if __name__ == "__main__":
    sys.exit(main())
