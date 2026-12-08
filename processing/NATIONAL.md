# National processing: a common grid for 52 geographies

## 1. Overview and geographic coverage

The USGRIDS 2020 national dataset combines the gridded demographic, housing, land area and water area products for all 50 states, the District of Columbia, and Puerto Rico. The workflow integrates these 52 datasets on a common 15-arc-second WGS84 grid. For each of the 31 variables, it sums all valid contributions to the same cell. Cells with no valid observations retain NoData; an observed zero remains a value.

The complete workflow produces 31 national GeoTIFFs and one NetCDF containing all 31 variables. Alaska, Hawaii and Puerto Rico appear at their geographic locations.

## 2. Required input datasets

Use the [registry](geographies.csv) and all 31 single-band geography TIFFs per component (1,612 total). Two layouts are supported:

| Configuration `layout` | Required structure under `component_root/<two-digit FIPS>/` |
| --- | --- |
| `component_maps` | The component run's `tiffs.json`, `spatial_complete.json` and mapped TIFFs. The code validates the recorded FIPS and mapping and compares each TIFF hash with its spatial receipt during assembly. |
| `archive_tiffs` | The verified extracted TIFFs directly under each FIPS directory: for example `10/usaDE_TOTALPOP_CNT.tif` and `10/usaDE_PIXEL_LAND.tif`. The archive provider's hashes and edition identify the source. |

Supply Alaska as **one** assembled geography per variable, not its county or longitude parts. Use the same year and scientific edition throughout. TOTALPOP-only mode needs 52 TOTALPOP TIFFs; in component-map layout the complete component mappings and receipts are still required.

## 3. Scientific methodology

For variable *v* and cell *p*, sum *v(p)* across the geographies with valid observations there. Shared boundary cells receive every valid contribution. Counts are fractional estimates in the units of each source variable; land and water are km². The algorithm applies no averaging, normalization or interpolation.

Components enter ArcGIS in ascending two-digit FIPS order. The native call is `arcpy.ia.CellStatistics(inputs, "SUM", "DATA", "SINGLE_BAND", 90, "AUTO_DETECT")` with WGS84 output and `extent="MAXOF"` (the component union). `DATA` ignores a missing contributor where another has a value; the last two arguments preserve the native signature and do not request a percentile. Masks and snap raster are unset. There is no resampling or longitude relocation step.

Each input must be a Float64 single band in EPSG:4326. The nominal cell spacing is `0.00416666665°` (per-axis relative difference at most `1e-7`); the allowed registration discrepancy at grid edges is `0.001` cell. These are limits for rejecting incompatible inputs, not offsets to apply. The national raster spans 86,195 columns × 12,863 rows with a northwestern corner near 179.25833333351645° W, 71.45833311895305° N.

## 4. Software requirements

The native spatial stage requires ArcGIS Pro **3.7.1 Advanced** and an available Spatial Analyst extension. Use its licensed Python environment with NumPy. A separate Python environment with the [pinned NetCDF dependencies](requirements-netcdf.txt) may write the NetCDF; set `netcdf_python` in your JSON to its executable if needed. The command-line scope and input roster can be checked without ArcPy.

## 5. Configuration and execution

Copy [example.national.json](example.national.json) to `national.json`. Set `component_root` to the prepared input tree, `layout` to the matching structure above, and `outdir` to a **new** directory outside the input tree with an existing parent. Paths are relative to the JSON. Run from `processing/`:

```console
python usgrids.py national.json --stage check
python usgrids.py national.json --stage spatial
python usgrids.py national.json --stage netcdf
```

The full check resolves the input roster and reports storage; the spatial stage enforces the storage floor. Use `--stage all` to run spatial then NetCDF in one command. For just the full-extent population TIFF, use a separate configuration with a different fresh output:

```console
python usgrids.py national_totalpop.json --stage check --variable TOTALPOP
python usgrids.py national_totalpop.json --stage spatial --variable TOTALPOP
```

The single-variable check enforces its disk budget. After an interrupted spatial stage, preserve the failed run for diagnosis and choose a new output directory before starting again.

## 6. Output products

The full spatial stage writes the 31 lossless LZW Float64 TIFFs to `geotiff/`, `tiffs.json` and `spatial_complete.json` (file hashes and component reconciliation). Conversion reads the verified rasters and preserves each mask in `USGRIDS_2020_NATIONAL_31vars.nc`. The single-variable route instead writes `geotiff/TOTALPOP_CNT_national.tif` and `TOTALPOP_only_complete.json`. It does not produce a NetCDF or fulfill the complete spatial stage.

## 7. Computational requirements

Allow space for 1,612 component TIFFs, working files and a 15-GiB operating reserve. Reference outputs occupy 9.81 GB for all 31 TIFFs plus 5.05 GB for the NetCDF. A single uncompressed Float64 plane is 8.87 GB even where most cells are NoData.

| Run | Starting free-space requirement |
| --- | --- |
| All 31 variables, spatial | At least 39.84 GB on the output filesystem (includes a full native plane and the operating reserve); allow extra room for actual GIS scratch. |
| NetCDF stage | 15 GiB reserve plus 5,046,576,081 bytes on the output filesystem. |
| TOTALPOP only, separate output and temp volumes | 26,586,550,376 bytes on output and 7,516,192,768 bytes on temp. |
| TOTALPOP only, same volume | 28,734,034,024 bytes free. |

The reference TOTALPOP TIFF occupies 419,212,225 bytes; its 52 source TIFFs total 353,267,581 bytes. Final compression does not predict native temporary size. Before starting Python, select a local system temporary volume with sufficient space. In the single-variable route the code verifies the native intermediate and sidecars before the final raster copy. The floors are planning minima, not peak-use guarantees.

## 8. Scientific validation and relevant limitations

For each variable the code independently sums each input and the national output in 32-row windows from south to north. It sums valid cells in Float64 per window, combines subtotals and components with `math.fsum`, and requires `abs(national_total - component_total) <= 1e-9 + 1e-12 * abs(component_total)` in the variable's units. Totals complement rather than replace tests of cell locations, masks and values.

A licensed cropped-grid experiment exercised all 31 variables. Separately, a fresh full-extent TOTALPOP TIFF, assembled from all 52 components, matched the reference TIFF byte-for-byte and the archived NetCDF population grid at **all 1,108,726,285 cells**. Of those, 62,967,001 were valid, including 25,270,316 valid zeros. Neither comparison found a mask, zero-class or value difference; the TIFF maximum absolute difference and RMSE were zero. A storage-only continuation completed the final native write after the original scratch budget interrupted the command. These results verify one full-extent national variable; they do not establish a fresh full-extent 31-variable NetCDF run.
