import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import calendar

# ======================
# 1. Page Configuration
# ======================
st.set_page_config(page_title="Smart City Traffic Dashboard", layout="wide")

# Sidebar for filters
st.sidebar.header("Filters")
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("datasets/train_aWnotuB.csv")
        required_columns = ['DateTime', 'Junction', 'Vehicles']
        if not all(col in df.columns for col in required_columns):
            st.error(f"Dataset is missing required columns: {required_columns}")
            st.stop()
        df['DateTime'] = pd.to_datetime(df['DateTime'], errors='coerce')
        if df['DateTime'].isnull().any():
            st.warning("Some DateTime values could not be parsed and were set to NaT.")
        df['Hour'] = df['DateTime'].dt.hour
        df['Day'] = df['DateTime'].dt.day_name()
        df['Month'] = df['DateTime'].dt.strftime('%b')
        return df
    except FileNotFoundError:
        st.error("Dataset file 'datasets/train_aWnotuB.csv' not found. Please ensure the file exists.")
        st.stop()
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.stop()

with st.spinner("Loading traffic data..."):
    train_data = load_data()

# Junction filter
junctions = train_data['Junction'].unique()
selected_junctions = st.sidebar.multiselect("Select Junction(s)", options=junctions, default=junctions)
filtered_data = train_data[train_data['Junction'].isin(selected_junctions)]

# ======================
# 2. Title and Subtitle
# ======================
st.markdown("""
<h1 style='text-align: center; 
           font-size: 48px; 
           font-weight: 700; 
           color: #2C3E50;
           font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;'>
 Smart City Traffic Analysis Dashboard 
</h1>
""", unsafe_allow_html=True)

st.markdown("""
<h3 style='text-align: center; 
           font-size: 22px; 
           color: #7F8C8D; 
           font-style: normal;
           font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;'>
This dashboard shows key traffic insights for Smart City management ⚡
</h3>
""", unsafe_allow_html=True)

# Define a consistent color palette
palette = ['#1F77B4', '#FF7F0E', '#2CA02C', '#D62728']

# ======================
# 3. Layout & Visuals
# ======================

# --- Row 1: Average Traffic by Junction & Hourly Pattern ---
col1, col2 = st.columns(2)

with col1:
    try:
        fig, ax = plt.subplots(figsize=(7,5))
        junction_avg = filtered_data.groupby("Junction")["Vehicles"].mean()
        colors = palette[:len(junction_avg)]
        ax.bar(junction_avg.index, junction_avg.values, color=colors)
        ax.set_title("Average Traffic by Junction", fontsize=16, weight='bold')
        ax.set_xlabel("Junction ID", fontsize=12)
        ax.set_ylabel("Average Vehicles", fontsize=12)
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(axis='both', which='major', labelsize=10)
        st.pyplot(fig)
    except Exception as e:
        st.error(f"Error generating junction traffic chart: {str(e)}")

with col2:
    try:
        fig, ax = plt.subplots(figsize=(7,5))
        hourly_pattern = filtered_data.groupby("Hour")["Vehicles"].mean()
        hourly_pattern.plot(ax=ax, kind="line", marker="o", color=palette[0], linewidth=2)
        ax.set_title("Traffic Pattern Throughout the Day", fontsize=16, weight='bold')
        ax.set_xlabel("Hour of Day", fontsize=12)
        ax.set_ylabel("Average Vehicles", fontsize=12)
        ax.grid(True, linestyle='--', alpha=0.7)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(axis='both', which='major', labelsize=10)
        st.pyplot(fig)
    except Exception as e:
        st.error(f"Error generating hourly pattern chart: {str(e)}")

# --- Row 2: Daily & Monthly Trends ---
col3, col4 = st.columns(2)

with col3:
    try:
        fig, ax = plt.subplots(figsize=(7,5))
        daily_avg = filtered_data.groupby("Day")["Vehicles"].mean()
        # Order days of week properly
        days_order = list(calendar.day_name)
        daily_avg = daily_avg.reindex(days_order)
        sns.barplot(x=daily_avg.index, y=daily_avg.values, palette=palette, ax=ax)
        ax.set_title("Daily Traffic Trends", fontsize=16, weight='bold')
        ax.set_xlabel("Day of Week", fontsize=12)
        ax.set_ylabel("Average Vehicles", fontsize=12)
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(axis='both', which='major', labelsize=10)
        st.pyplot(fig)
    except Exception as e:
        st.error(f"Error generating daily trends chart: {str(e)}")

with col4:
    try:
        fig, ax = plt.subplots(figsize=(7,5))
        monthly_avg = filtered_data.groupby("Month")["Vehicles"].mean()
        # Order months properly
        months_order = list(calendar.month_abbr)[1:]
        monthly_avg = monthly_avg.reindex(months_order)
        sns.barplot(x=monthly_avg.index, y=monthly_avg.values, palette=palette, ax=ax)
        ax.set_title("Monthly Traffic Trends", fontsize=16, weight='bold')
        ax.set_xlabel("Month", fontsize=12)
        ax.set_ylabel("Average Vehicles", fontsize=12)
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(axis='both', which='major', labelsize=10)
        st.pyplot(fig)
    except Exception as e:
        st.error(f"Error generating monthly trends chart: {str(e)}")

# --- Row 3: Heatmap & Distribution ---
col5, col6 = st.columns(2)

with col5:
    try:
        fig, ax = plt.subplots(figsize=(7,5))
        pivot = filtered_data.pivot_table(index="Day", columns="Hour", values="Vehicles", aggfunc="mean")
        pivot = pivot.reindex(days_order)
        sns.heatmap(pivot, cmap="YlGnBu", ax=ax, cbar_kws={'shrink': 0.8})
        ax.set_title("Traffic Heatmap (Day vs Hour)", fontsize=16, weight='bold')
        ax.set_xlabel("Hour of Day", fontsize=12)
        ax.set_ylabel("Day of Week", fontsize=12)
        st.pyplot(fig)
    except Exception as e:
        st.error(f"Error generating traffic heatmap: {str(e)}")

with col6:
    try:
        fig, ax = plt.subplots(figsize=(7,5))
        sns.histplot(filtered_data["Vehicles"], bins=30, kde=True, color=palette[2], ax=ax)
        ax.set_title("Distribution of Vehicle Counts", fontsize=16, weight='bold')
        ax.set_xlabel("Vehicles", fontsize=12)
        ax.set_ylabel("Frequency", fontsize=12)
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(axis='both', which='major', labelsize=10)
        st.pyplot(fig)
    except Exception as e:
        st.error(f"Error generating distribution chart: {str(e)}")

# Footer
st.markdown("""
<footer style='text-align: center; 
               color: #95A5A6; 
               font-size: 14px; 
               margin-top: 40px; 
               font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;'>
    &copy; 2025 Smart City Traffic Dashboard.
</footer>
""", unsafe_allow_html=True)
