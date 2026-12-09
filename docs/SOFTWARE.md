# Software and reference geometry

To reproduce a geography, prepare its Census counts, matched blocks, area-water data, and exact reference grid; allocate the counts to grid cells; then export the GeoTIFF and NetCDF products. The geographic allocation uses licensed ArcGIS Pro software. See the [processing implementation and its input guide](https://github.com/kyttmacmanus/usgrids-2020-atlas/tree/810b20e687c8863ce446c4226aa5405fa122afd1/processing) for the command-line entry point, environment requirements, worked Delaware example, national configuration, and tests.

## Why the reference geometry matters

The 15-arc-second spacing identifies the lattice but does not specify which cells a geography includes, their recorded identifiers, native polygon precision, or feature order. Use the matching block Shapefile from the selected geography archive and the matching version of the prepared geometry package. Substituting a fresh grid from a bounding box cannot establish exact reproduction.

[USGRIDS 2020: Reference Grid Geometry](https://doi.org/10.7910/DVN/3W1VLE) supplies 52 compact, lossless packages. Select one geography, verify its ZIP against the geometry inventory, and restore the recorded native geometry. Ordinary packages preserve ordered polygon grids; Alaska preserves a signed Int32 sparse grid. Use the matching scientific edition's block Shapefile and the companion's native template where specified; Puerto Rico uses its block Shapefile directly.

Follow the [reference geometry instructions](https://github.com/kyttmacmanus/usgrids-2020-atlas/blob/810b20e687c8863ce446c4226aa5405fa122afd1/processing/GEOMETRY.md) for verification and restoration, then the [Delaware walkthrough](https://github.com/kyttmacmanus/usgrids-2020-atlas/blob/810b20e687c8863ce446c4226aa5405fa122afd1/processing/DELAWARE.md) for allocation and output comparison. Native restoration preserves a recorded input; it does not establish end-to-end numerical agreement for every product. Independent grid generation from matched blocks has been demonstrated for Delaware and the District of Columbia, not nationwide.
