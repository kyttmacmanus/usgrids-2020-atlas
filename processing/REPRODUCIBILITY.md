# Reproducing one geography: Delaware

Use Delaware (FIPS 10) to check the workflow before selecting another geography.
Run the commands below from the repository's `processing/` directory. No command
requires a particular drive letter, user account or workstation layout.

## Check the software before downloading inputs

Use Python 3.11 for source preparation and the portable tests. For NetCDF,
install [requirements-netcdf.txt](requirements-netcdf.txt) in a separate
environment. If restoring native geometry, see
[requirements-geometry.txt](requirements-geometry.txt) and the [geometry guide](GEOMETRY.md).
Spatial allocation requires licensed ArcGIS Pro Python; the reference was
ArcGIS Pro 3.7.1 Advanced. Do not replace its GIS libraries with pip wheels.

```console
python usgrids.py example.delaware.json --stage check
python -m unittest discover -v
```

The first command checks the JSON, not the presence of the Census/GIS inputs
or an ArcGIS license. The second exercises small local fixtures; it is not a
statewide test. Use a filesystem that supports hard links for newly created
outputs. Verify free space for working geometries as well as final files.

## Obtain four distinct inputs

1. **Block counts.** Use the official
   [2020 Census Demographic and Housing Characteristics File](https://api.census.gov/data/2020/dec/dhc.html).
   See [source preparation](SOURCE_PREPARATION.md) for the block-level query,
   required fields and key handling. Either supply the complete wide block
   CSV or acquire it with the first command below. Its parent must exist;
   the command will not overwrite an existing file.
2. **Block polygons.** Use the complete Delaware Shapefile family from the
   matching geography archive, including the index, attributes, projection
   and encoding sidecars. The two scientific editions have assigned records:
   [NetCDF](https://doi.org/10.7910/DVN/GK6BXP) and
   [GeoTIFF](https://doi.org/10.7910/DVN/JJYP3A). Both are currently
   unpublished. Do not rely on either link for an anonymous file download yet.
3. **Matching grid and native block specification.** The companion package
   `USGRIDS_2020_DE_geometry_inputs.zip` is separate from the scientific
   product. It contains the exact fishnet ZIP, native templates and
   `DE.json`; it is not a nationwide grid generator. Until a publicly
   accessible companion deposit is verified, use an authorized copy from
   the provider. Use the [native restoration commands](GEOMETRY.md) and
   check the restored precision and identifiers before using the layers.
4. **Area water.** Supply the matched historical prepared water, or the
   ordered nationwide [TIGER/Line 2022 AREAWATER inputs](https://www2.census.gov/geo/tiger/TIGER2022/AREAWATER/)
   prepared as in [INPUTS.md](INPUTS.md). A state-only list can omit
   cross-boundary water. The area rasters are outputs, not water geometry.

```console
python prepare_counts.py --geography DE --fetch-to dhc_DE.csv
python prepare_counts.py --geography DE --input dhc_DE.csv --output counts_DE.csv
```

The online command requires a Census API key in the session, not in a file,
URL or shell argument. With the official wide CSV already on disk, run only
the offline second command. Expect one row per block (20,198 for Delaware),
unique 15-digit GEOIDs and 29 integer count columns. `counts_DE.csv` is a
check product; the geography configuration's `source` is the **raw wide
table**, not this 29-column output.

## Run the spatial and NetCDF stages when the inputs are available

Copy `example.delaware.json` to a new configuration such as `de.json`.
Set `source`, `blocks`, `fishnet` and `water` to the matching inputs; relative
paths resolve from the configuration's directory. Set `outdir` to a **new**
directory with an existing parent. If NetCDF uses a different interpreter,
set `netcdf_python` accordingly. Use the ArcGIS interpreter for the spatial
stage. The initial state-count check above is optional and does not replace
the following pipeline stage or its receipts:

```console
python usgrids.py de.json --stage check
python usgrids.py de.json --stage counts
python usgrids.py de.json --stage spatial
python usgrids.py de.json --stage netcdf
```

Look for `canonical_counts.csv`, `geotiff/` with 29 count and two area TIFFs,
the `tiffs.json` variable-to-file map, and `usaDE_31vars.nc`. Compare each
NetCDF variable with its corresponding TIFF: CRS, grid, full NoData mask,
valid zeros and all cell values. For another jurisdiction select its own
inputs/configuration; Minnesota uses county partitions and
[Alaska](ALASKA.md) has a distinct signed-ID/dateline route.

**Offline checks on the documented inputs.** The 30 portable tests passed on
Python 3.11.9. From the official Delaware block table, the example recreated
the complete canonical CSV byte-for-byte (20,198 blocks × 29 counts). A fresh
native restoration also verified all 39,174 Delaware fishnet cells and all
20,198 block polygons against their geometry specifications. These checks used
local copies of the prepared inputs; they were not anonymous download tests
and did not rerun spatial allocation. Unlike a state configuration check,
national `--stage check` needs actual component files. It resolved all 1,612
existing state TIFFs in `archive_tiffs` layout without starting a build.

**Earlier spatial comparisons:** independent state comparisons passed
all 29 counts and `PIXEL_WATER` in Delaware, Puerto Rico and Minnesota.
For `PIXEL_LAND`, 97, 354 and 368 cells respectively differed between valid
zero and small positive land area; their NoData masks did not change.
In an eastern Alaska fixture all 29 counts matched, but the area checks did
not: the original clipped water geometry was not retained. These results do
not establish strict statewide Alaska equivalence or anonymous acquisition
of the prepared geometry. National assembly has separate prerequisites and
storage checks; see [NATIONAL.md](NATIONAL.md).
