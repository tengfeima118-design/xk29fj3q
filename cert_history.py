import urllib.request, json, re, ssl
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA='Mozilla/5.0'

# 更全面的候选域名池（含老牌 + 这轮发现的）
DOMAINS={
 'freegate':'dongtaiwang.com','lantern':'getlantern.org','psiphon':'psiphon.ca',
 'nunu':'nunuvpn.com','umi':'umivpn.com','hz':'huozhongvpn.com','kuaiya':'kuaiyavpn.com',
 'xlb':'xlbjxq.com','tty':'ttyjsq.com','dushe':'dushejiasuqi.com','zoog':'zoog.pro',
 'transocks':'transocks.org','astrill':'astrill.com','vyprvpn':'vyprvpn.com',
 'windscribe':'windscribe.com','hideeme':'hide.me','protonvpn':'protonvpn.com',
 'mullvad':'mullvad.net','ivacy':'ivacy.com','strongvpn':'strongvpn.com',
 'purevpn':'purevpn.com','tunnelbear':'tunnelbear.com','surfshark':'surfshark.com',
 'nordvpn':'nordvpn.com','expressvpn':'expressvpn.com','cyberghost':'cyberghostvpn.com',
 'hotspotshield':'hotspotshield.com','ipvanish':'ipvanish.com','pia':'privateinternetaccess.com',
}
def certfirst(domain):
    """crt.sh 查该域最早证书年份"""
    try:
        u=f'https://crt.sh/?q=%25.{domain}&output=json'
        d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=40,context=ctx).read().decode()
        if not d.strip() or d.strip()[0]!='[': return None,None
        rows=json.loads(d)
        if not rows: return None,None
        ents=[r.get('not_before','') for r in rows if r.get('not_before')]
        if not ents: return None,None
        ents.sort()
        return ents[0][:4], ents[-1][:4]
    except Exception:
        return None,None

print(f"{'brand':16s} {'domain':26s} cert_first cert_last")
for n,dm in DOMAINS.items():
    f,l=certfirst(dm)
    print(f'{n:16s} {dm:26s} {f or "?":10s} {l or "?"}')
