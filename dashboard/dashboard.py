"""
Dashboard Analisis Bike Sharing Dataset
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

#  Page Config
st.set_page_config(
    page_title="Bike Sharing Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

#  Color Palette 
C_BLUE    = '#2563EB'
C_AMBER   = '#F59E0B'
C_GREEN   = '#10B981'
C_RED     = '#EF4444'
C_GRAY    = '#6B7280'

#  Load Data 
@st.cache_data
def load_data():
    df = pd.read_csv("dashboard/main_data.csv", parse_dates=['dteday'])
    return df

@st.cache_data
def load_hour_data():
    """Load and clean hour.csv"""
    df = pd.read_csv("data/hour.csv")
    df['dteday'] = pd.to_datetime(df['dteday'])
    season_map  = {1:'Spring',2:'Summer',3:'Fall',4:'Winter'}
    weather_map = {1:'Clear',2:'Mist/Cloudy',3:'Light Rain/Snow',4:'Heavy Rain/Snow'}
    weekday_map = {0:'Sunday',1:'Monday',2:'Tuesday',3:'Wednesday',
                   4:'Thursday',5:'Friday',6:'Saturday'}
    df['season_label']      = df['season'].map(season_map)
    df['weather_label']     = df['weathersit'].map(weather_map)
    df['weekday_label']     = df['weekday'].map(weekday_map)
    df['year_actual']       = df['yr'].map({0:2011,1:2012})
    df['workingday_label']  = df['workingday'].map({0:'Non-Working Day',1:'Working Day'})
    df['temp_actual']       = (df['temp'] * 41).round(1)
    df['hum_actual']        = (df['hum'] * 100).round(1)
    df['casual_pct']        = (df['casual'] / df['cnt'] * 100).round(1)
    df['registered_pct']    = (df['registered'] / df['cnt'] * 100).round(1)
    return df

day_df  = load_data()
hour_df = load_hour_data()

#  Sidebar 
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2972/2972185.png", width=80)
    st.title("Bike Sharing")
    st.markdown("**Dashboard Analisis Data**")
    st.markdown("---")

    st.subheader("Filter Data")
    year_filter = st.multiselect(
        "Tahun", options=[2011, 2012], default=[2011, 2012]
    )
    season_filter = st.multiselect(
        "Musim", options=['Spring','Summer','Fall','Winter'],
        default=['Spring','Summer','Fall','Winter']
    )
    weather_filter = st.multiselect(
        "Kondisi Cuaca",
        options=['Clear','Mist/Cloudy','Light Rain/Snow'],
        default=['Clear','Mist/Cloudy','Light Rain/Snow']
    )

    st.markdown("---")
    st.caption("Data: Capital Bikeshare, Washington D.C., 2011–2012")
    st.caption("Marhan Aristoteles Simanjuntak")

#  Apply Filters 
day_filtered  = day_df[
    (day_df['year_actual'].isin(year_filter)) &
    (day_df['season_label'].isin(season_filter)) &
    (day_df['weather_label'].isin(weather_filter))
]
hour_filtered = hour_df[
    (hour_df['year_actual'].isin(year_filter)) &
    (hour_df['season_label'].isin(season_filter)) &
    (hour_df['weather_label'].isin(weather_filter))
]

#  Header ───────────────────────────────────────────────────────────────────
st.title("Bike Sharing Analysis Dashboard")
st.markdown(
    "Analisis pola peminjaman sepeda di Washington D.C. berdasarkan dataset "
    "Capital Bikeshare System tahun **2011–2012**."
)
st.markdown("---")

#  KPI Cards 
col1, col2, col3, col4 = st.columns(4)

total_rentals   = day_filtered['cnt'].sum()
avg_daily       = day_filtered['cnt'].mean()
total_days      = len(day_filtered)
pct_registered  = (day_filtered['registered'].sum() / day_filtered['cnt'].sum() * 100) if total_rentals > 0 else 0

col1.metric("Total Peminjaman", f"{total_rentals:,.0f}")
col2.metric("Rata-rata / Hari", f"{avg_daily:,.0f}")
col3.metric("Total Hari Data", f"{total_days:,}")
col4.metric("% Pengguna Registered", f"{pct_registered:.1f}%")

st.markdown("---")

#  Tabs 
tab1, tab2, tab3, tab4 = st.tabs([
    "Pola Per Jam",
    "Pengaruh Cuaca",
    "Tren Bulanan",
    "Segmentasi Hari"
])


# TAB 1: POLA PER JAM

with tab1:
    st.subheader("Pola Peminjaman Sepeda per Jam: Hari Kerja vs Non-Kerja")
    st.markdown(
        "**Pertanyaan Bisnis 1:** Bagaimana pola rata-rata peminjaman sepeda per jam antara "
        "hari kerja dan hari non-kerja, dan jam berapa saja yang mencatat puncak tertinggi?"
    )

    hourly_pattern = hour_filtered.groupby(['workingday_label','hr'])['cnt'] \
        .mean().round(1).reset_index()
    hourly_pattern.columns = ['workingday_label','hr','mean_cnt']

    fig, axes = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
    fig.suptitle('Rata-rata Peminjaman per Jam — Hari Kerja vs Non-Kerja',
                 fontsize=13, fontweight='bold')

    groups = [
        ('Working Day',     C_BLUE,  'Hari Kerja (Senin–Jumat)'),
        ('Non-Working Day', C_AMBER, 'Hari Non-Kerja (Weekend/Holiday)')
    ]
    for ax, (label, color, title) in zip(axes, groups):
        sub = hourly_pattern[hourly_pattern['workingday_label'] == label]
        if sub.empty:
            ax.text(12, 200, 'No data', ha='center')
            continue
        ax.fill_between(sub['hr'], sub['mean_cnt'], alpha=0.15, color=color)
        ax.plot(sub['hr'], sub['mean_cnt'], color=color, linewidth=2.5,
                marker='o', markersize=4)
        peak = sub.nlargest(3, 'mean_cnt')
        for _, row in peak.iterrows():
            ax.annotate(f"{int(row['hr'])}:00\n({row['mean_cnt']:.0f})",
                        xy=(row['hr'], row['mean_cnt']),
                        xytext=(row['hr']+0.8, row['mean_cnt']+12),
                        fontsize=8, fontweight='bold', color=color,
                        arrowprops=dict(arrowstyle='->', color=color, lw=1.1))
        ax.set_title(title, fontsize=11, fontweight='semibold')
        ax.set_xlabel('Jam (0–23)', fontsize=9)
        ax.set_ylabel('Rata-rata Peminjaman', fontsize=9)
        ax.set_xticks(range(0, 24, 2))
        ax.set_xlim(-0.5, 23.5)
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y', alpha=0.35)
        ax.grid(axis='x', alpha=0.15)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

    # Heatmap
    st.markdown("#### Heatmap: Peminjaman per Jam & Hari dalam Seminggu")
    day_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    heatmap_data = hour_filtered.groupby(['weekday_label','hr'])['cnt'] \
        .mean().round(0).unstack()
    heatmap_data = heatmap_data.reindex(
        [d for d in day_order if d in heatmap_data.index]
    )

    if not heatmap_data.empty:
        fig2, ax2 = plt.subplots(figsize=(14, 4))
        sns.heatmap(heatmap_data, cmap='YlOrRd', annot=False,
                    linewidths=0.3, ax=ax2,
                    cbar_kws={'label': 'Rata-rata Peminjaman'})
        ax2.set_title('Heatmap: Rata-rata Peminjaman per Jam dan Hari', fontsize=12, fontweight='bold')
        ax2.set_xlabel('Jam', fontsize=9)
        ax2.set_ylabel('Hari', fontsize=9)
        ax2.set_xticklabels(range(len(heatmap_data.columns)), fontsize=7.5)
        ax2.set_yticklabels(ax2.get_yticklabels(), rotation=0)
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close()

    with st.expander("Insight Pertanyaan 1"):
        st.markdown("""
        - Hari kerja menunjukkan pola bahwa terdapat 3 jam peak
            yaitu pada jam 08:00 (pagi) dan 17:00–18:00 (sore)
        - Hari non-kerja menunjukkan pola 3 jam berturut dari jam 12:00–14:00
        - Rata-rata cnt pada hari kerja di sekitar ≈ 194/jam sedikit
            lebih tinggi dari hari non-kerja di sekitar ≈ 177/jam
        - Distribusi hari kerja jauh lebih terkonsentrasi di jam-jam spesifik, 
            sedangkan hari non-kerja lebih merata sepanjang siang
        """)


# TAB 2: PENGARUH CUACA

with tab2:
    st.subheader("Pengaruh Kondisi Cuaca terhadap Peminjaman Harian")
    st.markdown(
        "**Pertanyaan Bisnis 2:** Kondisi cuaca mana yang paling memengaruhi jumlah "
        "peminjaman, dan seberapa besar perbedaannya?"
    )

    weather_order  = ['Clear','Mist/Cloudy','Light Rain/Snow']
    colors_weather = [C_GREEN, C_AMBER, C_RED]
    weather_labels = ['Cerah (Clear)', 'Berkabut (Mist)', 'Hujan Ringan']

    weather_available = [w for w in weather_order if w in day_filtered['weather_label'].unique()]

    colA, colB = st.columns(2)

    with colA:
        fig3, ax3 = plt.subplots(figsize=(6, 5))
        weather_avg = day_filtered.groupby('weather_label')['cnt'].median()
        vals  = [weather_avg.get(w, 0) for w in weather_order]
        cols  = colors_weather
        bars  = ax3.bar(weather_labels[:len(vals)], vals,
                        color=cols[:len(vals)], width=0.55,
                        edgecolor='white', linewidth=1.2)
        for bar, val in zip(bars, vals):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 50,
                     f'{val:,.0f}', ha='center', va='bottom',
                     fontsize=10, fontweight='bold')
        if vals[0] > 0:
            for i, val in enumerate(vals[1:], 1):
                diff = (val - vals[0]) / vals[0] * 100
                ax3.text(i, val - 180,
                         f'{diff:.1f}%\nvs Cerah',
                         ha='center', va='top', fontsize=8.5,
                         color='white', fontweight='bold')
        ax3.set_title('Median Peminjaman per Kondisi Cuaca', fontsize=11, fontweight='semibold')
        ax3.set_ylabel('Median cnt / Hari', fontsize=9)
        ax3.set_ylim(0, max(vals) * 1.2 if vals else 6000)
        ax3.spines[['top','right']].set_visible(False)
        ax3.grid(axis='y', alpha=0.4)
        plt.xticks(fontsize=8.5)
        plt.tight_layout()
        st.pyplot(fig3)
        plt.close()

    with colB:
        fig4, ax4 = plt.subplots(figsize=(6, 5))
        weather_data_box = [
            day_filtered[day_filtered['weather_label'] == w]['cnt'].values
            for w in weather_order
        ]
        weather_data_box = [d for d in weather_data_box if len(d) > 0]
        if weather_data_box:
            bp = ax4.boxplot(weather_data_box, patch_artist=True, widths=0.45,
                             medianprops=dict(color='white', linewidth=2.5))
            active_colors = [c for c, w in zip(colors_weather, weather_order)
                             if w in day_filtered['weather_label'].unique()]
            for patch, color in zip(bp['boxes'], active_colors):
                patch.set_facecolor(color); patch.set_alpha(0.8)
            for i, (data, color) in enumerate(zip(weather_data_box, active_colors), 1):
                jitter = np.random.normal(i, 0.07, size=len(data))
                ax4.scatter(jitter, data, alpha=0.25, s=12, color=color, zorder=2)
        active_labels = [l for l, w in zip(weather_labels, weather_order)
                         if w in day_filtered['weather_label'].unique()]
        ax4.set_xticklabels([l.split('(')[0].strip() for l in active_labels], fontsize=8.5)
        ax4.set_title('Distribusi cnt per Kondisi Cuaca', fontsize=11, fontweight='semibold')
        ax4.set_ylabel('Jumlah Peminjaman / Hari', fontsize=9)
        ax4.spines[['top','right']].set_visible(False)
        ax4.grid(axis='y', alpha=0.4)
        plt.tight_layout()
        st.pyplot(fig4)
        plt.close()

    # Korelasi cuaca
    st.markdown("# Korelasi Variabel Cuaca dengan Total Peminjaman")
    corr_cols = ['temp_actual','hum_actual','windspeed_actual','cnt']
    avail_corr = [c for c in corr_cols if c in day_filtered.columns]
    if len(avail_corr) > 1 and len(day_filtered) > 5:
        corr = day_filtered[avail_corr].corr()['cnt'].drop('cnt').sort_values()
        fig5, ax5 = plt.subplots(figsize=(7, 3))
        colors_corr = [C_RED if v < 0 else C_BLUE for v in corr.values]
        bars5 = ax5.barh(corr.index, corr.values, color=colors_corr,
                         height=0.5, edgecolor='white')
        for bar, val in zip(bars5, corr.values):
            ax5.text(val + (0.01 if val >= 0 else -0.01), bar.get_y() + bar.get_height()/2,
                     f'{val:.3f}', va='center', ha='left' if val >= 0 else 'right', fontsize=9)
        ax5.axvline(0, color='black', linewidth=0.8)
        ax5.set_xlabel('Korelasi Pearson dengan cnt', fontsize=9)
        ax5.set_title('Korelasi Variabel Cuaca vs Total Peminjaman', fontsize=10, fontweight='semibold')
        ax5.set_yticklabels(['Kelembapan (%)','Wind Speed (km/h)','Suhu Terasa (°C)'], fontsize=9)
        ax5.spines[['top','right']].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig5)
        plt.close()

    with st.expander("Insight Pertanyaan 2"):
        st.markdown("""
        - Cuaca cerah (Clear) menghasilkan rata-rata peminjaman tertinggi di sekitar ~4.876/hari
        - Cuaca berkabut (Mist/Cloudy) turun ~ 8 persen dibanding cerah ~4.496/hari
        - Hujan/salju ringan (Light Rain/Snow) turun drastis ~56% menjadi ~1.803/hari
        - Suhu memiliki korelasi positif paling kuat dengan cnt (r ≈ 0.63)
        - Kelembapan berkorelasi negatif (r ≈ -0.10) dengnan interpretasi dimana semakin lembap maka peminjaman sedikit turun
        - Tren menunjukkan peningkatan signifikan dari 2011 ke 2012 (~+64% secara keseluruhan)
        """)


# TAB 3: TREN BULANAN

with tab3:
    st.subheader("Tren Peminjaman Bulanan 2011–2012")

    monthly = day_filtered.groupby(['year_actual','mnth'])['cnt'].mean().reset_index()
    month_labels = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
                    7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
    monthly['month_str'] = monthly['mnth'].map(month_labels)

    fig6, ax6 = plt.subplots(figsize=(13, 5))
    palette = {2011: C_BLUE, 2012: C_AMBER}
    markers  = {2011: 'o', 2012: 's'}

    for yr in sorted(monthly['year_actual'].unique()):
        sub = monthly[monthly['year_actual'] == yr].sort_values('mnth')
        ax6.plot(sub['mnth'], sub['cnt'], color=palette.get(yr, C_GRAY),
                 linewidth=2.5, marker=markers.get(yr,'o'), markersize=7, label=str(yr))
        ax6.fill_between(sub['mnth'], sub['cnt'],
                         alpha=0.07, color=palette.get(yr, C_GRAY))

    ax6.set_xticks(range(1, 13))
    ax6.set_xticklabels(list(month_labels.values()))
    ax6.set_title('Tren Rata-rata Peminjaman per Bulan', fontsize=12, fontweight='bold')
    ax6.set_xlabel('Bulan', fontsize=9)
    ax6.set_ylabel('Rata-rata cnt / Hari', fontsize=9)
    ax6.legend(title='Tahun', fontsize=9)
    ax6.spines[['top','right']].set_visible(False)
    ax6.grid(alpha=0.3)
    ax6.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{int(x):,}'))
    plt.tight_layout()
    st.pyplot(fig6)
    plt.close()

    # Tren per musim
    st.markdown("#Rata-rata Peminjaman per Musim")
    season_stats = day_filtered.groupby('season_label')['cnt'].agg(['mean','median']).round(0)
    season_order = ['Spring','Summer','Fall','Winter']
    season_stats = season_stats.reindex([s for s in season_order if s in season_stats.index])

    fig7, ax7 = plt.subplots(figsize=(7, 4))
    season_colors = [C_GREEN, C_AMBER, C_RED, C_BLUE]
    ax7.bar(season_stats.index, season_stats['mean'],
            color=season_colors[:len(season_stats)], width=0.5,
            edgecolor='white', linewidth=1)
    for i, (idx, row) in enumerate(season_stats.iterrows()):
        ax7.text(i, row['mean'] + 50, f"{row['mean']:,.0f}",
                 ha='center', fontsize=10, fontweight='bold')
    ax7.set_title('Rata-rata Peminjaman per Musim', fontsize=11, fontweight='semibold')
    ax7.set_ylabel('Rata-rata cnt / Hari', fontsize=9)
    ax7.spines[['top','right']].set_visible(False)
    ax7.grid(axis='y', alpha=0.4)
    ax7.set_ylim(0, season_stats['mean'].max() * 1.18)
    plt.tight_layout()
    st.pyplot(fig7)
    plt.close()


# TAB 4: SEGMENTASI HARI (CLUSTERING)

with tab4:
    st.subheader("Segmentasi Hari Operasional (Analisis Lanjutan — Clustering)")
    st.markdown("""
    **Metode:** Manual Binning berdasarkan volume peminjaman (persentil ke-75 cnt) 
    dan kondisi cuaca → menghasilkan **4 segmen hari operasional**.
    """)

    # Clustering
    cluster_df = day_filtered[['dteday','cnt','casual_pct','registered_pct',
                                'weather_label','workingday_label','season_label',
                                'temp_actual','hum_actual']].copy()
    if len(cluster_df) > 4:
        p75 = cluster_df['cnt'].quantile(0.75)

        def assign_cluster(row):
            high = row['cnt'] >= p75
            good = row['weather_label'] == 'Clear'
            if high and good:       return 'A: Hari Puncak'
            elif high and not good: return 'B: Hari Sibuk Berawan'
            elif not high and good: return 'C: Hari Normal'
            else:                   return 'D: Hari Rendah'

        cluster_df['cluster'] = cluster_df.apply(assign_cluster, axis=1)
        cluster_colors = {
            'A: Hari Puncak'       : C_GREEN,
            'B: Hari Sibuk Berawan': C_BLUE,
            'C: Hari Normal'       : C_AMBER,
            'D: Hari Rendah'       : C_RED
        }

        # Ringkasan cluster
        cluster_summary = cluster_df.groupby('cluster').agg(
            Jumlah_Hari=('cnt','count'),
            Median_cnt=('cnt','median'),
            Mean_cnt=('cnt','mean'),
            Median_Casual_pct=('casual_pct','median'),
            Median_Suhu=('temp_actual','median')
        ).round(1)
        cluster_summary.columns = ['Jumlah Hari','Median cnt','Rata-rata cnt',
                                    'Median Casual (%)','Median Suhu (°C)']
        st.dataframe(cluster_summary, use_container_width=True)

        col_cl1, col_cl2 = st.columns(2)

        with col_cl1:
            # Scatter plot
            fig8, ax8 = plt.subplots(figsize=(6, 5))
            for cluster, color in cluster_colors.items():
                sub = cluster_df[cluster_df['cluster'] == cluster]
                if sub.empty: continue
                ax8.scatter(sub['casual_pct'], sub['cnt'], c=color,
                            s=sub['temp_actual']*2.5+8, alpha=0.55,
                            label=cluster[:14], edgecolors='white', linewidth=0.5)
            ax8.set_xlabel('Proporsi Pengguna Casual (%)', fontsize=9)
            ax8.set_ylabel('Total Peminjaman (cnt)', fontsize=9)
            ax8.set_title('Distribusi Cluster\n(ukuran bubble = suhu °C)',
                          fontsize=10, fontweight='semibold')
            ax8.legend(fontsize=7.5, loc='upper left')
            ax8.spines[['top','right']].set_visible(False)
            ax8.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f'{int(x):,}'))
            plt.tight_layout()
            st.pyplot(fig8)
            plt.close()

        with col_cl2:
            # Pie chart jumlah hari
            fig9, ax9 = plt.subplots(figsize=(6, 5))
            cluster_counts = cluster_df['cluster'].value_counts().sort_index()
            wedge_colors   = [cluster_colors[c] for c in cluster_counts.index]
            wedges, texts, autotexts = ax9.pie(
                cluster_counts.values,
                labels=[c.split(':')[1].strip() for c in cluster_counts.index],
                autopct='%1.1f%%',
                colors=wedge_colors,
                startangle=90,
                pctdistance=0.8,
                textprops={'fontsize': 9}
            )
            for at in autotexts:
                at.set_fontweight('bold')
                at.set_color('white')
            ax9.set_title('Proporsi Hari per Cluster', fontsize=10, fontweight='semibold')
            plt.tight_layout()
            st.pyplot(fig9)
            plt.close()

        # Distribusi cluster per musim
        st.markdown("# Distribusi Cluster per Musim")
        crosstab = pd.crosstab(cluster_df['season_label'], cluster_df['cluster'])
        crosstab = crosstab.reindex(
            [s for s in ['Spring','Summer','Fall','Winter'] if s in crosstab.index]
        )
        fig10, ax10 = plt.subplots(figsize=(10, 4))
        crosstab.plot(kind='bar', ax=ax10, stacked=True,
                      color=[cluster_colors.get(c, C_GRAY) for c in crosstab.columns],
                      edgecolor='white', linewidth=0.8)
        ax10.set_title('Distribusi Cluster per Musim', fontsize=11, fontweight='semibold')
        ax10.set_xlabel('Musim', fontsize=9)
        ax10.set_ylabel('Jumlah Hari', fontsize=9)
        ax10.legend(fontsize=8, loc='upper right')
        ax10.spines[['top','right']].set_visible(False)
        ax10.set_xticklabels(ax10.get_xticklabels(), rotation=0)
        plt.tight_layout()
        st.pyplot(fig10)
        plt.close()

        with st.expander("Insight Segmentasi Hari"):
            st.markdown("""
            - Cluster A (Hari Puncak): ~19% hari dengan volume tinggi dan cuaca cerah. 
              Median cnt ≈7.100 dimana didominasi di musim Fall/Summer. Ini adalah hari dengan permintaan tertinggi sehingga memerlukan jumlah sepeda yang lebih banyak
            - Cluster B (Hari Sibuk Berawan): ~5% hari dimana volume tinggi tapi cuaca berkabut/mendung.
              Pengguna registered mendominasi. Hari berawan tidak mengurangin volume di hari kerja
            - Cluster C (Hari Normal): ~44% hari dimana volume rendah tapi cuaca cerah.
              Ini biasanya hari musim dingin atau Spring awal suhu masih dingin meskipun cerah
            - Cluster D (Hari Rendah): ~31% hari dimana volume rendah + cuaca buruk. 
              Proporsi casual sangat kecil. Hari-hari ini tidak memerlukan jumlah sepeda yang banyak
            """)
    else:
        st.warning("Data tidak cukup untuk clustering dengan filter yang dipilih.")

# Footer 
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:gray; font-size:12px;'>"
    "📊 Bike Sharing Dashboard | Marhan Aristoteles Simanjuntak | "
    "Data: Capital Bikeshare System, Washington D.C., 2011–2012"
    "</div>",
    unsafe_allow_html=True
)
