# Membuat AI Saham Otomatis Jalan Setiap Hari

Tujuan:
• AI scan saham otomatis
• Kirim ranking ke Telegram
• Jalan otomatis tiap hari
• Tidak perlu buka laptop terus

Metode paling gampang:
Gunakan GitHub Actions.

Keuntungan:
• Gratis
• Jalan otomatis di cloud
• Tidak perlu VPS
• Bisa jalan setiap hari

---

# 1. Buat akun GitHub

Buka:
[https://github.com](https://github.com)

Buat akun jika belum punya.

---

# 2. Buat repository baru

Klik:
New Repository

Nama contoh:

ai-trading-indo

Pilih:
• Public
• Add README

Klik Create Repository.

---

# 3. Buat file Python

Nama file:

bot_trading.py

Isi file:

```python
import yfinance as yf
import pandas as pd
import requests
from sklearn.ensemble import RandomForestClassifier

TOKEN = "TOKEN_TELEGRAM_KAMU"
CHAT_ID = "6809245174"


def kirim_telegram(pesan):

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    params = {
        "chat_id": CHAT_ID,
        "text": pesan
    }

    r = requests.get(url, params=params)

    print(r.text)


def analisa_saham(ticker):

    data = yf.download(ticker, start="2020-01-01")

    data["MA5"] = data["Close"].rolling(5).mean()
    data["MA20"] = data["Close"].rolling(20).mean()

    delta = data["Close"].diff()

    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()

    rs = gain / loss

    data["RSI"] = 100 - (100 / (1 + rs))

    ema12 = data["Close"].ewm(span=12).mean()
    ema26 = data["Close"].ewm(span=26).mean()

    data["MACD"] = ema12 - ema26

    data["Return_next"] = data["Close"].pct_change().shift(-1)

    data["Label"] = (data["Return_next"] > 0).astype(int)

    data = data.dropna()

    features = ["MA5", "MA20", "RSI", "MACD"]

    X = data[features]
    y = data["Label"]

    split = int(len(X) * 0.8)

    X_train = X[:split]
    X_test = X[split:]

    y_train = y[:split]

    model = RandomForestClassifier(n_estimators=100)

    model.fit(X_train, y_train)

    proba = model.predict_proba(X_test)[:,1]

    last_price = float(data["Close"].iloc[-1])
    last_proba = float(proba[-1])

    return {
        "ticker": ticker,
        "price": last_price,
        "proba": last_proba
    }


# daftar saham

tickers = [
    "BBRI.JK",
    "BBCA.JK",
    "BMRI.JK",
    "TLKM.JK",
    "ASII.JK",
    "ADRO.JK"
]

hasil = []

for t in tickers:

    try:
        hasil.append(analisa_saham(t))

    except Exception as e:
        print(t, e)


df_hasil = pd.DataFrame(hasil)

# filter score
df_hasil = df_hasil[df_hasil["proba"] > 0.55]

# ranking

df_hasil = df_hasil.sort_values(
    by="proba",
    ascending=False
)

pesan = "TOP SAHAM HARI INI\n\n"

for i, row in df_hasil.head(5).iterrows():

    status = "BUY" if row["proba"] > 0.60 else "WATCH"

    pesan += (
        f"{row['ticker']} | "
        f"Harga: {float(row['price']):.0f} | "
        f"Score: {float(row['proba']):.2f} | "
        f"{status}\n"
    )

print(pesan)

kirim_telegram(pesan)
```

---

# 4. Buat requirements.txt

Isi:

```text
pandas
numpy
yfinance
scikit-learn
requests
```

---

# 5. Buat folder workflow

Buat folder:

.github/workflows/

Lalu buat file:

stock_ai.yml

Isi:

```yaml
name: AI Trading Bot

on:
  schedule:
    - cron: '0 1 * * *'

  workflow_dispatch:

jobs:
  run-bot:

    runs-on: ubuntu-latest

    steps:

      - name: Checkout repository
        uses: actions/checkout@v3

      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Run bot
        run: python bot_trading.py
```

---

# 6. Penjelasan jam otomatis

Bagian:

```yaml
cron: '0 1 * * *'
```

Artinya:
• jalan setiap hari
• jam 08:00 WIB

Karena GitHub pakai UTC.

---

# 7. Upload semua file

Upload:
• bot_trading.py
• requirements.txt
• stock_ai.yml

Commit perubahan.

---

# 8. Jalankan manual pertama kali

Masuk:
Actions

Pilih:
AI Trading Bot

Klik:
Run workflow

Kalau berhasil:
Telegram akan menerima ranking saham.

---

# 9. Hasil akhir

Setiap hari otomatis:
• scan saham
• hitung score AI
• ranking saham
• kirim ke Telegram

Tanpa buka laptop.

---

# 10. Upgrade berikutnya

Setelah stabil:
• scan 50+ saham
• tambah berita saham
• sentiment analysis
• dashboard web
• email otomatis
• simpan histori performa
• auto paper trading
