"""用 Play 内部 batchexecute API 批量拿 App 详情（结构化，含安装量/官网）
接口：POST /_/PlayStoreUi/data/batchexecute?rpcids=...  body: f.req=[[["rpcid","json",null,"generic"]]]
用 rpcid 'FcN4Ac' （GetAppDetails / 详情）
"""
import urllib.request, urllib.parse, json, re, ssl, time
from concurrent.futures import ThreadPoolExecutor
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36'

def fetch_detail(pkg):
    inner=json.dumps([pkg,7,0])
    f_req=json.dumps([[["FcN4Ac",inner,None,"generic"]]])
    body=urllib.parse.urlencode({'f.req':f_req}).encode()
    url='https://play.google.com/_/PlayStoreUi/data/batchexecute?rpcids=FcN4Ac&hl=en&gl=US'
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,data=body,headers={
            'User-Agent':UA,'Content-Type':'application/x-www-form-urlencoded;charset=UTF-8'}),timeout=25,context=ctx)
        raw=r.read().decode('utf-8','replace')
    except Exception:
        return pkg,None
    # 去前缀
    idx=raw.find('[[')
    if idx<0: return pkg,None
    try:
        # 取第一条 rpc 响应体
        m=re.search(r'\n?\[\["wrb.fr","FcN4Ac","(.*?)",null,null,null,"generic"\]\]', raw, re.S)
        if not m: return pkg,None
        payload=json.loads(json.loads('"'+m.group(1)+'"'))
        # payload[1][0] 是详情块数组，结构复杂，尽力提取
        s=json.dumps(payload,ensure_ascii=False)
        name=None; installs=None; website=None
        m2=re.search(r'\["(com\.[a-z0-9_\.]+|[a-z][a-z0-9_\.]+)"',s)
        # 名称常在 ["title"] 附近；安装量形如 "10M+"
        mi=re.search(r'"(\d+(?:\.\d+)?[KMB]?\+)"',s)
        if mi: installs=mi.group(1)
        mw=re.search(r'"(https?://(?!/play)[^"]{6,80})"',s)
        if mw: website=mw.group(1)
        return pkg,{'installs':installs,'website':website,'rawlen':len(s)}
    except Exception:
        return pkg,None

if __name__=='__main__':
    db=json.load(open('vpn_db.json'))
    keys=list(db.keys())
    print('probe',len(keys))
    ok=0
    res={}
    with ThreadPoolExecutor(8) as ex:
        for pkg,info in ex.map(fetch_detail, keys[:40]):
            if info and info.get('installs'):
                ok+=1; res[pkg]=info
                print(pkg, info.get('installs'), info.get('website'))
    print('OK',ok)
