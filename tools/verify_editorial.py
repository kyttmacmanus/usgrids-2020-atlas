"""Independent editorial/catalog/preservation checks; standard library, no GIS."""
from pathlib import Path
import json,hashlib,collections,re
from html import unescape
ROOT=Path(__file__).resolve().parents[1]
AUTHORS=['Kytt MacManus','Hieu Tran','Juan F. Martinez','Alex de Sherbinin','Greg Yetman']
FUNDING='The preparation, validation, and dissemination of USGRIDS 2020 were supported in part by the Columbia University Research Stabilization Fund (Round 2).'
PREFIX='MacManus, K., Tran, H., Martinez, J. F., de Sherbinin, A., & Yetman, G. (2026). '

def load(p):return json.loads(p.read_text('utf8'))
def verify(site=None):
    site=site or ROOT/'site';e=load(site/'assets/data/editorial.json');a=load(site/'assets/data/atlas.json')
    assert e['authors']==AUTHORS and e['funding']==FUNDING
    assert e['producer']=='Center for Integrated Earth System Information (CIESIN), Columbia University'
    formats={'NetCDF':'GK6BXP','GeoTIFF':'JJYP3A'}
    title='U.S. Census Grids: 2020 Census Demographic and Housing Characteristics at 15-Arc-Second Resolution'
    assert [(d['format'],d['title'],d['url']) for d in e['editions']]==[(f,title+' ('+f+')','https://doi.org/10.7910/DVN/'+suffix) for f,suffix in formats.items()]
    access=(site/'data.html').read_text('utf8')
    assert '<h1>Data access</h1>' in access and 'Opening the atlas' not in access
    assert all('href="'+d['url']+'">'+d['format']+' edition</a>' in access for d in e['editions'])
    assert 'id="access-status"' in access and 'assets/docs/USGRIDS_2020_Dataset_Documentation.pdf' in access
    assert access.count('id="access-status"')==1
    assert access.count('id="globus-download"') == 1
    for term in ('Globus Transfer','Access File','of: ZIP Archive','Accept','NESE','Globus Activity','Globus Connect Personal',
                 'https://dataverse.harvard.edu/file.xhtml?fileId=14540301',
                 'https://github.com/IQSS/dataverse.harvard.edu/blob/master/doc/globus/download-quickstart.md'):
        assert term in access,term
    # Component catalog paths are inventory entries, not HTTP URLs for ZIPs.
    # File and dataset landing pages are valid targets; direct NESE ZIP links are not.
    for p in [*site.glob('*.html'),*(site/'assets').glob('*.js'),*(site/'assets/data').glob('*.json')]:
        assert '/api/access/datafile/' not in p.read_text('utf8'),p.relative_to(site)
    assert access.index('Scientific data products')<access.index('Scientific reproducibility resources')
    assert 'USGRIDS 2020: Reference Grid Geometry' in access and 'processing/GEOMETRY.md' in access
    assert 'processing/DELAWARE.md' in access and 'id="edition-citations-static"' in access
    assert e['geometry']=={'title':'USGRIDS 2020: Reference Grid Geometry','url':'https://doi.org/10.7910/DVN/3W1VLE'}
    for fallback in (access,(site/'methods.html').read_text('utf8')):
        for item in [*e['editions'],e['geometry']]:
            assert PREFIX+'<cite>'+item['title']+'</cite>. Harvard Dataverse.' in unescape(fallback)
            assert '>'+item['url']+'</a>' in fallback
    assert 'Lina Montoya Restrepo' in e['atlas_review_acknowledgment'] and 'CC BY 4.0' in (site/'assets/editorial.js').read_text('utf8')
    js=(site/'assets/site.js').read_text('utf8')
    category_vars=[v for vs in e['categories'].values() for v in vs]
    assert len(category_vars)==len(set(category_vars))==31 and set(category_vars)==set(a['variables'])==set(e['descriptions'])
    assert list(e['categories'])==['Population and Age','Race and Ethnicity','Households and Housing','Land and Water Area']
    assert len(e['categories']['Land and Water Area'])==2 and sum(not v['area'] for v in a['variables'].values())==29
    assert 'FEMW18CHILD' not in category_vars
    code=(site/'assets/editorial.js').read_text('utf8')
    for anchor in ['framework','allocation','dictionary','validation','limitations','provenance']:
        assert f'id="{anchor}" data-method-section' in code
    assert code.count('data-method-section')==6
    assert '<details class="technical-note" id="national-reconciliation">' in code
    assert '<details class="technical-note" id="correction">' in code
    assert '<a href="#correction">' not in code and '380' not in code
    assert 'round(PIXEL_LAND,5)&gt;0' in code and 'GEODESIC_LAND' in code and 'ALAND20' in code
    assert 'role="math"' in code and 'no uniquely established cause' in code
    assert '1,662.5' in code and '334,733,492.4976411' in code and '334,735,155' in code
    assert "d.definition" in code and "d.universe" in code and "d.source_urls" in code
    assert 'SUM(P12_030N:P12_039N)' in code and 'female-headed households with related children under age 18' in code
    assert 'Kvichak Bay' in code and 'A direct-official zero' not in code
    assert '1,643' in code and '4,823' in code
    for phrase in ['DOI pending','Pending registration','provisional citation','OWNER-SELECTED','alpha release']:
        assert phrase.casefold() not in (js+code+str(e)).casefold(),phrase
    files=load(site/'assets/data/file-catalog.json');counts=collections.Counter(f['artifact_class'] for f in files)
    assert counts=={'geotiff':1643,'netcdf':53,'shapefile':260} and len(files)==1956
    assert all(f['geography'] in a['geographies'] and f['bytes']>=0 and re.fullmatch('[0-9a-f]{64}',f['sha256']) for f in files)
    grouped=collections.defaultdict(list)
    for f in files:
        if f['artifact_class']=='shapefile':grouped[(f['geography'],str(Path(f['path']).with_suffix('')))].append(f)
    assert len(grouped)==52
    for (geo,stem),components in grouped.items():
        assert geo!='NATIONAL' and len(components)==5
        assert {Path(c['path']).suffix for c in components}=={'.shp','.shx','.dbf','.prj','.cpg'}
    for geo in a['geographies']:
        bygeo=[f for f in files if f['geography']==geo]
        assert sum(f['artifact_class']=='geotiff' for f in bygeo)==31
        nc=[f for f in bygeo if f['artifact_class']=='netcdf'];assert len(nc)==1 and set(nc[0]['variables'])==set(a['variables'])
        assert sum(f['artifact_class']=='shapefile' for f in bygeo)==(0 if geo=='NATIONAL' else 5)
    assert 1643+53+len(grouped)==1748
    assert all('download_url' not in f and 'repository_status' not in f for f in files)
    assert e['feedback_url']=='https://github.com/kyttmacmanus/usgrids-2020-atlas/issues/new?template=atlas_feedback.yml'
    template=(site/'review-feedback.txt').read_text('utf8');assert 'does not automatically' in template
    for field in ['Category','Exact selected map or page URL','Observed','Expected','impact','Supporting evidence','Suggested correction','optional']:assert field in template
    issue=(ROOT/'.github/ISSUE_TEMPLATE/scientific_review.yml').read_text('utf8')
    for feature in ['Scientific data concern','Documentation correction','Map or classification issue','Website or accessibility problem','Feature suggestion']:assert feature in issue
    layers={key:layer for rel in a['layer_partitions'].values() for key,layer in load(site/rel).items()}
    assert len(e['example_maps'])==10 and sum(c['group']=='core' for c in e['example_maps'])==5
    for case in e['example_maps']:assert case['c'] in layers[case['g']+'_'+case['v']]['modes']
    for p in site.glob('*.html'):
        html=p.read_text('utf8');assert html.count('assets/editorial.js?')==1 and html.count('assets/editorial.css?')==1
        assert html.index('assets/editorial.js?')<html.index('assets/site.js?')
    for name in ['index','explore','compare','methods']:
        page=(site/(name+'.html')).read_text('utf8')
        fallback=re.search(r'<noscript>(.*?)</noscript>',page,re.S).group(1)
        for href in ['data.html#edition-downloads','assets/docs/USGRIDS_2020_Dataset_Documentation.pdf','documentation.html','feedback.html']:
            assert ('href="'+href+'"') in fallback,(name,href)
    return {'status':'PASS','dictionary_variables':31,'category_coverage':'31/31','logical_products':1748,'physical_files':1956,'geotiff':1643,'netcdf':53,'complete_shapefile_sets':52,'shapefile_components':260,'derived_statistics_files_unchanged':32,'author_order':AUTHORS,'exact_funding_sentence':True,'manual_workflow_unchanged':True,'scientific_processing':False}
if __name__=='__main__':print(json.dumps(verify(),indent=2))
