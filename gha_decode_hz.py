#!/usr/bin/env python3
"""GHA: apktool 反编译火种 HZVPN，导出 VIP/订阅相关 smali + 类清单"""
import subprocess, os, re, json, glob
APK='huozhong.apk'
if not os.path.exists(APK):
    import urllib.request
    urllib.request.urlretrieve('https://r2.r2hz.top/hz1.1.26.apk', APK)
subprocess.run(['apktool','d','-f','--no-res','-o','hz',APK], check=False,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print('decoded:', os.path.isdir('hz'))

classes=[]
for f in glob.glob('hz/smali*/**/*.smali', recursive=True):
    classes.append(f)
print('smali files', len(classes))

# 1) 列出 com/idtkl 下所有类
idtkl=[f for f in classes if '/com/idtkl/' in f]
print('\n=== com/idtkl 类 (%d) ==='%len(idtkl))
for f in sorted(idtkl): print(' ', f.replace('hz/smali','').lstrip('/'))

# 2) VIP/订阅相关
KW=['Vip','VIP','vip','Subscription','Premium','Plan','plan','Purchase','Order','Account','User']
hits={}
for f in classes:
    name=f.split('/')[-1]
    for k in KW:
        if k in name:
            hits.setdefault(k,[]).append(f)
print('\n=== VIP/订阅相关文件 ===')
for k,v in hits.items():
    print(f'[{k}] {len(v)}')
    for f in v[:10]: print('  ',f)

# 3) 导出一个汇总
with open('hz_classes.txt','w') as fp:
    for f in sorted(classes): fp.write(f+'\n')
