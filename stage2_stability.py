import urllib.request, json
UA='Mozilla/5.0'
DOMS=['xlbjxq.com','ttyjsq.com','slwcloud.com','wkjiasu.com','hailianvpn.com',
      'nunuvpn.com','huozhongvpn.com','umivpn.com','letsvpn.wiki','vpnunlimited.com',
      'dushejiasuqi.com','gougouvpn.com','futizi.net',
      # 机场
      'weituyun.com','dalaoyun.com','yuzhouyun.com','guangsuyun.com','feiniaoyun.com',
      # 参照
      'xuanfengvpn.com','expressvpn.com']
def get(u,t=25):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=t).read().decode()
    except Exception: return ''
def wb(h):
    first=last=None
    try:
        j=json.loads(get(f'http://web.archive.org/cdx/search/cdx?url={h}&output=json&fl=timestamp&limit=1&collapse=timestamp:4'))
        first=j[1][0] if len(j)>1 else None
    except Exception: pass
    try:
        j2=json.loads(get(f'http://web.archive.org/cdx/search/cdx?url={h}&output=json&fl=timestamp&limit=-1'))
        last=j2[1][0] if len(j2)>1 else None
    except Exception: pass
    fy=first[:4] if first else '?'
    ly=last[:4] if last else '?'
    try: span=int(ly)-int(fy)
    except Exception: span=-1
    return fy,ly,span
print(f"{'domain':24s} first last span")
for h in DOMS:
    fy,ly,sp=wb(h)
    print(f'{h:24s} {fy:6s} {ly:5s} {sp}')
