#!/usr/bin/env python3
"""GHA端：挖全部A类站的APK直链并下载（海外网络快）"""
import urllib.request, re, ssl, os, json
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Linux; Android 13) Chrome/120'
def get(u,t=20):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=t,context=ctx)
        return r.read(),r.geturl()
    except Exception: return b'',''
def gettxt(u,t=20):
    d,_=get(u,t)
    return d.decode('utf-8','replace') if d else ''

SITES={
 'huozhong':'https://huozhongvpn.com','xlb':'https://xlbjxq.com','tty':'https://ttyjsq.com',
 'dushe':'https://dushejiasuqi.com','slwcloud':'https://slwcloud.com','letsvpn':'https://www.letsvpn.wiki',
 'wkjiasu':'https://wkjiasu.com','hailian':'https://hailianvpn.com','gougou':'https://gougouvpn.com',
 'vpnunlimited':'https://vpnunlimited.com','futizi':'https://futizi.net',
}
PATHS=['','/download','/download.html','/app','/android','/dl','/zh/download','/portal/page/download?client=android',
       '/downloads/android','/api/keepsolid/vpn-download?platform=android','/download/app','/xiazai']
found={}
for name,base in SITES.items():
    apks=set()
    for p in PATHS:
        b=gettxt(base+p,15)
        if not b: continue
        for m in re.finditer(r'(https?://[^\s"\'<>\)]+\.apk[^\s"\'<>\)]*)',b,re.I):
            u=m.group(1).rstrip('\\')
            if 'apk' in u.lower(): apks.add(u)
        for m in re.finditer(r'["\']([^"\']{3,120}\.apk)["\']',b,re.I):
            v=m.group(1)
            apks.add(v if v.startswith('http') else base+('/' if not v.startswith('/') else '')+v)
    # 抓 JS 找 apk
    if not apks:
        js=re.findall(r'src=["\']([^"\']+\.js[^"\']*)["\']',gettxt(base,15))
        for j in js[:6]:
            ju=j if j.startswith('http') else base+('/' if not j.startswith('/') else '')+j
            jb=gettxt(ju,15)
            for m in re.finditer(r'["\']([^"\']{3,140}\.apk)["\']',jb,re.I):
                v=m.group(1); apks.add(v if v.startswith('http') else base+'/'+v.lstrip('/'))
    found[name]=sorted(apks)
    print(f'{name:14s} {len(apks)} -> {list(apks)[:2]}')

json.dump(found,open('apk_found.json','w'),ensure_ascii=False,indent=1)
# 下载
os.makedirs('apks',exist_ok=True)
for name,urls in found.items():
    if not urls: continue
    u=urls[0]
    try:
        d,_=get(u,120)
        if d and len(d)>1000000:
            open(f'apks/{name}.apk','wb').write(d)
            print(f'DOWNLOADED {name} {len(d)}')
    except Exception as e: print('dl fail',name,e)
