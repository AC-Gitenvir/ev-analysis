import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import base64
import os
import html # <--- NEW LIBRARY REQUIRED FOR THE FIX

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="India EV Growth Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# 2. ASSET MANAGEMENT
# ---------------------------------------------------------
def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def set_background(image_file):
    bin_str = get_base64_of_bin_file(image_file)
    page_bg_img = f"""
    <style>
    .stApp {{
        background-image: 
            linear-gradient(to bottom, rgba(10, 25, 47, 0.85), rgba(10, 25, 47, 0.85)),
            url("data:image/jpg;base64,{bin_str}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    </style>
    """
    st.markdown(page_bg_img, unsafe_allow_html=True)

if os.path.exists('background.jpg'):
    set_background('background.jpg')

# ---------------------------------------------------------
# 3. CUSTOM CSS 
# ---------------------------------------------------------
st.markdown("""
    <style>
    /* GLOBAL TEXT */
    h1, h2, h3, h4, h5, h6, p, div, span, label {
        color: #E0E0E0 !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.8);
    }
    
    /* CARD STYLE */
    .dashboard-card {
        background-color: rgba(16, 24, 39, 0.7);
        backdrop-filter: blur(5px);
        padding: 20px;
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        margin-bottom: 20px;
    }
    
    /* METRIC CARDS */
    div[data-testid="stMetric"] {
        background-color: rgba(0, 0, 0, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        padding: 15px;
    }
    div[data-testid="stMetricLabel"] { color: #FFD700 !important; }
    
    /* SIDEBAR */
    section[data-testid="stSidebar"] {
        background-color: rgba(11, 15, 25, 0.95);
    }
    </style>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# 4. DATA LOADING
# ---------------------------------------------------------
@st.cache_data
def load_data():
    data = {
        'Year': [2020, 2021, 2022, 2023, 2024, 2025],
        '2W_Scooters': [25735, 143121, 631464, 859000, 1050000, 1350000],
        '3W_Passenger': [80000, 140000, 310000, 490000, 530000, 610000],
        '3W_Cargo':     [8300, 16000, 40200, 92000, 110000, 140000],
        '4W_Cars':      [3400, 14800, 30500, 82500, 99000, 145000],
        'Buses':        [100, 300, 1900, 2800, 3700, 5500]
    }
    df = pd.DataFrame(data)
    df['Total_Sales'] = df.iloc[:, 1:].sum(axis=1)
    df['Growth_Rate'] = df['Total_Sales'].pct_change() * 100
    return df

df = load_data()

# ---------------------------------------------------------
# 5. SIDEBAR
# ---------------------------------------------------------
with st.sidebar:
    if os.path.exists('slidebar.jpg'):
        st.image("slidebar.jpg", use_container_width=True)
        
    st.title("⚡ Controls")
    selected_years = st.slider("📅 Filter Years", 2020, 2025, (2020, 2025))
    all_segments = ['2W_Scooters', '3W_Passenger', '3W_Cargo', '4W_Cars', 'Buses']
    selected_segments = st.multiselect("🚗 Select Segments", all_segments, default=all_segments)
    
    st.divider()
    st.caption("Created by: Ayush Choudhary | B.Tech 2025")

df_filtered = df[(df['Year'] >= selected_years[0]) & (df['Year'] <= selected_years[1])]

# ---------------------------------------------------------
# 6. MAIN DASHBOARD
# ---------------------------------------------------------
st.title("🇮🇳 India EV Market Intelligence")
st.markdown("##### *Strategic Growth Analysis (2020-2025)*")
st.markdown("---")

# --- KPI ROW ---
col1, col2, col3, col4 = st.columns(4)
total_sales = df_filtered['Total_Sales'].sum()
avg_growth = df_filtered['Growth_Rate'].mean()

with col1: st.metric("Total EVs Sold", f"{total_sales:,.0f}")
with col2: st.metric("Avg Growth Rate", f"{avg_growth:.1f}%")
with col3: st.metric("Peak Year Sales", f"{df_filtered['Total_Sales'].max():,.0f}")
with col4: st.metric("2-Wheeler Share", "60%")

st.markdown("<br>", unsafe_allow_html=True)

# --- BOX 1: VISUAL ANALYTICS ---
st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
st.markdown('<h3>📊 Visual Analytics</h3>', unsafe_allow_html=True)

c1, c2 = st.columns([2, 1])

with c1:
    st.caption("Sales Growth Trend (Log Scale)")
    plt.rcParams['figure.facecolor'] = '#00000000'
    plt.rcParams['axes.facecolor'] = '#00000000'
    plt.rcParams['text.color'] = 'white'
    plt.rcParams['axes.labelcolor'] = 'white'
    plt.rcParams['xtick.color'] = 'white'
    plt.rcParams['ytick.color'] = 'white'
    
    colors = ['#00d2ff', '#ff7675', '#55efc4', '#fab1a0', '#a29bfe']
    fig, ax = plt.subplots(figsize=(10, 5))
    for i, segment in enumerate(selected_segments):
        ax.plot(df_filtered['Year'], df_filtered[segment], marker='o', linewidth=3, label=segment, color=colors[i % len(colors)])
    ax.set_yscale('log')
    ax.grid(True, which='major', linestyle='-', alpha=0.3, color='white')
    ax.legend(facecolor='#1F2937', edgecolor='white', framealpha=0.8, loc='upper left').get_texts()[0].set_color("white")
    sns.despine(left=True, bottom=True)
    st.pyplot(fig)

with c2:
    st.caption("Market Split (Latest Year)")
    last_year = df_filtered.iloc[-1]
    vals = [last_year[seg] for seg in selected_segments]
    fig2, ax2 = plt.subplots()
    wedges, texts, autotexts = ax2.pie(vals, labels=selected_segments, autopct='%1.1f%%', startangle=140, colors=colors, wedgeprops={"edgecolor": "white", 'linewidth': 1})
    for text in texts: text.set_color('white')
    for autotext in autotexts: autotext.set_color('white')
    st.pyplot(fig2)

st.markdown('</div>', unsafe_allow_html=True)

# --- BOX 2: RAW DATA VIEW ---
st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
st.markdown('<h3>📋 Raw Data View</h3>', unsafe_allow_html=True)
st.dataframe(df_filtered.style.background_gradient(cmap="Blues"), use_container_width=True)
csv = df_filtered.to_csv(index=False).encode('utf-8')
st.download_button("⬇️ Download CSV", data=csv, file_name="ev_data.csv", mime="text/csv")
st.markdown('</div>', unsafe_allow_html=True)

# --- BOX 3: SOURCE CODE (THE HTML HACK) ---
st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
st.markdown('<h3>💻 Source Code (Transparent Review)</h3>', unsafe_allow_html=True)

with st.expander("Click to View Python Code"):
    # 1. Read the code text
    raw_code = open(__file__, encoding='utf-8').read()
    
    # 2. Escape HTML characters so they display correctly
    escaped_code = html.escape(raw_code)
    
    # 3. Create a Custom HTML Block (The "Hacker" Terminal)
    # This bypasses Streamlit's styling entirely
    custom_code_block = f"""
    <div style="
        background-color: #000000; 
        padding: 15px; 
        border: 2px solid #FFFF00; 
        border-radius: 5px; 
        overflow-x: auto;
        font-family: 'Courier New', monospace;
        font-size: 12px;
        line-height: 1.5;">
        <pre style="margin: 0; background-color: #000000; color: #FFFF00;">{escaped_code}</pre>
    </div>
    """
    
    # 4. Render it as HTML
    st.markdown(custom_code_block, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)