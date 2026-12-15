"""Exercise analytics guards in a real browser with every request intercepted.

The Cloudflare SDK is stubbed or blocked; no test beacon reaches Cloudflare.
No source scientific data are recomputed or modified.
"""
import argparse
from datetime import datetime,timezone
import json
import mimetypes
from pathlib import Path
import sys
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
legacy=ROOT.parent/'permits/Petauke_Zambia/review_2026-10-20/browser_tools'
if legacy.is_dir():sys.path.insert(0,str(legacy))
from playwright.sync_api import sync_playwright

HOST='kyttmacmanus.github.io'
PREFIX='/usgrids-2020-atlas/'
SDK='https://static.cloudflareinsights.com/beacon.min.js'
PAGES=['index.html','explore.html','compare.html','data.html','methods.html','documentation.html','feedback.html','review.html']


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,default=ROOT/'qa/analytics-2026-12-11.json');args=parser.parse_args()
    report={'started_utc':datetime.now(timezone.utc).isoformat(),'passed':False,'cases':[],'failures':[],'test_network':'All HTTP requests intercepted; SDK stubbed or blocked; zero actual external requests permitted.'}
    cases=[{'name':'page-'+name,'page':name,'expect':1} for name in PAGES]
    cases += [
        {'name':'cache-and-selection-queries','page':'explore.html','query':'?cache=analytics-20261211&g=NATIONAL&v=TOTALPOP&c=fixed&d=values','expect':1},
        {'name':'webdriver','page':'index.html','webdriver':True,'expect':0},
        {'name':'explicit-opt-out','page':'index.html','query':'?analytics=off','expect':0},
        {'name':'do-not-track','page':'index.html','dnt':True,'expect':0},
        {'name':'global-privacy-control','page':'index.html','gpc':True,'expect':0},
        {'name':'foreign-host','page':'index.html','host':'example.invalid','expect':0},
        {'name':'other-project','page':'index.html','prefix':'/career-timeline/','expect':0},
        {'name':'local-http','page':'index.html','host':'127.0.0.1','prefix':'/','scheme':'http','expect':0},
        {'name':'production-http-hsts-upgrade','page':'index.html','scheme':'http','hsts_test':True,'expect':None},
        {'name':'duplicate-loader','page':'index.html','duplicate':True,'expect':1},
        {'name':'blocked-sdk','page':'index.html','blocked':True,'expect':1},
    ]
    with sync_playwright() as playwright:
        edge=Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
        browser=playwright.chromium.launch(**({'executable_path':str(edge)} if edge.is_file() else {}),headless=True)
        for case in cases:
            print('Analytics browser:',case['name'],flush=True)
            result={'name':case['name'],'passed':False,'sdk_requests':0,'beacon_requests':0,'page_errors':[],'unexpected_requests':[]}
            context=browser.new_context(viewport={'width':1280,'height':900})
            context.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>"+str(case.get('webdriver',False)).lower()+"});Object.defineProperty(navigator,'doNotTrack',{get:()=>"+json.dumps('1' if case.get('dnt') else None)+"});Object.defineProperty(navigator,'globalPrivacyControl',{get:()=>"+str(case.get('gpc',False)).lower()+"});")
            host=case.get('host',HOST);prefix=case.get('prefix',PREFIX)
            def route_handler(route):
                url=route.request.url;parts=urlsplit(url)
                if url==SDK:
                    result['sdk_requests']+=1
                    if case.get('blocked'):route.abort();return
                    route.fulfill(status=200,content_type='application/javascript',headers={'Access-Control-Allow-Origin':'*'},body="window.__analyticsStubLoads=(window.__analyticsStubLoads||0)+1;");return
                if parts.hostname=='cloudflareinsights.com':
                    result['beacon_requests']+=1;route.abort();return
                if parts.hostname!=host or not parts.path.startswith(prefix):
                    result['unexpected_requests'].append(url);route.abort();return
                name=parts.path.removeprefix(prefix) or 'index.html'
                source=(ROOT/'site'/name).resolve()
                if not source.is_relative_to((ROOT/'site').resolve()) or not source.is_file():
                    result['unexpected_requests'].append(url);route.abort();return
                route.fulfill(status=200,content_type=mimetypes.guess_type(source.name)[0] or 'application/octet-stream',body=source.read_bytes())
            context.route('**/*',route_handler)
            page=context.new_page();page.on('pageerror',lambda error:result['page_errors'].append(str(error)))
            try:
                url=case.get('scheme','https')+'://'+host+prefix+case['page']+case.get('query','')
                page.goto(url,wait_until='networkidle')
                page.locator('h1').first.wait_for()
                heading=page.locator('h1').first.inner_text().strip()
                assert heading and heading!='Selection unavailable.', 'Atlas still renders its real page heading'
                if case.get('duplicate'):
                    page.add_script_tag(content=(ROOT/'site/assets/analytics.js').read_text(encoding='utf-8'))
                page.wait_for_timeout(100)
                expected=int(urlsplit(page.url).scheme=='https') if case.get('hsts_test') else case['expect']
                result['effective_scheme']=urlsplit(page.url).scheme
                assert result['sdk_requests']==expected,result
                assert result['beacon_requests']==0 and not result['unexpected_requests'],result
                assert not result['page_errors'],result
                beacon=page.locator('#usgrids-cloudflare-beacon')
                if expected:
                    assert beacon.count()==1 and beacon.get_attribute('type')=='module'
                    settings=json.loads(beacon.get_attribute('data-cf-beacon'))
                    assert settings=={'token':'007b6c670f084ff98899a883aaeab84b','spa':False}
                else:assert beacon.count()==0
                result['heading']=page.locator('h1').first.inner_text();result['passed']=True
            except Exception as error:
                result['error']=str(error);report['failures'].append({'name':case['name'],'error':str(error)})
            report['cases'].append(result);context.close()
        browser.close()
    report['passed']=not report['failures'] and len(report['cases'])==len(cases)
    report['finished_utc']=datetime.now(timezone.utc).isoformat()
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'passed':report['passed'],'cases':len(report['cases']),'failures':report['failures'],'report':str(args.output)}))
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
