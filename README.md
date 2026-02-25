# Hisobchi AI — Aqlli Moliyaviy Yordamchi 🚀

Hisobchi AI — bu Telegram bot va Web App interfeysiga ega bo'lgan, shaxsiy moliyalarni boshqarish tizimi. Bot ovozli va matnli xabarlarni tushunadi, xarajatlarni toifalarga ajratadi va chiroyli dashboard taqdim etadi.

## ✨ Imkoniyatlar

- 🎤 **Ovozli xabarlar**: Whisper AI orqali ovozni matnga o'girish va tranzaksiyalarni kiritish.
- 📊 **Premium Dashboard**: Xarajatlar tahlili, balans va amallar tarixi bilan premium Web App.
- 💱 **Valyuta konvertatsiyasi**: USD va EUR xarajatlarini avtomatik Markaziy Bank kursi bilan so'mga o'girish.
- ⚙️ **Limitlar**: Kategoriya bo'yicha oylik xarajat limitlarini o'rnatish.
- 📂 **Avtomatik toifalash**: Sun'iy intellekt xabarlarni 'Idora', 'Bozor', 'Transport' kabi toifalarga avtomatik ajratadi.

## 🚀 O'rnatish va Ishga tushirish (Local)

1.  Repozitoriyani yuklab oling.
2.  Zarur kutubxonalarni o'rnating:
    ```bash
    pip install -r requirements.txt
    ```
3.  `.env` faylini yarating va quyidagilarni kiriting:
    - `BOT_TOKEN`: Telegram bot tokeni.
    - `WEBAPP_URL`: Web App manzili.
4.  Loyiha ishga tushiring:
    ```bash
    ./start.sh
    ```

## 🌐 Render Deployment

Loyiha **Render.com** platformasiga deploy qilishga tayyorlangan:

1.  **Build Command**: `pip install -r requirements.txt`
2.  **Start Command**: `bash render_start.sh`
3.  **Environment Variables**: Render panelida `.env` dagi barcha o'zgaruvchilarni kiriting.

> [!NOTE]
> Loyihada SQLite ma'lumotlar bazasi ishlatilgan. Render'ning bepul tier'ida ma'lumotlar saqlanib qolishi uchun **Blueprint Disk** ulash tavsiya etiladi.

## 🛠 Texnologiyalar

- **Backend**: Python, aiogram 3.x, FastAPI, Whisper AI.
- **Frontend**: HTML5, CSS3, Vanilla JS, Chart.js.
- **Baza**: SQLite3.
