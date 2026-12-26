#!/usr/bin/env python3
import subprocess, os, glob, urllib.request
APK='vpnunlimited.apk'
if not os.path.exists(APK):
    req=urllib.request.Request('https://vpnunlimited.com/api/keepsolid/vpn-download?platform=android',
        headers={'User-Agent':'Mozilla/5.0 (Linux; Android 13) Chrome/120','Referer':'https://vpnunlimited.com/downloads/android'})
    with urllib.request.urlopen(req,timeout=300) as r, open(APK,'wb') as f:
        f.write(r.read())
    print('downloaded', os.path.getsize(APK))
subprocess.run(['apktool','d','-f','--no-res','-o','vu',APK], check=False,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
files=glob.glob('vu/smali*/**/*.smali', recursive=True)
print('smali files', len(files))
biz=[f for f in files if '/com/simplexsolutionsinc/' in f or '/com/keepsolid/' in f]
print('biz classes', len(biz))
for f in sorted(biz)[:100]: print(' ', f.split('/smali')[-1])
with open('vu_classes.txt','w') as fp:
    for f in sorted(files): fp.write(f+'\n')
