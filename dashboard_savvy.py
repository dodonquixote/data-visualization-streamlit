import re
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="TikTok Affiliate Performance Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.3rem;
            padding-bottom: 2rem;
        }
        .hero {
            padding: 1.25rem 1.4rem;
            border-radius: 18px;
            background: linear-gradient(135deg, rgba(59,130,246,0.10), rgba(16,185,129,0.08));
            border: 1px solid rgba(148,163,184,0.25);
            margin-bottom: 1rem;
        }
        .hero h1 {
            margin: 0;
            font-size: 2rem;
        }
        .hero p {
            margin: 0.35rem 0 0 0;
            color: #475569;
            font-size: 0.98rem;
        }
        section[data-testid="stSidebar"] {
            border-right: 1px solid rgba(148,163,184,0.25);
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>TikTok Affiliate Performance Dashboard</h1>
        <p>MVP untuk memantau performa creator, campaign, dan produk dari data TikTok Affiliate secara cepat dan terstruktur.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

EXPECTED_COLUMNS = [
    "Date",
    "Comparison date",
    "Campaign ID",
    "Campaign name",
    "Campaign duration",
    "Creator name",
    "Video ID",
    "Video name",
    "Post time",
    "Product ID",
    "Product name",
    "Shop ID",
    "Shop name",
    "Level 1 category",
    "Level 2 category",
    "Affiliate video GMV",
    "Video orders",
    "Estimated affiliate partner commission",
    "Actual affiliate partner commission",
    "Duration",
    "Video views",
    "Video likes",
    "Video product RPM",
    "Items sold",
]


def parse_rupiah(value):
    if pd.isna(value):
        return np.nan
    if isinstance(value, (int, float, np.integer, np.floating)):
        return float(value)
    text = str(value).strip()
    if not text or text in {"-", "--"}:
        return np.nan
    text = text.replace("Rp", "").replace("rp", "").replace(" ", "")
    text = text.replace(".", "")
    text = text.replace(",", ".")
    text = re.sub(r"[^0-9\.-]", "", text)
    if text in {"", "-", ".", "-."}:
        return np.nan
    try:
        return float(text)
    except ValueError:
        return np.nan


def parse_duration_to_seconds(value):
    if pd.isna(value):
        return np.nan
    text = str(value).strip().lower()
    if not text:
        return np.nan

    total = 0
    matched = False
    for number, unit in re.findall(
        r"(\d+(?:\.\d+)?)\s*(h|hr|hrs|hour|hours|m|min|mins|minute|minutes|s|sec|secs|second|seconds)",
        text,
    ):
        matched = True
        number = float(number)
        if unit.startswith("h"):
            total += number * 3600
        elif unit.startswith("m"):
            total += number * 60
        else:
            total += number

    if matched:
        return total

    try:
        return float(re.sub(r"[^0-9.]", "", text))
    except ValueError:
        return np.nan


def parse_period_start(value):
    if pd.isna(value):
        return pd.NaT
    text = str(value).strip()
    if not text:
        return pd.NaT
    first_date = re.search(r"(\d{4}-\d{2}-\d{2})", text)
    if first_date:
        return pd.to_datetime(first_date.group(1), errors="coerce")
    return pd.NaT


def format_rupiah_id(value) -> str:
    if pd.isna(value):
        return "-"
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return "-"
    return f"Rp{numeric:,.0f}".replace(",", ".")


def minmax_normalize(series: pd.Series) -> pd.Series:
    numeric = pd.to_numeric(series, errors="coerce")
    min_value = numeric.min(skipna=True)
    max_value = numeric.max(skipna=True)
    if pd.isna(min_value) or pd.isna(max_value) or min_value == max_value:
        return pd.Series(np.nan, index=series.index)
    return (numeric - min_value) / (max_value - min_value)


def safe_sum(series: pd.Series) -> float:
    value = pd.to_numeric(series, errors="coerce").sum(skipna=True)
    return 0 if pd.isna(value) else float(value)


def safe_mean(series: pd.Series) -> float:
    value = pd.to_numeric(series, errors="coerce").mean(skipna=True)
    return 0 if pd.isna(value) else float(value)


def build_scale_recommendations(data: pd.DataFrame, group_col: str, top_n: int = 10) -> pd.DataFrame:
    if data.empty or group_col not in data.columns:
        return pd.DataFrame()

    grouped = (
        data.groupby(group_col, dropna=True)
        .agg(
            {
                "Affiliate video GMV": "sum",
                "Video orders": "sum",
                "Video views": "sum",
                "Video likes": "sum",
                "Actual affiliate partner commission": "sum",
            }
        )
        .reset_index()
    )

    grouped["Engagement rate"] = grouped["Video likes"] / grouped["Video views"].replace({0: np.nan})
    grouped["Order rate"] = grouped["Video orders"] / grouped["Video views"].replace({0: np.nan})
    grouped["Commission rate"] = grouped["Actual affiliate partner commission"] / grouped["Affiliate video GMV"].replace({0: np.nan})
    grouped["Weighted RPM"] = (grouped["Affiliate video GMV"] / grouped["Video views"].replace({0: np.nan})) * 1000

    gmv_norm = minmax_normalize(grouped["Affiliate video GMV"]).fillna(0)
    order_rate_norm = minmax_normalize(grouped["Order rate"]).fillna(0)
    rpm_norm = minmax_normalize(grouped["Weighted RPM"]).fillna(0)
    commission_rate_norm = minmax_normalize(grouped["Commission rate"]).fillna(0)

    grouped["Scale score"] = 0.45 * gmv_norm + 0.25 * order_rate_norm + 0.15 * rpm_norm + 0.15 * commission_rate_norm

    gmv_q75 = grouped["Affiliate video GMV"].quantile(0.75) if len(grouped) >= 4 else grouped["Affiliate video GMV"].median()
    order_q75 = grouped["Order rate"].quantile(0.75) if len(grouped) >= 4 else grouped["Order rate"].median()
    rpm_q75 = grouped["Weighted RPM"].quantile(0.75) if len(grouped) >= 4 else grouped["Weighted RPM"].median()

    reasons = []
    for _, row in grouped.iterrows():
        reason_bits = []
        if row.get("Affiliate video GMV", 0) >= gmv_q75:
            reason_bits.append("High GMV")
        if row.get("Order rate", 0) >= order_q75:
            reason_bits.append("High conversion")
        if row.get("Weighted RPM", 0) >= rpm_q75:
            reason_bits.append("Good RPM")
        reasons.append(" • ".join(reason_bits) if reason_bits else "Potential scale candidate")
    grouped["Reason"] = reasons

    grouped = grouped.sort_values("Scale score", ascending=False)
    keep_cols = [
        group_col,
        "Scale score",
        "Affiliate video GMV",
        "Video views",
        "Video orders",
        "Order rate",
        "Weighted RPM",
        "Commission rate",
        "Reason",
    ]
    return grouped[keep_cols].head(top_n)


def build_alerts(data: pd.DataFrame) -> pd.DataFrame:
    if data.empty:
        return pd.DataFrame()

    alerts = []

    def add_alert_rows(agg: pd.DataFrame, entity_col: str, entity_type: str):
        if agg.empty or len(agg) < 5:
            return

        agg = agg.copy()
        agg["Order rate"] = agg["Video orders"] / agg["Video views"].replace({0: np.nan})
        agg["Engagement rate"] = agg["Video likes"] / agg["Video views"].replace({0: np.nan})
        agg["Commission rate"] = agg["Actual affiliate partner commission"] / agg["Affiliate video GMV"].replace({0: np.nan})

        views_q80 = agg["Video views"].quantile(0.80)
        order_q20 = agg["Order rate"].quantile(0.20)
        commission_q20 = agg["Commission rate"].quantile(0.20)

        high_views_low_orders = agg[(agg["Video views"] >= views_q80) & (agg["Order rate"] <= order_q20)]
        for _, row in high_views_low_orders.head(5).iterrows():
            alerts.append(
                {
                    "Alert": "High views, low orders",
                    "Entity type": entity_type,
                    "Entity": row.get(entity_col, "-"),
                    "Views": row.get("Video views", np.nan),
                    "Orders": row.get("Video orders", np.nan),
                    "Order rate": row.get("Order rate", np.nan),
                    "GMV": row.get("Affiliate video GMV", np.nan),
                    "Suggested action": "Review CTA/product fit; test new hook or product selection",
                }
            )

        low_commission = agg[agg["Commission rate"].notna() & (agg["Commission rate"] <= commission_q20)]
        for _, row in low_commission.sort_values("Affiliate video GMV", ascending=False).head(5).iterrows():
            alerts.append(
                {
                    "Alert": "Low commission rate",
                    "Entity type": entity_type,
                    "Entity": row.get(entity_col, "-"),
                    "Views": row.get("Video views", np.nan),
                    "Orders": row.get("Video orders", np.nan),
                    "Order rate": row.get("Order rate", np.nan),
                    "GMV": row.get("Affiliate video GMV", np.nan),
                    "Suggested action": "Check campaign terms; prioritize higher-margin products",
                }
            )

    creator_agg = (
        data.groupby("Creator name", dropna=True)
        .agg(
            {
                "Affiliate video GMV": "sum",
                "Video orders": "sum",
                "Video views": "sum",
                "Video likes": "sum",
                "Actual affiliate partner commission": "sum",
            }
        )
        .reset_index()
        if "Creator name" in data.columns
        else pd.DataFrame()
    )
    product_agg = (
        data.groupby("Product name", dropna=True)
        .agg(
            {
                "Affiliate video GMV": "sum",
                "Video orders": "sum",
                "Video views": "sum",
                "Video likes": "sum",
                "Actual affiliate partner commission": "sum",
            }
        )
        .reset_index()
        if "Product name" in data.columns
        else pd.DataFrame()
    )

    add_alert_rows(creator_agg, "Creator name", "Creator")
    add_alert_rows(product_agg, "Product name", "Product")

    if not alerts:
        return pd.DataFrame()
    return pd.DataFrame(alerts)


def load_csv(file) -> pd.DataFrame:
    return pd.read_csv(file)


file = st.sidebar.file_uploader("Upload CSV performance TikTok Affiliate", type=["csv"])

if st.sidebar.button("🔄 Refresh data", use_container_width=True):
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()

st.sidebar.caption(f"Loaded at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if file is None:
    st.sidebar.info("Belum ada file di-upload. Dashboard masih kosong.")
    df = pd.DataFrame(columns=EXPECTED_COLUMNS)
else:
    df = load_csv(file).copy()

# Clean column names

df.columns = [c.strip() for c in df.columns]

# Ensure all expected columns exist
for col in EXPECTED_COLUMNS:
    if col not in df.columns:
        df[col] = np.nan

# Normalize numeric fields
for col in [
    "Affiliate video GMV",
    "Estimated affiliate partner commission",
    "Actual affiliate partner commission",
    "Video product RPM",
]:
    df[col] = df[col].apply(parse_rupiah)

for col in ["Video orders", "Video views", "Video likes", "Items sold"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Parse duration
if "Duration" in df.columns:
    df["Duration (sec)"] = df["Duration"].apply(parse_duration_to_seconds)
else:
    df["Duration (sec)"] = np.nan

# Parse dates more safely
if "Date" in df.columns:
    df["Date parsed"] = df["Date"].apply(parse_period_start)
else:
    df["Date parsed"] = pd.NaT

if "Campaign duration" in df.columns:
    df["Campaign start parsed"] = df["Campaign duration"].apply(parse_period_start)
else:
    df["Campaign start parsed"] = pd.NaT

df["Date parsed"] = df["Date parsed"].fillna(df["Campaign start parsed"])

if "Comparison date" in df.columns:
    df["Comparison date parsed"] = pd.to_datetime(df["Comparison date"], errors="coerce")
else:
    df["Comparison date parsed"] = pd.NaT

if "Post time" in df.columns:
    df["Post time parsed"] = pd.to_datetime(df["Post time"], errors="coerce")
else:
    df["Post time parsed"] = pd.NaT

# Remove summary row if present
if "Campaign ID" in df.columns:
    df = df[df["Campaign ID"].astype(str).str.lower().ne("-")].copy()

# Derived metrics
safe_views = df["Video views"].replace({0: np.nan})
df["Engagement rate"] = df["Video likes"] / safe_views
df["Order rate"] = df["Video orders"] / safe_views
df["GMV per order"] = df["Affiliate video GMV"] / df["Video orders"].replace({0: np.nan})
df["Commission rate"] = df["Actual affiliate partner commission"] / df["Affiliate video GMV"].replace({0: np.nan})

# Sidebar filters
st.sidebar.header("Filters")

# Reset filters button
if "selected_campaign" not in st.session_state:
    st.session_state.selected_campaign = "All"
if "selected_creator" not in st.session_state:
    st.session_state.selected_creator = "All"
if "selected_category" not in st.session_state:
    st.session_state.selected_category = "All"
if "selected_date_range" not in st.session_state:
    st.session_state.selected_date_range = None
if "selected_date_basis" not in st.session_state:
    st.session_state.selected_date_basis = "Operational date (Date/Campaign)"


def reset_filters():
    st.session_state.selected_campaign = "All"
    st.session_state.selected_creator = "All"
    st.session_state.selected_category = "All"
    st.session_state.selected_date_range = None
    st.session_state.selected_date_basis = "Operational date (Date/Campaign)"


st.sidebar.button("↩ Reset Filters", use_container_width=True, on_click=reset_filters)
st.sidebar.divider()

selected_date_basis = st.sidebar.selectbox(
    "Date basis",
    ["Operational date (Date/Campaign)", "Settlement date (Comparison date)"],
    key="selected_date_basis",
)

# Dependent filter chain
base_df = df.copy()

campaign_options = ["All"] + sorted(base_df["Campaign name"].dropna().astype(str).unique().tolist())
if st.session_state.selected_campaign not in campaign_options:
    st.session_state.selected_campaign = "All"
selected_campaign = st.sidebar.selectbox(
    "Campaign",
    campaign_options,
    key="selected_campaign",
)

if selected_campaign != "All":
    base_df = base_df[base_df["Campaign name"] == selected_campaign]

creator_options = ["All"] + sorted(base_df["Creator name"].dropna().astype(str).unique().tolist())
if st.session_state.selected_creator not in creator_options:
    st.session_state.selected_creator = "All"
selected_creator = st.sidebar.selectbox(
    "Creator",
    creator_options,
    key="selected_creator",
)

if selected_creator != "All":
    base_df = base_df[base_df["Creator name"] == selected_creator]

category_options = ["All"] + sorted(base_df["Level 1 category"].dropna().astype(str).unique().tolist())
if st.session_state.selected_category not in category_options:
    st.session_state.selected_category = "All"
selected_category = st.sidebar.selectbox(
    "Category",
    category_options,
    key="selected_category",
)

# Main filtered dataframe
filtered = df.copy()
if selected_campaign != "All":
    filtered = filtered[filtered["Campaign name"] == selected_campaign]
if selected_creator != "All":
    filtered = filtered[filtered["Creator name"] == selected_creator]
if selected_category != "All":
    filtered = filtered[filtered["Level 1 category"] == selected_category]

date_col = "Date parsed" if selected_date_basis == "Operational date (Date/Campaign)" else "Comparison date parsed"

# Date filter, constrained to current filtered subset
if filtered[date_col].notna().any():
    min_date = filtered[date_col].min().date()
    max_date = filtered[date_col].max().date()
    if (
        st.session_state.selected_date_range is None
        or len(st.session_state.selected_date_range) != 2
        or st.session_state.selected_date_range[0] < min_date
        or st.session_state.selected_date_range[1] > max_date
    ):
        st.session_state.selected_date_range = (min_date, max_date)

    selected_date_range = st.sidebar.date_input(
        "Date range",
        key="selected_date_range",
        min_value=min_date,
        max_value=max_date,
    )

    if isinstance(selected_date_range, tuple) and len(selected_date_range) == 2:
        start_date, end_date = selected_date_range
        filtered = filtered[
            (filtered[date_col].dt.date >= start_date)
            & (filtered[date_col].dt.date <= end_date)
        ]
else:
    st.sidebar.info("Tidak ada data tanggal yang valid untuk difilter.")

# Header / top summary
st.subheader("Executive Summary")

kpi1, kpi2, kpi3, kpi4, kpi5, kpi6 = st.columns(6)

kpi1.metric("Total GMV", format_rupiah_id(safe_sum(filtered["Affiliate video GMV"])))
kpi2.metric("Orders", f"{int(safe_sum(filtered['Video orders'])):,}".replace(",", "."))
kpi3.metric("Views", f"{int(safe_sum(filtered['Video views'])):,}".replace(",", "."))
kpi4.metric("Likes", f"{int(safe_sum(filtered['Video likes'])):,}".replace(",", "."))
kpi5.metric("Items Sold", f"{int(safe_sum(filtered['Items sold'])):,}".replace(",", "."))
estimated_commission = safe_sum(filtered["Estimated affiliate partner commission"])
actual_commission = safe_sum(filtered["Actual affiliate partner commission"])
kpi6.metric(
    "Actual Commission",
    format_rupiah_id(actual_commission),
    delta=f"Est: {format_rupiah_id(estimated_commission)}",
)

st.divider()

# Insight strip
st.subheader("Key Statistics")

avg_conversion = (filtered["Video orders"].sum() / filtered["Video views"].sum()) if filtered["Video views"].sum() > 0 else 0

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Avg Views / Video", f"{int(safe_mean(filtered['Video views'])):,}".replace(",", "."))

with col2:
    st.metric("Avg Orders / Video", f"{int(safe_mean(filtered['Video orders'])):,}".replace(",", "."))

with col3:
    st.metric("Avg GMV / Video", format_rupiah_id(safe_mean(filtered["Affiliate video GMV"])))

# Conversion dipisah sendiri biar lebih menonjol
st.markdown("### Conversion Insight")
st.metric("Conversion Rate", f"{avg_conversion:.2%}")

st.divider()

# Insight strip
insight_col_1, insight_col_2, insight_col_3 = st.columns(3)
insights = []

if not filtered.empty:
    top_creator = (
        filtered.groupby("Creator name", dropna=True)["Affiliate video GMV"]
        .sum()
        .sort_values(ascending=False)
        .head(1)
    )
    if not top_creator.empty:
        insights.append(f"Top creator: **{top_creator.index[0]}**")

    top_product = (
        filtered.groupby("Product name", dropna=True)["Affiliate video GMV"]
        .sum()
        .sort_values(ascending=False)
        .head(1)
    )
    if not top_product.empty:
        insights.append(f"Top product: **{top_product.index[0]}**")

    low_conversion = filtered.dropna(subset=["Video views", "Video orders"]).copy()
    low_conversion = low_conversion[low_conversion["Video views"] > 0]
    if not low_conversion.empty:
        low_conversion = low_conversion.sort_values("Order rate", ascending=True).head(1)
        row = low_conversion.iloc[0]
        insights.append(f"Low conversion signal: **{row.get('Creator name', '-')}**")

with insight_col_1:
    st.info(insights[0] if len(insights) > 0 else "-")
with insight_col_2:
    st.info(insights[1] if len(insights) > 1 else "-")
with insight_col_3:
    st.info(insights[2] if len(insights) > 2 else "-")

st.divider()

# Tabs for cleaner layout
summary_tab, creator_tab, product_tab, breakdown_tab, data_tab = st.tabs(
    ["Overview", "Creator", "Product", "Breakdown", "Data"]
)

with summary_tab:
    left, right = st.columns([1.2, 0.8])

    with left:
        st.markdown("#### Performance Trend")
        trend_basis = filtered.copy()
        if trend_basis["Post time parsed"].notna().any():
            trend_basis["time_bucket"] = trend_basis["Post time parsed"].dt.to_period("D").dt.to_timestamp()
        elif trend_basis[date_col].notna().any():
            trend_basis["time_bucket"] = trend_basis[date_col].dt.to_period("D").dt.to_timestamp()
        else:
            trend_basis["time_bucket"] = pd.Timestamp("2026-03-01")

        trend = (
            trend_basis.groupby("time_bucket", dropna=False)
            .agg({"Affiliate video GMV": "sum", "Video views": "sum", "Video orders": "sum"})
            .reset_index()
            .sort_values("time_bucket")
        )

        if not filtered.empty and not trend.empty:
            fig_gmv = px.line(
                trend,
                x="time_bucket",
                y="Affiliate video GMV",
                markers=True,
                title="GMV Over Time",
            )
            fig_gmv.update_layout(height=300, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_gmv, use_container_width=True)

            fig_views = px.line(
                trend,
                x="time_bucket",
                y="Video views",
                markers=True,
                title="Views Over Time",
            )
            fig_views.update_layout(height=300, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_views, use_container_width=True)

            fig_orders = px.line(
                trend,
                x="time_bucket",
                y="Video orders",
                markers=True,
                title="Orders Over Time",
            )
            fig_orders.update_layout(height=300, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_orders, use_container_width=True)
        else:
            st.info("-")

        st.divider()
        st.markdown("#### Decision Support")

        rec_products = build_scale_recommendations(filtered, "Product name", top_n=10)
        rec_creators = build_scale_recommendations(filtered, "Creator name", top_n=10)

        st.markdown("##### Scale Recommendations")
        rs1, rs2 = st.columns(2)
        with rs1:
            st.caption("Top products to scale (score-based)")
            if not rec_products.empty:
                display_products = rec_products.copy()
                display_products["Affiliate video GMV"] = display_products["Affiliate video GMV"].apply(format_rupiah_id)
                display_products["Order rate"] = display_products["Order rate"].map(lambda x: f"{x:.2%}" if pd.notna(x) else "-")
                display_products["Weighted RPM"] = display_products["Weighted RPM"].apply(format_rupiah_id)
                display_products["Commission rate"] = display_products["Commission rate"].map(lambda x: f"{x:.2%}" if pd.notna(x) else "-")
                st.dataframe(display_products, use_container_width=True, height=320)
            else:
                st.info("-")

        with rs2:
            st.caption("Top creators to scale (score-based)")
            if not rec_creators.empty:
                display_creators = rec_creators.copy()
                display_creators["Affiliate video GMV"] = display_creators["Affiliate video GMV"].apply(format_rupiah_id)
                display_creators["Order rate"] = display_creators["Order rate"].map(lambda x: f"{x:.2%}" if pd.notna(x) else "-")
                display_creators["Weighted RPM"] = display_creators["Weighted RPM"].apply(format_rupiah_id)
                display_creators["Commission rate"] = display_creators["Commission rate"].map(lambda x: f"{x:.2%}" if pd.notna(x) else "-")
                st.dataframe(display_creators, use_container_width=True, height=320)
            else:
                st.info("-")

        st.markdown("##### Alerts / Problems to Investigate")
        alerts = build_alerts(filtered)
        if not alerts.empty:
            alerts_display = alerts.copy()
            alerts_display["GMV"] = alerts_display["GMV"].apply(format_rupiah_id)
            alerts_display["Order rate"] = alerts_display["Order rate"].map(lambda x: f"{x:.2%}" if pd.notna(x) else "-")
            st.dataframe(alerts_display, use_container_width=True, height=280)
        else:
            st.info("-")

    with right:
        st.markdown("#### Campaign Performance")
        campaign_perf = (
            filtered.groupby("Campaign name", dropna=True)["Affiliate video GMV"]
            .sum()
            .reset_index()
            .sort_values("Affiliate video GMV", ascending=False)
        )
        if not campaign_perf.empty:
            fig_campaign = px.bar(
                campaign_perf.head(10).sort_values("Affiliate video GMV"),
                x="Affiliate video GMV",
                y="Campaign name",
                orientation="h",
                title="Top Campaigns by GMV",
            )
            fig_campaign.update_layout(height=430, yaxis_title="", margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_campaign, use_container_width=True)
        else:
            st.info("-")

with creator_tab:
    st.markdown("#### Creator Ranking")
    creator_rank = (
        filtered.groupby("Creator name", dropna=True)
        .agg(
            {
                "Affiliate video GMV": "sum",
                "Video orders": "sum",
                "Video views": "sum",
                "Video likes": "sum",
            }
        )
        .reset_index()
    )

    if not creator_rank.empty:
        creator_rank["Weighted RPM"] = (creator_rank["Affiliate video GMV"] / creator_rank["Video views"].replace({0: np.nan})) * 1000
        creator_rank["Engagement rate"] = creator_rank["Video likes"] / creator_rank["Video views"].replace({0: np.nan})
        creator_rank["Order rate"] = creator_rank["Video orders"] / creator_rank["Video views"].replace({0: np.nan})
        creator_rank = creator_rank.sort_values("Affiliate video GMV", ascending=False)

        c1, c2 = st.columns([0.7, 0.3])
        with c1:
            st.dataframe(
                creator_rank.head(10).style.format(
                    {
                        "Affiliate video GMV": "Rp{:,.0f}",
                        "Video orders": "{:,.0f}",
                        "Video views": "{:,.0f}",
                        "Video likes": "{:,.0f}",
                        "Weighted RPM": "Rp{:,.0f}",
                        "Engagement rate": "{:.2%}",
                        "Order rate": "{:.4%}",
                    }
                ),
                use_container_width=True,
                height=420,
            )
        with c2:
            fig_creator = px.scatter(
                creator_rank,
                x="Video views",
                y="Affiliate video GMV",
                size="Video orders",
                color="Weighted RPM",
                hover_name="Creator name",
                title="Views vs GMV",
            )
            fig_creator.update_layout(height=420, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_creator, use_container_width=True)
    else:
        st.info("-")

with product_tab:
    st.markdown("#### Product Performance Ranking")
    product_rank = (
        filtered.groupby("Product name", dropna=True)
        .agg(
            {
                "Affiliate video GMV": "sum",
                "Video orders": "sum",
                "Items sold": "sum",
                "Video views": "sum",
            }
        )
        .reset_index()
        .sort_values("Affiliate video GMV", ascending=False)
    )

    if not product_rank.empty:
        product_rank["Weighted RPM"] = (product_rank["Affiliate video GMV"] / product_rank["Video views"].replace({0: np.nan})) * 1000
        p1, p2 = st.columns([0.6, 0.4])
        with p1:
            st.dataframe(
                product_rank.head(10).style.format(
                    {
                        "Affiliate video GMV": "Rp{:,.0f}",
                        "Video orders": "{:,.0f}",
                        "Items sold": "{:,.0f}",
                        "Video views": "{:,.0f}",
                        "Weighted RPM": "Rp{:,.0f}",
                    }
                ),
                use_container_width=True,
            )
        with p2:
            fig_product = px.bar(
                product_rank.head(10).sort_values("Affiliate video GMV"),
                x="Affiliate video GMV",
                y="Product name",
                orientation="h",
                title="Top 10 Products by GMV",
            )
            fig_product.update_layout(height=420, yaxis_title="", margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_product, use_container_width=True)
    else:
        st.info("-")

with breakdown_tab:
    st.markdown("#### Campaign / Category Breakdown")
    col_a, col_b = st.columns(2)

    with col_a:
        camp = (
            filtered.groupby("Campaign name", dropna=True)["Affiliate video GMV"]
            .sum()
            .reset_index()
            .sort_values("Affiliate video GMV", ascending=False)
        )
        if not camp.empty:
            fig_camp = px.bar(camp.head(10).sort_values("Affiliate video GMV"), x="Affiliate video GMV", y="Campaign name", orientation="h")
            fig_camp.update_layout(height=360, yaxis_title="", margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_camp, use_container_width=True)
        else:
            st.info("-")

    with col_b:
        cat = (
            filtered.groupby("Level 1 category", dropna=True)["Affiliate video GMV"]
            .sum()
            .reset_index()
            .sort_values("Affiliate video GMV", ascending=False)
        )
        if not cat.empty:
            fig_cat = px.pie(cat, values="Affiliate video GMV", names="Level 1 category", hole=0.45)
            fig_cat.update_layout(height=360, margin=dict(l=20, r=20, t=50, b=20))
            st.plotly_chart(fig_cat, use_container_width=True)
        else:
            st.info("-")

with data_tab:
    st.markdown("#### Cleaned Data Preview")
    cols_to_show = [
        c
        for c in [
            "Date",
            "Campaign name",
            "Creator name",
            "Product name",
            "Level 1 category",
            "Affiliate video GMV",
            "Video orders",
            "Video views",
            "Video likes",
            "Video product RPM",
            "Estimated affiliate partner commission",
            "Actual affiliate partner commission",
            "Items sold",
            "Engagement rate",
            "Order rate",
        ]
        if c in filtered.columns
    ]
    st.dataframe(filtered[cols_to_show], use_container_width=True, height=420)

    csv = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download filtered data as CSV",
        data=csv,
        file_name="tiktok_affiliate_filtered_data.csv",
        mime="text/csv",
    )

st.sidebar.divider()
st.sidebar.markdown("### Demo Notes")
st.sidebar.write(
    "Gunakan dashboard ini untuk menunjukkan: summary, ranking creator, ranking produk, filter campaign, tren performa, dan insight otomatis."
)
