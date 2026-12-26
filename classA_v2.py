#!/usr/bin/env python3
"""A类 v2：长尾场景词 x 多引擎，严格过滤噪声，只留真实站点域名
改进：黑名单更全 + 只认出现在结果标题/摘要区附近的域名 + 多引擎交叉计数
"""
import urllib.request, urllib.parse, re, ssl, time, html, json
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
UA_M='Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36'
UA_D='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120'
UA_B='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120; Edg/120'

# 引擎/CDN/门户 黑名单（按域名后缀/片段）
BAD=('baidu','bdstatic','bcebos','sogou','sogoucdn','so.com','360.cn','qihoo','bing.com','msn.com',
     'google','gstatic','googleapis','microsoft','windows','office','apple','icloud','amazon','aws',
     'zhihu','weibo','sina','sohu','163.com','126.net','qq.com','qcloud','toutiao','bytedance',
     'csdn','cnblogs','jianshu','bilibili','douban','juejin','segmentfault','oschina','51cto',
     'gov.cn','miit','mps.gov','beian','w3.org','cloudflare','jsdelivr','bootcdn','unpkg','cdnjs',
     'aliyun','alicdn','taobao','tmall','alipay','wechat','tencent','github','gitlab','wikipedia',
     'youtube','twitter','facebook','instagram','t.me','telegram','medium.com','reddit',
     'doubleclick','hotjar','sentry','volcengine','byteimg','hicloud','hwcdn','kunlun','qiniu')

def bad(h):
    return any(b in h for b in BAD)

def get(u,ua,t=18):
    try:
        raw=urllib.request.urlopen(urllib.request.Request(u,headers={
            'User-Agent':ua,'Accept-Language':'zh-CN,zh;q=0.9,en;q=0.8'}),timeout=t,context=ctx).read()
        for enc in ('utf-8','gbk','gb18030'):
            try: return raw.decode(enc)
            except Exception: continue
        return raw.decode('utf-8','replace')
    except Exception:
        return ''

QUERIES=[
 'ChatGPT 国内 使用 工具','YouTube 打不开 怎么办','谷歌 搜索 用不了 解决',
 '外贸 收发邮件 软件','TikTok 国内 访问 方法','github 加速 访问',
 'docker 镜像 拉取 慢','Steam 商店 打不开','海外 网站 访问 工具',
 '推特 国内 看 方法','ins 国内 打开','P 站 国内 访问',
 '谷歌 学术 访问','海外 购物 网站 打开','境外 网站 访问 加速',
]
ENGINES=[
 ('bingcn','https://cn.bing.com/search?q=',UA_D),
 ('sogou','https://www.sogou.com/web?query=',UA_D),
 ('so360','https://www.so.com/s?q=',UA_D),
 ('baidu','https://www.baidu.com/s?wd=',UA_D),
]

hosts={}
for q in QUERIES:
    for name,base,ua in ENGINES:
        b=get(base+urllib.parse.quote(q),ua)
        if not b: continue
        found=set()
        # 1) 显示域名（结果区常形如 xxxx.com/xxx）
        for m in re.finditer(r'>([a-z0-9][a-z0-9\-\.]{2,40}\.(?:com|cn|net|org|io|cc|vip|top|xyz|me|app|pro|site|club|tech|live|link|info|co))(?:[/<])', b, re.I):
            h=m.group(1).lower()
            if not bad(h): found.add(h)
        # 2) 直链
        for m in re.finditer(r'(?:mu|data-landurl|href)\s*=\s*["\']?(https?://[^"\'>\s]+)', b):
            try: h=urllib.parse.urlparse(html.unescape(m.group(1))).netloc.lower().replace('www.','')
            except Exception: continue
            if h and not bad(h) and re.match(r'^[a-z0-9\-\.]+\.[a-z]{2,6}$',h): found.add(h)
        for h in found: hosts.setdefault(h,set()).add(name)
        print(f'{name:7s} {q[:16]:18s} +{len(found)}')
        time.sleep(0.6)

# 只保留出现在 >=2 个引擎 或 名字含 vpn/加速 关键字的
kw=('vpn','jiasu','tizi','fanqiang','proxy','acceler','sci','梯')
final={h:sorted(v) for h,v in hosts.items() if len(v)>=2 or any(k in h for k in kw)}
json.dump(final, open('classA_domains.json','w'), ensure_ascii=False, indent=1)
print(f'\nall={len(hosts)} kept={len(final)}')
for h,v in sorted(final.items(), key=lambda x:-len(x[1]))[:60]:
    print(f'{len(v)} {h:34s} {v}')
