#!/usr/bin/env python3
"""A类：国内本土 VPN 发现 —— 长尾场景词 x 多引擎 -> 域名"""
import urllib.request, urllib.parse, re, ssl, time, html, json
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA_M='Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
UA_D='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120'

def get(u,ua=UA_M,t=20):
    try:
        raw=urllib.request.urlopen(urllib.request.Request(u,headers={
            'User-Agent':ua,'Accept-Language':'zh-CN,zh;q=0.9'}),timeout=t,context=ctx).read()
        for enc in ('utf-8','gbk'):
            try: return raw.decode(enc)
            except Exception: continue
        return raw.decode('utf-8','replace')
    except Exception:
        return ''

# 长尾场景词：蹭需求，避开"VPN"直搜过滤
QUERIES=[
 'ChatGPT 国内 怎么用','ChatGPT 注册 手机','YouTube 国内 打开',
 '外贸 收发邮件 工具','谷歌 搜索 打不开 解决','TikTok 国内 怎么看',
 '海外 购物 网站 打不开','留学生 用 国内 应用','github 访问慢 解决',
 'docker 拉取 镜像 慢 解决','Steam 商店 打不开 解决',
 '小红书 海外 打开','抖音 海外 看不了',
]
SKIP=('baidu','bdstatic','zhihu','weibo','sina','sohu','163.com','qq.com','toutiao','csdn','cnblogs',
      'jianshu','bilibili','douban','bing.com','google.com','microsoft.com','apple.com','juejin')

hosts={}
for q in QUERIES:
    for name,base,ua in [('baidu-m','https://m.baidu.com/s?word=',UA_M),
                          ('sogou','https://www.sogou.com/web?query=',UA_D),
                          ('so360','https://www.so.com/s?q=',UA_D),
                          ('bingcn','https://cn.bing.com/search?q=',UA_D)]:
        b=get(base+urllib.parse.quote(q),ua)
        if not b: continue
        found=set()
        # 直链
        for m in re.finditer(r'(?:mu|data-landurl|href|url)\s*=\s*["\']?(https?://[^"\'>\s]+)', b):
            try:
                h=urllib.parse.urlparse(html.unescape(m.group(1))).netloc.lower()
            except Exception: continue
            if h and not any(s in h for s in SKIP): found.add(h)
        # 显示的裸域名
        for m in re.finditer(r'([a-z0-9][a-z0-9\-]{1,30}\.(?:com|cn|net|org|io|cc|vip|top|xyz|me|app|pro|site|club|tech))', b, re.I):
            h=m.group(1).lower()
            if not any(s in h for s in SKIP): found.add(h)
        for h in found: hosts.setdefault(h,set()).add(f'{name}:{q}')
        print(f'{name:9s} {q[:20]:22s} +{len(found)}')
        time.sleep(0.8)

json.dump({h:sorted(v) for h,v in hosts.items()}, open('classA_domains.json','w'), ensure_ascii=False, indent=1)
print('\nTOTAL A-class domains', len(hosts))
for h in sorted(hosts): print(h)
