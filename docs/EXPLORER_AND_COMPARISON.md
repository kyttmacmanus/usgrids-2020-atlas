# Reading the maps

Use the Explorer for one geography and variable and **Compare maps** to view two selections side by side. The two panels have independent legends. Equal-sized panels need not show equal geographic extents; Alaska, Hawaii, and Puerto Rico may appear as insets in the display. Use the scientific files for measurements.

## What the colors mean

Fixed classes use the same predetermined boundaries for a variable. Local quintiles divide the positive values within one geography; the same color can mean different values on two local maps. Global quintiles use positive values pooled across the 52 geographic components, excluding the national composite so its cells are not counted twice. “Global” means this study domain. Ties can produce fewer than five distinct positive classes. The two area variables offer Local and Global classifications. Check the legend for exact numeric bounds and units.

A valid zero is a measured or allocated value of zero. NoData identifies an excluded cell. The Explorer separates these categories. The count variables measure persons, households, or housing units, as defined for each variable; land and water are in square kilometres. In particular, WOMCHILD counts female persons aged 15–49. Its source expression does not measure female-headed households with children.

## Two ways to read the distribution

**Allocated values** shows each class's share of the total allocated count or area. The numerator is the sum of the original Float64 cell values in that class. **Grid cells** shows the percentage of valid cells falling into each class. A class can contain many cells and contribute little to the total; the two views answer different questions. A valid zero contributes one cell to the cell distribution but nothing to the allocated total. NoData contributes to neither denominator. When the total allocated value is zero, its percentage shares are undefined.

Class counts are checked against full-resolution histograms; sums are calculated in 1,024-by-1,024 windows and reconciled using an absolute tolerance of `1e-9 + 1e-12 × |reference total|`. The browser checks summary identity and classification before showing a value distribution. If the value summary is unavailable, the cell-count view remains usable.

For national TOTALPOP, the allocated sum is 334,733,492.4976411 persons and the corresponding Census benchmark is 334,735,155. This difference (about 1,662.50 persons, or 0.000497%) is distinct from national-to-component reconciliation, which has zero allocated-total residual in the recorded check. The evidence does not attribute the entire Census difference to a single cause.

## Comparing or sharing a selection

Compare the same variable using Fixed or Global classes for consistent color boundaries. For different variables, compare the definition, universe and unit as well as the colors. The [Delaware and Puerto Rico TOTALPOP example](https://kyttmacmanus.github.io/usgrids-2020-atlas/compare.html?g1=10&v1=TOTALPOP&c1=shared&g2=72&v2=TOTALPOP&c2=shared) uses the Global distribution. **Find data for this map** opens the format-specific catalog entries. Classification changes the map display, not the scientific files.
