import streamlit as st
import pandas as pd
import plotly.express as px
import calendar

# 1. Page Configuration
st.set_page_config(page_title="Smart City Traffic Dashboard", layout="wide")
st.markdown("""
    <style>
        .css-1d391kg { background: #23262e !important; }
        .stSidebar { background: linear-gradient(135deg, #181818 80%, #323474 100%) !important; }
        .st-bw { background: #262730 !important;}
        h1, h3 { color: #fff!important; }
        .st-cs { font-size: 22px; color: #A5B4FC;}
    </style>
""", unsafe_allow_html=True)

# 2. Data Loader
@st.cache_data
def load_data():
    df = pd.read_csv("datasets/train_aWnotuB.csv")
    required_columns = ['DateTime', 'Junction', 'Vehicles']
    if not all(col in df.columns for col in required_columns):
        st.error(f"Dataset is missing required columns: {required_columns}")
        st.stop()
    df['DateTime'] = pd.to_datetime(df['DateTime'])
    df['Hour'] = df['DateTime'].dt.hour
    df['Day'] = df['DateTime'].dt.day_name()
    df['Month'] = df['DateTime'].dt.strftime('%b')
    return df

with st.spinner("Loading traffic data..."):
    train_data = load_data()

# 3. Sidebar Filters
st.sidebar.header("🔎 Filters")
junctions = train_data['Junction'].unique()
selected = st.sidebar.multiselect("Select Junction(s)", junctions, default=list(junctions))
filtered = train_data[train_data['Junction'].isin(selected)]

# 4. Dashboard Title
st.markdown("""
<h1 style='text-align:center;font-size:40px;font-weight:700;color:#A5B4FC;'>🚦 Smart City Traffic Dashboard</h1>
<h3 style='text-align:center; font-size:20px; color:#F3F4F6;'>Key Traffic Insights & Patterns</h3>
""", unsafe_allow_html=True)

# 5. Metrics Cards
colA, colB, colC, colD = st.columns(4)
with colA:
    st.metric("Total Records", f"{len(filtered):,}")
with colB:
    st.metric("Active Junctions", f"{len(selected)}")
with colC:
    st.metric("Peak Hour", filtered.groupby("Hour")["Vehicles"].mean().idxmax())
with colD:
    st.metric("Busiest Day", filtered.groupby('Day')['Vehicles'].mean().idxmax())

# 6. Plotly Charts (Modern, Interactive, Dark Mode)
col1, col2 = st.columns(2)
with col1:
    fig = px.bar(
        filtered.groupby("Junction")["Vehicles"].mean().reset_index(),
        x="Junction", y="Vehicles", 
        title="Average Traffic by Junction",
        color="Junction", template="plotly_dark", color_discrete_sequence=px.colors.sequential.Plasma
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.line(
        filtered.groupby("Hour")["Vehicles"].mean().reset_index(),
        x="Hour", y="Vehicles", 
        markers=True, title="Traffic Pattern Throughout the Day",
        template="plotly_dark", color_discrete_sequence=['#A5B4FC']
    )
    st.plotly_chart(fig, use_container_width=True)

col3, col4 = st.columns(2)
with col3:
    daily_order = list(calendar.day_name)
    day_avg = (filtered.groupby("Day")["Vehicles"].mean().reindex(daily_order).reset_index())
    fig = px.bar(
        day_avg, x="Day", y="Vehicles", color="Day",
        title="Daily Traffic Trends",
        template="plotly_dark",
        color_discrete_sequence=px.colors.qualitative.Antique
    )
    st.plotly_chart(fig, use_container_width=True)
with col4:
    months_order = list(calendar.month_abbr)[1:]
    month_avg = filtered.groupby("Month")["Vehicles"].mean().reindex(months_order).reset_index()
    fig = px.bar(
        month_avg, x="Month", y="Vehicles", color="Month",
        title="Monthly Traffic Trends",
        template="plotly_dark",
        color_discrete_sequence=px.colors.sequential.Viridis
    )
    st.plotly_chart(fig, use_container_width=True)
