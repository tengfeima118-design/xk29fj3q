#!/usr/bin/env python3
"""从 445 个候选仓库抓 README，提取官网域名
过滤：只保留像 VPN/加速 官网的（README 里链接 + 品牌词）
"""
import urllib.request, json, re, ssl, time
from concurrent.futures import ThreadPoolExecutor
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0'

repos=json.load(open('gh_vpn_repos_all.json'))
# 先过滤掉明显无关的（大杂烩列表、非VPN）
BAD=('awesome-stars','chinese-independent-developer','TelegramGroup','awesome-telegram',
     'china-dictatorship','dictatroship','dictattorshrip','Penetration_Testing','IPTV',
     'shadowrocket-rules','Surge_Module','stash-override','Adguard-Home','NeriPlayer',
     'AliceHub','public-apis','zju-connect','mac_software','wvd','GBF-Accelerator',
     'pocket-car','github-trending','AIxPlayer','awesome')
cands={k:v for k,v in repos.items() if not any(b.lower() in k.lower() for b in BAD)}
print('after filter',len(cands))

SKIP=('github','githubusercontent','imgur','shields.io','google','youtube','t.me','telegram',
      'twitter','wikipedia','gstatic','baidu','w3.org','jsdelivr','bootcdn','cloudflare',
      'microsoft','apple','npmjs','pypi','docker','stackoverflow','travis','circleci',
      'badge','star-history','api.star','gitee.com','qq.com','weibo','zhihu')

def fetch(item):
    repo,info=item
    branch=info.get('branch','main')
    for fn in ('README.md','readme.md','README.MD'):
        try:
            u=f'https://raw.githubusercontent.com/{repo}/{branch}/{fn}'
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=10,context=ctx)
            t=r.read().decode('utf-8','replace')
            hosts=set()
            for m in re.finditer(r'https?://([a-z0-9\-\.]+)', t, re.I):
                h=m.group(1).lower()
                if not any(s in h for s in SKIP) and re.match(r'^[a-z0-9\-\.]+\.[a-z]{2,8}$',h):
                    hosts.add(h)
            return repo, info.get('desc',''), sorted(hosts)
        except Exception:
            continue
    return repo, info.get('desc',''), []

out=[]
with ThreadPoolExecutor(16) as ex:
    for repo,desc,hosts in ex.map(fetch, list(cands.items())):
        if hosts: out.append({'repo':repo,'desc':desc[:80],'hosts':hosts})

json.dump(out,open('gh_vpn_hosts.json','w'),ensure_ascii=False,indent=1)
print(f'repos with hosts: {len(out)}')
for r in out[:50]:
    print(f"\n[★] {r['repo']}  {r['desc'][:50]}")
    print('   ', ' '.join(r['hosts'][:8]))
