"""Acquire immutable USGRIDS inputs, or verify a copy obtained through an authorized repository.

Water is acquired county by county from the fixed 2022 Census distribution.
County boundaries never restrict which water is included in a state overlay.
Each completed ZIP and extracted file is independently rechecked on restart.
Harvard's USGRIDS science and geometry ZIPs are obtained through Globus and
verified here as local files. Other providers' supported HTTPS originals can
also be verified. No sign-in information is required or saved by this program.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.parse import parse_qsl, urlencode, urlsplit
from urllib.request import build_opener
from zipfile import BadZipFile, ZipFile

from obtain_geometry import fetch, HTTPSOnly
from water_catalog import ID_SET, ordered_water_sources

DOCS = Path(__file__).with_name("docs")
WATER_BASE = "https://www2.census.gov/geo/tiger/TIGER2022/AREAWATER/"
REQUIRED = {".shp", ".shx", ".dbf", ".prj"}
SUFFIXES = REQUIRED | {".cpg", ".shp.ea.iso.xml", ".shp.iso.xml"}
SCIENCE_DOIS = {"NetCDF":"10.7910/DVN/GK6BXP", "GeoTIFF":"10.7910/DVN/JJYP3A"}
GEOMETRY_DOI = "10.7910/DVN/3W1VLE"
HARVARD = "https://dataverse.harvard.edu"


def sha(path):
    """Hash a local regular file in bounded memory."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def originals(path, size, digest, url=None):
    """Validate an existing original, or fetch to a previously absent destination."""
    if size <= 0 or not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ValueError("Require a trusted positive length and SHA-256")
    if path.exists():
        if path.is_symlink() or not path.is_file() or path.stat().st_size != size or sha(path) != digest:
            raise ValueError(f"Existing file conflicts with its expected identity: {path.name}")
    elif url:
        try:
            fetch(url, path, size, digest)
        except (OSError, URLError):
            # Neither signed storage redirects nor their query strings belong in logs.
            raise ValueError(f"Original download unavailable: {path.name}; use the authorized repository route") from None
    else:
        raise ValueError(f"Supply the original file or its supported HTTPS download: {path.name}")
    return path


def water_rows():
    """Read and verify the sorted 52-jurisdiction, 3,222-county 2022 source catalog."""
    with (DOCS / "tiger2022-areawater.csv").open(encoding="ascii", newline="") as f:
        rows = list(csv.DictReader(f))
    ids = [r["county"] for r in rows]
    if (ids != sorted(set(ids)) or len(ids) != 3222 or
        hashlib.sha256(("\n".join(ids) + "\n").encode("ascii")).hexdigest() != ID_SET):
        raise ValueError("Incorrect vintage, membership or ordering in county source catalog")
    if any(not re.fullmatch("[0-9a-f]{64}", r["sha256"]) or int(r["bytes"]) <= 0 for r in rows):
        raise ValueError("County source catalog has an invalid original identity")
    return rows


def unpack_flat(archive, target, allowed, required):
    """Expose an entire new input directory atomically; on restart, verify its contents.

    Members must be ordinary files with explicitly allowed flat names. Refuse
    unexpected paths, links, duplicates and extra local files. Read members to
    EOF so the ZIP reader checks their CRC. The trusted outer SHA covers them all.
    """
    with ZipFile(archive) as z:
        names = []
        for info in z.infolist():
            name = info.filename
            if (name not in allowed or name in names or info.is_dir() or
                stat.S_IFMT(info.external_attr >> 16) not in (0, stat.S_IFREG) or
                re.fullmatch(r"[A-Za-z0-9_.-]+", name) is None or name in (".", "..")):
                raise ValueError(f"Unexpected or duplicate archive member in {archive.name}")
            names.append(name)
        if not required.issubset(names):
            raise ValueError(f"Missing required archive members in {archive.name}")
        if target.exists():
            if (target.is_symlink() or not target.is_dir() or {p.name for p in target.iterdir()} != set(names)):
                raise ValueError(f"Existing extracted directory conflicts: {target}")
            for name in names:
                path = target / name
                with z.open(name) as member:
                    if path.is_symlink() or not path.is_file() or sha(path) != hashlib.file_digest(member, "sha256").hexdigest():
                        raise ValueError(f"Existing extracted member conflicts: {name}")
            return
        target.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix=".usgrids_input_", dir=target.parent) as tmp:
            stage = Path(tmp) / "members"
            stage.mkdir()
            for name in names:
                with z.open(name) as src, (stage / name).open("xb") as dest:
                    shutil.copyfileobj(src, dest, 1024 * 1024)
            if target.exists():
                raise FileExistsError(target)
            stage.rename(target)


def acquire_water(cache, extracted, county=None, offline=False, verify_only=False):
    """Prepare all matched components; a single-county sample cannot pass full certification."""
    rows = water_rows()
    if county is not None:
        rows = [r for r in rows if r["county"] == county]
        if not rows:
            raise ValueError("Unknown county in the 2022 source catalog")
    for row in rows:
        code = row["county"]
        stem = f"tl_2022_{code}_areawater"
        path = cache / code[:2] / (stem + ".zip")
        target = extracted / code[:2] / stem
        if verify_only and (not path.is_file() or not target.is_dir()):
            raise ValueError(f"No previously extracted input to verify for {code}")
        if not verify_only:
            path.parent.mkdir(parents=True, exist_ok=True)
        archive = originals(path, int(row["bytes"]), row["sha256"], None if offline or verify_only else WATER_BASE + path.name)
        unpack_flat(archive, target,
                    {stem + s for s in SUFFIXES}, {stem + s for s in REQUIRED})
        print(f"{code} verified", flush=True)
    if county is None:
        print(f"{len(ordered_water_sources(extracted))} county components ready in reference order")
    else:
        print("One county sample only; not a complete water input.")


def published_original(doi, name, size, kind, read=None):
    """Identify the Harvard file *page*, not a byte stream, for a published ZIP.

    Verify the returned DOI, title for the geometry companion, registration and
    exact size before selecting a file ID. These three records use Globus for
    ZIPs; the Native API is used only for public metadata, never for their bytes.
    """
    if not re.fullmatch(r"10\.7910/DVN/[A-Z0-9]{6}",doi):
        raise ValueError("Require the actual Harvard DOI, without a resolver prefix")
    if doi != {**SCIENCE_DOIS, "geometry": GEOMETRY_DOI}.get(kind):
        raise ValueError("DOI does not identify the requested distribution")
    endpoint = HARVARD+"/api/datasets/:persistentId/versions/:latest-published?"+urlencode(
        {"persistentId":"doi:"+doi,"excludeFiles":"false"})
    if read is None:
        with build_opener(HTTPSOnly).open(endpoint,timeout=60) as stream:
            payload = json.load(stream)
    else:
        payload = read(endpoint)
    v = payload.get("data",{})
    if payload.get("status") != "OK" or v.get("datasetPersistentId") != "doi:"+doi or v.get("versionState") != "RELEASED":
        raise ValueError("A published version of the requested DOI was not confirmed")
    if kind == "geometry":
        fields = v.get("metadataBlocks",{}).get("citation",{}).get("fields",[])
        if [f.get("value") for f in fields if f.get("typeName")=="title"] != ["USGRIDS 2020: Reference Grid Geometry"]:
            raise ValueError("Reference geometry title differs")
    matches = [f for f in v.get("files",[]) if f.get("label") == name]
    if len(matches) != 1:
        raise ValueError("Original filename absent or ambiguous in the published inventory")
    meta = matches[0]["dataFile"]
    if (matches[0].get("restricted") or meta.get("filename") != name or meta.get("filesize") != size
            or type(meta.get("id")) is not int or meta["id"] <= 0):
        raise ValueError("Registration is restricted or does not match the expected original")
    return HARVARD+"/file.xhtml?fileId="+str(meta["id"])


def geography_package(kind, abbr, directory, url=None, size=None, digest=None, extract_to=None, public_doi=None):
    """Verify the selected original only, optionally unpacking a geometry companion.

    The prepared grid inventory identifies the reference package; science
    archives require independent expected identity from the data provider.
    """
    if url and any(pair != ("format","original") for pair in parse_qsl(urlsplit(url).query,keep_blank_values=True)):
        raise ValueError("Use a public original path, not a signed or token-bearing URL")
    with (DOCS / "reference-geometry-v1.csv").open(encoding="utf8", newline="") as f:
        records = {r["geography"]: r for r in csv.DictReader(f)}
    if abbr not in records:
        raise ValueError("Select a two-letter USGRIDS geography")
    if kind == "geometry":
        row = records[abbr]
        name, size, digest = row["archive"], int(row["bytes"]), row["sha256"]
    else:
        if not size or not digest:
            raise ValueError("Science originals require --bytes and --sha256 from a trusted source")
        name = f"USGRIDS_2020_{abbr}_{kind}_Shapefile.zip"
    if public_doi and not (directory/name).exists():
        doi = SCIENCE_DOIS.get(kind) if public_doi == "edition" else public_doi
        if not doi:
            raise ValueError("Use the registered geometry companion DOI, not a science edition DOI")
        try:
            file_page = published_original(doi,name,size,kind)
        except (OSError, URLError):
            raise ValueError("Public inventory unavailable; check the Harvard dataset record") from None
        if not (directory/name).exists():
            raise ValueError(
                f"Globus Transfer required for {name}. Registered file: {file_page}. "
                f"Open https://doi.org/{doi}, find the ZIP in Files, and choose Globus Transfer. "
                "Receive the original in the specified directory and rerun to verify its bytes and SHA-256."
            )
    if url and urlsplit(url).hostname == "dataverse.harvard.edu" and not (directory/name).exists():
        raise ValueError("Harvard delivers these ZIPs with Globus Transfer. Use the dataset Files tab, then verify the local ZIP.")
    path = originals(directory / name, size, digest.lower(), url)
    if extract_to:
        if kind != "geometry":
            raise ValueError("Only the outer reference geometry package is expanded here")
        # All companion members are versioned inputs; validate exact per-geography names.
        with ZipFile(path) as z:
            names = set(z.namelist())
        allowed = {f"{abbr}.json", "README.txt", "USGRIDS_2020_native_block_template.zip",
                   "USGRIDS_2020_native_fishnet_template.zip", f"USGRIDS_2020_{abbr}_exact_fishnet.zip",
                   "USGRIDS_2020_AK_signed_pixelids.tif"}
        expected = {f"{abbr}.json", "README.txt"}
        if abbr != "PR":
            expected.add("USGRIDS_2020_native_block_template.zip")
        if abbr == "AK":
            expected.add("USGRIDS_2020_AK_signed_pixelids.tif")
        else:
            expected.update({"USGRIDS_2020_native_fishnet_template.zip", f"USGRIDS_2020_{abbr}_exact_fishnet.zip"})
        if names != expected:
            raise ValueError("Unexpected companion archive layout")
        unpack_flat(path, extract_to, allowed, expected)
    print(f"{name}: {size} bytes; SHA-256 verified")


def main():
    """A failed or incomplete acquisition returns nonzero; completed files are never overwritten."""
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="operation", required=True)
    w = sub.add_parser("water", help="Acquire and verify all nationwide 2022 county water components")
    w.add_argument("cache", type=Path); w.add_argument("extracted", type=Path)
    w.add_argument("--sample-county", help="One diagnostic component; does not certify a full catalog")
    w.add_argument("--offline", action="store_true", help="Require every requested county ZIP in cache")
    w.add_argument("--verify-existing", action="store_true", help="Read only: require and verify all requested original and extracted files")
    g = sub.add_parser("package", help="Obtain or verify a state science archive or its reference companion")
    g.add_argument("kind", choices=("NetCDF", "GeoTIFF", "geometry")); g.add_argument("abbr")
    g.add_argument("directory", type=Path, help="Existing directory holding or receiving the original")
    route = g.add_mutually_exclusive_group()
    route.add_argument("--url", help="Public HTTPS original link, not a DOI landing page or a private signed URL")
    route.add_argument("--public-doi", metavar="DOI", help="Check Harvard's public file registration; use 'edition' for science. Missing ZIPs require a reader-initiated Globus transfer.")
    g.add_argument("--bytes", type=int); g.add_argument("--sha256")
    g.add_argument("--extract-to", type=Path, help="Restore the outer geometry package into its own directory")
    a = p.parse_args()
    try:
        if a.operation == "water":
            acquire_water(a.cache, a.extracted, a.sample_county, a.offline, a.verify_existing)
        else:
            geography_package(a.kind, a.abbr.upper(), a.directory, a.url, a.bytes, a.sha256, a.extract_to, a.public_doi)
    except (ValueError, OSError, BadZipFile) as exc:
        p.exit(1, f"Input not accepted: {exc}\n")


if __name__ == "__main__":
    main()
