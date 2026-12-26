"""从 Google Play 批量拉 VPN 类 App（名字/包名/安装量/开发者/官网）
Play 搜索页是 SSR 的，海外出口可直接解析
"""
import urllib.request, urllib.parse, re, json, ssl, time, html
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

def get(u,t=30):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,'Accept-Language':'en-US,en;q=0.9'}),timeout=t,context=ctx)
        return r.read().decode('utf-8','replace')
    except Exception as e:
        return ''

KW=['vpn','free vpn','vpn proxy','加速器 vpn','科学上网','shadowsocks','v2ray','proxy vpn','unblock vpn','fast vpn']
out={}
for kw in KW:
    u='https://play.google.com/store/search?q='+urllib.parse.quote(kw)+'&c=apps&hl=en'
    b=get(u)
    print(f'kw={kw!r} len={len(b)}')
    if not b: time.sleep(2); continue
    # 包名
    pkgs=re.findall(r'/store/apps/details\?id=([a-zA-Z0-9_\.]+)', b)
    # 顺带名字（AF_initDataCallback 里）
    names=re.findall(r'\[\"([^\"]{2,50})\",\"https://play-lh', b)
    for i,p in enumerate(dict.fromkeys(pkgs)):
        out.setdefault(p, {'name': names[i] if i < len(names) else '', 'kw': kw})
    print(f'  +{len(set(pkgs))} pkgs, total {len(out)}')
    time.sleep(1.5)

json.dump(out, open('play_vpn.json','w'), ensure_ascii=False, indent=1)
print('TOTAL pkgs', len(out))
for p,v in list(out.items())[:60]:
    print(p, '|', v.get('name',''))
