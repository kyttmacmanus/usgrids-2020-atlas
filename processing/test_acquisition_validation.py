"""Small functional tests for restart safety, extraction, and scientific comparison."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import netCDF4
import numpy as np
import rasterio
from rasterio.transform import from_origin

import acquire_inputs as ac
from grid_netcdf import VARIABLES, write_netcdf
from prepare_counts import cached_request
import validate_products as vp


class Acquisition(unittest.TestCase):
    def test_published_metadata_route_rejects_ambiguous_or_draft(self):
        name = "USGRIDS_2020_DE_NetCDF_Shapefile.zip"
        doi = ac.SCIENCE_DOIS["NetCDF"]
        file = {"label":name,"restricted":False,"dataFile":{"filename":name,"filesize":123,"id":1}}
        version = {"datasetPersistentId":"doi:"+doi,"files":[file],"versionState":"RELEASED"}
        def read(url):
            self.assertIn("excludeFiles=false",url)
            return {"status":"OK","data":version}
        self.assertEqual(ac.published_original(doi,name,123,"NetCDF",read),
                         "https://dataverse.harvard.edu/file.xhtml?fileId=1")
        version["files"].append(file)
        with self.assertRaisesRegex(ValueError,"ambiguous"):
            ac.published_original(doi,name,123,"NetCDF",read)
        version["versionState"] = "DRAFT"
        with self.assertRaisesRegex(ValueError,"published version"):
            ac.published_original(doi,name,123,"NetCDF",read)
        with self.assertRaisesRegex(ValueError,"distribution"):
            ac.published_original(doi,name,123,"geometry",read)

    def test_globus_archives_use_metadata_and_local_hashes_not_http_content(self):
        with TemporaryDirectory() as temporary, patch.object(ac, "fetch") as content:
            path = Path(temporary)
            for kind, doi in {**ac.SCIENCE_DOIS, "geometry":ac.GEOMETRY_DOI}.items():
                with patch.object(ac, "published_original", return_value=ac.HARVARD+"/file.xhtml?fileId=1") as metadata:
                    with self.assertRaisesRegex(ValueError, "Globus Transfer required"):
                        ac.geography_package(kind,"DE",path,size=3,digest="0"*64,public_doi=doi)
                    self.assertEqual(metadata.call_args.args[0],doi)
            with self.assertRaisesRegex(ValueError, "Globus Transfer"):
                ac.geography_package("NetCDF","DE",path,url=ac.HARVARD+"/api/access/datafile/1",size=3,digest="0"*64)
            returned = path/"USGRIDS_2020_DE_NetCDF_Shapefile.zip"
            returned.write_bytes(b"abc")
            ac.geography_package("NetCDF","DE",path,size=3,digest=ac.sha(returned))
            with self.assertRaisesRegex(ValueError, "conflicts"):
                ac.geography_package("NetCDF","DE",path,size=3,digest="0"*64)
            content.assert_not_called()

    def test_ordered_county_vintage(self):
        rows = ac.water_rows()
        self.assertEqual((len(rows),sum(int(r["bytes"]) for r in rows)),(3222,1158776340))
        self.assertEqual(next(r for r in rows if r["county"]=="10001")["sha256"],
                         "1a4ab00539a58053f4e0d6ad580255522fba754ee197cfd429cd84627e576041")

    def test_no_clobber_and_extraction_resume(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            z = root/"example.zip"; out = root/"out"
            with ZipFile(z,"w") as f:
                f.writestr("a.shp",b"shape")
            with self.assertRaisesRegex(ValueError,"conflicts"):
                ac.originals(z,z.stat().st_size,"0"*64)
            self.assertEqual(ac.originals(z,z.stat().st_size,ac.sha(z)),z)
            for _ in range(2):
                ac.unpack_flat(z,out,{"a.shp"},{"a.shp"})
            (out/"a.shp").write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError,"conflicts"):
                ac.unpack_flat(z,out,{"a.shp"},{"a.shp"})
            self.assertEqual((out/"a.shp").read_bytes(),b"wrong")

    def test_unsafe_member_and_incomplete_county_rejected(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            for index,name in enumerate(("../a.shp","bad.shp","nested/a.shp")):
                z = root/f"{index}.zip"
                with ZipFile(z,"w") as f:
                    f.writestr(name,b"shape")
                with self.assertRaises(ValueError):
                    ac.unpack_flat(z,root/"out",{"a.shp"},{"a.shp"})
            self.assertFalse((root/"out").exists())
            with self.assertRaisesRegex(ValueError,"No previously extracted"):
                ac.acquire_water(root/"zip",root/"out","10001",verify_only=True)
            self.assertFalse((root/"zip").exists())

    def test_census_response_cache_and_corruption(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            calls = []
            def request(params):
                calls.append(params)
                return [["state"],["10"]]
            f = cached_request(root,request)
            self.assertEqual(f([("for","state:10")]),f([("for","state:10")]))
            self.assertEqual(len(calls),1)
            with self.assertRaises(ValueError):
                f([("key","example")])
            item = next(root.glob("*.response"))
            item.write_bytes(item.read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError,"changed"):
                f([("for","state:10")])


class Comparison(unittest.TestCase):
    def test_hardlinked_self_reference_or_repeated_reference_is_not_independent(self):
        import os
        with TemporaryDirectory() as td:
            root = Path(td)
            actual = {n:root/(n+".tif") for n in VARIABLES}
            refs = {n:root/("ref_"+n+".tif") for n in VARIABLES}
            for p in actual.values(): p.touch()
            for n,p in refs.items():
                if n == "TOTALPOP": os.link(actual[n],p)
                else: p.touch()
            with self.assertRaisesRegex(ValueError, "distinct"):
                vp.independent_sources(actual,refs)
            refs["TOTALPOP"] = refs["PIXEL_LAND"]
            with self.assertRaisesRegex(ValueError, "distinct"):
                vp.independent_sources(actual,refs)

    def test_multiband_or_nonfloat64_independent_grid_is_rejected(self):
        with TemporaryDirectory() as td:
            root = Path(td); paths={}; refs={}
            profile=dict(driver="GTiff",width=1,height=1,count=1,dtype="float64",
                         crs="EPSG:4326",transform=from_origin(-75,39,1/240,1/240))
            for n in VARIABLES:
                for folder, label in ((paths,"candidate-"),(refs,"reference-")):
                    p = folder[n] = root/(label+n+".tif")
                    with rasterio.open(p,"w",**profile) as ds: ds.write(np.ones((1,1)),1)
            nc = write_netcdf("fixture",paths,root/"sample.nc")
            for bad in ({"count":2},{"dtype":"float32"}):
                with rasterio.open(refs["TOTALPOP"],"w",**{**profile,**bad}) as ds:
                    ds.write(np.ones((1,1)),1)
                with self.assertRaisesRegex(ValueError,"single-band Float64"):
                    vp.run(paths,nc,refs,{n:1 for n in VARIABLES})

    def test_count_denominator_is_bound_to_state_and_full_universe(self):
        with TemporaryDirectory() as td:
            p = Path(td)/"counts.csv"
            for geoid,pattern in (("100010001001001","complete requested DHC"),
                                  ("110010001001001","requested jurisdiction")):
                with p.open("w",newline="",encoding="utf8") as f:
                    w = csv.writer(f)
                    w.writerow(["GEOID",*[k for k in VARIABLES if k not in vp.AREAS]])
                    w.writerow([geoid,*([0]*29)])
                with self.assertRaisesRegex(ValueError,pattern):
                    vp.source_totals(p,"DE")

    def test_empty_scientific_support_is_not_a_pass(self):
        m = vp.metrics()
        a = np.ma.masked_all((1,1),dtype=np.float64)
        vp.accumulate(m,a,a)
        vp.assess(m,"format")
        self.assertTrue(m["exact"])
        self.assertFalse(m["pass"])
        self.assertTrue(m["no_common_valid_cells"])

    def test_format_values_axes_masks_and_variable_identity(self):
        with TemporaryDirectory() as td:
            root = Path(td); paths = {}
            for i,name in enumerate(VARIABLES):
                p = root/(name+".tif")
                paths[name] = p
                with rasterio.open(p,"w",driver="GTiff",width=3,height=1,count=1,
                    dtype="float64",nodata=-999,crs="EPSG:4326",transform=from_origin(-75,39,1/240,1/240)) as f:
                    f.write(np.array([[0,i+1,-999]],dtype="float64"),1)
            nc = write_netcdf("fixture",paths,root/"out.nc")
            self.assertEqual(vp.run(paths,nc)["format_pass"],31)
            with netCDF4.Dataset(nc,"a") as f:
                f["TOTALPOP"][0,0]=.000000001
                f["PIXEL_WATER"][0,2]=0.
            result = vp.run(paths,nc)
            self.assertEqual(result["format_pass"],29)
            self.assertEqual(result["variables"]["TOTALPOP"]["format"]["zero_class_differences"],1)
            self.assertEqual(result["variables"]["PIXEL_WATER"]["format"]["mask_differences"],1)
            with netCDF4.Dataset(nc,"a") as f:
                f["x"][0] += .0001
            with self.assertRaisesRegex(ValueError,"coordinate"):
                vp.run(paths,nc)
            with netCDF4.Dataset(nc,"a") as f:
                f["x"][0] = -75+.5/240
                f["TOTALPOP"].units="square_kilometres"
            with self.assertRaisesRegex(ValueError,"scientific metadata"):
                vp.run(paths,nc)

    def test_small_positive_is_not_zero(self):
        m = vp.metrics()
        a = np.ma.masked_array([[0.,1.]])
        b = np.ma.masked_array([[1e-10,1.]])
        vp.accumulate(m,a,b,np.array([1.]))
        vp.assess(m,"area")
        self.assertTrue(m["numerical_pass"])
        self.assertFalse(m["pass"])
        self.assertEqual(m["zero_class_differences"],1)

    def test_unexplained_count_mass_is_reported(self):
        m = vp.metrics()
        a = np.ma.masked_array([[1.,1.]])
        vp.accumulate(m,a,a)
        vp.assess(m,"count",1000)
        self.assertTrue(m["exact"])
        self.assertFalse(m["pass"])
        self.assertTrue(m["independent_loss_accounting_required"])


if __name__ == "__main__":
    unittest.main()
