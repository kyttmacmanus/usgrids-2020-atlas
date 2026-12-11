# Alaska: one state on two longitude domains

Alaska spans the antimeridian. Its allocation uses a sparse grid and separates
the western and eastern longitude domains before assembling the statewide
rasters. Set `"state": "02"` to select this route. Use the [matched block
geometry and grid](GEOMETRY.md), [2020 DHC counts](SOURCE_PREPARATION.md) and
[2022 TIGER/Line water polygons](INPUTS.md). Reserve space for county
overlays, sparse arrays, domain rasters and 31 final TIFFs.

## Supplying the grid

Provide one of three **explicit** Alaska input configurations. Path examples
are relative to the configuration file; replace them with your inputs.

| Top-level `fishnet` | `alaska.fishnet_kind` | Other `alaska` settings |
| --- | --- | --- |
| WGS84 polygon feature class containing the signed integer `PIXELID` | `polygons` (default) | `grid_reference`: retained historical grid for its affine and crop |
| Single-band Int32 GeoTIFF with signed global cell IDs | `pixelid_raster` | `grid_reference`: retained historical grid for its affine and crop |
| Original single-band historical land-area GeoTIFF (its **mask only**) | `paired_area_masks` | `water_mask`: original corresponding water-area GeoTIFF (its **mask only**); the first input also provides the reference grid unless `grid_reference` is supplied |

For example, the Alaska-specific portion for paired masks is:

```json
{
  "fishnet": "inputs/grids/ak_historical_land.tif",
  "alaska": {
    "fishnet_kind": "paired_area_masks",
    "water_mask": "inputs/grids/ak_historical_water.tif",
    "county_field": "COUNTYFP20"
  }
}
```

The two masks describe the original grid footprint. The top-level `water`
option separately supplies TIGER 2022 polygons for measured water area.
For the [version 1.0 reference package](GEOMETRY.md), use the supplied signed-ID
TIFF as both `fishnet` and `alaska.grid_reference`, with `fishnet_kind`
set to `pixelid_raster`. A statewide bounding box includes unsupported cells.

The native GIS stage requires ArcPy and NumPy. Paired-mask preparation also
requires Rasterio in that interpreter; the optional mask step writes only
an integer **ID geometry input**, never a final scientific surface. All final
rasters are written by ArcGIS. No live network access or user-specific path
is used. A fresh run refuses to overwrite its input or an existing output
directory. Intermediate files are removed only from the run's private directory
after all 31 TIFFs are written; on failure they remain available.

## How the calculation works

1. The historical lattice is north-up WGS84 with a nominal cell size of
   0.00416666665°. Its cropped dimensions are 86,195 by 4,872, but only
   18,129,391 cells belong to its sparse support. The first global row/column
   is (4450, 178). IDs use
   `(global_row - 18720) * 86400 + global_col`, not raster index or OBJECTID.
   The implementation verifies the support fingerprint, center positions and
   cell sizes; it does not create polygons for the whole rectangular crop.
2. Classify whole blocks by county. Split county 016 into western/eastern
   longitudes, giving 31 partitions from 30 counties. Do not split a polygon
   merely because the state spans the dateline: a source block whose envelope
   crosses the representation boundary is an error. Select intersecting
   sparse fishnet polygons separately for each county/side.
3. Measure geodesic block area (km²); clip by prepared state water; store
   block wet area as Float32 and dry area as Float64. Intersect the block
   polygons with local cells (no input rank override); measure intersection
   area and clipped water in double precision. Missing water for an existing
   piece is zero; dry area is `max(total - wet, 0)`. A missing piece is
   not a zero-area observation.
4. Sum all piece land and water separately by signed PIXELID. Join only the
   **local** fishnet; convert its sums with `PolygonToRaster(CELL_CENTER)`.
   Accumulate westerly area rasters by sequential `SUM` in county order.
   East contains only 016_E. Use `FIRST` between proven-disjoint longitude
   domains, plus two NoData corner anchors to preserve the global crop.
5. For counts, retain only finite pieces with block dry area > 0 and
   `numpy.round(piece_dry_km2, 5) > 0`. Compute the **unrounded** Float64
   weight `piece_dry_km2 / block_dry_km2`, then multiply the block's
   canonical count by that weight. Reduce in stable source-row order within
   PIXELID and fixed part order within each longitude domain. Shared pixels
   receive both contributions. Place one variable at a time by signed ID;
   do not average, rescale or renormalize. Valid zero counts stay zero;
   absence of eligible pieces stays NoData. Preserve the count mask independently
   of the two area masks.
6. Write 29 count and two area TIFFs (Float64, WGS84, lossless LZW). The
   shared NetCDF stage reads these TIFFs and their individual masks.

## What has been tested

`python -m unittest test_alaska` covers both longitude domains, signed negative
IDs, stable reduction, overlap/zero/NoData, the five-decimal eligibility gate,
and rejection of an invalid geographic representation. In a test **starting
from retained intersections**, all per-PIXELID count arrays matched across
659,362 intersections in three county/side partitions. On the eastern
Aleutian component, the 29 count grids matched, and the two area fields
agreed to within 2.8 × 10⁻¹⁷ km² with identical masks.

A different experiment **recomputed the water overlay** for the eastern
component. All 29 counts matched, but both area checks failed. Two serial
water clips agreed with one another on 54,834 clipped features and 66,231
tested pixels. Compared with the retained measurements, 1,089 piece-water
values differed before field storage or joining; 109 land pixels changed
between zero and positive. The original clipped polygons were not retained,
so the source of the difference remains unresolved. Neither experiment
establishes statewide Alaska equivalence. For another run, compare all 31
grids with the independent scientific reference.
