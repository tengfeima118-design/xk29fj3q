#!/usr/bin/env python3
"""GitHub 全量深挖：搜索代码/issue/仓库，提取所有提到的 VPN 域名
GitHub 代码搜索需要 token；这里用仓库搜索 + raw README 批量提取（无需 token）
"""
import urllib.request, urllib.parse, json, re, ssl, time
from concurrent.futures import ThreadPoolExecutor
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0'
import os
TOK=os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN') or ''
def api(path):
    for _ in range(2):
        try:
            r=urllib.request.Request('https://api.github.com'+path,headers={
                'Authorization':'token '+TOK,'User-Agent':UA,'Accept':'application/vnd.github+json'})
            return json.loads(urllib.request.urlopen(r,timeout=25,context=ctx).read().decode())
        except Exception:
            time.sleep(6)
    return {}

# 更多长尾关键词，含"官网/下载/评测/推荐/2026/跑路"等
KWS=['vpn官网','vpn 官网 下载','免费vpn官网','vpn 推荐 2026','梯子 推荐 2026',
     '机场推荐 2026','vpn 跑路','vpn 实测','中国 vpn 2026','安卓 vpn 推荐',
     'vpn 测评','加速器 官网','翻墙 工具 2026','vpn app 推荐','电脑 vpn 推荐']

repos={}
for kw in KWS:
    d=api('/search/repositories?q='+urllib.parse.quote(kw)+'&sort=updated&per_page=20')
    if 'items' in d:
        for it in d['items']:
            repos[it['full_name']]=it['default_branch'] or 'main'
        print(f'{kw}: +{len(d["items"])} total {len(repos)}')
    time.sleep(2)

print('REPOS', len(repos))
# 抓 README 提取域名
SKIP=('github','githubusercontent','imgur','shields','google','youtube','t.me','telegram',
      'twitter','wikipedia','gstatic','baidu','w3.org','jsdelivr','bootcdn','cloudflare',
      'microsoft','apple','npmjs','pypi','docker','stackoverflow')
def fetch(item):
    repo,branch=item
    for fn in ('README.md','readme.md'):
        try:
            d=urllib.request.urlopen(urllib.request.Request(
                f'https://raw.githubusercontent.com/{repo}/{branch}/{fn}',headers={'User-Agent':UA}),
                timeout=10,context=ctx).read().decode('utf-8','replace')
            hs=set()
            for m in re.finditer(r'https?://([a-z0-9\-\.]+\.[a-z]{2,8})', d, re.I):
                h=m.group(1).lower()
                if not any(s in h for s in SKIP): hs.add(h)
            return repo,hs
        except Exception: continue
    return repo,set()

hosts={}
with ThreadPoolExecutor(12) as ex:
    for repo,hs in ex.map(fetch, list(repos.items())[:120]):
        for h in hs: hosts.setdefault(h,set()).add(repo.split('/')[0])

json.dump({h:sorted(v) for h,v in hosts.items()}, open('gh_all_hosts.json','w'), ensure_ascii=False, indent=1)
print('TOTAL hosts', len(hosts))
for h,v in sorted(hosts.items(), key=lambda x:-len(x[1]))[:120]:
    print(f'{len(v)} {h}')
