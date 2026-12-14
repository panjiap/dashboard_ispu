import os
import pandas as pd
import plotly.express as px
import streamlit as st

# 1. KONFIGURASI HALAMAN
st.set_page_config(
    page_title="Dashboard Katalog Data KLH/BPLH 2026",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling CSS
st.markdown(
    """
    <style>
    .metric-container {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #2563EB;
        border-radius: 10px;
        padding: 12px 18px;
        margin-bottom: 15px;
    }
    .metric-title { color: #64748B; font-size: 0.85rem; font-weight: 600; }
    .metric-value { color: #0F172A; font-size: 1.8rem; font-weight: 700; }
    </style>
""",
    unsafe_allow_html=True,
)


# 2. LOAD DATA
@st.cache_data
def load_data():
  file_path = (
      "Daftar Keseluruhan Data Statistik Lingkungan Hidup KLH_BPLH Tahun 2026"
      " (5).xlsx"
  )
  if not os.path.exists(file_path):
    st.error(f"File '{file_path}' tidak ditemukan di folder dashboard.")
    st.stop()

  xls = pd.ExcelFile(file_path)
  df_prioritas = pd.read_excel(xls, "Statistik Prioritas")
  df_spasial = pd.read_excel(xls, "Spasial")
  df_umum = pd.read_excel(xls, "Umum Statistik")
  df_usulan = pd.read_excel(xls, "Usulan Perubahan Statistik")

  # Reading Master Sheet Data
  df_master = pd.read_excel(xls, "Daftar Data", header=1).dropna(
      how="all", subset=["Nama Data", "Produsen Data Eselon I"]
  )

  return df_prioritas, df_spasial, df_umum, df_usulan, df_master


df_prioritas, df_spasial, df_umum, df_usulan, df_master = load_data()

# 3. SIDEBAR FILTER
st.sidebar.title("🌿 Filter Dashboard")
eselon_list = sorted(
    [
        x
        for x in df_prioritas["Produsen Data Eselon I"].dropna().unique()
        if str(x) != "nan"
    ]
)
selected_eselon = st.sidebar.multiselect(
    "Pilih Eselon I:", eselon_list, default=eselon_list
)

# Apply Filter
df_prio_filtered = df_prioritas[
    df_prioritas["Produsen Data Eselon I"].isin(selected_eselon)
]
df_spasial_filtered = df_spasial[
    df_spasial["Produsen Data Eselon I"].isin(selected_eselon)
]

# HEADER
st.title("📊 Dashboard Katalog Data Statistik KLH/BPLH 2026")
st.caption(
    "Sistem Informasi Pengelolaan & Pemantauan Katalog Data Statistik Lingkungan"
    " Hidup"
)
st.markdown("---")

# 4. TAB NAVIGATION
tab1, tab2, tab3, tab4 = st.tabs([
    "1. Executive Summary",
    "2. Roadmap Pemutakhiran (2027-2029)",
    "3. Evaluasi & Redundansi",
    "4. Master Data Explorer",
])

# ==================== TAB 1 ====================
with tab1:
  col_m1, col_m2, col_m3, col_m4 = st.columns(4)
  with col_m1:
    st.markdown(
        f'<div class="metric-container"><div'
        " class=\"metric-title\">Statistik Prioritas</div><div"
        f' class="metric-value">{len(df_prio_filtered):,}</div></div>',
        unsafe_allow_html=True,
    )
  with col_m2:
    st.markdown(
        f'<div class="metric-container" style="border-left-color:'
        ' #059669;"><div class="metric-title">Data Spasial</div><div'
        f' class="metric-value">{len(df_spasial_filtered):,}</div></div>',
        unsafe_allow_html=True,
    )
  with col_m3:
    st.markdown(
        f'<div class="metric-container" style="border-left-color:'
        ' #D97706;"><div class="metric-title">Umum Statistik</div><div'
        f' class="metric-value">{len(df_umum):,}</div></div>',
        unsafe_allow_html=True,
    )
  with col_m4:
    st.markdown(
        f'<div class="metric-container" style="border-left-color:'
        ' #DC2626;"><div class="metric-title">Usulan Evaluasi</div><div'
        f' class="metric-value">{len(df_usulan):,}</div></div>',
        unsafe_allow_html=True,
    )

  col1, col2 = st.columns([1.2, 1])
  with col1:
    st.subheader("Top Eselon I (Statistik Prioritas)")
    prio_data = (
        df_prio_filtered["Produsen Data Eselon I"].value_counts().reset_index()
    )
    prio_data.columns = ["Eselon_I", "Count"]

    fig_prioritas = px.bar(
        prio_data.head(7),
        x="Count",
        y="Eselon_I",
        orientation="h",
        text="Count",
        color="Count",
        color_continuous_scale="Blues",
    )
    fig_prioritas.update_layout(
        height=380,
        xaxis_title="Jumlah Data",
        yaxis_title="",
        yaxis={"categoryorder": "total ascending"},
        margin=dict(l=10, r=20, t=20, b=30),
        showlegend=False,
    )
    fig_prioritas.update_traces(textposition="outside")
    st.plotly_chart(fig_prioritas, use_container_width=True)

  with col2:
    st.subheader("Komposisi Spasial (Prioritas vs Umum)")
    fig_spasial = px.pie(
        df_spasial_filtered,
        names="Prioritas/\nNon-Prioritas",
        hole=0.5,
        color_discrete_sequence=["#2563EB", "#10B981"],
    )
    fig_spasial.update_layout(
        height=380,
        margin=dict(l=20, r=20, t=20, b=30),
        legend=dict(
            orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5
        ),
    )
    fig_spasial.update_traces(textposition="inside", textinfo="percent+label")
    st.plotly_chart(fig_spasial, use_container_width=True)

# ==================== TAB 2 ====================
with tab2:
  st.subheader("Rencana Pemutakhiran Data (2027 - 2029)")
  st.write("Proyeksi kesiapan pemutakhiran data per tahun berdasarkan Eselon I")

  year_data = {
      "2027": df_prio_filtered[2027].value_counts().get("Ya", 0),
      "2028": df_prio_filtered[2028].value_counts().get("Ya", 0),
      "2029": df_prio_filtered[2029].value_counts().get("Ya", 0),
  }
  df_years = pd.DataFrame(
      list(year_data.items()), columns=["Tahun", "Jumlah_Data"]
  )

  fig_roadmap = px.bar(
      df_years,
      x="Tahun",
      y="Jumlah_Data",
      text="Jumlah_Data",
      color="Tahun",
      color_discrete_sequence=px.colors.qualitative.Set2,
      title="Target Jumlah Data Diproduksi per Tahun",
  )
  fig_roadmap.update_layout(height=400, showlegend=False)
  st.plotly_chart(fig_roadmap, use_container_width=True)

# ==================== TAB 3 ====================
with tab3:
  st.subheader("Evaluasi & Status Redundansi Data")

  c_red1, c_red2 = st.columns(2)
  with c_red1:
    fig_red = px.pie(
        df_usulan,
        names="Status Redundan",
        title="Status Redundansi Data",
        hole=0.4,
        color_discrete_map={"Tidak Redundan": "#10B981", "Redundan": "#EF4444"},
    )
    st.plotly_chart(fig_red, use_container_width=True)

  with c_red2:
    fig_usul = px.pie(
        df_usulan,
        names="Usul Perubahan",
        title="Pengajuan Usulan Perubahan Metadata",
        hole=0.4,
        color_discrete_map={"Tidak Usul": "#3B82F6", "Usul": "#F59E0B"},
    )
    st.plotly_chart(fig_usul, use_container_width=True)

  st.write("Daftar Usulan Perubahan Metadata & Redundansi:")
  st.dataframe(
      df_usulan[[
          "ID DDP",
          "Nama Data Prioritas",
          "Produsen Data Eselon I",
          "Status Redundan",
          "Usul Perubahan",
      ]].dropna(subset=["Nama Data Prioritas"]),
      use_container_width=True,
      hide_index=True,
  )

# ==================== TAB 4 ====================
with tab4:
  st.subheader("Explorer Master Data KLH/BPLH")

  search_keyword = st.text_input("🔍 Cari nama data atau ID DDP:", "")

  filtered_master = df_master.copy()
  if search_keyword:
    filtered_master = filtered_master[
        filtered_master["Nama Data"]
        .astype(str)
        .str.contains(search_keyword, case=False, na=False)
        | filtered_master["ID DDP"]
        .astype(str)
        .str.contains(search_keyword, case=False, na=False)
    ]

  cols_to_show = [
      "ID DDP",
      "Nama Data",
      "Jenis",
      "Produsen Data Eselon I",
      "Link Data di Portal Satu Data",
  ]
  available_cols = [c for c in cols_to_show if c in filtered_master.columns]

  st.dataframe(
      filtered_master[available_cols],
      column_config={
          "Link Data di Portal Satu Data": st.column_config.LinkColumn(
              "Link Portal", display_text="Buka Link"
          )
      },
      use_container_width=True,
      hide_index=True,
  )

  st.download_button(
      label="⬇️ Unduh Master Data Terfilter (CSV)",
      data=filtered_master.to_csv(index=False).encode("utf-8"),
      file_name="master_data_klh_2026.csv",
      mime="text/csv",
  )