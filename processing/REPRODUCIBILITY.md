# Reproduce Delaware: from Census blocks to 31 gridded variables

Delaware (FIPS `10`) is small enough to examine each stage and uses the standard statewide allocation. The goal is 29 gridded Census count estimates, two geodesic areas and a NetCDF representing those same 31 rasters. Below, commands run from the repository's `processing/` directory. The example files may live on any local volume; keep the configuration next to its input and output directories, or adjust its paths.

## 1. Choose the environments and collect four inputs

Use Python 3.11 for the portable commands and a licensed ArcGIS Pro Python for the spatial command (reference: Pro 3.7.1 Advanced). In a separate portable environment, install the two [dependency specifications](README.md#software-and-inputs):

```console
python -m pip install -r requirements-geometry.txt -r requirements-netcdf.txt
python -m unittest discover -v
python usgrids.py example.delaware.json --stage check
```

Install into the activated portable environment, not into the managed ArcGIS environment. The test uses small scientific fixtures; the state check validates the configuration, not the existence of the inputs or the GIS license.

| Input | File or source for this example |
| --- | --- |
| Demographic and housing counts | Complete 2020 Census DHC wide table at block level, or acquire it as below. |
| Blocks | Delaware scientific geography ZIP from either edition. The example uses `USGRIDS_2020_DE_NetCDF_Shapefile.zip`; the verifier can read the matching Shapefile family directly inside it. |
| Fishnet and native block specification | `USGRIDS_2020_DE_geometry_inputs.zip`; identify it by its [trusted byte count and SHA-256](docs/reference-geometry-v1.csv). |
| Water | The matching prepared Delaware water polygons, or all 3,222 nationwide 2022 TIGER/Line AREAWATER Shapefiles for the documented [water preparation route](INPUTS.md). |

Create an `inputs/` directory next to your configuration, with room for two native FileGDB restorations. The block archive and the geometry companion are **different inputs**. The scientific edition identifiers are [NetCDF](https://doi.org/10.7910/DVN/GK6BXP) and [GeoTIFF](https://doi.org/10.7910/DVN/JJYP3A); consult the [Atlas data-access page](https://kyttmacmanus.github.io/usgrids-2020-atlas/data.html) for availability. The separate geometry companion has no verified public acquisition endpoint. Without an authorized matching copy you can prepare and test the counts; exact spatial reproduction then stops at geometry acquisition.

## 2. Prepare and check the block counts

If you have a complete official wide CSV, place it at `inputs/de_dhc_blocks.csv`. Otherwise, use a private Census API key in the session's `CENSUS_API_KEY` variable and run:

```console
python prepare_counts.py --geography DE --fetch-to inputs/de_dhc_blocks.csv
```

The [source guide](SOURCE_PREPARATION.md) describes the 95 DHC fields, 15-digit block keys, county query batches and formulas. Delaware has **20,198 distinct block GEOIDs**. The `counts` stage below computes 29 nonnegative integer columns, validates the block universe and Census identities, and writes `canonical_counts.csv`. The configured source is the raw wide file, **not** the resulting 29-column table.

## 3. Obtain and restore the indexed grid

Unpack the outer Delaware companion ZIP under `inputs/` and leave its inner ZIPs intact. Decode the saved fishnet polygons into a new geodatabase:

```console
python reference_geometry.py inputs/USGRIDS_2020_DE_exact_fishnet.zip --native-template inputs/USGRIDS_2020_native_fishnet_template.zip --new-gdb inputs/de_grid.gdb
```

Expect **39,174** cells in `inputs/de_grid.gdb/cells`. The reader reopens the feature class and verifies the ordered vertex bytes, feature and cell IDs, and native precision. This restores the geometry used for allocation. It does not regenerate that geometry from upstream boundaries; the distinction matters for comparing a shifted grid or different edge cells. As an alternative for Delaware, extract the matching Shapefile family from the science ZIP and run:

```console
python generate_verified_fishnet.py DE inputs/blocks_state_10.shp --native-template inputs/USGRIDS_2020_native_fishnet_template.zip --new-gdb inputs/de_generated.gdb
```

Use `inputs/de_generated.gdb/cells` instead of `inputs/de_grid.gdb/cells` in step 5. This independently reconstructed program generated the same 39,174 native cells from block support, without reading the saved fishnet vertices. It also passed for DC, but is **not** a generator for other jurisdictions. The [geometry guide](GEOMETRY.md#original-fishnet-generation-versus-exact-restoration) explains the failed Minnesota and Puerto Rico comparisons and the distinction from the original upstream program.

## 4. Prepare block and water geometry

Restore native blocks from the scientific archive using the companion's specification and template:

```console
python reference_blocks.py inputs/USGRIDS_2020_DE_NetCDF_Shapefile.zip inputs/DE.json --native-template inputs/USGRIDS_2020_native_block_template.zip --new-gdb inputs/de_blocks.gdb
```

Expect **20,198** polygons in `inputs/de_blocks.gdb/blocks`, keyed by `GEOID20`. For water, a verified prepared clip uses `mode: "prepared"` as below. Alternatively, prepare the nationwide water catalog in step 5. Water is measured by intersecting the spatial inputs, not by substituting the Census block area attributes.

## 5. Configure and run the allocation

Save the following as `de.json` next to `inputs/`. The output directory must not exist; its parent must already exist. Run from `processing/` or give the path to the JSON when calling the CLI.

```json
{
  "state": "10",
  "source": "inputs/de_dhc_blocks.csv",
  "blocks": "inputs/de_blocks.gdb/blocks",
  "geoid_field": "GEOID20",
  "fishnet": "inputs/de_grid.gdb/cells",
  "water": {"mode": "prepared", "sources": ["inputs/de_water_layer.shp"]},
  "outdir": "de_results"
}
```

If using county water inputs instead of a prepared clip, run `python water_catalog.py inputs/tiger2022 de.json de.full_water.json` and use **de.full_water.json for every subsequent stage**. The allocator builds the national merge in county-code order and clips the Delaware blocks with the water polygons. The matched Delaware state water layer has 1,473 features.

In the portable Python environment:

```console
python usgrids.py de.json --stage check
python usgrids.py de.json --stage counts
```

Then run in the licensed ArcGIS Pro Python environment, retaining the same working directory and JSON:

```console
python usgrids.py de.json --stage spatial
```

The stage requires a one-to-one GEOID join. It computes geodesic land areas in km² for blocks and their grid intersections. Where block land is positive and piece land is positive after rounding to five decimals, the contribution is `(block_count / block_land) * piece_land`, using **unrounded** areas. Count, land and water contributions are summed by `PIXELID`. Zero contributions on eligible land and absent observations remain distinct. See [allocation details](README.md#how-land-area-allocation-works).

## 6. Inspect the GeoTIFFs

The spatial stage writes Float64 GeoTIFFs to `de_results/geotiff/`, using ArcGIS `PolygonToRaster` with `CELL_CENTER` at `0.00416666665` degrees. `de_results/tiffs.json` maps each scientific variable to its file, e.g. `TOTALPOP` to `geotiff/state_10_TOTALPOP_CNT.tif`. Expect 29 count TIFFs plus `PIXEL_LAND` and `PIXEL_WATER` in km². Use the mapping, since the allocator's working filenames and the distributed edition's filenames differ.

## 7. Convert to NetCDF

Switch back to the portable NetCDF environment and run:

```console
python usgrids.py de.json --stage netcdf
```

The converter checks the saved mappings and TIFF hashes, then writes `de_results/usaDE_31vars.nc` on a filesystem supporting hard links. Longitudes (`x`) and latitudes (`y`) are cell centers. Each 2-D variable uses the TIFF's own mask, not a shared land mask; numeric zero is preserved. To run all stages in the licensed environment instead, configure `netcdf_python` **before the counts stage** to use a separate portable interpreter for conversion.

## 8. Validate the result

Start with format equivalence: compare all 31 newly produced TIFFs with their corresponding NetCDF arrays, on the same grid. For example, run the following Python from the directory containing `de_results/` in the portable environment. It checks the variable set, grid mapping, axes, units, masks, valid zeros and values; raster reads are bounded by the source's internal block size.

```python
from pathlib import Path
import json
import netCDF4
import numpy as np
import rasterio
from rasterio.crs import CRS

run = Path("de_results")
files = json.loads((run / "tiffs.json").read_text(encoding="utf-8"))
with netCDF4.Dataset(run / "usaDE_31vars.nc") as nc:
    assert len(files) == 31 and set(files) == set(nc.variables) - {"x", "y", "spatial_ref"}
    with rasterio.open(run / files["TOTALPOP"]) as ref:
        t = ref.transform
        assert CRS.from_wkt(nc["spatial_ref"].crs_wkt) == ref.crs == CRS.from_epsg(4326)
        assert nc["spatial_ref"].grid_mapping_name == "latitude_longitude"
        np.testing.assert_array_equal(nc["x"][:], t.c + t.a * (np.arange(ref.width) + 0.5))
        np.testing.assert_array_equal(nc["y"][:], t.f + t.e * (np.arange(ref.height) + 0.5))
    for variable, filename in files.items():
        v = nc[variable]
        with rasterio.open(run / filename) as tif:
            assert v.shape == tif.shape and v.dimensions == ("y", "x")
            assert v.grid_mapping == "spatial_ref"
            assert v.units == ("square_kilometres" if variable in ("PIXEL_LAND", "PIXEL_WATER") else "count")
            for _, win in tif.block_windows(1):
                a = tif.read(1, window=win, masked=True)
                b = v[win.toslices()]
                np.testing.assert_array_equal(np.ma.getmaskarray(a), np.ma.getmaskarray(b))
                np.testing.assert_array_equal(a.compressed() == 0, b.compressed() == 0)
                np.testing.assert_array_equal(a.compressed(), b.compressed())
print("All 31 TIFF/NetCDF variables agree.")
```

Next compare with the **independent scientific reference**, not just the NetCDF you generated. Check CRS, dimensions, registration, masks, valid zeros, individual values and totals for each variable. Format equivalence establishes that conversion preserved the grids; it cannot establish spatial equivalence to a different run.

**Measured results.** A complete Delaware count preparation matched the reference canonical table byte-for-byte (20,198 blocks × 29 counts). Native restoration verified all 39,174 grid cells and 20,198 blocks. The Delaware source population was 989,948, while both the reconstructed allocation and the fresh raster totaled 989,946.8229206394. The 1.1770793606-person residual reflects piece eligibility and geometric coverage; all source blocks were accounted for. In independent 31-product spatial comparisons, all 29 counts and `PIXEL_WATER` passed in Delaware, Puerto Rico and Minnesota. The strict result for each was **30/31**: respectively 97, 354 and 368 valid `PIXEL_LAND` cells changed between zero and a small positive value, within the numerical tolerance and without any NoData-mask change. Minnesota included all 87 county overlays; independent count accounting reconciled all 29 totals. See [Alaska](ALASKA.md#what-has-been-tested) for its eastern-section result and [national validation](NATIONAL.md#8-scientific-validation-and-relevant-limitations) for the separate national test scopes.
