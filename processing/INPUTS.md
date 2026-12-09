# Choosing inputs for one geography

A state code selects a Census block universe and an allocation route. A reproducible run also needs the same spatial inputs: the block polygons, indexed grid and water polygons. The Delaware examples below use FIPS `10`. Keep complete Shapefile families together and preserve file geodatabases as directories.

| Input | Source and required properties |
| --- | --- |
| Block counts | [2020 Census Demographic and Housing Characteristics File](https://api.census.gov/data/2020/dec/dhc.html), block level, complete GEOID coverage and the fields in the [variable dictionary](variable_definitions.csv). See [source preparation](SOURCE_PREPARATION.md). |
| Block polygons | The block Shapefile inside either USGRIDS scientific geography ZIP, with its corresponding companion block specification. Retain WGS84 coordinates, native precision, feature order, county code and 15-digit GEOID, including leading zeros. Restore the native feature class for 51 geographies; Puerto Rico uses its verified Shapefile directly. See [geometry restoration](GEOMETRY.md). [2020 TIGER/Line](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.2020.html) describes the underlying tabulation geography. |
| Analysis fishnet | The [USGRIDS 2020: Reference Grid Geometry](https://doi.org/10.7910/DVN/3W1VLE) package for the same geography. For 51 geographies restore the ordered polygons and `PIXELID`; for Alaska use its sparse signed-ID reference raster. For Delaware and DC there is also a [verified reconstruction from matched blocks](GEOMETRY.md#original-fishnet-generation-versus-exact-restoration); the original upstream generator remains unidentified. A new rectangular grid with nominal 15-arc-second cells does not supply the matched vertices, IDs or support. |
| Area-water polygons | Use the matched prepared state clip, the complete prepared national merge, or all [2022 TIGER/Line AREAWATER](https://www2.census.gov/geo/tiger/TIGER2022/AREAWATER/) county components. Water across a state boundary can intersect its blocks, so a list restricted to one state's counties can omit relevant features. |

## Water modes

To acquire the exact inputs directly from the [Census 2022 distribution](https://www2.census.gov/geo/tiger/TIGER2022/AREAWATER/), run:

```console
python acquire_inputs.py water inputs/water_zips inputs/tiger2022
```

The [county source catalog](docs/tiger2022-areawater.csv) contains the five-digit county codes, original byte counts and SHA-256 fingerprints measured on Census's ZIPs. These are source identities, not hashes of scientific outputs. The 3,222 ZIPs total 1,158,776,340 bytes; allow additional space for extracted files and the ArcGIS merge. Re-running this command rechecks existing originals and extracted members and downloads only missing county ZIPs. A conflict stops the workflow without replacing a file. Use `--offline` to require cached ZIPs, or `--verify-existing` for a read-only check of a complete cache and extraction. `--sample-county 10001` is a diagnostic only, not a state water preparation route.

- **`prepared`:** one matched WGS84 state water clip. The Delaware reference has 1,473 features; matching that count alone does not establish polygon identity.
- **`nationwide`:** one national merged polygon layer containing the 2,256,266 features from the matched 2022 inputs. The spatial stage clips the **blocks** with these water polygons.
- **`ordered_components`:** extract the 3,222 official county archives for the 52 jurisdictions, retaining `.shp`, `.shx`, `.dbf` and `.prj`. The following command validates county membership, sidecars and order, then writes a sibling configuration:

```console
python water_catalog.py inputs/tiger2022 de.json de.full_water.json
python usgrids.py de.full_water.json --stage check
```

Use the generated configuration for **all** stages. ArcGIS merges the polygons in five-digit county FIPS order and clips the block features in WGS84. The county catalog validates membership, not coordinate fidelity. A Census ALAND/AWATER attribute or gridded area product is not the water polygon used in these overlays.

## Choosing a processing route

Start from [Delaware](example.delaware.json) for the standard route, [Puerto Rico](example.puerto_rico.json) for direct Shapefile geometry, [Minnesota](example.minnesota.json) for county partitions, and [Alaska](ALASKA.md) for its sparse grid and longitude domains. Use [the geometry guide](GEOMETRY.md) for package names, fixity, access status and verification. Public Census inputs alone are insufficient for exact spatial reproduction without the matching block polygons and reference geometry.
