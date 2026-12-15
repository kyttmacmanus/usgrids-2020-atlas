# Reproduce Delaware: from Census blocks to 31 gridded variables

This walkthrough follows one state's estimates from the official 2020 Census counts to a GeoTIFF for each scientific variable and a NetCDF containing those same 31 grids. Delaware uses the statewide allocation route. The final comparison asks two different questions: did the format conversion preserve each grid, and do the newly calculated grids agree with the independent scientific edition?

Run the commands from `processing/`. Create an `inputs/` directory and copy [example.delaware.json](example.delaware.json) to `de.json` beside it. The configuration's paths are relative to **that file**. Select an output directory that does not yet exist. Use Python 3.11 for acquisition, restoration, conversion and validation; use a licensed ArcGIS Pro Python for the spatial stage (reference environment: ArcGIS Pro 3.7.1 Advanced).

```console
python -m pip install -r requirements-geometry.txt -r requirements-netcdf.txt
python usgrids.py de.json --stage check
```

Install these packages in the portable environment, not into the managed ArcGIS installation. The configuration check confirms its structure; it does not validate the GIS license or open the input layers.

## 1. Obtain the counts and geographic inputs

**Counts.** Supply the complete official Delaware DHC wide block CSV at `inputs/de_dhc_blocks.csv`, or fetch it from the Census API. Supply `CENSUS_API_KEY` privately through your session; do not put it in a command or configuration.

```console
python prepare_counts.py --geography DE --fetch-to inputs/de_dhc_blocks.csv --cache inputs/dhc_cache
```

On restart, verified county/field responses are reused. The [count preparer](SOURCE_PREPARATION.md) checks all 20,198 distinct block identifiers, calculates the 29 variables from the 95 source fields and checks the Census identities when the counts stage runs.

**Scientific geography and companion inputs.** Keep the original ZIP names. The [NetCDF edition](https://doi.org/10.7910/DVN/GK6BXP) supplies the blocks; the [GeoTIFF edition](https://doi.org/10.7910/DVN/JJYP3A) provides the independent reference below and also contains the matching blocks. The separate [Reference Grid Geometry package](GEOMETRY.md) supplies the native grid and its restoration information, **not** another set of gridded estimates.

For an unpublished version, use an authorized repository session and the download route offered on that record; place the originals in `inputs/`. Obtain the companion through the authorized route on [USGRIDS 2020: Reference Grid Geometry](https://doi.org/10.7910/DVN/3W1VLE). Do not substitute an edition DOI for a companion DOI or assume anonymous access from a DOI assignment. Verify all three local ZIPs:

```console
python acquire_inputs.py package NetCDF DE inputs --bytes 22262592 --sha256 9f0067697a1ad17bc65689cde825a26c51934ed34dba4d60ddc11253e625bea3
python acquire_inputs.py package GeoTIFF DE inputs --bytes 24160100 --sha256 da6aac6bdd6db4a44ad0888b4bfb6a3130051d110cc1352b108dc55245b6e381
python acquire_inputs.py package geometry DE inputs --extract-to inputs/de_geometry
```

The companion's trusted length and SHA-256 come from the [reference inventory](docs/reference-geometry-v1.csv); the command expands only its outer package. For a **published** science edition, adding `--public-doi edition` to its command can fetch a missing original via the [Dataverse Data Access API](https://guides.dataverse.org/en/latest/api/dataaccess.html). For published geometry, pass `--public-doi 10.7910/DVN/3W1VLE`. The utility reads the published inventory, requires a unique filename and exact size, and verifies the downloaded bytes. If the record requires a managed transfer, retrieve through the record instead and re-run the same local verification. Public download availability must be tested after release.

**Water.** Obtain the nationwide 2022 TIGER/Line water components in their versioned order:

```console
python acquire_inputs.py water inputs/water_zips inputs/tiger2022
python water_catalog.py inputs/tiger2022 de.json de.full_water.json
```

The complete 3,222-county collection is required for this route: water from adjacent jurisdictions can intersect Delaware blocks. An independently verified prepared Delaware water layer is an alternative; the reference has 1,473 features and the feature count alone does not identify it. See [water modes](INPUTS.md#water-modes). If using that alternative, keep the prepared-layer path in `de.json` and use that file instead of `de.full_water.json` in **all** remaining stages.

## 2. Restore the production geometry

```console
python reference_geometry.py inputs/de_geometry/USGRIDS_2020_DE_exact_fishnet.zip --native-template inputs/de_geometry/USGRIDS_2020_native_fishnet_template.zip --new-gdb inputs/de_grid.gdb
python reference_blocks.py inputs/USGRIDS_2020_DE_NetCDF_Shapefile.zip inputs/de_geometry/DE.json --native-template inputs/de_geometry/USGRIDS_2020_native_block_template.zip --new-gdb inputs/de_blocks.gdb
```

These commands reopen the new feature classes and compare ordered geometry, identifiers and native precision. Expect **39,174** indexed cells at `inputs/de_grid.gdb/cells` and **20,198** blocks at `inputs/de_blocks.gdb/blocks`, with the block join field `GEOID20`. Exact restoration is the nationwide input route; complete downstream scientific reproduction is a separate claim. The [independent Delaware/DC generator](GEOMETRY.md#original-fishnet-generation-versus-exact-restoration) is an additional example for those two jurisdictions.

## 3. Allocate, rasterize and convert

In the portable environment, verify the configuration and create the canonical counts:

```console
python usgrids.py de.full_water.json --stage check
python usgrids.py de.full_water.json --stage counts
```

In the licensed ArcGIS environment, run:

```console
python usgrids.py de.full_water.json --stage spatial
```

The overlay computes geodesic land and water areas and assigns each eligible piece's share of its block count to its grid identifier. The spatial stage writes 29 count and two area TIFFs under `de_results/geotiff/` and maps each variable to its own TIFF in `de_results/tiffs.json`. The [method diagram and eligibility rules](README.md#how-land-area-allocation-works) explain why a zero count on valid land differs from NoData. Return to the portable environment to convert:

```console
python usgrids.py de.full_water.json --stage netcdf
```

The product is `de_results/usaDE_31vars.nc`. Its longitude and latitude coordinates are pixel centers; each scientific variable retains its own TIFF mask.

## 4. Validate against the two independent standards

```console
python validate_products.py de_results/tiffs.json de_results/usaDE_31vars.nc
python validate_products.py de_results/tiffs.json de_results/usaDE_31vars.nc --reference inputs/USGRIDS_2020_DE_GeoTIFF_Shapefile.zip --geography DE --counts de_results/canonical_counts.csv
```

The first command checks CRS, dimensions, pixel-center axes, variable names, units, masks, valid zeros and exact values for all 31 TIFF/NetCDF pairs. Two entirely masked arrays can be identical, but do not pass as a scientific field. The second command also reads every corresponding TIFF from the independent edition; it reports per-variable totals, exact differences, RMSE, maximum error and zero-class changes. It binds the input count table to the requested jurisdiction by checking its complete, ordered DHC block-ID fingerprint with a temporary on-disk index. Raster reads are bounded to 256 × 256 cells. Capture standard output as JSON if desired. Exit 0 means all requested comparisons passed, 1 indicates a scientific discrepancy, and input or metadata errors also return nonzero. Count differences requiring independent loss accounting are flagged for further evidence, not automatically excused.

| Measured Delaware result | Scientific interpretation |
| --- | --- |
| 20,198 source blocks; 29 canonical count columns | The prepared table matched the independent canonical table byte-for-byte. All source blocks were accounted for. |
| 39,174 indexed fishnet cells | Restored ordered vertices, native IDs and storage precision matched the reference. |
| 113,104 block–cell intersections; 101,929 eligible pieces; 31,535 valid count pixels | Only pieces with positive block land and positive piece land after rounding to five decimals contribute counts. Area rasters retain unrounded values. |
| Source TOTALPOP 989,948; independently accounted allocation and measured raster total 989,946.8229206394 | The 1.1770793606-person difference is explained by excluded pieces and geometry coverage, not missing Census blocks. Different Float64 summation orders can change the last decimal places. |
| 31/31 TIFF-to-NetCDF pairs exact; 30/31 independent spatial comparisons passed | All 29 counts and PIXEL_WATER met the scientific comparison. Passing the numerical envelope does not imply bitwise identity between overlays. |
| PIXEL_LAND: 97 valid zero-class transitions; unchanged NoData mask | 94 reference zeros became tiny positives and three positives became zero. The largest positive at those locations was 3.9730 × 10⁻⁸ km². None changed count eligibility; all 29 count variables remained NoData at those locations in both products. Keep the raw areas unchanged. |

Puerto Rico and Minnesota also passed 30/31, with 354 and 368 valid-land zero-class changes respectively. Minnesota's independent allocation accounting covered all 87 county overlays. See [Alaska](ALASKA.md) and [national validation](NATIONAL.md) for their separate geographic and variable coverage.
