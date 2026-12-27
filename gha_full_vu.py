import subprocess,os,glob,urllib.request
try:
    import py7zr
except: pass
APK='vpnunlimited.apk'
if not os.path.exists(APK):
    req=urllib.request.Request('https://vpnunlimited.com/api/keepsolid/vpn-download?platform=android',
        headers={'User-Agent':'Mozilla/5.0 (Linux; Android 13) Chrome/120','Referer':'https://vpnunlimited.com/downloads/android'})
    with urllib.request.urlopen(req,timeout=300) as r, open(APK,'wb') as f: f.write(r.read())
subprocess.run(['apktool','d','-f','--no-res','-o','vufull',APK],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
# 只打包所有 smali（压缩后应能接受）
subprocess.run(['tar','czf','vufull.tgz']+[d for d in glob.glob('vufull/smali*')],check=False)
print('size', os.path.getsize('vufull.tgz') if os.path.exists('vufull.tgz') else 0)
