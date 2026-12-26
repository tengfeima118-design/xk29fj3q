#!/usr/bin/env python3
"""B类：国际 VPN 做中国适配的发现
用现成国际VPN域名池，探测中文路径 + 站内中文关键词 + 中国落地页
"""
import urllib.request, urllib.parse, re, ssl, json, time
from concurrent.futures import ThreadPoolExecutor
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120'

# 国际 VPN 主域池（含已知大厂 + 中小厂）
BASES=[
 'expressvpn.com','nordvpn.com','surfshark.com','protonvpn.com','privateinternetaccess.com',
 'cyberghostvpn.com','ivacy.com','strongvpn.com','purevpn.com','vyprvpn.com','windscribe.com',
 'ipvanish.com','mullvad.net','hotspotshield.com','tunnelbear.com','hide.me','privadovpn.com',
 'atlasvpn.com','perfect-privacy.com','airvpn.org','ovpn.com','ivpn.net','azirevpn.com',
 'astrill.com','hideipvpn.com','flyvpn.com','12vpn.net','torguard.net','thevpncompany.com.au',
 'pandavpnpro.com','lightyearvpn.com','vpnunlimited.com','keepsolid.com','betternet.co',
 'zenmate.com','hola.org','vpn360.com','hidemyass.com','cactusvpn.com','vpn.ac','bolehvpn.net',
 'trust.zone','slickvpn.com','vpnsecure.me','blackvpn.com','ironsocket.com','vpnarea.com',
 'zoogvpn.com','spyoff.com','vpnproxy.io','x-vpn.com','vpn.lat','turbo-vpn.com',
]
# 中国适配的路径特征
PATHS=['/zh','/zh-cn','/zh_cn','/cn','/chinese','/zh-hans','/tw','/hk',
       '/best-vpn-for-china','/vpn-for-china','/china','/zh/download','/zh-cn/download']

def probe(base):
    hits=[]
    # 主域检测：站内是否含中文/中国适配关键词
    for scheme in ('https','http'):
        try:
            b=urllib.request.urlopen(urllib.request.Request(f'{scheme}://{base}/',headers={'User-Agent':UA}),timeout=10,context=ctx).read().decode('utf-8','replace')
            kw=[]
            if re.search(r'[\u4e00-\u9fa5]{4,}', b): kw.append('中文内容')
            for k,label in [('china','有China'),('中国','有"中国"'),('alipay','支付宝'),('obfuscat','混淆协议'),('stealth','Stealth'),('great firewall','GFW')]:
                if k.lower() in b.lower(): kw.append(label)
            hits.append(('main',scheme,kw))
            break
        except Exception:
            continue
    # 中文路径探测
    for p in PATHS:
        try:
            r=urllib.request.urlopen(urllib.request.Request(f'https://{base}{p}',headers={'User-Agent':UA}),timeout=8,context=ctx)
            body=r.read(60000).decode('utf-8','replace')
            has_cn = bool(re.search(r'[\u4e00-\u9fa5]{4,}', body))
            hits.append((p, r.status, 'CN' if has_cn else ''))
        except Exception:
            pass
    return base,hits

out={}
with ThreadPoolExecutor(10) as ex:
    for base,hits in ex.map(probe, BASES):
        if hits:
            out[base]=[list(h) for h in hits]
            print(f'{base:32s} {hits[:5]}')

json.dump(out, open('classB_probe.json','w'), ensure_ascii=False, indent=1)
print('\nTOTAL B probed', len(out))
