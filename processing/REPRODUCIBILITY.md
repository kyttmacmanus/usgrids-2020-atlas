# Reproduce Delaware and interpret the comparison

Follow the [Delaware walkthrough](DELAWARE.md) from acquiring the four input families through restoring geometry, allocating counts, converting the 31 GeoTIFFs to NetCDF and comparing the result with an independent edition. Use the [project guide](README.md) for dependencies and the [geometry guide](GEOMETRY.md) to restore the native grid and blocks using [USGRIDS 2020: Reference Grid Geometry](https://doi.org/10.7910/DVN/3W1VLE).

## How to interpret the result

These comparisons answer three different scientific questions:

| Comparison | Delaware result | Meaning |
| --- | --- | --- |
| Source preparation | 20,198 blocks × 29 variables = 585,742 canonical values; the count table matched the reference bytes | This tests the demographic source table, not the spatial allocation. |
| Format equivalence | All 31 GeoTIFF layers of an existing Delaware run matched its NetCDF variables in grid, masks, zeros and values | The same numerical observations survived conversion, including zeros. |
| Independent spatial comparison | **30/31 strict**: all 29 count variables and water area passed; 97 valid land-area cells differed in zero class, with no NoData-mask changes | A zero is an observation. These cells were not missing in either result. Format agreement does not erase the land-area difference. |

The recorded production-input restoration covered 39,174 indexed grid cells and 20,198 source blocks. The Census source population was 989,948; independently reconstructed eligible contributions and the new raster each totaled 989,946.8229206394. The residual of about 1.1770793606 persons is accounted for by piece eligibility and geometric coverage, not by dropping an unjoined source block. Do not renormalize the estimates or change the zero threshold to remove the residual.

Delaware is a standard statewide overlay. It does not establish end-to-end equivalence for [Alaska](ALASKA.md), county-partitioned runs or the [national composite](NATIONAL.md). Nationwide restoration of reference inputs and nationwide scientific output reproduction are different claims.
