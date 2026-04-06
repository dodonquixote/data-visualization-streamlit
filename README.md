# 🎯 Savvy TAP Analytics Dashboard

Dashboard analytics untuk bisnis **TikTok Affiliate Partner (TAP)** Savvy Digital.

---

## 🚀 Cara Menjalankan

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Jalankan dashboard
```bash
streamlit run app.py
```

Browser akan otomatis terbuka di `http://localhost:8501`

---

## 📊 5 Fitur Utama

### 1. 📊 Executive Overview
- KPI summary: Total GMV, Orders, Views, RPM, Commission
- Tren GMV harian (time series)
- Breakdown GMV by creator & kategori
- Auto-generated insights (peluang & peringatan)

### 2. 👤 Creator Intelligence
- **Creator Performance Score** (weighted formula: GMV 40% + RPM 25% + Engagement 20% + CVR 15%)
- Leaderboard ranking dengan tier classification (Top Performer / Performing / Developing / Need Improvement)
- Bubble chart: Views vs GMV vs RPM
- Heatmap waktu posting optimal per creator

### 3. 📦 Product Scale Intelligence
- **Scale Score** otomatis (GMV 45% + RPM 30% + CVR 25%)
- Quadrant analysis: produk mana yang perlu di-scale vs dioptimasi vs direview
- Rekomendasi aksi konkret: SCALE NOW / OPTIMIZE / REVIEW

### 4. 🎬 Video Analytics Deep Dive
- Top video ranking by GMV / RPM / Views / Engagement / CVR
- Distribusi RPM histogram
- Scatter: Engagement Rate vs Conversion Rate
- Heatmap jam × hari terbaik untuk posting

### 5. 📈 Campaign Monitor
- Campaign performance cards dengan progress bar GMV share
- Perbandingan GMV antar campaign
- Treemap: distribusi creator per campaign
- Export laporan CSV (Creator Report / Product Report / Full Dataset)

---

## 📁 Format Data

Upload file Excel/CSV dari **TikTok Creator Marketplace** dengan kolom:
- Campaign ID, Campaign name, Campaign duration
- Creator name
- Video ID, Video name, Post time
- Product ID, Product name, Shop name
- Level 1 category, Level 2 category
- Affiliate video GMV, Video orders
- Estimated/Actual affiliate partner commission
- Video views, Video likes, Video product RPM
- Items sold

---

## 🎲 Demo Mode

Jika tidak memiliki data, pilih **"🎲 Demo Data"** di sidebar untuk melihat dashboard dengan data simulasi 400 baris.

---

## 📥 Export

Setiap tab Campaign Monitor menyediakan tombol download:
- Creator Performance Report (.csv)
- Product Scale Report (.csv)  
- Full Dataset (.csv)

---

*Built for Savvy Digital · TikTok Affiliate Partner Analytics · 2026*
