import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from ydata_profiling import ProfileReport
import io
import base64

# Page config
st.set_page_config(page_title="Auto EDA App", layout="wide")

# Title
st.title("🚀 Automated EDA Tool")
st.markdown("Upload your CSV/Excel file below for instant univariate, bivariate, and multivariate insights!")

# File uploader
uploaded_file = st.file_uploader("Choose a CSV or Excel file", type=['csv', 'xlsx', 'xls'])

if uploaded_file is not None:
    # Read the file
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        st.success(f"Data loaded successfully! Shape: {df.shape}")
        st.dataframe(df.head())  # Show preview
        
        # Filters sidebar
        st.sidebar.header("🔍 Filters")
        columns = df.columns.tolist()
        selected_columns = st.sidebar.multiselect("Select columns to include", columns, default=columns)
        df_filtered = df[selected_columns]
        
        # Numerical filters (example: for a numeric column)
        numeric_cols = df_filtered.select_dtypes(include=['number']).columns.tolist()
        if numeric_cols:
            col_filter = st.sidebar.selectbox("Filter by numeric column", numeric_cols)
            min_val = st.sidebar.slider("Min value", df_filtered[col_filter].min(), df_filtered[col_filter].max(), df_filtered[col_filter].min())
            max_val = st.sidebar.slider("Max value", df_filtered[col_filter].min(), df_filtered[col_filter].max(), df_filtered[col_filter].max())
            df_filtered = df_filtered[(df_filtered[col_filter] >= min_val) & (df_filtered[col_filter] <= max_val)]
        
        categorical_cols = df_filtered.select_dtypes(include=['object']).columns.tolist()
        if categorical_cols:
            cat_filter = st.sidebar.selectbox("Filter by categorical column", categorical_cols)
            unique_cats = df_filtered[cat_filter].unique()
            selected_cats = st.sidebar.multiselect("Select categories", unique_cats, default=unique_cats)
            df_filtered = df_filtered[df_filtered[cat_filter].isin(selected_cats)]
        
        st.sidebar.markdown("---")
        if st.sidebar.button("Refresh Analysis"):
            st.rerun()
        
        # Auto-generate EDA Report (ydata-profiling)
        st.header("📊 Full EDA Report")
        with st.spinner("Generating comprehensive report..."):
            profile = ProfileReport(df_filtered, title="Auto EDA Report", explorative=True)
            st_profile = profile.to_html()
            st.components.v1.html(st_profile, height=1000, scrolling=True)
        
        # Custom Charts & Insights
        st.header("🎨 Visual Insights")
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Univariate Analysis")
            if numeric_cols:
                fig_hist = px.histogram(df_filtered, x=numeric_cols[0], title=f"Distribution of {numeric_cols[0]}")
                st.plotly_chart(fig_hist, use_container_width=True)
                st.write(f"**Insight:** Mean = {df_filtered[numeric_cols[0]].mean():.2f}, Std = {df_filtered[numeric_cols[0]].std():.2f}. Skewed {'right' if df_filtered[numeric_cols[0]].skew() > 0 else 'left'}.")
            
            if categorical_cols:
                fig_pie = px.pie(df_filtered, names=categorical_cols[0], title=f"Breakdown of {categorical_cols[0]}")
                st.plotly_chart(fig_pie, use_container_width=True)
                st.write(f"**Insight:** Top category '{df_filtered[categorical_cols[0]].mode()[0]}' dominates with {df_filtered[categorical_cols[0]].value_counts().max()} occurrences.")
        
        with col2:
            st.subheader("Bivariate Analysis")
            if len(numeric_cols) >= 2:
                fig_scatter = px.scatter(df_filtered, x=numeric_cols[0], y=numeric_cols[1], title=f"{numeric_cols[0]} vs {numeric_cols[1]}")
                st.plotly_chart(fig_scatter, use_container_width=True)
                corr = df_filtered[numeric_cols[0]].corr(df_filtered[numeric_cols[1]])
                st.write(f"**Insight:** Correlation = {corr:.2f}. {'Positive' if corr > 0 else 'Negative'} relationship observed.")
            
            if numeric_cols and categorical_cols:
                fig_box = px.box(df_filtered, x=categorical_cols[0], y=numeric_cols[0], title=f"{numeric_cols[0]} by {categorical_cols[0]}")
                st.plotly_chart(fig_box, use_container_width=True)
                st.write(f"**Insight:** Higher values in '{df_filtered.groupby(categorical_cols[0])[numeric_cols[0]].mean().idxmax()}' group.")
        
        st.subheader("Multivariate Analysis")
        if len(numeric_cols) >= 3:
            fig_pair = px.scatter_matrix(df_filtered, dimensions=numeric_cols[:3], title="Pairplot (Correlations)")
            st.plotly_chart(fig_pair, use_container_width=True)
            
            # Correlation Heatmap
            corr_matrix = df_filtered[numeric_cols].corr()
            fig_heatmap = px.imshow(corr_matrix, text_auto=True, aspect="auto", title="Correlation Heatmap")
            st.plotly_chart(fig_heatmap, use_container_width=True)
            st.write("**Insight:** Strongest correlation between variables with |corr| > 0.7 (check heatmap for details).")
        
        # Download filtered data
        csv_buffer = io.StringIO()
        df_filtered.to_csv(csv_buffer, index=False)
        st.download_button("Download Filtered Data", csv_buffer.getvalue(), "filtered_data.csv", "text/csv")
        
    except Exception as e:
        st.error(f"Error loading file: {e}")
else:
    st.info("👆 Please upload a file to get started!")