# Reference grids and block geometry

The grid used to allocate Census counts is a scientific input. [USGRIDS 2020: Reference Grid Geometry](https://doi.org/10.7910/DVN/3W1VLE) preserves that production grid for each of the 52 geographies: 51 sets of indexed cell polygons (fishnets) and Alaska’s sparse signed-ID raster. Restore the package for the geography of interest; there is no need to reconstruct a national grid first. The separate geography ZIP from either scientific edition supplies the Census block polygons, identified by 15-digit GEOID. The companion supplies the grid and the specifications needed to preserve native geometry, feature order and coordinate precision.

Read the [dataset documentation (PDF)](https://dataverse.harvard.edu/file.xhtml?fileId=14540301) for the data definitions, allocation equations and scientific limitations.

Exact restoration answers a specific question: are these the spatial inputs used in production? It does not by itself establish that a new overlay or a resulting demographic raster is identical. Test new outputs separately against an independent scientific reference.

## What to obtain

Use the [52-geography package inventory](docs/reference-geometry-v1.csv) for the exact archive name, byte count, SHA-256 and grid/block type. Match its FIPS to the scientific geography archive from the [NetCDF](https://doi.org/10.7910/DVN/GK6BXP) or [GeoTIFF](https://doi.org/10.7910/DVN/JJYP3A) edition. Each contains the corresponding block Shapefile in `Shapefile/`; keep `.shp`, `.shx`, `.dbf`, `.prj` and `.cpg` together. The block polygons themselves are not duplicated in the companion.

| Geography | Contents of its reference package | Use in the workflow |
| --- | --- | --- |
| 49 states other than Alaska, and DC | Exact ordered fishnet ZIP, native fishnet and block template ZIPs, block specification and README | Restore both native feature classes. |
| Puerto Rico | Exact ordered fishnet ZIP, native fishnet template, block specification and README | Restore the fishnet; verify and use the scientific block Shapefile directly. |
| Alaska | Signed Int32 `USGRIDS_2020_AK_signed_pixelids.tif`, native block template, block specification and README | Use the sparse signed-ID raster and restore the native block feature class. |

From the companion record’s Files tab, choose the geometry ZIP and use **Globus Transfer** to a writable collection. Obtain the matching block archive from either scientific edition the same way. See the [Atlas download instructions](https://kyttmacmanus.github.io/usgrids-2020-atlas/data.html#globus-download). Before unzipping, check the geometry package against the inventory: for Delaware, run `python acquire_inputs.py package geometry DE inputs` with the original ZIP in `inputs/`. The 52 registered geometry originals were independently retrieved, verified by SHA-256, and restored natively with the matching blocks. That result establishes restoration of these spatial inputs, not independent reproduction of all gridded counts.

<details>
<summary>Choose matching Harvard ZIPs by geography</summary>

Choose the grid input and **one** of the two scientific editions in the same row.
Both scientific ZIPs include the same five Shapefile components. Links open Harvard
file pages for Globus transfer. There is no national geometry ZIP.

| Geography | Grid input | Block source A | Block source B |
| --- | --- | --- | --- |
| Alabama | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530278) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501565) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499898) |
| Alaska | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530294) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501595) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499912) |
| Arizona | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530283) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501576) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499918) |
| Arkansas | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530268) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501586) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499911) |
| California | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530295) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501610) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499896) |
| Colorado | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530298) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501568) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499913) |
| Connecticut | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530275) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501574) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499933) |
| Delaware | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530279) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501564) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499931) |
| District of Columbia | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530284) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501605) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499646) |
| Florida | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530260) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501611) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499893) |
| Georgia | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530282) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501609) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499909) |
| Hawaii | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530264) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501572) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499908) |
| Idaho | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530258) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501558) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499906) |
| Illinois | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530277) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501596) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499941) |
| Indiana | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530281) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501580) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499924) |
| Iowa | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530257) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501571) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499915) |
| Kansas | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530301) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501587) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499922) |
| Kentucky | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530290) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501559) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499936) |
| Louisiana | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530270) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501599) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499895) |
| Maine | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530289) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501566) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499932) |
| Maryland | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530265) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501582) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499934) |
| Massachusetts | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530274) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501585) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499917) |
| Michigan | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530254) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501615) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499901) |
| Minnesota | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530288) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501600) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499899) |
| Mississippi | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530259) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501592) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499925) |
| Missouri | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530291) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501606) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499920) |
| Montana | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530271) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501594) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499910) |
| Nebraska | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530302) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501561) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499929) |
| Nevada | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530253) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501607) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499894) |
| New Hampshire | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530263) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501584) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499930) |
| New Jersey | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530252) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501591) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499928) |
| New Mexico | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530272) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501562) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499904) |
| New York | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530299) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501602) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499927) |
| North Carolina | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530276) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501603) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499935) |
| North Dakota | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530267) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501570) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499937) |
| Ohio | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530286) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501560) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499897) |
| Oklahoma | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530293) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501581) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499905) |
| Oregon | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530296) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501577) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499943) |
| Pennsylvania | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530269) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501593) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499892) |
| Puerto Rico | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530273) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501590) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499923) |
| Rhode Island | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530280) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501573) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499919) |
| South Carolina | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530285) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501614) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499914) |
| South Dakota | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530255) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501604) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499916) |
| Tennessee | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530287) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501612) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499902) |
| Texas | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530300) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501601) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499942) |
| Utah | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530266) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501578) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499907) |
| Vermont | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530251) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501588) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499939) |
| Virginia | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530292) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501589) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499926) |
| Washington | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530262) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501583) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499940) |
| West Virginia | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530261) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501569) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499921) |
| Wisconsin | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530297) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501597) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499903) |
| Wyoming | [Geometry](https://dataverse.harvard.edu/file.xhtml?fileId=14530256) | [GeoTIFF](https://dataverse.harvard.edu/file.xhtml?fileId=14501567) | [NetCDF](https://dataverse.harvard.edu/file.xhtml?fileId=14499900) |

</details>

## Restore Delaware

Install the [geometry environment](requirements-geometry.txt). Unzip the **outer** Delaware geometry package into your input folder. Leave its inner ZIPs intact. Place the Delaware scientific geography archive alongside them. From `processing/`, assuming that folder is `inputs/`, run:

```console
python reference_geometry.py inputs/USGRIDS_2020_DE_exact_fishnet.zip --native-template inputs/USGRIDS_2020_native_fishnet_template.zip --new-gdb inputs/de_grid.gdb
python reference_blocks.py inputs/USGRIDS_2020_DE_NetCDF_Shapefile.zip inputs/DE.json --native-template inputs/USGRIDS_2020_native_block_template.zip --new-gdb inputs/de_blocks.gdb
```

Use `inputs/de_grid.gdb/cells` for `fishnet` and `inputs/de_blocks.gdb/blocks` for `blocks`, with `geoid_field: "GEOID20"`. Both destination geodatabases must be new. Omit destination/template arguments to verify the packaged geometry or Shapefile without creating a geodatabase. For Puerto Rico, verify with `python reference_blocks.py inputs/blocks_state_72.shp inputs/PR.json` and supply that same Shapefile to the allocator. For [Alaska](ALASKA.md), set `fishnet_kind` to `pixelid_raster` and supply the signed-ID raster as both `fishnet` and `alaska.grid_reference`.

The decoder preserves the original ordinary-grid vertices in well-known binary (WKB), native feature IDs and signed cell identifiers. It reopens the written FileGDB and verifies ordered geometry, feature count and native XY origin, scale and tolerance. The block verifier checks its specification against geometry, GEOIDs, county identifiers and ordered native IDs. A partial geodatabase from a failed check is not an accepted input; restart from the identified inputs and a fresh output path.

## Original fishnet generation versus exact restoration

Restoration reproduces a **recorded** native grid. Generation would reconstruct that grid from independent upstream inputs and the original indexing, selection, feature-order and precision rules. The nominal 86,400-column lattice and the relation `PIXELID = (row - 18720) * 86400 + column` help check placement, particularly for Alaska. They do not determine a state's selected cells, their native coordinate bits or their order. The original upstream program and complete geography-selection rules have not been recovered. An independently reconstructed generator reproduces the **complete Delaware and District of Columbia** grids from their matched WGS84 blocks plus the empty native schema template. It uses no saved fishnet coordinate stream. With both [geometry](requirements-geometry.txt) and [NetCDF](requirements-netcdf.txt) dependency sets installed (Rasterio is needed for cell selection), extract the matching Shapefile family from the scientific geography ZIP, then run either command:

```console
python generate_verified_fishnet.py DE inputs/blocks_state_10.shp --native-template inputs/USGRIDS_2020_native_fishnet_template.zip --new-gdb inputs/de_generated.gdb
python generate_verified_fishnet.py DC inputs/blocks_state_11.shp --native-template inputs/USGRIDS_2020_native_fishnet_template.zip --new-gdb inputs/dc_generated.gdb
```

The generator selects all cells touched by the blocks on a WGS84 lattice originating at 180° W, 90° N, at exactly 1/240 degree per side before native coordinate storage. It enumerates cells by row north-to-south, then column west-to-east; assigns the signed global ID from the formula above and a sequential native feature ID; and writes a clockwise rectangular ring starting at its southeast corner. It quantizes via the native XY domain origin of (−400, −400), scale `999999999.99999988` and tolerance `8.983152841195215e-09`. Before and after writing it checks ordered geometry and IDs against trusted references and rechecks the native spatial reference.

**What matched.** From the actual individual blocks, fresh Delaware and DC geodatabases reproduced all 39,174 and 1,165 cells respectively: footprint, centers, ordered vertices, native feature IDs, signed cell IDs, interpreted CRS and XY storage precision. The new catalogs do not reproduce every serialization detail: their literal WKT omits an authority token and they omit the optional historical `LeftLongitude=-180` property. This verifies the scientific layers, not byte-identical geodatabase directories.

**Where that rule applies.** A separate screening experiment used the retained *dissolved boundaries*, not individual blocks, for all 51 ordinary grids. With the all-touched selection rule, six matched the ordered feature-ID, cell-ID and WKB digests: DC, Delaware, Hawaii, Michigan, South Carolina and Vermont. The other 45 did not. Only Delaware and DC have the independent block-based generation and fresh native readback above; the CLI accepts only those two.

In Minnesota the all-touched boundary rasterization missed five reference cells and added nine. Testing true polygon/cell intersections against the retained dissolved boundary recovered the complete 1,521,040-cell **footprint**. This does not verify native generation from individual Minnesota blocks or their ordered native output. In Puerto Rico, the selection added 16,111 cells even with true intersections; 192 shared polygons also differed in ring start/order despite matching vertex sets. For those geographies and the remaining ordinary grids use the exact reference packages.

**Alaska.** Its sparse WGS84 crop spans 419,942,040 lattice positions and contains 18,129,391 signed cell IDs. The retained successor workflow uses the signed raster as input to ArcGIS `RasterToPolygon` (`NO_SIMPLIFY`, field `Value`, `SINGLE_OUTER_PART`) and preserves the two longitude domains without wrapping. Replay of the scientific raster reference found no differing cells; the encoded TIFF bytes differed. Agreement of that raster geometry does not establish the original upstream polygon-generation procedure or statewide land/water reproduction. See [Alaska](ALASKA.md) for the longitude representation and area limitations.

## Attribution

Credit CIESIN, Columbia University, for the version 1.0 prepared reference geometry and retain the Census, GPWv5 and applicable upstream source attribution. The enumerated geography packages and matching prepared block families are cleared for redistribution under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The reusable [processing software has its own attribution](ATTRIBUTION.md).
