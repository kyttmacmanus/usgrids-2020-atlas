# USGRIDS 2020 scientific processing

USGRIDS 2020 allocates demographic and housing counts from 2020 Census blocks to a 15-arc-second geographic grid using land-area-weighted spatial allocation. It estimates how much of each block's count belongs to the land in each intersecting cell. Values may therefore be fractional. Each of the 50 states, the District of Columbia and Puerto Rico has 29 count GeoTIFFs, two area GeoTIFFs and a NetCDF containing the same 31 variables. The [national workflow](NATIONAL.md) sums the 52 geographic components at their grid locations.

![Block A's 12 people allocate 8 and 4 to cells 101 and 102; block B contributes 3 more to cell 102.](docs/allocation-example.svg)

In this hypothetical example, block A's 0.08 km² includes 0.02 km² of water. Its density is 12 ÷ 0.06 = 200 people per km² of block land. The two pieces contribute 8 and 4 people. Adding block B's 3 people gives cell totals of 8 and 7. The calculation uses land, not total polygon area; cell boundaries do not change the block's source count. The [allocation rules](#how-land-area-allocation-works) below also cover ineligible pieces and valid zeros.

## Start with one geography

**[Reproduce Delaware: acquire inputs, restore the native grid, run the allocation, and compare all 31 outputs](DELAWARE.md).** The walkthrough separates exact TIFF-to-NetCDF equivalence from agreement with an independently distributed reference.

Run commands from `processing/`. [Prepare the count table](SOURCE_PREPARATION.md), [obtain the matched grid and blocks](GEOMETRY.md), and [prepare area-water polygons](INPUTS.md). Use [the Delaware configuration](example.delaware.json) for a first run. Its paths are examples; copy it to your own configuration directory, point it to your files and choose a new output directory whose parent already exists. Paths resolve relative to the configuration file.

```console
python usgrids.py example.delaware.json --stage check
python usgrids.py de.json --stage counts
python usgrids.py de.json --stage spatial
python usgrids.py de.json --stage netcdf
```

The example check reads configuration, not geometry or license status. Use the same edited `de.json` for all three processing stages. The counts stage creates the output directory and writes `canonical_counts.csv`; spatial writes 31 single-band GeoTIFFs under `geotiff/` and the variable-to-file index `tiffs.json`; netcdf writes `usaDE_31vars.nc`. Each stage verifies applicable upstream receipts and hashes before using prior results. Keep input files unchanged during the run; paths alone do not identify the contents of a geodatabase. After an interrupted spatial run, retain the partial directory and use a fresh output for a new run.

## Software and inputs

| Stage | Environment | Inputs |
| --- | --- | --- |
| Prepare counts | Python 3.11 standard library; Census API key only for online acquisition | Complete official 2020 DHC block table with source fields listed in the [variable dictionary](variable_definitions.csv) |
| Restore native geometry | Python 3.11 with [geometry dependencies](requirements-geometry.txt); tested with the Windows x86-64 Pyogrio/GDAL wheel | Geography reference ZIP and corresponding scientific block Shapefile family |
| Allocate and rasterize | Licensed ArcGIS Pro Python with ArcPy (reference: Pro 3.7.1 Advanced); Alaska also uses NumPy, and Rasterio for its paired-mask input option | Canonical counts, prepared block polygons, matching indexed grid and 2022 TIGER/Line area-water polygons |
| Write NetCDF | Python 3.11 with [NetCDF dependencies](requirements-netcdf.txt); output filesystem must support hard links | All 31 verified geography or national TIFFs and their variable mapping |

Install the portable dependencies in a separate environment. For example, `python -m pip install -r requirements-netcdf.txt -r requirements-geometry.txt` provides both sets for tests and restoration. Set `netcdf_python` in the geography configuration if the NetCDF writer uses a different interpreter. Use ArcGIS Pro Python for the spatial stage; the portable packages do not supply ArcPy.

## How land-area allocation works

1. Join the canonical counts to block polygons using the 15-digit Census GEOID. A block's land area is its geodesic polygon area less the geodesic area of its intersection with water (square kilometres). Missing water for an existing polygon contributes zero; negative land residuals are clamped to zero.
2. Intersect blocks with indexed grid polygons. For a block with positive land area and a piece with land area positive after rounding to five decimal places, the contribution is **(block count ÷ block land area) × piece land area**. The calculation uses unrounded areas; rounding determines eligibility only. Water area on blocks is stored as single precision, and on pieces as double precision. A block without eligible land may have a positive Census count with no gridded contribution.
3. Sum contributions by `PIXELID` and rasterize using ArcGIS `CELL_CENTER` at `0.00416666665` degrees. A valid zero means eligible land received zero count; NoData means no valid observation. `PIXEL_LAND` and `PIXEL_WATER` are independently summed areas in km². Variables retain their own masks.
4. The NetCDF writer reads the TIFFs without resampling. It checks WGS84 registration to within `1e-7` pixel at the four corners; writes Float64 values on pixel-center coordinates with north-to-south rows; and applies lossless zlib compression (level 4, shuffle). The `spatial_ref` grid-mapping variable describes the coordinate reference system.

The [geography registry](geographies.csv) gives the component codes and block coverage. Minnesota, Oklahoma and South Carolina use county-partitioned overlays, with whole blocks and contributions summed across county boundaries. [Alaska](ALASKA.md) uses a sparse signed-ID grid across two longitude domains. Use each geography's own prepared inputs; grid spacing alone does not determine its footprint, vertices or identifiers.

## Software architecture

[Architecture and tests](ARCHITECTURE.md) traces the two command-line routes and identifies every Python module. To exercise the portable fixtures in the environment with both dependency sets, run:

```console
python -m unittest discover -v
```

For a scientific comparison, inspect grid dimensions, transform, CRS, variable-specific NoData mask, valid zeros, individual cell values and totals. Compare each NetCDF variable with its own TIFF. Passing a unit test or comparing a statewide sum alone does not establish spatial equivalence. The [national guide](NATIONAL.md) describes the full-extent and cropped validation scopes.

## Data and credit

The [Scientific Atlas](https://kyttmacmanus.github.io/usgrids-2020-atlas/) provides maps and edition access information. The edition identifiers are [NetCDF — 10.7910/DVN/GK6BXP](https://doi.org/10.7910/DVN/GK6BXP) and [GeoTIFF — 10.7910/DVN/JJYP3A](https://doi.org/10.7910/DVN/JJYP3A). The [geometry guide](GEOMETRY.md) describes the inputs provided by [USGRIDS 2020: Reference Grid Geometry](https://doi.org/10.7910/DVN/3W1VLE). See [attribution and software license](ATTRIBUTION.md) for dataset authorship, acknowledgments and use of this implementation.
