import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------------------
# PAGE CONFIGURATION
# ----------------------------
st.set_page_config(page_title="Smart Canteen Dashboard", layout="wide")
st.title("🍽️ Smart Canteen Analytics Dashboard")
st.markdown("Analyze canteen performance, revenue, and trends interactively!")

# ----------------------------
# SIDEBAR NAVIGATION
# ----------------------------
st.sidebar.title("📊 Dashboard Navigation")
menu_options = [
    "Overview",
    "Category Analysis",
    "Top Performing Items",
    "Trends & Insights",
    "Raw Data"
]
choice = st.sidebar.radio("Go to section:", menu_options)

# ----------------------------
# FILE UPLOAD SECTION
# ----------------------------
st.sidebar.header("📂 Upload Your Sales Data")
uploaded_sales = st.sidebar.file_uploader("Upload Sales CSV", type=["csv"])

# Load menu data (kept local)
menu_df = pd.read_csv("menu.csv")

# ----------------------------
# LOAD AND PROCESS DATA
# ----------------------------
if uploaded_sales is not None:
    sales = pd.read_csv(uploaded_sales)

    # Normalize column names (in case user uploads differently formatted file)
    sales.columns = sales.columns.str.strip().str.lower()
    menu_df.columns = menu_df.columns.str.strip().str.lower()

    # Auto-convert datatypes to avoid KeyError
    sales['item_id'] = sales['item_id'].astype(str)
    menu_df['item_id'] = menu_df['item_id'].astype(str)

    # Merge both datasets
    df = pd.merge(sales, menu_df, on='item_id', how='left')

    # Create extra calculated columns
    df['revenue'] = df['quantity'] * df['price']
    df['date'] = pd.to_datetime(df['date'], errors='coerce')

    # ----------------------------
    # SIDEBAR FILTERS
    # ----------------------------
    st.sidebar.header("🔍 Filters")
    categories = df['category'].dropna().unique().tolist()
    selected_category = st.sidebar.multiselect("Select Category", categories, default=categories)
    df = df[df['category'].isin(selected_category)]

    # Date filter (optional)
    min_date, max_date = df['date'].min(), df['date'].max()
    start_date, end_date = st.sidebar.date_input("Select Date Range", [min_date, max_date])
    if isinstance(start_date, list):
        start_date, end_date = start_date
    df = df[(df['date'] >= pd.Timestamp(start_date)) & (df['date'] <= pd.Timestamp(end_date))]

    # ----------------------------
    # KPI SECTION (Overview)
    # ----------------------------
    total_sales = df['quantity'].sum()
    total_revenue = df['revenue'].sum()
    total_items = df['item_id'].nunique()
    avg_spent = df['revenue'].mean()

    if choice == "Overview":
        st.subheader("📈 Key Performance Indicators (KPIs)")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Revenue", f"₹{total_revenue:,.2f}")
        col2.metric("Total Items Sold", f"{total_sales}")
        col3.metric("Unique Menu Items", f"{total_items}")
        col4.metric("Avg Revenue per Sale", f"₹{avg_spent:,.2f}")

        # Trend Chart
        rev_trend = df.groupby('date')['revenue'].sum().reset_index()
        fig = px.line(rev_trend, x='date', y='revenue', title="📅 Daily Revenue Trend", markers=True)
        st.plotly_chart(fig, use_container_width=True)

    # ----------------------------
    # CATEGORY ANALYSIS
    # ----------------------------
    elif choice == "Category Analysis":
        st.subheader("🍲 Revenue by Category")
        cat_rev = df.groupby('category')['revenue'].sum().reset_index().sort_values(by='revenue', ascending=False)
        fig = px.bar(cat_rev, x='category', y='revenue', color='category', title="Revenue Distribution by Category")
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(cat_rev, use_container_width=True)

    # ----------------------------
    # TOP ITEMS
    # ----------------------------
    elif choice == "Top Performing Items":
        st.subheader("🏆 Top Performing Items")
        top_items = df.groupby('item_name')['revenue'].sum().reset_index().sort_values(by='revenue', ascending=False).head(10)
        fig = px.bar(top_items, x='item_name', y='revenue', color='item_name', title="Top 10 Revenue Generating Items")
        st.plotly_chart(fig, use_container_width=True)

    # ----------------------------
    # TRENDS
    # ----------------------------
    elif choice == "Trends & Insights":
        st.subheader("📊 Trends & Insights")

        # Quantity Trend
        qty_trend = df.groupby('date')['quantity'].sum().reset_index()
        fig1 = px.line(qty_trend, x='date', y='quantity', title="Daily Quantity Sold Trend", markers=True)

        # Student Count vs Sales
        fig2 = px.scatter(df, x='student_count', y='revenue',
                          title="👥 Student Count vs Revenue",
                          color='category', size='quantity')

        col1, col2 = st.columns(2)
        col1.plotly_chart(fig1, use_container_width=True)
        col2.plotly_chart(fig2, use_container_width=True)

    # ----------------------------
    # RAW DATA
    # ----------------------------
    elif choice == "Raw Data":
        st.subheader("🧾 Raw Merged Data")
        st.dataframe(df, use_container_width=True)

else:
    st.info("👆 Please upload your Sales CSV file to begin.")
