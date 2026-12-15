# U.S. Census Grids, 2020

USGRIDS maps 2020 Census demographic and housing counts from census blocks onto a 15-arc-second grid. The products cover the 50 states, Washington, DC, and Puerto Rico, individually and in a national composite. A cell can contain a fractional count: it represents an allocation from the contributing blocks, not the location of a particular person or household.

[Explore the Scientific Atlas](https://kyttmacmanus.github.io/usgrids-2020-atlas/) · [Read the published dataset documentation (PDF)](https://dataverse.harvard.edu/file.xhtml?fileId=14540301) · [Interpret the maps](docs/EXPLORER_AND_COMPARISON.md)

## Choose a data edition

| Edition | Use it for | Harvard Dataverse identifier |
| --- | --- | --- |
| NetCDF | Reading multiple variables together. Each geography has one NetCDF containing 29 count and two area variables. The national composite has its own NetCDF. | [10.7910/DVN/GK6BXP](https://doi.org/10.7910/DVN/GK6BXP) |
| GeoTIFF | Reading individual variables in GIS or raster software. The national GeoTIFFs are distributed in six archive parts. | [10.7910/DVN/JJYP3A](https://doi.org/10.7910/DVN/JJYP3A) |

Each edition includes the matching block Shapefile in its 52 geography archives. The [Atlas Data Access page](https://kyttmacmanus.github.io/usgrids-2020-atlas/data.html) explains availability and how to choose files. Use the DOI of the edition you use. The dataset authors, in order, are Kytt MacManus, Hieu Tran, Juan F. Martinez, Alex de Sherbinin, and Greg Yetman. The data license is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Download ZIPs from the chosen Harvard dataset’s **Files** tab using **Globus Transfer**, not a direct HTTP link. The [reader instructions](https://kyttmacmanus.github.io/usgrids-2020-atlas/data.html#globus-download) explain how to choose a destination and monitor delivery. The PDF does not need Globus.

## Understand or reproduce the data

Cite the data product used in your analysis. If you use the reference grid geometry to reproduce the gridded data, cite the supporting dataset as well.

**Data products**

- MacManus, K., Tran, H., Martinez, J. F., de Sherbinin, A., & Yetman, G. (2026). U.S. Census Grids: 2020 Census Demographic and Housing Characteristics at 15-Arc-Second Resolution (NetCDF). Harvard Dataverse. <https://doi.org/10.7910/DVN/GK6BXP>
- MacManus, K., Tran, H., Martinez, J. F., de Sherbinin, A., & Yetman, G. (2026). U.S. Census Grids: 2020 Census Demographic and Housing Characteristics at 15-Arc-Second Resolution (GeoTIFF). Harvard Dataverse. <https://doi.org/10.7910/DVN/JJYP3A>

**Supporting data for scientific reproducibility**

- MacManus, K., Tran, H., Martinez, J. F., de Sherbinin, A., & Yetman, G. (2026). USGRIDS 2020: Reference Grid Geometry. Harvard Dataverse. <https://doi.org/10.7910/DVN/3W1VLE>

### From inputs to gridded outputs

**Software citation:** USGRIDS 2020 scientific processing software contributors. (2026). *USGRIDS 2020 scientific processing software* (Version 1.0.0) [Software]. Zenodo. [https://doi.org/10.5281/zenodo.25254807](https://doi.org/10.5281/zenodo.25254807). The software archive covers `processing/` only.

Start with the [Delaware walkthrough](processing/DELAWARE.md) to work through one geography. The [scientific software guide](processing/README.md) explains the allocation equations, dependencies, configuration and outputs. The [dataset documentation](site/assets/docs/USGRIDS_2020_Dataset_Documentation.pdf) defines the source tables, variables, methods and limitations.

The two editions distribute scientific **outputs**. The separate [USGRIDS 2020: Reference Grid Geometry](https://doi.org/10.7910/DVN/3W1VLE) companion supplies an **input**: the exact production grid for each geography. Pair the geometry package with the block Shapefile from the same geography's scientific archive. See [software and reference geometry](docs/SOFTWARE.md) for the native restoration procedure and its verification limits. Cite the edition used for the data and the [software citation](CITATION.cff) for the implementation.

The [Atlas](site/) is a static application with 4,823 map views. Read [how map classes and distributions work](docs/EXPLORER_AND_COMPARISON.md) before comparing colored areas across geographies. To view the Atlas locally, run `python -m http.server 8000 --bind 127.0.0.1 --directory site` at the repository root, then open `http://localhost:8000/`. To check the site, run `python tools/verify_site.py`. The [Pages workflow](.github/workflows/pages-review.yml) requires manual, exact-commit approval. Pushing a branch does not deploy it.

[Feedback and corrections](https://kyttmacmanus.github.io/usgrids-2020-atlas/feedback.html) are welcome; identify the geography, variable, and edition where applicable. The project acknowledges Lina Montoya Restrepo for her Scientific Atlas review and recommendations. The preparation, validation, and dissemination of USGRIDS 2020 were supported in part by the Columbia University Research Stabilization Fund (Round 2).

Cloudflare Web Analytics measures aggregate website visits and performance on the eight existing HTML pages. Local previews, automated checks and privacy opt-outs are excluded. See [analytics configuration and verification](docs/ANALYTICS.md). No map, scientific input or dataset publication status is changed by this addition.
