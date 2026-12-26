#!/usr/bin/env python3
"""管道3+4：发布页/导航页挖掘 + 短链反解析
思路：这类产品靠"最新地址发布页"告知用户 -> 找到发布页 = 拿到一批官网
"""
import urllib.request, urllib.parse, re, ssl, time, html, json
from concurrent.futures import ThreadPoolExecutor
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120'

def get(u,t=15):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,'Accept-Language':'zh-CN,zh;q=0.9'}),timeout=t,context=ctx)
        raw=r.read()
        for enc in ('utf-8','gbk','gb18030'):
            try: return raw.decode(enc), r.geturl()
            except Exception: continue
        return raw.decode('utf-8','replace'), r.geturl()
    except Exception:
        return '', ''

# 已知/猜测的中文 VPN 导航站与发布页候选
NAV_SITES=[
 'https://www.vpnchina.tech/','https://vpn-power3.com/','https://www.tomvpn.com/',
 'https://www.vpn68.com/','https://www.tizibang.com/','https://www.jisuvpn.com/',
 'https://www.vpnlist.top/','https://www.vpnhu.com/','https://www.vpn8.net/',
 'https://www.fanqiang.bz/','https://www.fqvod.com/','https://www.vpnsos.com/',
]
# 发布页常见特征词
PUB_KW=['最新地址','永久地址','发布页','防失联','备用地址','最新网址','本站永久']

CHAIN_SKIP=('baidu','bdstatic','google','gstatic','zhihu','weibo','sina','qq.com','csdn',
            'w3.org','cloudflare','jsdelivr','bootcdn','aliyun','gstatic','bing','microsoft')

found=set()
pub_pages={}

def scan_site(u):
    b,final=get(u)
    if not b: return u,None,set()
    links=set()
    for m in re.finditer(r'href=["\']?(https?://[^"\'>\s]+)', b):
        try: h=urllib.parse.urlparse(html.unescape(m.group(1))).netloc.lower()
        except Exception: continue
        if h and not any(s in h for s in CHAIN_SKIP): links.add(h)
    ispub=any(k in b for k in PUB_KW)
    return u, ispub, links

with ThreadPoolExecutor(6) as ex:
    for u,ispub,links in ex.map(scan_site, NAV_SITES):
        if ispub: pub_pages[u]='发布页特征'
        found |= links
        print(f'{u:38s} {"[发布页]" if ispub else "":8s} +{len(links)}')

json.dump({'nav_links':sorted(found),'pub_pages':pub_pages}, open('classC_nav.json','w'), ensure_ascii=False, indent=1)
print('\nTOTAL discovered hosts from nav pages:', len(found))
for h in sorted(found)[:80]: print(h)
