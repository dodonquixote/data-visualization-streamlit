import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import re
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# ─── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Savvy TAP Analytics",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CUSTOM CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Space+Mono:wght@400;700&display=swap');

/* Root variables */
:root {
    --primary: #FF2D55;
    --primary-light: #FF6B84;
    --secondary: #00F2EA;
    --accent: #FFC107;
    --dark: #0A0A0F;
    --card-bg: #13131A;
    --card-border: rgba(255,255,255,0.08);
    --text-primary: #FFFFFF;
    --text-secondary: #9B9BAD;
    --success: #00E676;
    --warning: #FFD740;
    --danger: #FF5252;
}

/* Base */
.stApp {
    background: linear-gradient(135deg, #0A0A0F 0%, #0D0D1A 50%, #0A0F0D 100%);
    font-family: 'Plus Jakarta Sans', sans-serif;
}

/* Hide default elements */
#MainMenu, footer, header {visibility: hidden;}
.block-container {padding-top: 1.5rem; padding-bottom: 2rem;}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0D0D1A 0%, #0A0A0F 100%);
    border-right: 1px solid rgba(255,45,85,0.2);
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] .stSlider label {
    color: #9B9BAD !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
}

/* KPI Cards */
.kpi-card {
    background: linear-gradient(135deg, #13131A 0%, #1A1A25 100%);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 20px 24px;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s ease, border-color 0.2s ease;
}
.kpi-card:hover {
    transform: translateY(-2px);
    border-color: rgba(255,45,85,0.3);
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, var(--primary), var(--secondary));
}
.kpi-label {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #9B9BAD;
    margin-bottom: 8px;
}
.kpi-value {
    font-family: 'Space Mono', monospace;
    font-size: 1.8rem;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.2;
}
.kpi-delta {
    font-size: 0.75rem;
    font-weight: 600;
    margin-top: 6px;
    display: flex;
    align-items: center;
    gap: 4px;
}
.kpi-delta.positive { color: #00E676; }
.kpi-delta.negative { color: #FF5252; }
.kpi-icon {
    position: absolute;
    top: 20px; right: 20px;
    font-size: 1.5rem;
    opacity: 0.3;
}

/* Section headers */
.section-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 32px 0 16px;
    padding-bottom: 12px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}
.section-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: #FFFFFF;
    letter-spacing: -0.01em;
}
.section-badge {
    background: rgba(255,45,85,0.15);
    color: #FF2D55;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 3px 10px;
    border-radius: 20px;
    border: 1px solid rgba(255,45,85,0.3);
}

/* Insight cards */
.insight-card {
    background: linear-gradient(135deg, #1A1A25 0%, #13131A 100%);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 10px;
}
.insight-card.warning { border-left: 3px solid #FFD740; }
.insight-card.success { border-left: 3px solid #00E676; }
.insight-card.danger  { border-left: 3px solid #FF5252; }
.insight-card.info    { border-left: 3px solid #00F2EA; }
.insight-title {
    font-size: 0.8rem;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 4px;
}
.insight-text {
    font-size: 0.75rem;
    color: #9B9BAD;
    line-height: 1.5;
}

/* Rank badge */
.rank-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px; height: 28px;
    border-radius: 50%;
    font-size: 0.75rem;
    font-weight: 700;
    font-family: 'Space Mono', monospace;
}
.rank-1 { background: linear-gradient(135deg, #FFD700, #FFA500); color: #000; }
.rank-2 { background: linear-gradient(135deg, #C0C0C0, #A0A0A0); color: #000; }
.rank-3 { background: linear-gradient(135deg, #CD7F32, #8B4513); color: #fff; }
.rank-other { background: rgba(255,255,255,0.1); color: #9B9BAD; }

/* Alert banner */
.alert-banner {
    background: linear-gradient(135deg, rgba(255,45,85,0.1), rgba(255,45,85,0.05));
    border: 1px solid rgba(255,45,85,0.3);
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 12px;
}
.alert-text { color: #FF8099; font-size: 0.85rem; font-weight: 500; }

/* Tab styling */
.stTabs [data-baseweb="tab-list"] {
    background: rgba(255,255,255,0.03);
    border-radius: 12px;
    padding: 4px;
    gap: 2px;
    border: 1px solid rgba(255,255,255,0.06);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #9B9BAD;
    font-weight: 600;
    font-size: 0.85rem;
    padding: 8px 18px;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #FF2D55, #C0003A) !important;
    color: #FFFFFF !important;
}

/* Dataframe */
.stDataFrame {
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.06);
    overflow: auto;
    overflow-y: auto;
    overflow-x: auto;
    max-width: 100%;
}

/* Make dataframe table scrollable */
[data-testid="stDataFrame"] {
    display: block;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
}

/* Custom scroll styling */
.stDataFrame::-webkit-scrollbar,
[data-testid="stDataFrame"]::-webkit-scrollbar {
    height: 8px;
    background: rgba(255,255,255,0.05);
}

.stDataFrame::-webkit-scrollbar-thumb,
[data-testid="stDataFrame"]::-webkit-scrollbar-thumb {
    background: rgba(255,45,85,0.3);
    border-radius: 4px;
}

.stDataFrame::-webkit-scrollbar-thumb:hover,
[data-testid="stDataFrame"]::-webkit-scrollbar-thumb:hover {
    background: rgba(255,45,85,0.6);
}

/* Table column wrapper scroll */
.stDataFrame > div {
    overflow-x: auto !important;
}

/* Ensure all divs within dataframe allow horizontal scroll */
div[data-testid*="table"] {
    overflow-x: auto !important;
    display: block !important;
    max-width: 100%;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #FF2D55, #C0003A);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 600;
    font-size: 0.85rem;
    padding: 10px 24px;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 8px 24px rgba(255,45,85,0.3);
}

/* Metric override */
[data-testid="metric-container"] {
    background: #13131A;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 16px;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(255,45,85,0.3); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ─── HELPER FUNCTIONS ─────────────────────────────────────────────────────────

def parse_rupiah(val):
    """Parse Rupiah string or numeric to float"""
    if pd.isna(val):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    val = str(val).strip()
    val = val.replace('Rp', '').replace('.', '').replace(',', '.').strip()
    try:
        return float(val)
    except:
        return 0.0

def format_rupiah(val, short=False):
    """Format number to Rupiah string"""
    if pd.isna(val) or val == 0:
        return "Rp 0"
    if short:
        if val >= 1_000_000_000:
            return f"Rp {val/1_000_000_000:.1f}M"
        elif val >= 1_000_000:
            return f"Rp {val/1_000_000:.1f}Jt"
        elif val >= 1_000:
            return f"Rp {val/1_000:.0f}K"
    return f"Rp {val:,.0f}".replace(",", ".")

def format_number(val, short=False):
    if pd.isna(val) or val == 0:
        return "0"
    if short:
        if val >= 1_000_000:
            return f"{val/1_000_000:.1f}M"
        elif val >= 1_000:
            return f"{val/1_000:.1f}K"
    return f"{val:,.0f}"

def kpi_card(label, value, delta=None, icon="📊", delta_positive=True):
    delta_html = ""
    if delta is not None:
        css_class = "positive" if delta_positive else "negative"
        arrow = "▲" if delta_positive else "▼"
        delta_html = f'<div class="kpi-delta {css_class}">{arrow} {delta}</div>'
    return f"""
    <div class="kpi-card">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """

def section_header(title, badge=None):
    badge_html = f'<span class="section-badge">{str(badge).strip()}</span>' if badge and str(badge).strip() else ""
    header_html = f'<div class="section-header"><span class="section-title">{title}</span>{badge_html}</div>'
    st.markdown(header_html, unsafe_allow_html=True)

def insight_card(title, text, card_type="info"):
    icons = {"warning": "⚠️", "success": "✅", "danger": "🔴", "info": "💡"}
    st.markdown(f"""
    <div class="insight-card {card_type}">
        <div class="insight-title">{icons[card_type]} {title}</div>
        <div class="insight-text">{text}</div>
    </div>
    """, unsafe_allow_html=True)

# ─── SAMPLE DATA GENERATOR ────────────────────────────────────────────────────

@st.cache_data
def generate_sample_data():
    np.random.seed(42)
    
    creators = [
        "diahagustina2977", "beautybyvina", "makeupbysari", "glowwithme_id",
        "skincarejunkie99", "tiktokmakeup.id", "beautyreview_jakarta",
        "naturalglow_ina", "kecantikankita", "beautytips_indo",
        "dailybeauty.id", "glamourous_life"
    ]
    
    campaigns = [
        ("SC-11 X SAVVY DIGITAL", "7581377864198358804", "2025-12-08", "2026-12-02"),
        ("PINK FLASH X SAVVY DIGITAL", "7552812549890524946", "2025-09-22", "2026-09-16"),
        ("SKINTIFIC X SAVVY DIGITAL", "7612345678901234567", "2026-01-01", "2026-12-31"),
        ("SOMETHINC X SAVVY DIGITAL", "7623456789012345678", "2026-01-15", "2026-12-15"),
        ("WARDAH X SAVVY DIGITAL", "7634567890123456789", "2025-11-01", "2026-11-01"),
    ]
    
    products = [
        ("SC-11 Krim Tabir Surya SPF50", "1732385547358406076", "7496255363236334012", "SC-11.official.id", "Beauty & Personal Care", "Skincare"),
        ("PINKFLASH ColorLock Eyebrow Pomade", "1729673294027262194", "7493995260116894962", "PINKFLASH STORE", "Beauty & Personal Care", "Makeup"),
        ("SKINTIFIC Barrier Serum", "1745678901234567890", "7512345678901234567", "SKINTIFIC Official", "Beauty & Personal Care", "Skincare"),
        ("SOMETHINC Niacinamide Toner", "1756789012345678901", "7523456789012345678", "SOMETHINC Store", "Beauty & Personal Care", "Skincare"),
        ("WARDAH UV Shield SPF50", "1767890123456789012", "7534567890123456789", "Wardah Official", "Beauty & Personal Care", "Skincare"),
        ("PINKFLASH Lip Tint", "1778901234567890123", "7493995260116894962", "PINKFLASH STORE", "Beauty & Personal Care", "Makeup"),
        ("SC-11 Face Wash Brightening", "1789012345678901234", "7496255363236334012", "SC-11.official.id", "Beauty & Personal Care", "Skincare"),
        ("SKINTIFIC AHA BHA Peeling", "1790123456789012345", "7512345678901234567", "SKINTIFIC Official", "Beauty & Personal Care", "Skincare"),
    ]
    
    rows = []
    base_date = datetime(2026, 3, 1)
    
    for _ in range(400):
        creator = np.random.choice(creators)
        camp_name, camp_id, camp_start, camp_end = campaigns[np.random.randint(0, len(campaigns))]
        prod_name, prod_id, shop_id, shop_name, cat1, cat2 = products[np.random.randint(0, len(products))]
        
        # Creator skill factor
        creator_factor = {
            "diahagustina2977": 3.5, "beautybyvina": 2.8, "makeupbysari": 2.2,
            "glowwithme_id": 1.8, "skincarejunkie99": 1.5, "tiktokmakeup.id": 2.0,
            "beautyreview_jakarta": 1.6, "naturalglow_ina": 1.2, "kecantikankita": 0.9,
            "beautytips_indo": 0.8, "dailybeauty.id": 1.1, "glamourous_life": 1.4
        }.get(creator, 1.0)
        
        views = int(np.random.lognormal(11, 1.5) * creator_factor)
        likes = int(views * np.random.uniform(0.02, 0.12))
        orders = int(np.random.lognormal(3, 1.2) * creator_factor)
        items_sold = orders + int(orders * np.random.uniform(0, 0.3))
        
        avg_price = np.random.uniform(50000, 350000)
        gmv = items_sold * avg_price
        commission_rate = np.random.uniform(0.05, 0.15)
        est_commission = gmv * commission_rate
        actual_commission = est_commission * np.random.uniform(0.7, 0.95)
        
        rpm = (gmv / views * 1000) if views > 0 else 0
        
        days_offset = np.random.randint(0, 31)
        post_date = base_date + timedelta(days=days_offset, hours=np.random.randint(7, 22), minutes=np.random.randint(0, 59))
        
        duration_secs = np.random.choice([15, 30, 45, 60, 90, 120, 180, 240, 300])
        dur_str = f"{duration_secs}s" if duration_secs < 60 else f"{duration_secs//60}min"
        
        video_id = str(np.random.randint(7000000000000000000, 7999999999999999999))
        video_name = np.random.choice([
            "Review jujur produk ini!", "POV: pakai ini setiap hari",
            "Tutorial makeup natural", "Membalas @user skincare tips",
            "Honest review after 1 month", "Haul skincare murah tapi bagus",
            "Tips kulit glowing alami", "Skincare routine pagi hari",
            "Produk favorit bulan ini", "Unboxing + review lengkap"
        ])
        
        rows.append({
            "Date": f"2026-03-01-2026-03-31",
            "Campaign ID": camp_id,
            "Campaign name": camp_name,
            "Campaign duration": f"{camp_start}-{camp_end}",
            "Creator name": creator,
            "Video ID": video_id,
            "Video name": video_name,
            "Post time": post_date,
            "Product ID": prod_id,
            "Product name": prod_name,
            "Shop ID": shop_id,
            "Shop name": shop_name,
            "Level 1 category": cat1,
            "Level 2 category": cat2,
            "Affiliate video GMV": gmv,
            "Video orders": orders,
            "Estimated affiliate partner commission": est_commission,
            "Actual affiliate partner commission": actual_commission,
            "Duration": dur_str,
            "Video views": views,
            "Video likes": likes,
            "Video product RPM": rpm,
            "Items sold": items_sold,
        })
    
    df = pd.DataFrame(rows)
    df["Post time"] = pd.to_datetime(df["Post time"])
    df["Post date"] = df["Post time"].dt.date
    df["Post hour"] = df["Post time"].dt.hour
    df["Post day"] = df["Post time"].dt.day_name()
    df["Engagement rate"] = df["Video likes"] / df["Video views"].replace(0, np.nan)
    df["Conversion rate"] = df["Video orders"] / df["Video views"].replace(0, np.nan)
    df["Return rate"] = 1 - (df["Actual affiliate partner commission"] / df["Estimated affiliate partner commission"].replace(0, np.nan))
    
    return df

# ─── DATA LOADING ─────────────────────────────────────────────────────────────

@st.cache_data
def load_excel_data(file):
    try:
        # Try reading as Excel
        df = pd.read_excel(file, header=0)
    except:
        try:
            df = pd.read_csv(file)
        except:
            return None
    
    # Normalize column names
    col_map = {
        col: col.strip() for col in df.columns
    }
    df.rename(columns=col_map, inplace=True)
    
    # Parse GMV and commission columns
    money_cols = [c for c in df.columns if any(k in c.lower() for k in ['gmv', 'commission', 'rpm'])]
    for col in money_cols:
        if col in df.columns:
            df[col] = df[col].apply(parse_rupiah)
    
    num_cols = ['Video views', 'Video likes', 'Video orders', 'Items sold']
    for col in num_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col].astype(str).str.replace(',', ''), errors='coerce').fillna(0)
    
    if 'Post time' in df.columns:
        df['Post time'] = pd.to_datetime(df['Post time'], errors='coerce')
        df['Post date'] = df['Post time'].dt.date
        df['Post hour'] = df['Post time'].dt.hour
        df['Post day'] = df['Post time'].dt.day_name()
    
    if 'Video views' in df.columns and 'Video likes' in df.columns:
        df['Engagement rate'] = df['Video likes'] / df['Video views'].replace(0, np.nan)
    if 'Video views' in df.columns and 'Video orders' in df.columns:
        df['Conversion rate'] = df['Video orders'] / df['Video views'].replace(0, np.nan)
    if 'Actual affiliate partner commission' in df.columns and 'Estimated affiliate partner commission' in df.columns:
        df['Return rate'] = 1 - (df['Actual affiliate partner commission'] / df['Estimated affiliate partner commission'].replace(0, np.nan))
    
    # Drop rows that appear to be summary/header rows
    # Filter out rows where Date column is "Summary" (TikTok report summary rows)
    if 'Date' in df.columns:
        df = df[(df['Date'] != 'Summary') & (df['Date'] != '--')]
    
    # Also filter out rows where Creator name is Summary
    if 'Creator name' in df.columns:
        df = df[df['Creator name'].notna()]
        df = df[df['Creator name'] != '-']
        df = df[~df['Creator name'].astype(str).str.contains('Summary|Creator name', na=False)]
    
    return df

# ─── PLOTLY THEME ─────────────────────────────────────────────────────────────

PLOTLY_LAYOUT = dict(
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)',
    font=dict(family='Plus Jakarta Sans, sans-serif', color='#9B9BAD'),
    title_font=dict(color='#FFFFFF', size=14, family='Plus Jakarta Sans, sans-serif'),
    legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='#9B9BAD')),
    xaxis=dict(gridcolor='rgba(255,255,255,0.05)', linecolor='rgba(255,255,255,0.1)', tickfont=dict(color='#9B9BAD')),
    yaxis=dict(gridcolor='rgba(255,255,255,0.05)', linecolor='rgba(255,255,255,0.1)', tickfont=dict(color='#9B9BAD')),
    margin=dict(l=0, r=0, t=40, b=0),
    hoverlabel=dict(bgcolor='#1A1A25', bordercolor='rgba(255,45,85,0.4)', font=dict(color='#FFFFFF')),
)

COLOR_SEQ = ['#FF2D55', '#00F2EA', '#FFC107', '#7C4DFF', '#00E676', '#FF6B84', '#40C4FF', '#FFAB40']

# ─── SIDEBAR ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 20px 0 16px;">
        <div style="font-size:2rem">🎯</div>
        <div style="font-family:'Space Mono',monospace; font-size:1rem; font-weight:700; color:#FF2D55; letter-spacing:0.05em;">SAVVY TAP</div>
        <div style="font-size:0.65rem; color:#9B9BAD; letter-spacing:0.15em; text-transform:uppercase; margin-top:2px;">Analytics Dashboard</div>
    </div>
    <hr style="border:none; border-top:1px solid rgba(255,255,255,0.06); margin:0 0 20px;">
    """, unsafe_allow_html=True)
    
    # Data source
    st.markdown('<div style="font-size:0.7rem; color:#9B9BAD; letter-spacing:0.1em; text-transform:uppercase; font-weight:700; margin-bottom:10px;">📁 Data Source</div>', unsafe_allow_html=True)
    
    data_mode = st.radio(
        "Mode",
        ["📊 Upload Data", "🎲 Demo Data"],
        label_visibility="collapsed"
    )
    
    df_raw = None
    
    if data_mode == "📊 Upload Data":
        uploaded_file = st.file_uploader(
            "Upload Excel/CSV",
            type=["xlsx", "xls", "csv"],
            help="Upload file data TikTok Affiliate dari TikTok Creator Marketplace"
        )
        if uploaded_file:
            df_raw = load_excel_data(uploaded_file)
            if df_raw is not None:
                st.success(f"✅ {len(df_raw)} baris data loaded")
            else:
                st.error("Gagal membaca file. Pastikan format sesuai.")
    else:
        df_raw = generate_sample_data()
        st.info(f"🎲 Demo: {len(df_raw)} baris data simulasi")
    
    if df_raw is None:
        st.stop()
    
    st.markdown('<hr style="border:none; border-top:1px solid rgba(255,255,255,0.06); margin:16px 0;">', unsafe_allow_html=True)
    st.markdown('<div style="font-size:0.7rem; color:#9B9BAD; letter-spacing:0.1em; text-transform:uppercase; font-weight:700; margin-bottom:10px;">🔽 Filters</div>', unsafe_allow_html=True)
    
    # Filters
    all_campaigns = ["All"] + sorted(df_raw["Campaign name"].dropna().unique().tolist()) if "Campaign name" in df_raw.columns else ["All"]
    selected_campaign = st.selectbox("Campaign", all_campaigns)
    
    all_creators = ["All"] + sorted(df_raw["Creator name"].dropna().unique().tolist()) if "Creator name" in df_raw.columns else ["All"]
    selected_creators = st.multiselect("Creator", sorted(df_raw["Creator name"].dropna().unique().tolist()), placeholder="Semua creator")
    
    all_cats = ["All"] + sorted(df_raw["Level 2 category"].dropna().unique().tolist()) if "Level 2 category" in df_raw.columns else ["All"]
    selected_category = st.selectbox("Kategori", all_cats)
    
    st.markdown('<hr style="border:none; border-top:1px solid rgba(255,255,255,0.06); margin:16px 0;">', unsafe_allow_html=True)
    
    # RPM threshold
    min_rpm = st.slider("Min RPM Filter (Rp)", 0, 10000, 0, 100)
    
    st.markdown(f"""
    <div style="margin-top:20px; padding:12px; background:rgba(255,255,255,0.03); border-radius:10px; text-align:center;">
        <div style="font-size:0.65rem; color:#9B9BAD; text-transform:uppercase; letter-spacing:0.1em;">Periode Data</div>
        <div style="font-size:0.8rem; color:#FF2D55; font-weight:600; margin-top:4px;">Maret 2026</div>
    </div>
    """, unsafe_allow_html=True)

# ─── APPLY FILTERS ────────────────────────────────────────────────────────────

df = df_raw.copy()
if selected_campaign != "All" and "Campaign name" in df.columns:
    df = df[df["Campaign name"] == selected_campaign]
if selected_creators and "Creator name" in df.columns:
    df = df[df["Creator name"].isin(selected_creators)]
if selected_category != "All" and "Level 2 category" in df.columns:
    df = df[df["Level 2 category"] == selected_category]
if min_rpm > 0 and "Video product RPM" in df.columns:
    df = df[df["Video product RPM"] >= min_rpm]

if len(df) == 0:
    st.warning("⚠️ Tidak ada data dengan filter yang dipilih. Reset filter.")
    st.stop()

# ─── COMPUTE AGGREGATES ───────────────────────────────────────────────────────

total_gmv = df["Affiliate video GMV"].sum() if "Affiliate video GMV" in df.columns else 0
total_orders = df["Video orders"].sum() if "Video orders" in df.columns else 0
total_views = df["Video views"].sum() if "Video views" in df.columns else 0
total_videos = df["Video ID"].nunique() if "Video ID" in df.columns else 0
total_creators = df["Creator name"].nunique() if "Creator name" in df.columns else 0
total_commission = df["Actual affiliate partner commission"].sum() if "Actual affiliate partner commission" in df.columns else 0
avg_rpm = df["Video product RPM"].mean() if "Video product RPM" in df.columns else 0
avg_er = df["Engagement rate"].mean() if "Engagement rate" in df.columns else 0
avg_cvr = df["Conversion rate"].mean() if "Conversion rate" in df.columns else 0

# Creator aggregates
creator_agg = df.groupby("Creator name").agg(
    GMV=("Affiliate video GMV", "sum"),
    Orders=("Video orders", "sum"),
    Views=("Video views", "sum"),
    Videos=("Video ID", "nunique"),
    Likes=("Video likes", "sum"),
    Commission=("Actual affiliate partner commission", "sum"),
    RPM=("Video product RPM", "mean"),
    Items=("Items sold", "sum"),
).reset_index()
creator_agg["Engagement Rate"] = (creator_agg["Likes"] / creator_agg["Views"].replace(0, np.nan) * 100).round(2)
creator_agg["CVR"] = (creator_agg["Orders"] / creator_agg["Views"].replace(0, np.nan) * 100).round(3)
creator_agg["GMV/Video"] = creator_agg["GMV"] / creator_agg["Videos"].replace(0, np.nan)

# Creator score
gmv_max = creator_agg["GMV"].max() or 1
rpm_max = creator_agg["RPM"].max() or 1
er_max = creator_agg["Engagement Rate"].max() or 1
cvr_max = creator_agg["CVR"].max() or 1

creator_agg["Score"] = (
    0.40 * (creator_agg["GMV"] / gmv_max) +
    0.25 * (creator_agg["RPM"] / rpm_max) +
    0.20 * (creator_agg["Engagement Rate"] / er_max) +
    0.15 * (creator_agg["CVR"] / cvr_max)
) * 100
creator_agg["Score"] = creator_agg["Score"].round(1)
creator_agg = creator_agg.sort_values("Score", ascending=False).reset_index(drop=True)

# Product aggregates
product_agg = df.groupby(["Product name", "Level 2 category"]).agg(
    GMV=("Affiliate video GMV", "sum"),
    Orders=("Video orders", "sum"),
    Views=("Video views", "sum"),
    Items=("Items sold", "sum"),
    RPM=("Video product RPM", "mean"),
    Commission=("Actual affiliate partner commission", "sum"),
    Creators=("Creator name", "nunique"),
).reset_index()
product_agg["CVR"] = (product_agg["Orders"] / product_agg["Views"].replace(0, np.nan) * 100).round(3)
product_agg["AOV"] = product_agg["GMV"] / product_agg["Orders"].replace(0, np.nan)

# Scale score for products
g_max = product_agg["GMV"].max() or 1
r_max = product_agg["RPM"].max() or 1
c_max = product_agg["CVR"].max() or 1
product_agg["Scale Score"] = (
    0.45 * product_agg["GMV"] / g_max +
    0.30 * product_agg["RPM"] / r_max +
    0.25 * product_agg["CVR"] / c_max
) * 100
product_agg["Scale Score"] = product_agg["Scale Score"].round(1)
product_agg = product_agg.sort_values("Scale Score", ascending=False).reset_index(drop=True)

# ─── HEADER ───────────────────────────────────────────────────────────────────

st.markdown("""
<div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:24px;">
    <div>
        <h1 style="font-size:1.8rem; font-weight:800; color:#FFFFFF; margin:0; letter-spacing:-0.03em;">
            TikTok Affiliate <span style="color:#FF2D55;">Performance</span> Hub
        </h1>
        <p style="color:#9B9BAD; margin:6px 0 0; font-size:0.85rem;">
            Savvy Digital · Campaign Analytics · Maret 2026
        </p>
    </div>
    <div style="text-align:right;">
        <div style="font-family:'Space Mono',monospace; font-size:0.7rem; color:#FF2D55; letter-spacing:0.1em;">LIVE DATA</div>
        <div style="width:8px; height:8px; background:#00E676; border-radius:50%; display:inline-block; margin-right:6px; animation:pulse 2s infinite;"></div>
        <span style="font-size:0.75rem; color:#9B9BAD;">Active</span>
    </div>
</div>
<style>@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.4} }</style>
""", unsafe_allow_html=True)

# ─── TABS ─────────────────────────────────────────────────────────────────────

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Overview",
    "👤 Creator Intelligence",
    "📦 Product Scale",
    "🎬 Video Analytics",
    "📈 Campaign Monitor"
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1: OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════

with tab1:
    # KPI Row 1
    cols = st.columns(4)
    with cols[0]:
        st.markdown(kpi_card("Total GMV", format_rupiah(total_gmv, short=True), "Campaign Period", "💰"), unsafe_allow_html=True)
    with cols[1]:
        st.markdown(kpi_card("Total Orders", format_number(total_orders, short=True), f"~{format_rupiah(total_gmv/total_orders if total_orders else 0, short=True)} AOV", "🛍️"), unsafe_allow_html=True)
    with cols[2]:
        st.markdown(kpi_card("Total Views", format_number(total_views, short=True), f"{total_videos} videos", "👁️"), unsafe_allow_html=True)
    with cols[3]:
        st.markdown(kpi_card("Avg RPM", format_rupiah(avg_rpm, short=True), f"{total_creators} creators", "📡"), unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # KPI Row 2
    cols2 = st.columns(4)
    with cols2[0]:
        st.markdown(kpi_card("Total Commission", format_rupiah(total_commission, short=True), "Actual Earned", "💎"), unsafe_allow_html=True)
    with cols2[1]:
        st.markdown(kpi_card("Avg Engagement Rate", f"{avg_er*100:.2f}%", "Likes/Views", "❤️"), unsafe_allow_html=True)
    with cols2[2]:
        st.markdown(kpi_card("Avg Conversion Rate", f"{avg_cvr*100:.3f}%", "Orders/Views", "🎯"), unsafe_allow_html=True)
    with cols2[3]:
        total_items = df["Items sold"].sum() if "Items sold" in df.columns else 0
        st.markdown(kpi_card("Items Sold", format_number(total_items, short=True), "Total SKU terjual", "📦"), unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Charts Row
    col_left, col_right = st.columns([3, 2])
    
    with col_left:
        section_header("GMV by Creator (Top 10)", "Revenue")
        top_creators = creator_agg.head(10).copy()
        fig = go.Figure(go.Bar(
            x=top_creators["GMV"],
            y=top_creators["Creator name"],
            orientation='h',
            marker=dict(
                color=top_creators["GMV"],
                colorscale=[[0, "#3D0010"], [0.5, "#FF2D55"], [1, "#FF6B84"]],
                line=dict(width=0)
            ),
            text=[format_rupiah(v, short=True) for v in top_creators["GMV"]],
            textposition='outside',
            textfont=dict(color='#FFFFFF', size=11),
            hovertemplate='<b>%{y}</b><br>GMV: Rp%{x:,.0f}<extra></extra>'
        ))
        fig.update_layout(**PLOTLY_LAYOUT, height=320)
        fig.update_yaxes(autorange="reversed", tickfont=dict(size=11))
        st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        section_header("GMV by Category", "Breakdown")
        if "Level 2 category" in df.columns:
            cat_gmv = df.groupby("Level 2 category")["Affiliate video GMV"].sum().sort_values(ascending=False)
            fig2 = go.Figure(go.Pie(
                labels=cat_gmv.index,
                values=cat_gmv.values,
                hole=0.6,
                marker=dict(colors=COLOR_SEQ, line=dict(color='#0A0A0F', width=2)),
                textfont=dict(color='#FFFFFF', size=11),
                hovertemplate='<b>%{label}</b><br>GMV: Rp%{value:,.0f}<br>Share: %{percent}<extra></extra>'
            ))
            fig2.update_layout(**PLOTLY_LAYOUT, height=320, showlegend=True)
            fig2.add_annotation(
                text=f"<b>{format_rupiah(total_gmv, short=True)}</b><br>Total GMV",
                x=0.5, y=0.5, showarrow=False,
                font=dict(color='#FFFFFF', size=12, family='Space Mono')
            )
            st.plotly_chart(fig2, use_container_width=True)
    
    # Daily trend
    section_header("Tren GMV Harian", "Time Series")
    if "Post date" in df.columns:
        daily = df.groupby("Post date").agg(
            GMV=("Affiliate video GMV", "sum"),
            Orders=("Video orders", "sum"),
            Views=("Video views", "sum")
        ).reset_index()
        daily["Post date"] = pd.to_datetime(daily["Post date"])
        daily = daily.sort_values("Post date")
        
        fig3 = make_subplots(specs=[[{"secondary_y": True}]])
        fig3.add_trace(go.Scatter(
            x=daily["Post date"], y=daily["GMV"],
            name="GMV", line=dict(color='#FF2D55', width=2.5),
            fill='tozeroy', fillcolor='rgba(255,45,85,0.08)',
            hovertemplate='%{x}<br>GMV: Rp%{y:,.0f}<extra></extra>'
        ), secondary_y=False)
        fig3.add_trace(go.Bar(
            x=daily["Post date"], y=daily["Orders"],
            name="Orders", marker_color='rgba(0,242,234,0.3)',
            hovertemplate='%{x}<br>Orders: %{y:,}<extra></extra>'
        ), secondary_y=True)
        fig3.update_layout(**PLOTLY_LAYOUT, height=280, hovermode='x unified')
        fig3.update_yaxes(title_text="GMV (Rp)", secondary_y=False, title_font=dict(color='#FF2D55'))
        fig3.update_yaxes(title_text="Orders", secondary_y=True, title_font=dict(color='#00F2EA'))
        st.plotly_chart(fig3, use_container_width=True)
    
    # Auto Insights (rule-based, not external AI)
    section_header("🧠 Auto-Generated Insights", "Auto Analysis")
    ins_cols = st.columns(2)
    
    top_creator = creator_agg.iloc[0] if len(creator_agg) > 0 else None
    top_product = product_agg.iloc[0] if len(product_agg) > 0 else None
    
    with ins_cols[0]:
        if top_creator is not None:
            insight_card(
                f"🏆 Top Creator: {top_creator['Creator name']}",
                f"Menghasilkan {format_rupiah(top_creator['GMV'], short=True)} GMV dari {int(top_creator['Videos'])} video dengan RPM rata-rata {format_rupiah(top_creator['RPM'], short=True)}. Score: {top_creator['Score']:.0f}/100",
                "success"
            )
        
        low_rpm = creator_agg[creator_agg["RPM"] < creator_agg["RPM"].median()]
        if len(low_rpm) > 0:
            insight_card(
                f"⚠️ {len(low_rpm)} Creator Butuh Perhatian",
                f"Creator dengan RPM di bawah median ({format_rupiah(creator_agg['RPM'].median(), short=True)}): {', '.join(low_rpm['Creator name'].head(3).tolist())}. Pertimbangkan review konten.",
                "warning"
            )
    
    with ins_cols[1]:
        if top_product is not None:
            insight_card(
                f"🚀 Produk Siap di-Scale: {top_product['Product name'][:40]}...",
                f"Scale Score {top_product['Scale Score']:.0f}/100 · GMV {format_rupiah(top_product['GMV'], short=True)} · RPM {format_rupiah(top_product['RPM'], short=True)} · {int(top_product['Creators'])} creators aktif",
                "info"
            )
        
        high_views_low_cvr = df[df["Video views"] > df["Video views"].quantile(0.7)]
        if "Conversion rate" in high_views_low_cvr.columns:
            high_views_low_cvr = high_views_low_cvr[high_views_low_cvr["Conversion rate"] < df["Conversion rate"].quantile(0.3)]
        insight_card(
            f"💡 Optimasi Peluang",
            f"{len(high_views_low_cvr)} video dengan views tinggi tapi konversi rendah. CTA & product placement perlu dioptimasi untuk meningkatkan GMV potensial.",
            "warning"
        )

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2: CREATOR INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════════════════

with tab2:
    section_header("Creator Performance Score", "Leaderboard · Weighted Scoring")
    
    st.markdown("""
    <div style="background:rgba(255,193,7,0.08); border:1px solid rgba(255,193,7,0.2); border-radius:10px; padding:12px 16px; margin-bottom:16px; font-size:0.8rem; color:#FFD740;">
        <b>💡 Scoring Formula:</b> GMV (40%) + RPM (25%) + Engagement Rate (20%) + Conversion Rate (15%)
    </div>
    """, unsafe_allow_html=True)
    
    # Creator leaderboard chart
    top_n = min(12, len(creator_agg))
    top_c = creator_agg.head(top_n).copy()
    
    colors = ['#FFD700' if i == 0 else '#C0C0C0' if i == 1 else '#CD7F32' if i == 2 else '#FF2D55' for i in range(top_n)]
    
    fig_score = go.Figure(go.Bar(
        x=top_c["Creator name"],
        y=top_c["Score"],
        marker=dict(color=colors, line=dict(width=0)),
        text=top_c["Score"].apply(lambda x: f"{x:.0f}"),
        textposition='outside',
        textfont=dict(color='#FFFFFF', size=11),
        hovertemplate='<b>%{x}</b><br>Score: %{y:.1f}/100<extra></extra>'
    ))
    fig_score.update_layout(**PLOTLY_LAYOUT, height=280, xaxis_tickangle=-25)
    st.plotly_chart(fig_score, use_container_width=True)
    
    # Creator detail table
    col_t, col_bubble = st.columns([2, 3])
    
    with col_t:
        section_header("Ranking Detail", f"Top {top_n}")
        display_cols = ["Creator name", "Score", "GMV", "RPM", "Engagement Rate", "Videos"]
        disp_df = top_c[display_cols].copy()
        disp_df["Rank"] = range(1, len(disp_df) + 1)
        disp_df["GMV"] = disp_df["GMV"].apply(lambda x: format_rupiah(x, short=True))
        disp_df["RPM"] = disp_df["RPM"].apply(lambda x: format_rupiah(x, short=True))
        disp_df["Engagement Rate"] = disp_df["Engagement Rate"].apply(lambda x: f"{x:.2f}%")
        disp_df["Score"] = disp_df["Score"].apply(lambda x: f"{x:.1f}")
        disp_df = disp_df[["Rank", "Creator name", "Score", "GMV", "RPM", "Engagement Rate", "Videos"]]
        st.dataframe(disp_df, use_container_width=True, hide_index=True, height=360)
    
    with col_bubble:
        section_header("Views vs GMV vs RPM", "Bubble Chart")
        fig_bubble = px.scatter(
            creator_agg.head(top_n),
            x="Views", y="GMV",
            size="RPM", color="Score",
            hover_name="Creator name",
            size_max=50,
            color_continuous_scale=[[0, "#3D0010"], [0.5, "#FF2D55"], [1, "#FFD740"]],
            custom_data=["Creator name", "RPM", "Score", "Engagement Rate"]
        )
        fig_bubble.update_traces(
            hovertemplate='<b>%{customdata[0]}</b><br>Views: %{x:,.0f}<br>GMV: Rp%{y:,.0f}<br>RPM: Rp%{customdata[1]:,.0f}<br>Score: %{customdata[2]:.1f}<extra></extra>'
        )
        fig_bubble.update_layout(**PLOTLY_LAYOUT, height=360, coloraxis_showscale=False)
        st.plotly_chart(fig_bubble, use_container_width=True)
    
    # Creator tier classification
    section_header("Creator Tier Classification", "Segmentasi Otomatis")
    
    creator_agg["Tier"] = pd.cut(
        creator_agg["Score"],
        bins=[0, 40, 60, 80, 100],
        labels=["🔴 Need Improvement", "🟡 Developing", "🟢 Performing", "⭐ Top Performer"]
    )
    tier_counts = creator_agg["Tier"].value_counts()
    
    t_cols = st.columns(4)
    tier_colors = {"⭐ Top Performer": "#FFD740", "🟢 Performing": "#00E676", "🟡 Developing": "#FFD740", "🔴 Need Improvement": "#FF5252"}
    for i, (tier, count) in enumerate(tier_counts.items()):
        with t_cols[i % 4]:
            color = tier_colors.get(str(tier), "#9B9BAD")
            avg_gmv = creator_agg[creator_agg["Tier"] == tier]["GMV"].mean()
            st.markdown(f"""
            <div style="background:#13131A; border:1px solid {color}33; border-left:3px solid {color}; border-radius:10px; padding:14px; text-align:center;">
                <div style="font-size:1.4rem; font-weight:800; color:{color};">{count}</div>
                <div style="font-size:0.7rem; color:#9B9BAD; margin-top:4px;">{tier}</div>
                <div style="font-size:0.75rem; color:{color}; margin-top:6px;">Avg GMV: {format_rupiah(avg_gmv, short=True)}</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Best post timing for creators
    if "Post hour" in df.columns:
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Best Posting Time by Creator", "Waktu Optimal")
        top3_creators = creator_agg.head(5)["Creator name"].tolist()
        creator_hour = df[df["Creator name"].isin(top3_creators)].groupby(
            ["Creator name", "Post hour"]
        )["Affiliate video GMV"].mean().reset_index()
        
        fig_time = px.density_heatmap(
            creator_hour,
            x="Post hour", y="Creator name", z="Affiliate video GMV",
            color_continuous_scale=[[0, "#0A0A0F"], [0.5, "#FF2D55"], [1, "#FFD740"]],
            nbinsx=24
        )
        fig_time.update_layout(**PLOTLY_LAYOUT, height=260, coloraxis_colorbar=dict(title="Avg GMV"))
        fig_time.update_xaxes(title="Jam Posting (WIB)", dtick=1)
        st.plotly_chart(fig_time, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3: PRODUCT SCALE INTELLIGENCE
# ═══════════════════════════════════════════════════════════════════════════════

with tab3:
    section_header("Product Scale Intelligence", "Rekomendasi Produk untuk di-Scale")
    
    st.markdown("""
    <div style="background:rgba(0,242,234,0.06); border:1px solid rgba(0,242,234,0.2); border-radius:10px; padding:12px 16px; margin-bottom:16px; font-size:0.8rem; color:#00F2EA;">
        <b>🚀 Scale Score Formula:</b> GMV Performance (45%) + RPM Efficiency (30%) + Conversion Rate (25%)
    </div>
    """, unsafe_allow_html=True)
    
    # Top products bar
    top_prod = product_agg.head(8)
    fig_prod = go.Figure()
    fig_prod.add_trace(go.Bar(
        name="Scale Score",
        x=top_prod["Scale Score"],
        y=top_prod["Product name"].apply(lambda x: x[:35] + "..." if len(x) > 35 else x),
        orientation='h',
        marker=dict(color=top_prod["Scale Score"], colorscale=[[0,"#1A3D1A"],[0.5,"#00A854"],[1,"#00E676"]], line=dict(width=0)),
        text=top_prod["Scale Score"].apply(lambda x: f"{x:.0f}"),
        textposition='outside',
        textfont=dict(color='#FFFFFF'),
        hovertemplate='<b>%{y}</b><br>Scale Score: %{x:.1f}/100<extra></extra>'
    ))
    fig_prod.update_layout(**PLOTLY_LAYOUT, height=320)
    fig_prod.update_yaxes(autorange="reversed")
    st.plotly_chart(fig_prod, use_container_width=True)
    
    # Product details
    section_header("Product Analysis", "Metrics & Quadrant")
    col_rec, col_matrix = st.columns([3, 2])
    
    with col_rec:
        st.markdown("**Product Performance Matrix** — Detail Metrics")
        p_disp = product_agg.head(10).copy()
        p_disp["Scale Score"] = p_disp["Scale Score"].apply(lambda x: f"🔥 {x:.0f}" if x >= 70 else f"✅ {x:.0f}" if x >= 50 else f"⚠️ {x:.0f}")
        p_disp["GMV"] = p_disp["GMV"].apply(lambda x: format_rupiah(x, short=True))
        p_disp["RPM"] = p_disp["RPM"].apply(lambda x: format_rupiah(x, short=True))
        p_disp["CVR"] = p_disp["CVR"].apply(lambda x: f"{x:.3f}%")
        p_disp["AOV"] = p_disp["AOV"].apply(lambda x: format_rupiah(x, short=True))
        p_disp["Product name"] = p_disp["Product name"].apply(lambda x: x[:38] + "..." if len(x) > 38 else x)
        
        cols_show = ["Product name", "Scale Score", "GMV", "RPM", "CVR", "AOV", "Creators"]
        st.dataframe(p_disp[cols_show], use_container_width=True, hide_index=True, height=350)
    
    with col_matrix:
        st.markdown("**GMV vs RPM** — Quadrant Analysis")
        gmv_med = product_agg["GMV"].median()
        rpm_med = product_agg["RPM"].median()
        
        fig_quad = go.Figure()
        
        # Quadrant backgrounds
        for (x0, x1, y0, y1, label, color) in [
            (rpm_med, product_agg["RPM"].max()*1.1, gmv_med, product_agg["GMV"].max()*1.1, "🏆 SCALE NOW", "rgba(0,230,118,0.05)"),
            (0, rpm_med, gmv_med, product_agg["GMV"].max()*1.1, "📈 Boost RPM", "rgba(255,214,0,0.05)"),
            (rpm_med, product_agg["RPM"].max()*1.1, 0, gmv_med, "💡 Drive Volume", "rgba(0,242,234,0.05)"),
            (0, rpm_med, 0, gmv_med, "⚠️ Review", "rgba(255,82,82,0.05)"),
        ]:
            fig_quad.add_shape(type="rect", x0=x0, x1=x1, y0=y0, y1=y1, fillcolor=color, line=dict(width=0))
            fig_quad.add_annotation(x=(x0+x1)/2, y=(y0+y1)/2, text=label, showarrow=False, font=dict(color='#9B9BAD', size=9))
        
        fig_quad.add_trace(go.Scatter(
            x=product_agg["RPM"], y=product_agg["GMV"],
            mode='markers+text',
            marker=dict(color='#FF2D55', size=12, line=dict(color='#FFFFFF', width=1.5)),
            text=product_agg["Product name"].apply(lambda x: x.split()[0]),
            textposition='top center',
            textfont=dict(size=9, color='#FFFFFF'),
            hovertemplate='<b>%{text}</b><br>RPM: Rp%{x:,.0f}<br>GMV: Rp%{y:,.0f}<extra></extra>'
        ))
        
        fig_quad.add_hline(y=gmv_med, line=dict(color='rgba(255,255,255,0.2)', dash='dash'))
        fig_quad.add_vline(x=rpm_med, line=dict(color='rgba(255,255,255,0.2)', dash='dash'))
        fig_quad.update_layout(**PLOTLY_LAYOUT, height=350, showlegend=False)
        st.plotly_chart(fig_quad, use_container_width=True)
    
    # Scale recommendations
    section_header("🚀 Rekomendasi Aksi Scale", "Strategic Actions")
    
    scale_now = product_agg[product_agg["Scale Score"] >= 70]
    optimize = product_agg[(product_agg["Scale Score"] >= 40) & (product_agg["Scale Score"] < 70)]
    review = product_agg[product_agg["Scale Score"] < 40]
    
    rec_cols = st.columns(3)
    with rec_cols[0]:
        st.markdown(f"""
        <div style="background:rgba(0,230,118,0.08); border:1px solid rgba(0,230,118,0.25); border-radius:12px; padding:16px;">
            <div style="color:#00E676; font-weight:700; font-size:0.85rem; margin-bottom:10px;">🏆 SCALE NOW ({len(scale_now)} produk)</div>
            <div style="font-size:0.75rem; color:#9B9BAD; margin-bottom:10px;">Tingkatkan budget creator & tambah creator baru untuk produk ini:</div>
            {"".join([f'<div style="color:#FFFFFF; font-size:0.8rem; margin:5px 0; padding:5px 8px; background:rgba(0,230,118,0.06); border-radius:6px;">✅ {r["Product name"][:35]}...<br><span style="color:#00E676; font-size:0.7rem;">Score {r["Scale Score"]:.0f} · {format_rupiah(r["GMV"], short=True)}</span></div>' for _, r in scale_now.iterrows()])}
        </div>
        """, unsafe_allow_html=True)
    
    with rec_cols[1]:
        st.markdown(f"""
        <div style="background:rgba(255,214,0,0.08); border:1px solid rgba(255,214,0,0.25); border-radius:12px; padding:16px;">
            <div style="color:#FFD740; font-weight:700; font-size:0.85rem; margin-bottom:10px;">⚡ OPTIMIZE ({len(optimize)} produk)</div>
            <div style="font-size:0.75rem; color:#9B9BAD; margin-bottom:10px;">Potensi besar, perlu optimasi konten & targeting:</div>
            {"".join([f'<div style="color:#FFFFFF; font-size:0.8rem; margin:5px 0; padding:5px 8px; background:rgba(255,214,0,0.06); border-radius:6px;">🔧 {r["Product name"][:35]}...<br><span style="color:#FFD740; font-size:0.7rem;">Score {r["Scale Score"]:.0f} · CVR {r["CVR"]:.3f}%</span></div>' for _, r in optimize.iterrows()])}
        </div>
        """, unsafe_allow_html=True)
    
    with rec_cols[2]:
        st.markdown(f"""
        <div style="background:rgba(255,82,82,0.08); border:1px solid rgba(255,82,82,0.25); border-radius:12px; padding:16px;">
            <div style="color:#FF5252; font-weight:700; font-size:0.85rem; margin-bottom:10px;">🔍 REVIEW ({len(review)} produk)</div>
            <div style="font-size:0.75rem; color:#9B9BAD; margin-bottom:10px;">Evaluasi brief, harga, atau ganti strategi konten:</div>
            {"".join([f'<div style="color:#FFFFFF; font-size:0.8rem; margin:5px 0; padding:5px 8px; background:rgba(255,82,82,0.06); border-radius:6px;">⚠️ {r["Product name"][:35]}...<br><span style="color:#FF5252; font-size:0.7rem;">Score {r["Scale Score"]:.0f} · RPM {format_rupiah(r["RPM"], short=True)}</span></div>' for _, r in review.iterrows()])}
        </div>
        """, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4: VIDEO ANALYTICS
# ═══════════════════════════════════════════════════════════════════════════════

with tab4:
    col_vl, col_vr = st.columns([2, 1])
    
    with col_vl:
        section_header("Top Videos by GMV", "Video Performance")
    with col_vr:
        sort_metric = st.selectbox("Sort by", ["Affiliate video GMV", "Video product RPM", "Video views", "Engagement rate", "Conversion rate"], label_visibility="collapsed")
    
    top_videos = df.nlargest(20, sort_metric)[
        ["Creator name", "Video name", "Post time", "Affiliate video GMV", "Video views", "Video likes", "Video product RPM", "Video orders", "Items sold", "Conversion rate", "Engagement rate"]
    ].copy() if sort_metric in df.columns else df.head(20)
    
    # Video cards
    for idx, (_, row) in enumerate(top_videos.head(8).iterrows()):
        gmv_val = row.get("Affiliate video GMV", 0)
        views_val = row.get("Video views", 0)
        rpm_val = row.get("Video product RPM", 0)
        orders_val = row.get("Video orders", 0)
        er_val = row.get("Engagement rate", 0)
        creator = row.get("Creator name", "Unknown")
        vname = str(row.get("Video name", ""))[:60]
        post_dt = row.get("Post time", "")
        post_str = post_dt.strftime("%d %b %Y %H:%M") if hasattr(post_dt, 'strftime') else str(post_dt)[:16]
        
        rank_color = "#FFD700" if idx == 0 else "#C0C0C0" if idx == 1 else "#CD7F32" if idx == 2 else "#FF2D55"
        
        st.markdown(f"""
        <div style="background:#13131A; border:1px solid rgba(255,255,255,0.07); border-radius:12px; padding:14px 18px; margin-bottom:8px; display:flex; justify-content:space-between; align-items:center;">
            <div style="display:flex; align-items:center; gap:14px; flex:1;">
                <div style="font-family:'Space Mono',monospace; font-size:1rem; font-weight:700; color:{rank_color}; min-width:30px;">#{idx+1}</div>
                <div style="flex:1;">
                    <div style="font-size:0.85rem; color:#FFFFFF; font-weight:600; margin-bottom:2px;">{vname}</div>
                    <div style="font-size:0.72rem; color:#9B9BAD;">@{creator} · {post_str}</div>
                </div>
            </div>
            <div style="display:flex; gap:20px; text-align:right;">
                <div>
                    <div style="font-family:'Space Mono',monospace; font-size:0.9rem; color:#FF2D55; font-weight:700;">{format_rupiah(gmv_val, short=True)}</div>
                    <div style="font-size:0.65rem; color:#9B9BAD; text-transform:uppercase;">GMV</div>
                </div>
                <div>
                    <div style="font-family:'Space Mono',monospace; font-size:0.9rem; color:#00F2EA; font-weight:700;">{format_number(views_val, short=True)}</div>
                    <div style="font-size:0.65rem; color:#9B9BAD; text-transform:uppercase;">Views</div>
                </div>
                <div>
                    <div style="font-family:'Space Mono',monospace; font-size:0.9rem; color:#FFC107; font-weight:700;">{format_rupiah(rpm_val, short=True)}</div>
                    <div style="font-size:0.65rem; color:#9B9BAD; text-transform:uppercase;">RPM</div>
                </div>
                <div>
                    <div style="font-family:'Space Mono',monospace; font-size:0.9rem; color:#00E676; font-weight:700;">{int(orders_val)}</div>
                    <div style="font-size:0.65rem; color:#9B9BAD; text-transform:uppercase;">Orders</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # RPM distribution and engagement
    section_header("RPM & Engagement Analysis", "Advanced Metrics")
    col_rpm, col_er = st.columns(2)
    
    with col_rpm:
        st.markdown("**Distribusi RPM** — Revenue Per 1K Views")
        fig_rpm = px.histogram(
            df[df["Video product RPM"] > 0],
            x="Video product RPM",
            nbins=40,
            color_discrete_sequence=['#FF2D55'],
        )
        fig_rpm.update_traces(marker_line=dict(width=0), opacity=0.8)
        fig_rpm.update_layout(**PLOTLY_LAYOUT, height=240, showlegend=False)
        fig_rpm.add_vline(x=df["Video product RPM"].median(), line=dict(color='#FFD740', dash='dash'),
                          annotation_text=f"Median: {format_rupiah(df['Video product RPM'].median(), short=True)}", 
                          annotation_font=dict(color='#FFD740', size=10))
        st.plotly_chart(fig_rpm, use_container_width=True)
    
    with col_er:
        st.markdown("**Engagement vs Conversion** — Scatter by Creator")
        fig_er = px.scatter(
            df.dropna(subset=["Engagement rate", "Conversion rate"]).sample(min(200, len(df))),
            x="Engagement rate", y="Conversion rate",
            color="Creator name",
            size="Affiliate video GMV",
            size_max=25,
            color_discrete_sequence=COLOR_SEQ,
            hover_data={"Video name": True, "Affiliate video GMV": True}
        )
        fig_er.update_layout(**PLOTLY_LAYOUT, height=240, showlegend=False)
        st.plotly_chart(fig_er, use_container_width=True)
    
    # Posting time heatmap
    section_header("Heatmap: Jam × Hari vs Avg GMV", "Optimal Posting Schedule")
    if "Post hour" in df.columns and "Post day" in df.columns:
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        heatmap_df = df.groupby(["Post day", "Post hour"])["Affiliate video GMV"].mean().reset_index()
        heatmap_pivot = heatmap_df.pivot_table(index="Post day", columns="Post hour", values="Affiliate video GMV", aggfunc="mean")
        heatmap_pivot = heatmap_pivot.reindex([d for d in day_order if d in heatmap_pivot.index])
        
        fig_heat = go.Figure(go.Heatmap(
            z=heatmap_pivot.values,
            x=[f"{int(h):02d}:00" for h in heatmap_pivot.columns],
            y=heatmap_pivot.index.tolist(),
            colorscale=[[0, "#0A0A0F"], [0.3, "#3D0010"], [0.7, "#FF2D55"], [1, "#FFD740"]],
            hovertemplate='%{y} · %{x}<br>Avg GMV: Rp%{z:,.0f}<extra></extra>',
            showscale=True,
            colorbar=dict(title="Avg GMV", tickfont=dict(color='#9B9BAD'), title_font=dict(color='#9B9BAD'))
        ))
        fig_heat.update_layout(**PLOTLY_LAYOUT, height=260)
        st.plotly_chart(fig_heat, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5: CAMPAIGN MONITOR
# ═══════════════════════════════════════════════════════════════════════════════

with tab5:
    section_header("Campaign Performance Overview", "Monitoring (After Upload)")
    
    # Campaign aggregates
    if "Campaign name" in df.columns:
        camp_agg = df.groupby("Campaign name").agg(
            GMV=("Affiliate video GMV", "sum"),
            Orders=("Video orders", "sum"),
            Views=("Video views", "sum"),
            Creators=("Creator name", "nunique"),
            Videos=("Video ID", "nunique"),
            Commission=("Actual affiliate partner commission", "sum"),
            RPM=("Video product RPM", "mean"),
            Items=("Items sold", "sum"),
        ).reset_index()
        camp_agg["CVR"] = (camp_agg["Orders"] / camp_agg["Views"].replace(0, np.nan) * 100).round(3)
        camp_agg["ROI"] = camp_agg["GMV"] / camp_agg["Commission"].replace(0, np.nan)

        # Use weighted RPM for aggregation (aligns with RPM definition: GMV per 1K views)
        camp_agg["RPM"] = (
            camp_agg["GMV"] / camp_agg["Views"].replace(0, np.nan) * 1000
        ).replace([np.inf, -np.inf], np.nan).fillna(0)

        # Campaign scale score (simple MVP scoring)
        g_max = camp_agg["GMV"].max() or 1
        r_max = camp_agg["RPM"].max() or 1
        c_max = camp_agg["CVR"].max() or 1
        camp_agg["Scale Score"] = (
            0.50 * (camp_agg["GMV"] / g_max) +
            0.30 * (camp_agg["RPM"] / r_max) +
            0.20 * (camp_agg["CVR"] / c_max)
        ) * 100
        camp_agg["Scale Score"] = camp_agg["Scale Score"].round(1)
        camp_agg = camp_agg.sort_values("GMV", ascending=False)

        # Quick scale recommendations
        section_header("🚀 Campaign Scale Recommendations", "Decision Support")
        top_scale = camp_agg.sort_values("Scale Score", ascending=False).head(3)
        for _, camp in top_scale.iterrows():
            tier = "🏆 SCALE NOW" if camp["Scale Score"] >= 70 else "⚡ OPTIMIZE" if camp["Scale Score"] >= 50 else "⚠️ REVIEW"
            insight_card(
                f"{tier}: {camp['Campaign name']}",
                f"Scale Score {camp['Scale Score']:.0f}/100 · GMV {format_rupiah(camp['GMV'], short=True)} · RPM {format_rupiah(camp['RPM'], short=True)} · CVR {camp['CVR']:.3f}% · {int(camp['Creators'])} creators",
                "success" if camp["Scale Score"] >= 70 else "info" if camp["Scale Score"] >= 50 else "warning",
            )
        
        # Campaign cards
        for i, (_, camp) in enumerate(camp_agg.iterrows()):
            gmv_share = camp["GMV"] / camp_agg["GMV"].sum() * 100
            progress_color = "#00E676" if gmv_share > 25 else "#FFD740" if gmv_share > 10 else "#FF5252"
            
            st.markdown(f"""
            <div style="background:#13131A; border:1px solid rgba(255,255,255,0.07); border-radius:14px; padding:18px 22px; margin-bottom:12px;">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:12px;">
                    <div>
                        <div style="font-size:0.95rem; font-weight:700; color:#FFFFFF;">{camp['Campaign name']}</div>
                        <div style="font-size:0.72rem; color:#9B9BAD; margin-top:3px;">{int(camp['Creators'])} creators · {int(camp['Videos'])} videos · GMV Share: {gmv_share:.1f}%</div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-family:'Space Mono',monospace; font-size:1.2rem; font-weight:700; color:#FF2D55;">{format_rupiah(camp['GMV'], short=True)}</div>
                        <div style="font-size:0.65rem; color:#9B9BAD; text-transform:uppercase;">Total GMV</div>
                    </div>
                </div>
                <div style="background:rgba(255,255,255,0.05); border-radius:4px; height:6px; margin-bottom:12px; overflow:hidden;">
                    <div style="background:{progress_color}; height:100%; width:{gmv_share:.1f}%; border-radius:4px; transition:width 0.5s;"></div>
                </div>
                <div style="display:flex; gap:24px;">
                    <div>
                        <div style="font-size:0.75rem; color:#9B9BAD;">Views</div>
                        <div style="font-size:0.85rem; color:#FFFFFF; font-weight:600;">{format_number(camp['Views'], short=True)}</div>
                    </div>
                    <div>
                        <div style="font-size:0.75rem; color:#9B9BAD;">Orders</div>
                        <div style="font-size:0.85rem; color:#FFFFFF; font-weight:600;">{format_number(camp['Orders'], short=True)}</div>
                    </div>
                    <div>
                        <div style="font-size:0.75rem; color:#9B9BAD;">RPM</div>
                        <div style="font-size:0.85rem; color:#00F2EA; font-weight:600;">{format_rupiah(camp['RPM'], short=True)}</div>
                    </div>
                    <div>
                        <div style="font-size:0.75rem; color:#9B9BAD;">CVR</div>
                        <div style="font-size:0.85rem; color:#FFC107; font-weight:600;">{camp['CVR']:.3f}%</div>
                    </div>
                    <div>
                        <div style="font-size:0.75rem; color:#9B9BAD;">Commission</div>
                        <div style="font-size:0.85rem; color:#7C4DFF; font-weight:600;">{format_rupiah(camp['Commission'], short=True)}</div>
                    </div>
                    <div>
                        <div style="font-size:0.75rem; color:#9B9BAD;">GMV/Commission</div>
                        <div style="font-size:0.85rem; color:#00E676; font-weight:600;">{camp['ROI']:.1f}x</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Campaign comparison charts
        col_c1, col_c2 = st.columns(2)
        
        with col_c1:
            section_header("Campaign GMV Comparison", "Bar Chart")
            fig_camp = px.bar(
                camp_agg,
                x="Campaign name",
                y="GMV",
                color="CVR",
                color_continuous_scale=[[0, "#1A0A1A"], [0.5, "#FF2D55"], [1, "#FFD740"]],
                text=camp_agg["GMV"].apply(lambda x: format_rupiah(x, short=True))
            )
            fig_camp.update_traces(textposition='outside', textfont=dict(color='#FFFFFF', size=10))
            fig_camp.update_layout(**PLOTLY_LAYOUT, height=300, xaxis_tickangle=-20, coloraxis_showscale=False)
            st.plotly_chart(fig_camp, use_container_width=True)
        
        with col_c2:
            section_header("Creator Distribution per Campaign", "Treemap")
            camp_creator = df.groupby(["Campaign name", "Creator name"])["Affiliate video GMV"].sum().reset_index()
            fig_tree = px.treemap(
                camp_creator,
                path=["Campaign name", "Creator name"],
                values="Affiliate video GMV",
                color="Affiliate video GMV",
                color_continuous_scale=[[0, "#1A0010"], [0.5, "#FF2D55"], [1, "#FFD740"]],
            )
            fig_tree.update_layout(**PLOTLY_LAYOUT, height=300, coloraxis_showscale=False)
            fig_tree.update_traces(textfont=dict(color='#FFFFFF'), hovertemplate='<b>%{label}</b><br>GMV: Rp%{value:,.0f}<extra></extra>')
            st.plotly_chart(fig_tree, use_container_width=True)
    
    # Download section
    st.markdown("<br>", unsafe_allow_html=True)
    section_header("📥 Export Data", "Download Reports")
    
    dl_cols = st.columns(3)
    with dl_cols[0]:
        csv_data = creator_agg.to_csv(index=False).encode('utf-8')
        st.download_button(
            "⬇️ Download Creator Report",
            csv_data,
            "creator_performance_report.csv",
            "text/csv",
            use_container_width=True
        )
    with dl_cols[1]:
        csv_prod = product_agg.to_csv(index=False).encode('utf-8')
        st.download_button(
            "⬇️ Download Product Report",
            csv_prod,
            "product_scale_report.csv",
            "text/csv",
            use_container_width=True
        )
    with dl_cols[2]:
        csv_full = df.to_csv(index=False).encode('utf-8')
        st.download_button(
            "⬇️ Download Full Dataset",
            csv_full,
            "full_campaign_data.csv",
            "text/csv",
            use_container_width=True
        )
    
    # Footer
    st.markdown("""
    <br>
    <div style="text-align:center; padding:20px 0; border-top:1px solid rgba(255,255,255,0.05);">
        <div style="font-size:0.7rem; color:#9B9BAD;">
            <span style="color:#FF2D55; font-weight:700;">SAVVY TAP</span> Analytics Dashboard · 
            Built for Savvy Digital TikTok Affiliate Partner Business · 
            <span style="font-family:'Space Mono',monospace;">v1.0.0</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
