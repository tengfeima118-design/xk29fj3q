"""Google Play 深度采集：关键词矩阵 + App 详情页（安装量/官网/开发者）
输出 vpn_db.json：包名 -> {name, installs, website, dev, updated}
"""
import urllib.request, urllib.parse, re, json, ssl, time
from concurrent.futures import ThreadPoolExecutor
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
def get(u,t=30):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,'Accept-Language':'en-US,en;q=0.9'}),timeout=t,context=ctx)
        return r.read().decode('utf-8','replace')
    except Exception:
        return ''

# 关键词矩阵：英文 + 中文 + 品类词
KW=set()
for base in ['vpn','proxy','free vpn','vpn free','vpn fast','vpn unblock','vpn secure','vpn private',
             '科学上网','翻墙','梯子','加速器','机场','vpn 加速','ssr','v2ray','clash','shadowsocks',
             'tunnel','vpn master','vpn unlimited','vpn speed','turbo vpn','vpn 中国','vpn china']:
    KW.add(base)
KW=sorted(KW)

pkgs={}
def collect(kw):
    u='https://play.google.com/store/search?q='+urllib.parse.quote(kw)+'&c=apps&hl=en&gl=US'
    b=get(u)
    return kw, list(dict.fromkeys(re.findall(r'/store/apps/details\?id=([a-zA-Z0-9_\.]+)', b)))

with ThreadPoolExecutor(6) as ex:
    for kw,ps in ex.map(collect, KW):
        for p in ps: pkgs.setdefault(p,{'kw':kw})
print('packages', len(pkgs))

def detail(p):
    b=get(f'https://play.google.com/store/apps/details?id={p}&hl=en&gl=US',30)
    if not b: return p,None
    info={}
    m=re.search(r'\[\[\[\"([^\"]{1,60})\"\]\],\[\[\[\"[^\"]*\"\]', b)
    t=re.search(r'<title[^>]*>([^<]{2,80})</title>', b)
    if t: info['name']=re.sub(r'\s*-\s*Apps on Google Play.*','',t.group(1)).strip()
    m2=re.search(r'(\d[\d,]*(?:\.\d+)?[KMB]?\+?)\s*Downloads', b)
    if m2: info['installs']=m2.group(1)
    m3=re.search(r'itemprop="url"[^>]*href="(https?://[^"]+)"', b) or re.search(r'Website[\s\S]{0,400}?href="(https?://[^"]+)"', b)
    if m3: info['website']=m3.group(1)
    m4=re.search(r'<a[^>]*href="/store/apps/dev(?:eloper)?\?id=([^"]+)"', b)
    if m4: info['dev']=urllib.parse.unquote(m4.group(1))
    return p,info

def n(v):
    if not v: return 0
    v=v.replace(',','').replace('+','')
    mul={'K':1e3,'M':1e6,'B':1e9}
    if v and v[-1] in mul: return int(float(v[:-1])*mul[v[-1]])
    try: return int(float(v))
    except: return 0

with ThreadPoolExecutor(10) as ex:
    for p,info in ex.map(detail, list(pkgs.keys())):
        if info:
            pkgs[p].update(info)
ok=[(p,v) for p,v in pkgs.items() if v.get('installs')]
ok.sort(key=lambda x:-n(x[1].get('installs')))
json.dump(pkgs, open('vpn_db.json','w'), ensure_ascii=False, indent=1)
print('with installs:', len(ok))
for p,v in ok[:80]:
    print(f"{n(v.get('installs')):>12,d} {v.get('name','')[:34]:34s} {p[:42]:42s} {(v.get('website') or '')[:34]}")
