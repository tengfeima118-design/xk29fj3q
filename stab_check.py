import urllib.request, json
UA='Mozilla/5.0'
CANDS={
 'NunuVPN':'nunuvpn.com','UmiVPN':'umivpn.com','HZVPNhuozhong':'huozhongvpn.com',
 'xunlianbao':'xlbjxq.com','tiaotiaoyu':'ttyjsq.com','kuaiya':'kuaiyavpn.com',
 'dushe':'dushejiasuqi.com','ZoogVPN':'zoog.pro','Transocks':'transocks.org',
 'Lantern':'getlantern.org','freegate':'dongtaiwang.com',
 'Xuanfeng':'xuanfengvpn.com','LetsVPN':'letsvpn.world',
 'ExpressVPN':'expressvpn.com','NordVPN':'nordvpn.com','Surfshark':'surfshark.com',
 'PIA':'privateinternetaccess.com','CyberGhost':'cyberghostvpn.com',
}
def get(u,t=25):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=t).read().decode()
    except Exception: return ''
def wb(host):
    first=last=None
    d=get(f'http://web.archive.org/cdx/search/cdx?url={host}&output=json&fl=timestamp&limit=1&collapse=timestamp:4')
    try:
        j=json.loads(d); first=j[1][0] if len(j)>1 else None
    except Exception: pass
    d2=get(f'http://web.archive.org/cdx/search/cdx?url={host}&output=json&fl=timestamp&limit=-1')
    try:
        j2=json.loads(d2); last=j2[1][0] if len(j2)>1 else None
    except Exception: pass
    fy=first[:4] if first else '?'
    ly=last[:4] if last else '?'
    try: span=int(ly)-int(fy)
    except Exception: span=-1
    return fy,ly,span
print(f"{'brand':18s} {'domain':26s} first  last   span")
for n,h in CANDS.items():
    fy,ly,span=wb(h)
    print(f'{n:18s} {h:26s} {fy:6s} {ly:6s} {span}')
