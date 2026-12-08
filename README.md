# U.S. Census Grids, 2020

USGRIDS maps 2020 Census demographic and housing counts from census blocks onto a 15-arc-second grid. The products cover the 50 states, Washington, DC, and Puerto Rico, individually and in a national composite. A cell can contain a fractional count: it represents an allocation from the contributing blocks, not the location of a particular person or household.

[Explore the Scientific Atlas](https://kyttmacmanus.github.io/usgrids-2020-atlas/) · [Read the dataset documentation (PDF)](site/assets/docs/USGRIDS_2020_Dataset_Documentation.pdf) · [Interpret the maps](docs/EXPLORER_AND_COMPARISON.md)

## Choose a data edition

| Edition | Use it for | Harvard Dataverse identifier |
| --- | --- | --- |
| NetCDF | Reading multiple variables together. Each geography has one NetCDF containing 29 count and two area variables. The national composite has its own NetCDF. | [10.7910/DVN/GK6BXP](https://doi.org/10.7910/DVN/GK6BXP) |
| GeoTIFF | Reading individual variables in GIS or raster software. The national GeoTIFFs are distributed in six archive parts. | [10.7910/DVN/JJYP3A](https://doi.org/10.7910/DVN/JJYP3A) |

Each edition includes the matching block Shapefile in its 52 geography archives. The [Atlas Data Access page](https://kyttmacmanus.github.io/usgrids-2020-atlas/data.html) explains availability and how to choose files. Use the DOI of the edition you use. The dataset authors, in order, are Kytt MacManus, Hieu Tran, Juan F. Martinez, Alex de Sherbinin, and Greg Yetman. The data license is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Understand or reproduce the data

Start with the [dataset documentation](site/assets/docs/USGRIDS_2020_Dataset_Documentation.pdf) for source tables, variables, allocation, limitations, citations, and distribution. Use [Software and reference geometry](docs/SOFTWARE.md) to locate the processing workflow and learn which inputs are required to reproduce a geography.

The [Atlas](site/) is a static application with 4,823 map views. Read [how map classes and distributions work](docs/EXPLORER_AND_COMPARISON.md) before comparing colored areas across geographies. To view the Atlas locally, run `python -m http.server 8000 --bind 127.0.0.1 --directory site` at the repository root, then open `http://localhost:8000/`. To check the site, run `python tools/verify_site.py`. The [Pages workflow](.github/workflows/pages-review.yml) requires manual, exact-commit approval. Pushing a branch does not deploy it.

[Feedback and corrections](https://kyttmacmanus.github.io/usgrids-2020-atlas/feedback.html) are welcome; identify the geography, variable, and edition where applicable. The project acknowledges Lina Montoya Restrepo for her Scientific Atlas review and recommendations. The preparation, validation, and dissemination of USGRIDS 2020 were supported in part by the Columbia University Research Stabilization Fund (Round 2).
