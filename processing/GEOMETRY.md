# Reference grids and block geometry

A fishnet is the indexed set of grid-cell polygons used in the block overlay. A block is a Census source polygon identified by its 15-digit GEOID. Reproducing the released grid requires both the matching fishnet and the block geometry with its original coordinate storage precision and feature order. The scientific geography ZIP supplies the blocks; the separate **USGRIDS 2020 reference geometry, version 1.0** package supplies the grid and native restoration specifications.

## What to obtain

Use the [52-geography package inventory](docs/reference-geometry-v1.csv) for the exact archive name, byte count, SHA-256 and grid/block type. Match its FIPS to the scientific geography archive from the [NetCDF](https://doi.org/10.7910/DVN/GK6BXP) or [GeoTIFF](https://doi.org/10.7910/DVN/JJYP3A) edition. Each contains the corresponding block Shapefile in `Shapefile/`; keep `.shp`, `.shx`, `.dbf`, `.prj` and `.cpg` together. The block polygons themselves are not duplicated in the companion.

| Geography | Contents of its reference package | Use in the workflow |
| --- | --- | --- |
| 49 states other than Alaska, and DC | Exact ordered fishnet ZIP, native fishnet and block template ZIPs, block specification and README | Restore both native feature classes. |
| Puerto Rico | Exact ordered fishnet ZIP, native fishnet template, block specification and README | Restore the fishnet; verify and use the scientific block Shapefile directly. |
| Alaska | Signed Int32 `USGRIDS_2020_AK_signed_pixelids.tif`, native block template, block specification and README | Use the sparse signed-ID raster and restore the native block feature class. |

**Access:** no registered public endpoint and anonymous original-byte download/restoration of the companion packages have been verified. Use an authorized matching copy for local restoration. The scientific edition identifiers name data products, not the companion. Once a repository supplies a public HTTPS original-file URL, `python obtain_geometry.py URL NEW_FILE --bytes EXPECTED_BYTES --sha256 EXPECTED_HASH` verifies one download against the inventory. Use a new destination. A successful local restore tests the files on hand, not remote availability.

## Restore Delaware

Install the [geometry environment](requirements-geometry.txt). Unzip the **outer** Delaware geometry package into your input folder. Leave its inner ZIPs intact. Place the Delaware scientific geography archive alongside them. From `processing/`, assuming that folder is `inputs/`, run:

```console
python reference_geometry.py inputs/USGRIDS_2020_DE_exact_fishnet.zip --native-template inputs/USGRIDS_2020_native_fishnet_template.zip --new-gdb inputs/de_grid.gdb
python reference_blocks.py inputs/USGRIDS_2020_DE_NetCDF_Shapefile.zip inputs/DE.json --native-template inputs/USGRIDS_2020_native_block_template.zip --new-gdb inputs/de_blocks.gdb
```

Use `inputs/de_grid.gdb/cells` for `fishnet` and `inputs/de_blocks.gdb/blocks` for `blocks`, with `geoid_field: "GEOID20"`. Both destination geodatabases must be new. Omit destination/template arguments to verify the packaged geometry or Shapefile without creating a geodatabase. For Puerto Rico, verify with `python reference_blocks.py inputs/blocks_state_72.shp inputs/PR.json` and supply that same Shapefile to the allocator. For [Alaska](ALASKA.md), set `fishnet_kind` to `pixelid_raster` and supply the signed-ID raster as both `fishnet` and `alaska.grid_reference`.

The decoder preserves the original ordinary-grid vertices in well-known binary (WKB), native feature IDs and signed cell identifiers. It reopens the written FileGDB and verifies ordered geometry, feature count and native XY origin, scale and tolerance. The block verifier checks its specification against geometry, GEOIDs, county identifiers and ordered native IDs. A partial geodatabase from a failed check is not an accepted input; restart from the identified inputs and a fresh output path.

## Original fishnet generation versus exact restoration

Restoration reproduces a **recorded** native grid. Generation would reconstruct that grid from independent upstream inputs and the original indexing, selection, feature-order and precision rules. The nominal 86,400-column lattice and the relation `PIXELID = (row - 18720) * 86400 + column` help check placement, particularly for Alaska. They do not determine a state's selected cells, their native coordinate bits or their order. Use the retained reference for exact reproduction. No general generator is claimed equivalent to all 52 production grids.

## Attribution

Credit the Center for International Earth Science Information Network (CIESIN), Columbia University, for the version 1.0 prepared reference geometry and retain the Census, GPWv5 and applicable upstream source attribution. The enumerated geography packages and matching prepared block families are cleared for redistribution under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reusable [processing software has its own attribution](ATTRIBUTION.md).
