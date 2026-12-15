"""Verify the scoped public analytics loader; never run scientific processing."""
import argparse
import csv
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
PAGES={'index.html','explore.html','compare.html','data.html','methods.html','documentation.html','feedback.html','review.html'}
ASSET='assets/analytics.js'
VERSION='analytics-20261211'


class Scripts(HTMLParser):
    def __init__(self):super().__init__();self.sources=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='script' and attrs.get('src'):self.sources.append(attrs['src'])


def verify(site=None):
    site=Path(site or ROOT/'site')
    assert {p.name for p in site.glob('*.html')}==PAGES
    source=(site/ASSET).read_text(encoding='utf-8')
    assert re.findall(r'https?://[^\s\'"<>]+',source)==['https://static.cloudflareinsights.com/beacon.min.js']
    assert "const host = 'kyttmacmanus.github.io'" in source
    assert "const prefix = '/usgrids-2020-atlas/'" in source
    pages=json.loads(re.search(r'const pages = (\[[^\n]+\]);',source)[1].replace("'",'"'))
    assert set(pages)==PAGES
    for guard in ["location.protocol !== 'https:'","location.hostname !== host","relative === null","pages.includes(relative || 'index.html')","navigator.webdriver","navigator.doNotTrack === '1'","navigator.globalPrivacyControl === true","get('analytics') === 'off'","getElementById('usgrids-cloudflare-beacon')"]:assert guard in source,guard
    assert "beacon.type = 'module'" in source and "beacon.referrerPolicy = 'origin'" in source
    assert re.search(r"setAttribute\('data-cf-beacon', JSON.stringify\(\{token:'[0-9a-f]{32}',spa:false\}\)\)",source)
    assert not any(marker in source for marker in ['localStorage','sessionStorage','document.cookie','sendBeacon(','fetch(','XMLHttpRequest','innerHTML','history.'])
    for name in PAGES:
        parser=Scripts();parser.feed((site/name).read_text(encoding='utf-8'))
        assert parser.sources.count(ASSET+'?v='+VERSION)==1,name
        assert not any(url.startswith(('https://','http://','//')) for url in parser.sources),name
    return {'status':'PASS','canonical_pages':len(PAGES),'provider':'Cloudflare Web Analytics','hostname':'kyttmacmanus.github.io','project_prefix':'/usgrids-2020-atlas/','public_site_tag':True,'local_and_automated_visits_excluded':True,'extra_trackers_or_storage':False,'scientific_processing':False}


def refresh_manifest():
    path=ROOT/'SITE_DEPLOYMENT_MANIFEST.csv'
    line_ending='\r\n' if b'\r\n' in path.read_bytes() else '\n'
    with path.open(encoding='utf-8',newline='') as stream:rows=list(csv.DictReader(stream))
    fields=list(rows[0]);by_path={row['relative_path']:row for row in rows}
    changed={f'site/{name}' for name in PAGES}|{'site/'+ASSET}
    for relative in changed:
        source=ROOT/relative
        row=by_path.get(relative,{'relative_path':relative,'role':'PRIVACY_FOCUSED_ANALYTICS_LOADER'})
        row.update(bytes=str(source.stat().st_size),sha256=hashlib.sha256(source.read_bytes()).hexdigest())
        by_path[relative]=row
    order=[row['relative_path'] for row in rows]
    order.extend(sorted(set(by_path)-set(order)))
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields,lineterminator=line_ending);writer.writeheader();writer.writerows(by_path[key] for key in order)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--refresh-manifest',action='store_true');args=parser.parse_args()
    result=verify()
    if args.refresh_manifest:refresh_manifest()
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
