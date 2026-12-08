"""Generate Delaware or District of Columbia analysis cells from matched block polygons.

This is an independently reconstructed generator, not the historical source code.
Only these two geographies have been shown to reproduce the ordered reference
polygons, FIDs and PIXELIDs from the matching Census-block geometry. Input may
also be the corresponding dissolved boundary in WGS 84. Never reuse the rule
for other jurisdictions without an independent whole-layer equivalence test.

Requires the geometry environment (Python 3.11+, NumPy, pyogrio/GDAL) and
Rasterio. Supply the empty native fishnet template from the matching reference
geometry package. A new FileGDB is not an interchangeable precision template.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import xml.etree.ElementTree as ET

import numpy as np
import pyogrio
from pyogrio.raw import read
from rasterio.features import rasterize
from rasterio.transform import from_origin
import shapely

from native_reference_io import inserter, unpack_empty
from reference_geometry import FISH_TEMPLATE, checked, hashes, update

# Hashes of canonical little-endian FID/PIXELID streams and unmodified native
# MultiPolygon WKB in feature order. They certify scientific identity, not the
# database's unrelated internal page layout or provenance history.
EXPECTED = {
    'DE': (39174, 'cf9f756df02111051ab7c89145f8bb878d2378bab362ded5d8a548c29df400fb',
           '16f9b8fe1990a8fb23e104b74c6748f231a318179c16587ec51a4d769bb24959',
           'e88c7a06e3569b61bbfe06fffca94ae6c24e134171dc52afdd63090eef819159'),
    'DC': (1165, 'b4212da25e79748e5584ccac91612cff092a8ef881fd3bd0bc68ec210a90312d',
           '4fe78a2592d4347640be46411d59587e685342c9ce57308a65787eeec9a3583a',
           '748ad5a1f962f1e778416f6df5db3a5254eec47bdc9ff3c3eaaa5d4ff7ba5786'),
}
SCALE = float('999999999.99999988')  # The native scale, NOT 1,000,000,000.
XY_TOLERANCE = float('8.983152841195215e-09')


def cell_wkb(row, col):
    """Encode one native rectangle clockwise from SE. Coordinates are in degrees."""
    def snap(degrees):
        """Encode then decode using the original FileGDB domain (-400,-400)."""
        return round((degrees + 400.0) * SCALE) / SCALE - 400.0
    w, e = [snap(-180 + c/240) for c in (col,col+1)]
    n, s = [snap(90 - r/240) for r in (row,row+1)]
    # Little-endian one-part MultiPolygon, one polygon/ring, five vertices.
    return (bytes.fromhex('01060000000100000001030000000100000005000000')
            + struct.pack('<10d',e,s,w,s,w,n,e,n,e,s))


def cells(geography, polygons, layer=None):
    """Yield FID, signed global cell ID, WKB from selected reference block/boundary polygons."""
    if geography not in EXPECTED:
        raise ValueError('Verified generation is limited to DE and DC.')
    info=pyogrio.read_info(polygons,layer=layer)
    if info['crs']!='EPSG:4326' or info['geometry_type'] not in ('MultiPolygon','Polygon'):
        raise ValueError('Expected the matched WGS 84 polygon source, without reprojection.')
    w,s,e,n=info['total_bounds']
    c0,c1=math.floor((w+180)*240)-1,math.ceil((e+180)*240)+1
    r0,r1=math.floor((90-n)*240)-1,math.ceil((90-s)*240)+1
    if not (0 <= c0 < c1 <= 86400 and 0 <= r0 < r1 <= 43200 and (r1-r0)*(c1-c0)<200000):
        raise ValueError('Source bounds are inconsistent with these two geographies.')
    mask=np.zeros((r1-r0,c1-c0),dtype='uint8')
    affine=from_origin(-180+c0/240,90-r0/240,1/240,1/240)
    for start in range(0,info['features'],4096):
        _,_,wkb,_=read(polygons,layer=layer,columns=[],skip_features=start,max_features=4096)
        polys=shapely.from_wkb(wkb)
        if any(shapely.is_missing(polys)) or any(shapely.is_empty(polys)):
            raise ValueError('Input contains missing or empty geometry.')
        rasterize(polys,out=mask,transform=affine,all_touched=True,default_value=1)
    for fid,(r,c) in enumerate(zip(*np.nonzero(mask),strict=True),1):
        row,col=int(r)+r0,int(c)+c0
        yield fid,(row-18720)*86400+col,cell_wkb(row,col)


def generate(geography, polygons, layer, template, dest):
    """Verify candidate streams before writing; re-read native OIDs, PIXELIDs, WKB and precision."""
    dest=Path(dest)
    count,fh,ph,wh=EXPECTED[geography]
    spec={'features':count,'sha256':dict(fid=fh,pixelid=ph,wkb=wh)}
    features=list(cells(geography,polygons,layer))  # bounded by the DE/DC crop check
    h=hashes()
    for fid,key,wkb in features:
        h['fid'].update(struct.pack('<q',fid));h['pixelid'].update(struct.pack('<q',key));h['wkb'].update(wkb)
    checked(spec,h,len(features))  # No output when the boundary/footprint is wrong.
    unpack_empty(template,dest,'cells',FISH_TEMPLATE)
    with inserter(dest,'cells',['PIXELID']) as put:
        for fid,key,wkb in features:put(fid,wkb,[float(key)])
    meta,fids,ww,attrs=read(dest,layer='cells',columns=['PIXELID'],return_fids=True)
    h=hashes();update(h,fids,attrs[0],ww);checked(spec,h,len(fids))
    defs=pyogrio.read_dataframe(dest,sql='SELECT Name,Definition FROM GDB_Items',read_geometry=False)
    sr=ET.fromstring(defs.loc[defs.Name=='cells','Definition'].iloc[0]).find('SpatialReference')
    required={'XYScale':SCALE,'XOrigin':-400.,'YOrigin':-400.,'XYTolerance':XY_TOLERANCE,'WKID':4326}
    if any(float(sr.findtext(k))!=v for k,v in required.items()) or sr.findtext('HighPrecision')!='true' or meta['crs']!='EPSG:4326':
        raise ValueError('Output native spatial reference mismatch; do not use this output.')
    return {'geography':geography,'layer':'cells','features':len(fids),'verified_sha256':spec['sha256'],
            'method':'Independent generation from matched polygon support and validated geometry, not upstream historical source.'}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('geography',choices=sorted(EXPECTED));parser.add_argument('polygons',help='Matched blocks, or the verified dissolved boundary.')
    parser.add_argument('--layer',help='Named feature class if the polygon source is a container.')
    parser.add_argument('--native-template',type=Path,required=True,help='Verified empty native fishnet template ZIP.')
    parser.add_argument('--new-gdb',type=Path,required=True,help='Unused .gdb path; no existing data are replaced.')
    args=parser.parse_args()
    print(json.dumps(generate(args.geography,args.polygons,args.layer,args.native_template,args.new_gdb),indent=2))
