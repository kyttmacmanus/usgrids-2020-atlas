# Software architecture

Start at [the processing guide](README.md). The command `python usgrids.py CONFIG --stage STAGE` selects either one geography (`state`, two-digit Census FIPS) or national assembly (`kind: national`). Select one scientific stage at a time or use `all` for the dependency chain. Data acquisition and native restoration from [USGRIDS 2020: Reference Grid Geometry](https://doi.org/10.7910/DVN/3W1VLE) are separate preparation steps: the CLI does not locate missing datasets or synthesize a fishnet.

An independently reconstructed [Delaware/DC fishnet generator](generate_verified_fishnet.py) is an alternative to restoring saved vertices for those two geographies. It runs before the spatial CLI and requires matched polygon support and the empty native template.

## From sources to products

```mermaid
flowchart TD
  D["Official 2020 Census DHC"] --> P["prepare_counts: 29 counts by GEOID"]
  A["acquire_inputs: science ZIP + reference geometry"] --> B["reference_blocks + reference_geometry: native blocks and indexed grid"]
  W["acquire_inputs: 3,222 TIGER water ZIPs"] --> C["water_catalog: ordered polygon components"]
  P --> R["usgrids → run_geography"]
  B --> R
  C --> R
  R --> S["land_allocation: standard or county-partitioned overlay"]
  R --> K["alaska: signed-ID, two-domain allocation"]
  S --> T["31 TIFFs for one geography"]
  K --> T
  T --> N["national: sum on the national grid across 52 geographies"]
  N --> U["31 national TIFFs"]
  T --> F["grid_netcdf: format conversion"]
  U --> F
  F --> V["validate_products: TIFF vs NetCDF; geography vs independent reference"]
  T --> V
  U --> V
```

For one geography, the count preparer converts a wide Census block table to 29 canonical counts. The spatial stage joins on GEOID, intersects blocks with water and indexed grid cells, allocates counts, and writes 31 GeoTIFFs. The converter writes NetCDF using the TIFFs' individual masks. For national assembly, the component TIFFs replace the block tables and overlays as inputs; the national stage reconciles 52 geographic components per variable and calls the same NetCDF converter.

| Python module | Role, inputs and outputs |
| --- | --- |
| [usgrids.py](usgrids.py) | Command-line entry point. Reads the configuration scope and dispatches to the geography or national coordinator. Rejects ambiguous scope. |
| [run_geography.py](run_geography.py) | Resolves config-relative paths, validates a state's count receipt, calls water preparation and the standard or Alaska allocator, writes TIFF mappings and invokes the NetCDF interpreter. |
| [prepare_counts.py](prepare_counts.py) | Retrieves official Census DHC county/block batches or reads a local CSV, joins fields by block GEOID, evaluates the count definitions, and checks block coverage, integers and demographic identities. |
| [water_catalog.py](water_catalog.py) | Checks extracted 2022 TIGER/Line county Shapefile membership and sidecars; writes a sibling configuration with all water polygons in county-code order. Spatial merging and clipping take place in ArcPy. |
| [acquire_inputs.py](acquire_inputs.py) | Acquires exact year-2022 county ZIPs from Census, safely extracts and rechecks individual members, and verifies existing science and companion inputs. Can resolve published original files through Harvard's read-only API; authenticated managed transfers remain at the repository. |
| [validate_products.py](validate_products.py) | Reads an explicit 31-TIFF mapping and its NetCDF in 256 × 256 windows. An optional independent geography TIFF archive and canonical block counts enable spatial and population comparisons. Returns JSON metrics and a nonzero exit for a failed scientific comparison. |
| [land_allocation.py](land_allocation.py) | Prepares state water; measures geodesic block and piece areas; computes count contributions; aggregates by PIXELID and rasterizes count and area fields, including county-partitioned overlays. |
| [alaska.py](alaska.py) | Uses shared block/piece geometry operations and Alaska's sparse signed cell IDs. Separates western/eastern footprints, adds shared-cell contributions in stable order, and places counts and areas on the same crop with their respective masks. |
| [national.py](national.py) | Resolves FIPS-ordered component rasters, checks registration and storage, performs the native cellwise SUM, reconciles totals and calls the NetCDF writer. Also supports one full-extent TOTALPOP TIFF. |
| [grid_netcdf.py](grid_netcdf.py) | Converts a complete 31-variable TIFF mapping to one NetCDF4 for a geography or the nation. Checks dimensions, WGS84 and cell alignment; preserves Float64 values, numeric zeros and per-variable masks. |
| [obtain_geometry.py](obtain_geometry.py) | Downloads an original HTTPS file to a new path and verifies trusted expected length and SHA-256 before accepting it. |
| [generate_verified_fishnet.py](generate_verified_fishnet.py) | Generates grid polygons from matched Delaware or DC blocks, checks the footprint and ordered native geometry against independent references, and reopens the new geodatabase. Rejects other geographies. |
| [reference_geometry.py](reference_geometry.py) | Decodes the supplied ordinary-grid package, verifies source digests, and optionally restores the ordered cells into an empty native-precision FileGDB. This is lossless restoration **from** production vertices, not generation of the original fishnet. |
| [reference_blocks.py](reference_blocks.py) | Verifies the matched block Shapefile family against its geography's specification; restores the native block feature class when required. Puerto Rico uses its verified Shapefile directly. |
| [native_reference_io.py](native_reference_io.py) | Shared low-level restoration support: checks and expands empty native templates, opens the GDAL library bundled with Pyogrio, and inserts explicit feature IDs, fields and ordered well-known binary (WKB) geometries. |

The [variable dictionary](variable_definitions.csv) maps source fields, formulas, units and raster names. The [geography registry](geographies.csv) supplies block counts and sorted-GEOID fingerprints. Start with the [Delaware](example.delaware.json), [Minnesota](example.minnesota.json), [Puerto Rico](example.puerto_rico.json), [Alaska](example.alaska.json) or [national](example.national.json) configuration. Use the [input guide](INPUTS.md), [geometry guide](GEOMETRY.md) and [national guide](NATIONAL.md) to supply the parts appropriate to each route.

## Tests and their scope

Run `python -m unittest discover -v` from this directory in the portable Python environment. Install both [NetCDF](requirements-netcdf.txt) and [geometry](requirements-geometry.txt) requirements for all fixtures, including the optional native binary decoding test. The tests use small inputs or mocked tool calls; a pass does not establish an end-to-end licensed spatial run.

| Test module | What it checks |
| --- | --- |
| [test_entrypoint.py](test_entrypoint.py) | Dispatch to state or national processing and rejection of ambiguous scope. |
| [test_prepare_counts.py](test_prepare_counts.py) | Official field formulas and keys, zero counts, ZIP reading, state registry and block fingerprints, invalid records and out-of-order API batches. |
| [test_science.py](test_science.py) | State routing, changed upstream inputs, GEOID joins, allocation eligibility and synthetic TIFF-to-NetCDF preservation of grid, values and masks. |
| [test_alaska.py](test_alaska.py) | Signed identifiers on both sides, whole-block partitions, count eligibility, stable accumulation, mask support and rejection of invalid reference grids. |
| [test_national.py](test_national.py) | FIPS order, valid/NoData reduction, alignment and totals; single-variable input scope, disk reservation and failure handling for native intermediates. |
| [test_generated_fishnet.py](test_generated_fishnet.py) | Checks the first Delaware cell’s exact native vertices/ring order and verifies that unsupported jurisdictions are rejected before input is opened. |
| [test_reference_geometry.py](test_reference_geometry.py) | Verified acquisition to a new path, HTTPS-only URLs and exact binary decoding of ordered signed IDs and polygon vertices. |
| [test_acquisition_validation.py](test_acquisition_validation.py) | Ordered county catalog, archive integrity and safe extraction, field-batch resume, public metadata/duplicate guards, and synthetic checks of grid axes, masks, units, count loss and valid zeros. |

For installation-level validation compare a fresh result with an independent scientific reference across **all** cells, including the valid-zero class, and compare TIFF and NetCDF for each variable separately. The [Alaska](ALASKA.md) and [national](NATIONAL.md) guides distinguish empirical results from untested spatial coverage.
