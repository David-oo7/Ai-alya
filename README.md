# AI Assistant — Telegram Mini App (Django + Python)

Bu loyiha sizning "AI Assistant" rejangiz (Django + Telegram Mini App + 3D
avatar + Memory) asosida qurilgan, **to'liq ishlaydigan MVP**.

## ⚠️ Muhim — 3D avatar haqida

Endi loyihada **siz yuborgan haqiqiy GLB model** ishlatiladi:
`backend/static/models/avatar.glb` (anime qiz, kundalik kiyimda).

Bu modelni tekshirib chiqdim: unda **skeleton (rig), animatsiya klip va
yuz uchun blendshape/morph target YO'Q** — u Sketchfab uslubidagi statik
"pose" model (ko'ylak, shim, soch, tana, krossovka — alohida mesh
qismlar, lekin harakatlanadigan suyaklarsiz). Shuning uchun:

- **Hozir ishlaydi:** model to'g'ri o'lchamda/markazda 3D sahnada
  ko'rsatiladi, va har bir emotionga ("happy", "sad", "thinking",
  "surprised" va h.k.) mos ravishda **butun figuraning tana tili**
  orqali jonlantiriladi — breathing/bob, chapga-o'ngga tebranish
  (sway), oldinga/orqaga moyillik (tilt), emotion o'zgarganda bir
  martalik "reaksiya sakrashi", gapirayotganda energiyaliroq bounce, va
  atrofdagi yorug'lik (rim light) rangi emotionga qarab o'zgaradi.
- **Hozircha mumkin EMAS:** haqiqiy qo'l/oyoq harakati (yurish, qo'l
  silkitish) va yuz ifodalari (jilmayish, yig'lash) — bular suyak
  (bone) va blendshape talab qiladi, buni faqat 3D dasturda (Blender)
  yoki avtomatik rigging xizmatida (Mixamo) qilish mumkin, kod orqali
  emas.

### Keyingi qadam — real animatsiya kerak bo'lsa (Mixamo, bepul)

1. https://blender.org dan Blender'ni o'rnating (bepul).
2. Blender'da `File → Import → glTF 2.0` orqali hozirgi
   `avatar.glb`ni oching, so'ng `File → Export → FBX` qilib saqlang
   (Mixamo GLB emas, FBX qabul qiladi).
3. https://mixamo.com ga (bepul Adobe akkaunt bilan) kiring, FBX
   faylni yuklang — u avtomatik skeleton (rig) qo'shadi.
4. O'ng tomondan kerakli animatsiyalarni tanlang: masalan **Idle**,
   **Talking**, **Waving**, **Happy Idle**, **Sad Idle** va h.k. —
   har birini alohida "Download" qiling (Format: FBX, "With Skin"
   faqat birinchi marta, qolganlarida "Without Skin" tezroq).
5. Blender'da hammasini bitta faylga yig'ib (Action'lar sifatida),
   qayta `glTF 2.0` formatida eksport qiling — bu safar animatsiyalar
   ham GLB ichida bo'ladi.
6. Yangi GLB faylni menga tashlang — men `avatar.js`ni haqiqiy
   `AnimationMixer` bilan ishlaydigan, emotionlarga qarab tegishli
   klipni (idle/talking/happy/sad) almashtiradigan qilib yangilayman.

Bu — o'yin/3D veb ishlab chiquvchilar odatda ishlatadigan standart yo'l;
xohlasangiz har bir qadamda batafsilroq yordam beraman.

### Fayl hajmi haqida eslatma

`avatar.glb` ~17 MB — bu mobil internetda birinchi ochilishda biroz
sekinroq yuklanishi mumkin (Wi-Fi'da muammo bo'lmaydi). Agar tezlik
muhim bo'lsa, keyinchalik uni siqish (Draco compression yoki texture
o'lchamini kichraytirish) mumkin — shunga alohida yordam bera olaman.

STT/TTS uchun tashqi pullik API (Google/ElevenLabs) o'rniga brauzerning
**Web Speech API**'si ishlatildi — bu bepul, API key talab qilmaydi va
Telegram ichida Android Chrome'da ishlaydi.

## 🔄 Bir nechta AI provider — avtomatik almashinadi (failover)

Endi loyihada **3 ta AI provider** bor: **Gemini**, **OpenRouter**, va
**OmniRoute**. `.env` faylida ularning API kalitlarini joylashtirsangiz,
tizim quyidagicha ishlaydi:

- `AI_PROVIDER_ORDER` (masalan `gemini,openrouter,omniroute`) tartibida
  birinchi providerga so'rov yuboriladi.
- Agar o'sha provider **limit tugashi (429)**, tarmoq xatosi yoki
  boshqa muammo bilan javob bermasa — **avtomatik ravishda** ro'yxatdagi
  keyingi providerga o'tiladi. Foydalanuvchi hech narsa sezmaydi, faqat
  javob keladi.
- API kaliti bo'sh qoldirilgan provider butunlay o'tkazib yuboriladi
  (unga so'rov yuborilmaydi).
- Agar **hammasi** ishlamasa (barcha limit tugagan/kalit yo'q), foydalanuvchiga
  muloyim xabar ko'rsatiladi.

`.env` faylida sozlash:

```
GEMINI_API_KEY=...
OPENROUTER_API_KEY=...
OMNIROUTE_API_KEY=
OMNIROUTE_BASE_URL=http://localhost:20128/v1
AI_PROVIDER_ORDER=gemini,openrouter,omniroute
```

- **OpenRouter**: https://openrouter.ai/keys dan kalit oling.
  `OPENROUTER_MODEL` orqali istalgan modelni tanlashingiz mumkin
  (masalan bepul modellar uchun OpenRouter saytidagi ":free" bilan
  tugaydigan modellar ro'yxatiga qarang).
- **OmniRoute**: bu — 160+ AI providerni bitta gateway orqali
  birlashtiruvchi ochiq-manba loyiha
  (https://github.com/diegosouzapw/OmniRoute). Uni o'zingiz
  `npm install -g omniroute && omniroute` bilan lokal ishga tushirasiz
  (standart port 20128), dashboardida o'zingiz xohlagan providerlarni
  ulaysiz — OmniRoute'ning o'zi ham ichida qo'shimcha avtomatik
  fallback qiladi, ya'ni bu ikki qavatli himoya beradi.
- Tartibni xohlagancha o'zgartirishingiz mumkin, masalan faqat ikkita
  provider: `AI_PROVIDER_ORDER=openrouter,omniroute`.

## Loyiha tuzilmasi

```
ai-assistant-project/
├── backend/          # Django loyiha (Mini App + API + WebSocket)
│   ├── config/        # settings, urls, asgi/wsgi
│   ├── users/          # UserProfile (Telegram foydalanuvchisi)
│   ├── chat/           # Conversation, Message, WebSocket consumer
│   ├── memory/         # Memory modeli va oddiy memory servisi
│   ├── voice/          # VoiceSettings
│   ├── assistant/      # AI adapter (ai_service.py), AvatarSettings
│   ├── telegram_app/   # Telegram initData tekshirish (auth)
│   ├── templates/assistant/index.html   # Mini App HTML
│   └── static/         # CSS, JS (avatar, chat, voice)
    (Telegram bot ham shu `backend` ichida — `telegram_app/bot.py`.
    Alohida jarayon SIFATIDA emas, `runserver` bilan birga avtomatik
    ishga tushadi — pastga qarang.)
```

## O'rnatish (Windows 11, lokal)

### 1) Backend (Django)

```
cd ai-assistant-project\backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

`.env` faylini oching va kamida quyidagilarni to'ldiring:
- `DJANGO_SECRET_KEY` — istalgan uzun tasodifiy satr
- `TELEGRAM_BOT_TOKEN` — @BotFather dan olingan token
- `GEMINI_API_KEY` — https://aistudio.google.com/apikey dan bepul olinadi
- `MINIAPP_URL` — Mini App qaysi URL orqali ochilishi (pastga qarang)

PostgreSQL o'rniga tez boshlash uchun `.env`da `USE_SQLITE=True`
qoldirilgan — ishga tushirish uchun boshqa hech narsa kerak emas.
PostgreSQL ishlatmoqchi bo'lsangiz, `USE_SQLITE=False` qiling va
`DB_*` qiymatlarni to'ldiring.

```
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Admin panelga kirib (`http://127.0.0.1:8000/admin/`) **AI Model
Configs** bo'limida kamida bitta yozuv yarating (masalan `name=default`,
`provider=gemini`, `is_active=True`) — aks holda AI javob bermaydi.

### 2) Telegram bot — ENDI ALOHIDA ISHGA TUSHIRISH SHART EMAS

Bot backend ichiga (`telegram_app/bot.py`) ko'chirildi. `.env`da
`TELEGRAM_BOT_TOKEN` va `MINIAPP_URL` to'ldirilgan bo'lsa,

```
python manage.py runserver
```

buyrug'ining o'zi ham web serverni, ham botni (background thread'da,
avtomatik) ishga tushiradi. Konsolda shunday qatorni ko'rasiz:

```
Telegram bot polling boshlandi.
```

Agar biror sababga ko'ra botni vaqtincha o'chirib, faqat web/Mini App'ni
sinamoqchi bo'lsangiz, `.env`da `AUTOSTART_BOT=False` qiling.

Botni webserversiz, alohida ham ishga tushirish mumkin (masalan alohida
serverda deploy qilinganda):

```
python manage.py runbot
```

### 3) Mini App URL haqida

Telegram Mini App **HTTPS** talab qiladi — `127.0.0.1` ishlamaydi. Lokal
test uchun eng oson yo'l: [ngrok](https://ngrok.com) yoki shunga o'xshash
tunnel ishlatish:

```
ngrok http 8000
```

Chiqqan `https://xxxx.ngrok-free.app` manzilini backend `.env`dagi
`MINIAPP_URL`ga qo'ying va serverni qayta ishga tushiring (`Ctrl+C` →
`python manage.py runserver`) — bot ham shu bilan birga qayta ishga
tushadi. Keyin botga `/start` yozing va "🤖 AI Assistant" tugmasini
bosing.

Doimiy (production) foydalanish uchun avval sizga aytilgandek
Render.com'ga deploy qilinadi — xohlasangiz shu loyihani Render uchun
ham moslab beraman.

## Ishlash tartibi (oqim)

1. Bot `/start` → "🤖 AI Assistant" tugmasi → Mini App ochiladi.
2. Mini App Telegram `initData`ni backendga yuboradi → `telegram_app`
   uni HMAC orqali tekshiradi → `UserProfile` yaratiladi/yangilanadi.
3. Foydalanuvchi yozadi yoki 🎙 tugmasini bosib gapiradi (Web Speech API
   orqali matnga aylanadi).
4. Matn `/api/chat/`ga boradi → `assistant/ai_service.py` Gemini API'ga
   so'rov yuboradi → javob matn + emotion + animation qaytadi.
5. Frontend javobni ekranga chiqaradi, avatar mos animatsiya/rangga
   o'tadi, `speechSynthesis` orqali ayol ovozda o'qib beradi.
6. Muhim faktlar (masalan "Mening ismim...") `memory` ilovasida
   saqlanadi va keyingi suhbatlarda kontekst sifatida ishlatiladi.

## Kengaytirish g'oyalari

- Yangi AI provider qo'shish: `assistant/ai_service.py`da yangi
  `BaseAIProvider` subclass yozib `PROVIDERS` dictga qo'shish kifoya.
- Haqiqiy `.glb` avatar: `avatar.js`ga `GLTFLoader` orqali model
  yuklovchi funksiya qo'shiladi, `buildFigure()` o'rniga chaqiriladi.
- Tashqi TTS (masalan ayol ovozli maxsus provider): `voice/views.py`ga
  proxy endpoint qo'shiladi, `voice.js`da `speak()` o'sha endpointni
  chaqiradigan qilib almashtiriladi.
"# Ai-alya" 
"# Ai-alya" 
