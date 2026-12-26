"""批量采集 VPN 产品：APK 聚合站分类页 + 包名 + 下载量
源头思路：VPN 不自己露脸，但要在分发渠道上架 -> 聚合站分类页是"产品目录"
"""
import urllib.request, urllib.parse, re, json, ssl, time
from concurrent.futures import ThreadPoolExecutor
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120'

def get(u,t=25):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,'Accept-Language':'en-US,en;q=0.9'}),timeout=t,context=ctx)
        return r.read().decode('utf-8','replace')
    except Exception as e:
        return ''

# APKCombo 有 VPN 分类和下载量，相对好抓
TARGETS=[
 ('apkcombo','https://apkcombo.com/vpn/'),
 ('apkcombo2','https://apkcombo.com/vpn/2/'),
 ('apkpure','https://apkpure.com/vpn/app'),
 ('apkmirror','https://www.apkmirror.com/categories/'),
]

def parse_apkcombo(body):
    out=[]
    # 形如 href="/app-name/com.pkg/"  带下载量
    for m in re.finditer(r'href="/([a-z0-9\-]+)/([a-z][a-z0-9_\.]+)/"[^>]*>(.*?)</a>', body, re.S):
        slug,pkg,inner=m.group(1),m.group(2),m.group(3)
        name=re.sub(r'<[^>]+>','',inner).strip()[:50]
        out.append((name,pkg,slug))
    return out

res={}
for tag,u in TARGETS:
    b=get(u)
    print(f'{tag} {u} len={len(b)}')
    if not b: continue
    if 'apkcombo' in u:
        items=parse_apkcombo(b)
        print(f'  parsed {len(items)}')
        for name,pkg,slug in items[:40]:
            res[pkg]={'name':name,'src':tag}
            print(f'   {pkg:45s} {name}')
    time.sleep(1)

json.dump(res,open('vpn_catalog.json','w'),ensure_ascii=False,indent=1)
print('TOTAL',len(res))
