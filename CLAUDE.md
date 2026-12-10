# وِرْدُنَا (Wirdna)

Quran wird-tracking app for families: mushaf (Madani 604 pages, Uthmani Hafs), daily wird with calendar, khatma in either direction, kids mode, 28 reciters (everyayah.com ayah-by-ayah; mp3quran/archive.org whole-surah), tasmee' (recitation check via speech recognition), prayer times (adhan.js) with full-screen prayer prompt and adhan, daily hadith (Bukhari/Muslim), fasting reminders (Umm al-Qura), adhkar, offline audio downloads, light/dark mode. UI is Egyptian Arabic, RTL.

The owner is not a developer. Explain in simple Egyptian Arabic, one step at a time.

## Two deliveries from one source

1. **Android app** (this repo, Capacitor 8): `www/` is bundled into the app. GitHub Actions (`.github/workflows/android.yml`) builds a signed AAB (Google Play) and APK (testing) on every push to `main`. Signing comes from repo secrets KEYSTORE_BASE64, KEYSTORE_PASSWORD, KEY_ALIAS, KEY_PASSWORD (the owner keeps the keystore file; never commit it). versionCode = GitHub run number, so it always increases. Package id `com.wirdna.app` must never change.
2. **Web/PWA** on Cloudflare Workers static assets: `https://wirdna-app.a-u-r-a-9-a-y.workers.dev` (owner uploads the folder by drag-and-drop via "New deployment"). User data lives in localStorage on that origin, so the URL must never change.

## Source of truth: `source/`

- `source/app/index.html` — the whole app (single file). Web code paths detect native via `window.Capacitor.isNativePlatform()`: local notifications (`capacitorLocalNotifications`), native speech (`capacitorSpeechRecognition`). Keep both paths working.
- `source/app/` also: `quran.json` (text + page/juz/rub maps), `hadith.json`, `adhan.min.js` (adhan 4.4.3), `adhan/*.mp3`.
- `source/pwa/` — manifest, `sw.js` (cache name is bumped automatically by build.py, which triggers the in-app "update available" bar), `privacy.html`, icons.
- `source/tools/build.py` — builds the PWA folder and standalone file. It expects this layout in the workspace: `/home/claude/app` = `source/app`, `/home/claude/wirdi-app` = `source/pwa` (plus outputs), `/home/claude/sw-register.js`. Pass the Google Apps Script URL as argv[1] so registrations reach the owner's Google Sheet:
  `https://script.google.com/macros/s/AKfycbw7RYK_n5vr5FgbdjZELZDO041S5ny4VFomosBvml5KlagnnFOfZbEroo_Oh9Zw9q5h/exec`
- `source/tools/prepare.py` — copies the built PWA into `www/` for Android (adds Capacitor scripts, removes the service worker), copies adhan sounds to `res/raw`, icons, permissions, signing config. Then `npx cap sync android`.

## Update flow

1. Edit `source/app/index.html` (keep localStorage keys `wirdi.*` and data shapes backward compatible).
2. Recreate the workspace layout, run `python3 build.py <AppsScriptURL>`, then `python3 prepare.py`, then `npx cap sync android`.
3. Commit and push to `main` → GitHub builds the signed AAB/APK. The owner uploads the AAB to Play Console.
4. Zip `wirdi-app/` for the owner to upload to Cloudflare.

Never commit keystores or passwords. The workspace network cannot reach Google Maven, so Android builds only run on GitHub Actions.

## Language & celebrations
- English mode: `LANG` (localStorage `wirdi.lang`), toggle button `#langBtn`. Translation is a runtime DOM translator: dictionary `EN_D` (Arabic UI fragment → English) inside index.html, applied by `T()` and a MutationObserver. Quran text, adhkar, hadith (`.qt,.page,.tspage,.dk p,.hd,#hadT,.hlist p,.nt`) stay Arabic. When adding a new Arabic UI string, add its English to `EN_D`. `AR()` returns Latin digits in English; `LOC()`/`HLOC()` give date locales.
- `celebrate(title,sub,{icon,big,stars})` shows confetti + chime + vibration: wird finished (streak milestones, khatma = big), prayer logged, adhkar set completed, tasmee ≥70%.
