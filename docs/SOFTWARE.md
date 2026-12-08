# Software and reference geometry

To reproduce a geography, prepare its Census counts, matched blocks, area-water data, and exact reference grid; allocate the counts to grid cells; then export the GeoTIFF and NetCDF products. The geographic allocation uses licensed ArcGIS Pro software. See the [processing implementation and its input guide](https://github.com/kyttmacmanus/usgrids-2020-atlas/tree/review/reproducibility-and-editions-20261201/processing) for the command-line entry point, environment requirements, worked Delaware example, national configuration, and tests.

## Why the reference geometry matters

The 15-arc-second spacing identifies the lattice but does not specify which cells a geography includes, their recorded identifiers, native polygon precision, or feature order. Use the matching block Shapefile from the selected geography archive and the matching version of the prepared geometry package. Substituting a fresh grid from a bounding box cannot establish exact reproduction.

The companion specification distinguishes ordinary ordered polygon grids from Alaska’s signed Int32 sparse grid, and includes native templates where required. Puerto Rico uses the supplied block Shapefile directly. Restoring verified geometry and recreating the original selection from its source inputs are separate procedures. Follow the [reference geometry instructions](https://github.com/kyttmacmanus/usgrids-2020-atlas/blob/review/reproducibility-and-editions-20261201/processing/GEOMETRY.md) for file verification and restoration. The two Harvard identifiers in the [project introduction](../README.md) identify data editions, not a companion geometry deposit.
