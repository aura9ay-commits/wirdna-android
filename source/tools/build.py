import shutil,os,re,sys
key=sys.argv[1] if len(sys.argv)>1 else ''
src=open('app/index.html').read()
if key: src=src.replace("const SIGNUP_URL='';","const SIGNUP_URL='"+key+"';",1)
# PWA build
s=src
head_add='''<meta name="theme-color" content="#2a7a69">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
'''
s=s.replace('<link rel="preconnect"',head_add+'<link rel="preconnect"',1)
s=s.replace('</body>',open('sw-register.js').read()+'\n</body>',1)
s=s.replace('<p class="src">النص بالرسم','<p class="src"><a href="privacy.html" style="color:inherit">سياسة الخصوصية</a> · النص بالرسم',1)
open('wirdi-app/index.html','w').write(s)
shutil.copy('app/adhan.min.js','wirdi-app/adhan.min.js');shutil.copy('app/hadith.json','wirdi-app/hadith.json')
shutil.rmtree('wirdi-app/adhan',ignore_errors=True);shutil.copytree('app/adhan','wirdi-app/adhan')
sw=open('wirdi-app/sw.js').read()
import time
sw=re.sub(r"const CACHE = 'wirdi-v[\w-]+';","const CACHE = 'wirdi-v"+time.strftime('%Y%m%d-%H%M%S')+"';",sw)
if 'adhan.min.js' not in sw: sw=sw.replace("'./quran.json',","'./quran.json', './adhan.min.js',")
if 'hadith.json' not in sw: sw=sw.replace("'./quran.json',","'./quran.json', './hadith.json',")
open('wirdi-app/sw.js','w').write(sw)
# standalone
q=open('app/quran.json').read().replace('<','\\u003c'); ad=open('app/adhan.min.js').read()
st=src.replace('<script src="adhan.min.js"></script>','<script>'+ad+'</script>\n<script id="qdata" type="application/json">'+q+'</script>\n<script id="hdata" type="application/json">'+open('app/hadith.json').read().replace('<','\\u003c')+'</script>',1)
open('wirdi.html','w').write(st)
print('built', 'key' if key else 'nokey')
