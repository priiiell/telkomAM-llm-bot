import os
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Load environment variables
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY tidak ditemukan di .env")

if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN tidak ditemukan di .env")


def generate_maps(company_name):
    prompt = f"""
Saya adalah seorang Account Manager di divisi Business Service dengan target Rising Star (11 bintang). 
Saya diminta menyusun dokumen MAPS (Market & Account Planning Strategy) secara komprehensif dan profesional.

Buatkan MAPS lengkap untuk perusahaan: {company_name}

Instruksi Penting:
- Gunakan pendekatan analisis bisnis strategis.
- Jika data spesifik tidak tersedia secara publik, gunakan estimasi profesional yang rasional.
- Dilarang menggunakan placeholder seperti [detail...] atau jawaban kosong.
- Semua poin wajib diisi dengan analisis nyata.
- Gunakan bahasa formal, sistematis, dan berbasis manajemen strategis.
- Maksimal 5000 kata.

Struktur WAJIB sebagai berikut:

1. CUSTOMER PROFILE
   - Nomor telepon
   - Email
   - Website
   - Estimasi nilai aset
   - Estimasi jumlah karyawan
   - Anak perusahaan

2. STRATEGIC HIGHLIGHT
   - Visi (pisahkan jelas)
   - Misi (pisahkan jelas)
   - Strategi jangka menengah (3–5 tahun)
   - Strategi jangka panjang (5–10 tahun)
   - Kinerja finansial (estimasi pertumbuhan, profitabilitas)
   - Kinerja operasional
   - Penghargaan atau positioning reputasi

3. MANAGEMENT PROFILE
   - Struktur organisasi
   - Peran strategis manajemen utama

4. INDUSTRY PROFILE

   A. Industry Value Chain Analysis (IVCA):
      - Supporting Industry
      - Complement Institution
      - Firm Infrastructure
      - HR Management
      - Technology Development
      - Procurement
      - Inbound Logistics
      - Operation
      - Outbound Logistics
      - Marketing & Sales
      - Public Socialization
      - Service
      - Related Industry
      - Customer

   B. Produk utama perusahaan

   C. Market Issues (Framework 3C):
      - Customer
      - Competitor
      - Key Challenges

5. CUSTOMER VALUE INNOVATION
   - Inovasi produk
   - Diferensiasi nilai terhadap pelanggan

6. BENCHMARK BEST PRACTICES
   - Praktik terbaik industri
   - Perbandingan dengan kompetitor utama

   SWOT Analysis:
   - Strength
   - Weakness
   - Opportunity
   - Threat

   TOWS Analysis:
   - S-O Strategy
   - S-T Strategy
   - W-O Strategy
   - W-T Strategy

7. REVENUE & WALLET SHARE
   - Estimasi revenue
   - Potensi wallet share
   - Kontribusi bisnis potensial

8. BUSINESS PROSPECT
   - Peluang ekspansi
   - Proyeksi pertumbuhan
   - Potensi kolaborasi strategis

9. PRODUK & INOVASI
   - Pengembangan produk
   - Transformasi digital
   - Inovasi masa depan

Susun dalam format poin yang rapi dan profesional.
"""

    response = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "openai/gpt-3.5-turbo",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.6,
            "max_tokens": 1200
        },
        timeout=60
    )

    if response.status_code != 200:
        raise Exception(f"OpenRouter Error: {response.text}")

    result = response.json()
    return result["choices"][0]["message"]["content"]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Halo 👋\nKetik nama perusahaan untuk generate MAPS profile otomatis."
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    company_name = update.message.text.strip()

    if not company_name:
        await update.message.reply_text("Masukkan nama perusahaan dulu ya 🙂")
        return

    await update.message.reply_text("⏳ Sedang generate MAPS, mohon tunggu...")

    try:
        result = generate_maps(company_name)

        # Telegram limit 4096 karakter
        for chunk in [result[i:i+4000] for i in range(0, len(result), 4000)]:
            await update.message.reply_text(chunk)

    except Exception as e:
        await update.message.reply_text(f"Terjadi error:\n{str(e)}")


if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot sedang berjalan 🚀")
    app.run_polling()
