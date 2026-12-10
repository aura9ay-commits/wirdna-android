# يجهّز مشروع أندرويد من نسخة الويب: الملفات، أصوات الأذان، الأيقونات، الصلاحيات، والتوقيع
import os, re, shutil, glob
from PIL import Image, ImageDraw
import math

N = '/home/claude/native'
A = N + '/android/app/src/main'
WEB = '/home/claude/wirdi-app'

# 1) ملفات الويب
shutil.rmtree(N + '/www', ignore_errors=True)
shutil.copytree(WEB, N + '/www', ignore=shutil.ignore_patterns('اقرأني.md', 'sw.js'))
os.makedirs(N + '/www/cap', exist_ok=True)
nm = N + '/node_modules'
for src, dst in [('@capacitor/core/dist/capacitor.js', 'capacitor.js'),
                 ('@capacitor/local-notifications/dist/plugin.js', 'local-notifications.js'),
                 ('@capacitor-community/speech-recognition/dist/plugin.js', 'speech-recognition.js')]:
    shutil.copy(f'{nm}/{src}', f'{N}/www/cap/{dst}')
h = open(N + '/www/index.html').read()
# شيل تسجيل الـ service worker (التطبيق متخزّن جوه الموبايل أصلاً)
h = re.sub(r"<script>\s*if\('serviceWorker' in navigator.*?</script>", '', h, flags=re.S)
assert 'serviceWorker' not in h
caps = '<script src="cap/capacitor.js"></script>\n<script src="cap/local-notifications.js"></script>\n<script src="cap/speech-recognition.js"></script>\n'
h = h.replace('<script src="adhan.min.js"></script>', caps + '<script src="adhan.min.js"></script>', 1)
assert 'cap/capacitor.js' in h
h = h.replace('<link rel="manifest" href="manifest.webmanifest">\n', '')
open(N + '/www/index.html', 'w').write(h)

# 2) أصوات الأذان للإشعارات
raw = A + '/res/raw'
os.makedirs(raw, exist_ok=True)
for f in glob.glob(WEB + '/adhan/*.mp3'):
    shutil.copy(f, raw + '/adhan_' + os.path.basename(f))

# 3) الأيقونات
TEAL = (14, 90, 78, 255); GOLD = (220, 182, 94, 255)
def art(S, scale=1.0, bg=True):
    im = Image.new('RGBA', (S, S), TEAL if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(im); c = S / 2; r = S * 0.40 * scale
    for rot in (0, 45):
        pts = [(c + r * math.cos(math.radians(rot + 45 + 90 * i)), c + r * math.sin(math.radians(rot + 45 + 90 * i))) for i in range(4)]
        d.polygon(pts, outline=GOLD, width=max(2, int(S * 0.018)))
    w = S * 0.22 * scale; hh = S * 0.15 * scale; y = c + S * 0.02 * scale
    d.polygon([(c, y - hh * .55), (c - w, y - hh * .85), (c - w, y + hh * .6), (c, y + hh * .9)], fill=GOLD)
    d.polygon([(c, y - hh * .55), (c + w, y - hh * .85), (c + w, y + hh * .6), (c, y + hh * .9)], fill=GOLD)
    d.line([(c, y - hh * .55), (c, y + hh * .9)], fill=TEAL, width=max(2, int(S * 0.012)))
    return im
big = art(1728)
fg = art(1728, 0.62, bg=False)
for dpi, s in [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)]:
    d = f'{A}/res/mipmap-{dpi}'
    sq = big.resize((s, s), Image.LANCZOS)
    m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, s - 1, s - 1], radius=int(s * .22), fill=255)
    o = Image.new('RGBA', (s, s), (0, 0, 0, 0)); o.paste(sq, (0, 0), m); o.save(d + '/ic_launcher.png')
    m2 = Image.new('L', (s, s), 0); ImageDraw.Draw(m2).ellipse([0, 0, s - 1, s - 1], fill=255)
    o2 = Image.new('RGBA', (s, s), (0, 0, 0, 0)); o2.paste(sq, (0, 0), m2); o2.save(d + '/ic_launcher_round.png')
    fs = int(s * 108 / 48 * 1)
    fg.resize((fs, fs), Image.LANCZOS).save(d + '/ic_launcher_foreground.png')
open(A + '/res/values/ic_launcher_background.xml', 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#0E5A4E</color>\n</resources>\n')
# شاشة البداية
for f in glob.glob(A + '/res/drawable*/splash.png'):
    w, hgt = Image.open(f).size
    sp = Image.new('RGB', (w, hgt), (245, 248, 246))
    k = int(min(w, hgt) * 0.32); ic = big.resize((k, k), Image.LANCZOS)
    mk = Image.new('L', (k, k), 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, k - 1, k - 1], radius=int(k * .22), fill=255)
    sp.paste(ic, ((w - k) // 2, (hgt - k) // 2), mk); sp.save(f)
# أيقونة الإشعار الصغيرة (أبيض)
os.makedirs(A + '/res/drawable', exist_ok=True)
open(A + '/res/drawable/ic_stat_wirdna.xml', 'w').write('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
  <path android:fillColor="#FFFFFFFF" android:pathData="M12,6.2C10,4.8 7,4.3 3,4.8L3,18.8C7,18.3 10,18.8 12,20.2C14,18.8 17,18.3 21,18.8L21,4.8C17,4.3 14,4.8 12,6.2ZM11.2,18.1C9.4,17.2 7.3,16.9 4.6,17.1L4.6,6.3C7.2,6.1 9.4,6.6 11.2,7.6ZM19.4,17.1C16.7,16.9 14.6,17.2 12.8,18.1L12.8,7.6C14.6,6.6 16.8,6.1 19.4,6.3Z"/>
</vector>
''')

# 4) الصلاحيات
man = open(A + '/AndroidManifest.xml').read()
extra = '''    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
    <uses-permission android:name="android.permission.VIBRATE" />
    <uses-permission android:name="android.permission.RECORD_AUDIO" />
'''
if 'ACCESS_COARSE_LOCATION' not in man:
    man = man.replace('    <uses-permission android:name="android.permission.INTERNET" />', '    <uses-permission android:name="android.permission.INTERNET" />\n' + extra)
open(A + '/AndroidManifest.xml', 'w').write(man)

# 5) رقم النسخة والتوقيع من متغيرات GitHub
g = open(N + '/android/app/build.gradle').read()
if 'signingConfigs' not in g:
    g = g.replace('        versionCode 1\n        versionName "1.0"',
                  '        def vc = System.getenv("VERSION_CODE")\n        def vn = System.getenv("VERSION_NAME")\n        versionCode = (vc ? vc.toInteger() : 1)\n        versionName = (vn ? vn : "1.0")')
    g = g.replace('    buildTypes {\n        release {\n            minifyEnabled false',
                  '''    signingConfigs {
        release {
            if (System.getenv("KEYSTORE_PATH")) {
                storeFile = file(System.getenv("KEYSTORE_PATH"))
                storePassword = System.getenv("KEYSTORE_PASSWORD")
                keyAlias = System.getenv("KEY_ALIAS")
                keyPassword = System.getenv("KEY_PASSWORD")
            }
        }
    }
    buildTypes {
        release {
            if (System.getenv("KEYSTORE_PATH")) { signingConfig = signingConfigs.release }
            minifyEnabled false''')
    assert 'signingConfigs' in g and 'VERSION_CODE' in g
open(N + '/android/app/build.gradle', 'w').write(g)
print('prepared')
