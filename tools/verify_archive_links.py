"""Offline V1 checks: published file pages, original ZIP membership and map identity.

The release digest pins the index reconciled to the 165-file published inventory
(two PDFs excluded) and local ZIP directories. Do not refresh it from a new
filename pattern. A new edition must be reconciled to its own registry first.
"""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
V1 = "7ce32c84fc8ecc010b78bd43d2a99c436ada69e4c8de105c6046275cb47eeaae"
BASE = "https://dataverse.harvard.edu/file.xhtml?fileId="


def verify(site=None):
    site = site or ROOT / "site"
    data = site / "assets/data"
    raw = (data / "archive-index.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == V1, "Unreviewed archive mapping"
    idx = json.loads(raw)
    files, places = idx["archives"], idx["places"]
    atlas = json.loads((data / "atlas.json").read_bytes())
    catalog = json.loads((data / "file-catalog.json").read_bytes())
    assert idx["variables"] == {v: row["name"] for v, row in atlas["variables"].items()}
    assert {g: row["name"] for g, row in places.items()} == atlas["geographies"]
    assert Counter(a["edition"] for a in files.values()) == {"GeoTIFF": 58, "NetCDF": 53, "Geometry": 52}
    assert len({a["filename"] for a in files.values()}) == 163
    for fid, archive in files.items():
        assert fid.isdecimal() and archive["url"] == BASE + fid
        assert archive["bytes"] > 0 and re.fullmatch("[0-9a-f]{64}", archive["sha256"])
    with (ROOT / "processing/docs/reference-geometry-v1.csv").open(encoding="utf-8-sig") as f:
        grids = {row["fips"]: row for row in csv.DictReader(f)}
    assert set(grids) == set(places) - {"NATIONAL"}
    guide = (ROOT / "processing/GEOMETRY.md").read_text("utf8")
    directory = (site / "data.html").read_text("utf8").split('id="archive-directory">')[1].split("</details>")[0]
    assert len(re.findall(r'fileId=\d+', directory)) == 163
    blocks = {g: set() for g in grids}
    for f in catalog:
        if f["artifact_class"] == "shapefile":
            blocks[f["geography"]].add("Shapefile/" + Path(f["path"]).name)

    reached = set()
    for g, place in places.items():
        assert set(place["rasters"]) == set(atlas["variables"])
        if g == "NATIONAL":
            assert not {"geometry", "blockArchives", "blocks"}.intersection(place)
            continue
        assert set(place["blocks"]) == blocks[g] and len(blocks[g]) == 5
        grid = grids[g]
        fid = place["geometry"]
        geo = files[fid]
        assert fid == grid["registered_file_id"] and geo["geography"] == g
        assert (geo["filename"], geo["bytes"], geo["sha256"]) == (
            grid["archive"], int(grid["bytes"]), grid["sha256"])
        assert place["blockArchives"]["NetCDF"] == place["netcdf"]["id"]
        assert {r["id"] for r in place["rasters"].values()} == {place["blockArchives"]["GeoTIFF"]}
        row = next(line for line in guide.splitlines() if line.startswith("| " + place["name"] + " | [Geometry]"))
        for link in [fid, *place["blockArchives"].values()]:
            assert "(" + files[link]["url"] + ")" in row
        reached.add(fid)

    parts = set()
    n = 0
    for v, partition in atlas["layer_partitions"].items():
        layers = json.loads((site / partition).read_bytes())
        for g, place in places.items():
            sources = layers[g + "_" + v]["sources"]
            for edition, target in (("GeoTIFF", place["rasters"][v]), ("NetCDF", place["netcdf"])):
                fid = target["id"]
                reached.add(fid)
                a = files[fid]
                assert a["edition"] == edition and a["geography"] == g
                assert target["member"] == edition + "/" + Path(sources[edition.lower()]["path"]).name
                assert 'href="' + a["url"] + '"' in directory
                if g == "NATIONAL" and edition == "GeoTIFF":
                    parts.add(a["part"])
                    line = next(s for s in directory.splitlines() if a["url"] in s)
                    assert v in line.removesuffix("</li>").split("</a> · ")[1].split(", ")
                else:
                    assert "part" not in a
                n += 1
    assert reached == set(files) and parts == set(range(1, 7)) and n == 3286
    for item in files.values():
        assert item["url"] in directory and item["filename"] + f' · {item["bytes"]:,} bytes' in directory
    return {"status": "PASS", "selection_format_pairs": n, "zip_pages": len(reached),
            "geometry_pairs": len(grids), "national_parts": len(parts)}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
