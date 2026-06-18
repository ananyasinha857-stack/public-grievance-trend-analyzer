"""
dashboard.py — Public Grievance Trend Analyzer
================================================
Run with:  streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os

st.set_page_config(
    page_title="Mumbai Grievance Analyzer",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

COLORS = {
    "primary": "#5B4FCF",
    "accent":  "#1D9E75",
    "warn":    "#EF9F27",
    "danger":  "#E05252",
    "neutral": "#888780",
}

CAT_COLOR_MAP = {
    "Roads & Potholes":       "#E05252",
    "Water Supply":           "#378ADD",
    "Garbage & Sanitation":   "#1D9E75",
    "Street Lights":          "#EF9F27",
    "Drainage & Flooding":    "#5B4FCF",
    "Tree Fallen / Trimming": "#2CAE8A",
    "Encroachment":           "#D4537E",
    "Noise Pollution":        "#888780",
    "Building Complaint":     "#A07840",
}

@st.cache_data
def load_data():
    path = os.path.join(os.path.dirname(__file__), "data", "grievances.csv")
    df = pd.read_csv(path, parse_dates=["filed_date", "resolved_date"])
    df["month_year"]  = df["filed_date"].dt.to_period("M").astype(str)
    df["is_resolved"] = df["status"].isin(["Resolved", "Closed - No Action"])
    df["is_monsoon"]  = df["month"].isin([6, 7, 8, 9])
    return df

df_full = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("Filters")

years            = sorted(df_full["year"].unique())
selected_years   = st.sidebar.multiselect("Year", years, default=years)
selected_cats    = st.sidebar.multiselect("Category", sorted(df_full["category"].unique()), default=sorted(df_full["category"].unique()))
selected_wards   = st.sidebar.multiselect("Ward", sorted(df_full["ward"].unique()), default=sorted(df_full["ward"].unique()))
selected_statuses= st.sidebar.multiselect("Status", df_full["status"].unique().tolist(), default=df_full["status"].unique().tolist())

st.sidebar.markdown("---")
st.sidebar.markdown("**Built by Ananya Sinha**  \nData Analytics Portfolio Project")

df = df_full[
    df_full["year"].isin(selected_years) &
    df_full["category"].isin(selected_cats) &
    df_full["ward"].isin(selected_wards) &
    df_full["status"].isin(selected_statuses)
].copy()

# ── Header ────────────────────────────────────────────────────────────────────
st.title("Mumbai Public Grievance Trend Analyzer")
st.markdown("Analyzing **3,000 civic complaints** filed with BMC across 23 wards (2022–2024). Use filters on the left to drill down.")
st.markdown("---")

# ── KPIs ──────────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
total        = len(df)
resolved     = df["is_resolved"].sum()
res_rate     = resolved / total * 100 if total else 0
avg_res_days = df[df["is_resolved"] & df["resolution_days"].notna()]["resolution_days"].mean()
escalated    = (df["status"] == "Escalated").sum()
repeat_pct   = df["repeat_complaint"].mean() * 100

k1.metric("Total Complaints", f"{total:,}")
k2.metric("Resolution Rate",  f"{res_rate:.1f}%")
k3.metric("Avg Resolution",   f"{avg_res_days:.1f} days")
k4.metric("Escalated",        f"{escalated:,}")
k5.metric("Repeat Filings",   f"{repeat_pct:.1f}%")
st.markdown("---")

# ── Row 1: Volume + Pie ───────────────────────────────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("Monthly complaint volume")
    monthly = df.groupby(["month_year", "category"]).size().reset_index(name="count")
    fig = px.bar(monthly, x="month_year", y="count", color="category",
                 color_discrete_map=CAT_COLOR_MAP,
                 labels={"month_year": "", "count": "Complaints", "category": "Category"})
    fig.update_layout(legend=dict(orientation="h", y=-0.3, font=dict(size=9, color="black")), font_color="black",
                      plot_bgcolor="white", paper_bgcolor="white", font=dict(color="black"),
                      margin=dict(t=10, b=10), height=320)
    fig.update_xaxes(tickangle=45, tickfont_size=9)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("By category")
    cat_counts = df["category"].value_counts().reset_index()
    cat_counts.columns = ["category", "count"]
    fig = px.pie(cat_counts, names="category", values="count",
                 color="category", color_discrete_map=CAT_COLOR_MAP, hole=0.4)
    fig.update_traces(textposition="inside", textinfo="percent+label", textfont=dict(size=9, color="black"))
    fig.update_layout(showlegend=False, font_color="black", margin=dict(t=10, b=10),
                      height=320, paper_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)

# ── Row 2: Resolution time + Status ──────────────────────────────────────────
col3, col4 = st.columns([2, 3])

with col3:
    st.subheader("⏱️ Avg resolution time")
    res_df = (df[df["is_resolved"] & df["resolution_days"].notna()]
              .groupby("category")["resolution_days"].mean()
              .reset_index().sort_values("resolution_days"))
    res_df.columns = ["category", "avg_days"]
    fig = px.bar(res_df, x="avg_days", y="category", orientation="h",
                 color="avg_days", color_continuous_scale="RdYlGn_r",
                 labels={"avg_days": "Avg days", "category": ""},
                 text=res_df["avg_days"].round(1))
    fig.update_traces(textposition="outside", textfont=dict(size=9, color="black"))
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", font=dict(color="black"),
                      coloraxis_showscale=False, font_color="black",
                      margin=dict(t=10, b=10, r=60), height=340)
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.subheader("📊 Status distribution by category")
    status_df = df.groupby(["category", "status"]).size().reset_index(name="count")
    status_df["pct"] = status_df.groupby("category")["count"].transform(lambda x: x / x.sum() * 100)
    STATUS_COLORS = {
        "Resolved":           "#1D9E75",
        "In Progress":        "#378ADD",
        "Pending":            "#EF9F27",
        "Escalated":          "#E05252",
        "Closed - No Action": "#888780",
    }
    fig = px.bar(status_df, x="pct", y="category", color="status",
                 orientation="h", barmode="stack",
                 color_discrete_map=STATUS_COLORS,
                 labels={"pct": "% of complaints", "category": "", "status": "Status"},
                 text=status_df["pct"].round(0).astype(int).astype(str) + "%")
    fig.update_traces(textposition="inside", textfont=dict(size=8, color="black"))
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", font=dict(color="black"), 
                      legend=dict(orientation="h", y=-0.25, font_size=9), font_color="black",
                      margin=dict(t=10, b=10), height=340)
    st.plotly_chart(fig, use_container_width=True)

# ── Row 3: Ward heatmap ───────────────────────────────────────────────────────
st.subheader("🗺️ Ward-level complaint heatmap")
ward_cat = df.groupby(["ward", "category"]).size().unstack(fill_value=0)
fig = px.imshow(ward_cat, color_continuous_scale="Purples",
                labels=dict(x="Category", y="Ward", color="Complaints"),
                aspect="auto", text_auto=True)
fig.update_layout(margin=dict(t=10, b=10), height=520, paper_bgcolor="white", font=dict(color="black"),
                  xaxis_tickangle=25, xaxis_tickfont_size=10, font_color="black")
st.plotly_chart(fig, use_container_width=True)

# ── Row 4: Monsoon + Channel ──────────────────────────────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("🌧️ Monsoon vs non-monsoon")
    monsoon_df = (df.groupby(["month_name", "month", "is_monsoon"])
                  .size().reset_index(name="count").sort_values("month"))
    monsoon_df["season"] = monsoon_df["is_monsoon"].map(
        {True: "Monsoon (Jun–Sep)", False: "Dry season"})
    fig = px.bar(monsoon_df, x="month_name", y="count", color="season",
                 color_discrete_map={"Monsoon (Jun–Sep)": COLORS["primary"],
                                     "Dry season": COLORS["neutral"]},
                 labels={"month_name": "Month", "count": "Complaints", "season": ""},
                 category_orders={"month_name": [
                     "January","February","March","April","May","June",
                     "July","August","September","October","November","December"]})
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", font=dict(color="black"),
                      margin=dict(t=10, b=10), height=300,
                      legend=dict(orientation="h", y=-0.3, font_size=10))
    fig.update_xaxes(tickangle=45, tickfont_size=9)
    st.plotly_chart(fig, use_container_width=True)

with col6:
    st.subheader("📱 Filing channel breakdown")
    channel_df = df["channel"].value_counts().reset_index()
    channel_df.columns = ["channel", "count"]
    fig = px.bar(channel_df, x="channel", y="count", color="channel",
                 color_discrete_sequence=[COLORS["primary"], COLORS["accent"],
                                          COLORS["warn"], COLORS["danger"], COLORS["neutral"]],
                 labels={"channel": "", "count": "Complaints"})
    fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", font=dict(color="black"),
                      showlegend=False, font_color="black", margin=dict(t=10, b=10), height=300)
    st.plotly_chart(fig, use_container_width=True)

# ── Row 5: YoY ───────────────────────────────────────────────────────────────
st.subheader("📈 Year-over-year trend by category")
yoy = df.groupby(["year", "category"]).size().reset_index(name="count")
fig = px.line(yoy, x="year", y="count", color="category",
              color_discrete_map=CAT_COLOR_MAP, markers=True,
              labels={"year": "Year", "count": "Complaints", "category": ""})
fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", font=dict(color="black"),
                  legend=dict(orientation="h", y=-0.25, font_size=10), font_color="black",
                  margin=dict(t=10, b=10), height=320)
fig.update_xaxes(tickvals=years, tickformat="d")
st.plotly_chart(fig, use_container_width=True)

# ── Insights ──────────────────────────────────────────────────────────────────
st.markdown("---")
st.subheader("💡 Key Insights")
top_cat     = df["category"].value_counts().idxmax()
top_cat_pct = df["category"].value_counts(normalize=True).max() * 100
worst_res   = res_df.sort_values("avg_days", ascending=False).iloc[0]
best_res    = res_df.sort_values("avg_days").iloc[0]
top_ward    = df["ward"].value_counts().idxmax()

i1, i2, i3 = st.columns(3)
with i1:
    st.info(f"**🔴 {top_cat}** accounts for **{top_cat_pct:.0f}%** of all complaints with one of the lowest resolution rates — suggesting structural under-resourcing at ward level.")
with i2:
    st.warning(f"**⏳ {worst_res['category']}** takes an avg of **{worst_res['avg_days']:.0f} days** to resolve — the slowest category. **{best_res['category']}** resolves fastest at {best_res['avg_days']:.0f} days.")
with i3:
    st.success(f"**🌧️ Monsoon months** generate significantly higher volumes, especially in Drainage & Flooding. **{top_ward}** is the highest-complaint ward overall.")

st.markdown("---")
st.caption("Data: Simulated based on BMC public grievance portal patterns (2022–2024). Built by Ananya Sinha as a data analytics portfolio project.")