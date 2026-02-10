import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import os
import base64

# --- CONFIG ---
st.set_page_config(page_title="E-Bike Market Intelligence", page_icon="⚡", layout="wide")

# --- FUNGSI UNTUK MERENDER GAMBAR LOKAL KE BACKGROUND ---
def get_base64_of_bin_file(bin_file):
    try:
        with open(bin_file, 'rb') as f:
            data = f.read()
        return base64.b64encode(data).decode()
    except:
        return None

# --- CSS REVISI ---
path_foto = os.path.join("assets", "Foto Sepeda Listrik.webp") 
bin_str = get_base64_of_bin_file(path_foto)

bg_style = f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@900&display=swap');

    .stApp {{
        background: linear-gradient(rgba(0, 0, 0, 0.8), rgba(0, 0, 0, 0.9)), 
                    url("data:image/webp;base64,{bin_str if bin_str else ""}");
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
    }}

    .main-title {{
        font-family: 'Inter', sans-serif !important;
        font-size: 85px !important; 
        font-weight: 900 !important;
        text-align: center !important;
        margin: 40px 0px 60px 0px !important;
        background: linear-gradient(to bottom, #ffffff 40%, #60a5fa 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        white-space: nowrap !important;
        letter-spacing: -1px !important; 
        text-transform: uppercase;
        line-height: 1.1 !important;
        filter: drop-shadow(0px 15px 25px rgba(0,0,0,0.6));
    }}

    div[data-testid="stMetric"] {{
        background: rgba(15, 23, 42, 0.92) !important;
        padding: 15px !important;
        border-radius: 14px !important;
        border: 1px solid rgba(96, 165, 250, 0.25) !important;
    }}
    
    .section-header {{ 
        font-size: 24px; color: #ffffff; font-weight: 700; 
        margin-top: 35px; margin-bottom: 20px;
        background: rgba(96, 165, 250, 0.2);
        border-left: 6px solid #60a5fa; padding: 10px 20px;
        border-radius: 0 10px 10px 0;
        text-transform: uppercase;
    }}
</style>
"""
st.markdown(bg_style, unsafe_allow_html=True)

# --- FUNGSI HELPER ---
@st.cache_data(show_spinner=False)
def load_image_url(url):
    try:
        if not isinstance(url, str) or not url.startswith("http"): return None
        response = requests.get(url.strip(), headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
        return response.content if response.status_code == 200 else None
    except: return None

def clean_num(val):
    if pd.isna(val) or val == 0: return 0.0
    if isinstance(val, str):
        clean = val.replace('Rp', '').replace('.', '').replace(',', '').strip()
        return float(clean) if clean != "" else 0.0
    return float(val)

@st.cache_data
def load_data(category):
    if category == "Sepeda Listrik":
        filenames = ["sepeda listrik.csv", "Sepeda Listrik.csv", os.path.join("data", "sepeda listrik.csv")]
    else:
        filenames = ["sepeda lipat.csv", "Sepeda Lipat.csv", os.path.join("data", "sepeda lipat.csv")]
    
    df = pd.DataFrame()
    for f in filenames:
        if os.path.exists(f):
            df = pd.read_csv(f)
            break
    if df.empty: return df
    
    df.columns = [c.strip() for c in df.columns]
    col_map = {'Harga': ['Harga', 'price', 'Price'], 'Omset': ['Omset 30 Hari', 'Revenue', 'Omset'], 
               'Sold': ['Penjualan 30 Hari', 'Terjual', 'Sold'], 'Rating': ['Rating', 'Stars']}
    
    for key, variants in col_map.items():
        found = next((v for v in variants if v in df.columns), None)
        df[f'{key}_Clean'] = df[found].apply(clean_num) if found else 0.0
    
    # Tambahkan Kolom Segment saat Load Data
    df['Segment'] = pd.cut(df['Harga_Clean'], 3, labels=['Entry', 'Mid', 'Premium'])
    return df

# --- SIDEBAR ---
with st.sidebar:
    # --- REVISI: JUDUL MARKET FILTER DI SINI (UKURAN 45PX) ---
    st.markdown("""
        <h1 style='font-size: 45px; color: white; font-weight: 900; line-height: 1.1; margin-bottom: 25px; text-transform: uppercase;'>
            MARKET FILTER
        </h1>
    """, unsafe_allow_html=True)

    category_choice = st.selectbox("Pilih Kategori", ["Sepeda Listrik", "Sepeda Lipat"])
    df = load_data(category_choice)
    
    if not df.empty:
        # --- FILTER BARU: SEGMENT ---
        all_segments = df['Segment'].unique().tolist()
        selected_segments = st.multiselect("Pilih Segmen Harga", all_segments, default=all_segments)
        
        toko_col = 'Nama Toko' if 'Nama Toko' in df.columns else df.columns[1]
        selected_shops = st.multiselect("Pilih Toko", sorted(df[toko_col].unique()))
        
        min_p, max_p = int(df['Harga_Clean'].min()), int(df['Harga_Clean'].max())
        price_range = st.slider("Rentang Harga (Rp)", min_p, max_p, (min_p, max_p))
        min_rating = st.slider("Minimal Rating ⭐", 0.0, 5.0, 4.0, 0.5)

# --- MAIN PAGE ---
if df.empty:
    st.error(f"❌ File CSV '{category_choice}' tidak ditemukan!")
else:
    # --- APPLY FILTERS ---
    mask = (df['Harga_Clean'].between(price_range[0], price_range[1])) & \
           (df['Rating_Clean'] >= min_rating) & \
           (df['Segment'].isin(selected_segments))
    
    if selected_shops: 
        mask = mask & (df[toko_col].isin(selected_shops))
        
    df_filtered = df[mask]

    st.markdown(f"<div class='main-title'>⚡ {category_choice.upper()} MARKET INTELLIGENCE</div>", unsafe_allow_html=True)

    # 1. METRICS
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Revenue", f"Rp {df_filtered['Omset_Clean'].sum():,.0f}")
    m2.metric("Units Sold", f"{int(df_filtered['Sold_Clean'].sum()):,} Pcs")
    m3.metric("Avg. Price", f"Rp {df_filtered['Harga_Clean'].mean():,.0f}")
    m4.metric("Active Listings", len(df_filtered))

    # 2. MARKET OVERVIEW
    st.markdown("<div class='section-header'>📊 Market Overview</div>", unsafe_allow_html=True)
    c1, c2 = st.columns([2, 1])
    
    with c1:
        fig = px.scatter(df_filtered, x="Harga_Clean", y="Sold_Clean", size="Sold_Clean", 
                         color="Rating_Clean", hover_name=df_filtered.columns[0], template="plotly_dark",
                         color_continuous_scale="Viridis", title="Korelasi Harga & Penjualan")
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="white")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig_pie = px.pie(df_filtered, names='Segment', hole=0.5, template="plotly_dark", title="Distribusi Segmen Terfilter")
        fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', showlegend=True)
        st.plotly_chart(fig_pie, use_container_width=True)

    # 3. DEEP ANALYSIS
    st.markdown("<div class='section-header'>🔍 Deep Analysis & Segmentation</div>", unsafe_allow_html=True)
    ana1, ana2 = st.columns(2)
    
    with ana1:
        rev_data = df_filtered.groupby('Segment', observed=True)['Omset_Clean'].sum().reset_index()
        fig_rev = px.bar(rev_data, x='Segment', y='Omset_Clean', color='Segment', template="plotly_dark", title="Revenue per Segmen")
        fig_rev.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_rev, use_container_width=True)
        
    with ana2:
        store_perf = df_filtered.groupby(toko_col)['Omset_Clean'].sum().nlargest(10).reset_index()
        fig_store = px.bar(store_perf, x='Omset_Clean', y=toko_col, orientation='h', template="plotly_dark", title="Top 10 Stores by Revenue")
        fig_store.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_store, use_container_width=True)

    # 4. GALLERY
    st.markdown("<div class='section-header'>🏆 Top Sellers Gallery</div>", unsafe_allow_html=True)
    top_10 = df_filtered.nlargest(10, 'Sold_Clean')
    col_img = next((c for c in ['Gambar', 'Gambar Produk', 'Image'] if c in top_10.columns), None)
    
    rows = st.columns(5)
    for i, (_, item) in enumerate(top_10.iterrows()):
        with rows[i % 5]:
            if col_img:
                img_data = load_image_url(item[col_img])
                if img_data: st.image(img_data, use_container_width=True)
            
            st.markdown(f"""
                <div class="gallery-card">
                    <p style='font-size:12px; font-weight:bold; color:#ddd; margin-bottom:5px;'>{str(item.iloc[0])[:40]}...</p>
                    <h4 style='color:#60a5fa; margin:0;'>Rp {item['Harga_Clean']:,.0f}</h4>
                    <p style='font-size:11px; color:#999;'>Terjual: {int(item['Sold_Clean'])}</p>
                </div>
            """, unsafe_allow_html=True)

    st.markdown("<br><hr><center style='color:white; opacity:0.5;'>E-Bike Intelligence Hub © 2026</center>", unsafe_allow_html=True)