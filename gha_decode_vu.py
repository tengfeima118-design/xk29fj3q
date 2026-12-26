#!/usr/bin/env python3
"""GHA: 反编译 vpnunlimited，导出 VIP/订阅判定相关 smali"""
import subprocess, os, re, glob, urllib.request
APK='vpnunlimited.apk'
if not os.path.exists(APK):
    urllib.request.urlretrieve('https://vpnunlimited.com/api/keepsolid/vpn-download?platform=android', APK)
subprocess.run(['apktool','d','-f','--no-res','-o','vu',APK], check=False,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
files=glob.glob('vu/smali*/**/*.smali', recursive=True)
print('smali files', len(files))

# 1) 业务包类清单
biz=[f for f in files if '/com/simplexsolutionsinc/' in f or '/com/keepsolid/' in f]
print('\n=== 业务包类 (%d) ==='%len(biz))
for f in sorted(biz)[:80]: print(' ', f.split('/smali')[-1])

# 2) VIP/订阅相关类
KW=['Vip','VIP','vip','Premium','Subscription','Plan','Purchase','Trial','Account','Profile','User']
print('\n=== 关键字类 ===')
for k in KW:
    hits=[f for f in biz if k in f.split('/')[-1]]
    if hits:
        print(f'[{k}] {len(hits)}')
        for h in hits[:12]: print('   ',h.split('/smali')[-1])

with open('vu_classes.txt','w') as fp:
    for f in sorted(files): fp.write(f+'\n')
