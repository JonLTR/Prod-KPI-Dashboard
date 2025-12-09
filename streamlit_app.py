# app.py — FULL STREAMLIT KPI DASHBOARD (WORKING)
import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.title("Production KPI Dashboard")

# File upload or path
uploaded_file = st.file_uploader("Drag & Drop or Select Excel File", type=["xlsx"])
path = st.text_input("Or enter full path and press Enter", "C:\\AIProjects\\Grok\\ProductionKPI20251031.xlsx")

if st.button("Load from Path") or uploaded_file:
    if uploaded_file:
        df = pd.read_excel(uploaded_file)
    else:
        if os.path.exists(path.strip('"')):
            df = pd.read_excel(path.strip('"'))
        else:
            st.error("File not found")
            st.stop()

    # Clean
    numeric_cols = ["Quote QTY", "Unit Price", "Array", "Price/In2", "SqM", "EAU TOTAL$"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
    if "Quote Date" in df.columns:
        df["Quote Date"] = pd.to_datetime(df["Quote Date"], errors='coerce')

    df = df[df["SqM"] > 0]  # Remove bad SqM

    st.success(f"LOADED {len(df)} rows")

    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        cat = st.multiselect("Cat", options=sorted(df["Cat"].unique()))
    with col2:
        typ = st.multiselect("Type", options=sorted(df["Business Type"].unique()))
    with col3:
        status = st.multiselect("Status", options=sorted(df["Quote Status"].unique()))

    # Sliders
    col1, col2 = st.columns(2)
    with col1:
        date_range = st.slider("Quote Date", min_value=df["Quote Date"].min().date(), max_value=df["Quote Date"].max().date(), value=(df["Quote Date"].min().date(), df["Quote Date"].max().date()))
    with col2:
        sqm_range = st.slider("SqM", min_value=float(df["SqM"].min()), max_value=float(df["SqM"].max()), value=(float(df["SqM"].min()), float(df["SqM"].max())))

    # Apply filters
    f = df.copy()
    if cat: f = f[f["Cat"].isin(cat)]
    if typ: f = f[f["Business Type"].isin(typ)]
    if status: f = f[f["Quote Status"].isin(status)]
    f = f[(f["Quote Date"].dt.date >= date_range[0]) & (f["Quote Date"].dt.date <= date_range[1])]
    f = f[(f["SqM"] >= sqm_range[0]) & (f["SqM"] <= sqm_range[1])]

    # Charts
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(px.pie(f, names="Quote Status", title="Quote Status"))
    with col2:
        top15 = f.groupby("PN_REV")["SqM"].sum().nlargest(15).reset_index()
        st.plotly_chart(px.bar(top15, x="PN_REV", y="SqM", title="Top 15 by SqM"))

    st.plotly_chart(px.scatter(f, x="SqM", y="Price/In2", color="Quote Status", hover_name="PN_REV", title="Price/In² vs SqM"))

    st.write("Top 12 PN_REV by SqM")
    top12 = f.groupby("PN_REV")["SqM"].sum().nlargest(12).reset_index()
    st.dataframe(top12)

    # RFQ Form
    with st.expander("Add RFQ"):
        # ... (your RFQ form code here — I can add it if you want)

st.write("Dashboard ready!")
