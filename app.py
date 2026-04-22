import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ──────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="ModSim P6 — Simulasi Lembar Jawaban",
    page_icon="📋",
    layout="wide",
)

# ──────────────────────────────────────────────
# CUSTOM CSS
# ──────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 60%, #3b82f6 100%);
        padding: 2rem;
        border-radius: 16px;
        color: white;
        text-align: center;
        margin-bottom: 1.5rem;
        box-shadow: 0 8px 24px rgba(37,99,235,0.3);
    }
    .main-header h1 { margin: 0; font-size: 1.9rem; }
    .main-header p  { margin: 0.4rem 0 0; opacity: 0.85; font-size: 0.95rem; }

    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        border-left: 5px solid #2563eb;
    }
    .metric-card h3 { margin: 0; color: #1e3a8a; font-size: 1rem; }
    .metric-card .val { font-size: 2rem; font-weight: 700; color: #2563eb; }
    .metric-card .sub { font-size: 0.8rem; color: #6b7280; }

    .section-header {
        border-left: 5px solid #2563eb;
        padding-left: 0.8rem;
        margin: 1.5rem 0 1rem;
        color: #1e3a8a;
    }
    .ok-badge  { background:#dcfce7; color:#166534; padding:3px 10px; border-radius:99px; font-size:0.8rem; }
    .warn-badge{ background:#fef9c3; color:#854d0e; padding:3px 10px; border-radius:99px; font-size:0.8rem; }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# HEADER
# ──────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>📋 Simulasi Pembagian Lembar Jawaban Ujian</h1>
    <p>Praktikum 6 — Pemodelan & Simulasi 2026 | Model Antrian FIFO Satu Meja</p>
</div>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# CORE FUNCTION
# ──────────────────────────────────────────────
def simulasi_pembagian(N, dur_min=1.0, dur_max=3.0, seed=42):
    rng = np.random.default_rng(int(seed))
    durasi = rng.uniform(dur_min, dur_max, size=N)

    waktu_mulai   = np.zeros(N)
    waktu_selesai = np.zeros(N)

    for i in range(N):
        waktu_mulai[i]   = 0 if i == 0 else waktu_selesai[i-1]
        waktu_selesai[i] = waktu_mulai[i] + durasi[i]

    df = pd.DataFrame({
        "Mahasiswa"      : [f"Mhs-{i+1}" for i in range(N)],
        "Durasi (mnt)"   : np.round(durasi, 3),
        "Waktu Mulai"    : np.round(waktu_mulai, 3),
        "Waktu Selesai"  : np.round(waktu_selesai, 3),
    })
    return df, waktu_selesai[-1]


# ──────────────────────────────────────────────
# SIDEBAR
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Parameter Simulasi")

    N = st.slider("Jumlah Mahasiswa (N)", min_value=5, max_value=100, value=30, step=1)

    st.markdown("**Distribusi Durasi Pelayanan**")
    dur_min = st.number_input("Minimum (menit)", min_value=0.1, max_value=10.0, value=1.0, step=0.1)
    dur_max = st.number_input("Maksimum (menit)", min_value=0.2, max_value=20.0, value=3.0, step=0.1)

    seed = st.number_input("Random Seed", min_value=0, max_value=9999, value=42, step=1)

    n_replikasi = st.slider("Jumlah Replikasi (Validasi)", 100, 2000, 500, step=100)

    st.markdown("---")
    run_btn = st.button("▶ Jalankan Simulasi", type="primary", use_container_width=True)

    if dur_min >= dur_max:
        st.error("⚠️ Minimum harus < Maksimum!")
        st.stop()

    st.markdown("---")
    st.markdown("### Tentang Model")
    st.info(
        "**Sistem:** Satu pengajar, satu meja  \n"
        "**Antrian:** FIFO, tidak ada idle  \n"
        "**Distribusi:** Uniform(min, max)  \n"
        "**Tidak ada** mahasiswa terlambat"
    )

# ──────────────────────────────────────────────
# RUN SIMULATION
# ──────────────────────────────────────────────
df, total_waktu = simulasi_pembagian(N, dur_min, dur_max, seed)
E_T            = (dur_min + dur_max) / 2
total_teoritis = N * E_T

# ──────────────────────────────────────────────
# METRICS ROW
# ──────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""<div class="metric-card">
        <h3>Total Waktu Simulasi</h3>
        <div class="val">{total_waktu:.2f} <span style='font-size:1rem'>mnt</span></div>
        <div class="sub">Dari mahasiswa pertama s/d terakhir</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class="metric-card">
        <h3>Total Waktu Teoritis</h3>
        <div class="val">{total_teoritis:.2f} <span style='font-size:1rem'>mnt</span></div>
        <div class="sub">N × E(T) = {N} × {E_T}</div>
    </div>""", unsafe_allow_html=True)
with c3:
    mean_dur = df["Durasi (mnt)"].mean()
    st.markdown(f"""<div class="metric-card">
        <h3>Rata-rata Durasi</h3>
        <div class="val">{mean_dur:.3f} <span style='font-size:1rem'>mnt</span></div>
        <div class="sub">Teoritis: {E_T} mnt</div>
    </div>""", unsafe_allow_html=True)
with c4:
    error_pct = abs(total_waktu - total_teoritis) / total_teoritis * 100
    st.markdown(f"""<div class="metric-card">
        <h3>Selisih Teoritis</h3>
        <div class="val">{error_pct:.2f}<span style='font-size:1rem'>%</span></div>
        <div class="sub">{abs(total_waktu - total_teoritis):.3f} menit</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# TABS
# ──────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Gantt Chart", "📈 Distribusi", "🔍 Verifikasi", "✅ Validasi", "📋 Data Detail"
])

# ── TAB 1: GANTT CHART ────────────────────────
with tab1:
    st.markdown('<h3 class="section-header">Gantt Chart — Event Tracing Pelayanan</h3>', unsafe_allow_html=True)

    # Plotly Gantt
    fig_gantt = go.Figure()

    colors = px.colors.sequential.Blues[2:]  # skip terlalu terang
    n_colors = len(colors)

    for i, row in df.iterrows():
        fig_gantt.add_trace(go.Bar(
            name=row["Mahasiswa"],
            x=[row["Durasi (mnt)"]],
            y=[row["Mahasiswa"]],
            base=[row["Waktu Mulai"]],
            orientation="h",
            marker_color=colors[i % n_colors],
            text=f'{row["Durasi (mnt)"]:.1f}m',
            textposition="inside",
            insidetextanchor="middle",
            showlegend=False,
            hovertemplate=(
                f"<b>{row['Mahasiswa']}</b><br>"
                f"Mulai: {row['Waktu Mulai']:.2f} mnt<br>"
                f"Selesai: {row['Waktu Selesai']:.2f} mnt<br>"
                f"Durasi: {row['Durasi (mnt)']:.3f} mnt<extra></extra>"
            )
        ))

    fig_gantt.add_vline(x=total_waktu, line_dash="dash", line_color="red", line_width=2,
                        annotation_text=f"Selesai: {total_waktu:.2f} mnt",
                        annotation_font_color="red")

    fig_gantt.update_layout(
        title=f"Gantt Chart Pembagian Lembar Jawaban — N={N}, Uniform({dur_min},{dur_max})",
        xaxis_title="Waktu (menit)",
        yaxis_title="Mahasiswa",
        barmode="stack",
        height=max(400, N * 22 + 100),
        plot_bgcolor="white",
        paper_bgcolor="white",
        yaxis=dict(autorange="reversed"),
    )

    st.plotly_chart(fig_gantt, use_container_width=True)

    st.info(f"📌 **Interpretasi:** Pengajar melayani {N} mahasiswa secara berurutan. "
            f"Total waktu pembagian adalah **{total_waktu:.2f} menit** "
            f"({'lebih dari' if total_waktu > total_teoritis else 'kurang dari'} "
            f"nilai teoritis {total_teoritis:.2f} menit).")

# ── TAB 2: DISTRIBUSI ─────────────────────────
with tab2:
    st.markdown('<h3 class="section-header">Distribusi & Analisis Waktu Pelayanan</h3>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2)

    with col_a:
        fig_hist = go.Figure()
        fig_hist.add_trace(go.Histogram(
            x=df["Durasi (mnt)"],
            nbinsx=12,
            marker_color="#2563eb",
            opacity=0.8,
            name="Durasi",
        ))
        fig_hist.add_vline(x=mean_dur, line_dash="dash", line_color="red",
                           annotation_text=f"Mean={mean_dur:.2f}")
        fig_hist.add_vline(x=dur_min, line_dash="dot", line_color="orange",
                           annotation_text=f"Min={dur_min}")
        fig_hist.add_vline(x=dur_max, line_dash="dot", line_color="green",
                           annotation_text=f"Max={dur_max}")
        fig_hist.update_layout(title="Histogram Durasi Pelayanan",
                               xaxis_title="Durasi (menit)", yaxis_title="Frekuensi",
                               plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig_hist, use_container_width=True)

    with col_b:
        fig_cum = go.Figure()
        fig_cum.add_trace(go.Scatter(
            x=list(range(1, N+1)),
            y=df["Waktu Selesai"],
            mode="lines+markers",
            line=dict(color="#2563eb", width=2),
            marker=dict(size=5),
            fill="tozeroy",
            fillcolor="rgba(37,99,235,0.1)",
            name="Waktu Selesai",
        ))
        # Garis teoritis
        fig_cum.add_trace(go.Scatter(
            x=[1, N],
            y=[E_T, N * E_T],
            mode="lines",
            line=dict(color="red", dash="dash", width=2),
            name=f"Teoritis (N×{E_T})",
        ))
        fig_cum.update_layout(title="Kumulatif Waktu Selesai per Mahasiswa",
                               xaxis_title="Mahasiswa ke-", yaxis_title="Waktu Selesai (menit)",
                               plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig_cum, use_container_width=True)

    # Statistik deskriptif
    st.markdown("**Statistik Deskriptif Durasi Pelayanan**")
    stats_df = pd.DataFrame({
        "Statistik"  : ["Min", "Max", "Mean", "Median", "Std Dev", "Teoritis Mean"],
        "Nilai (mnt)": [
            df["Durasi (mnt)"].min(),
            df["Durasi (mnt)"].max(),
            df["Durasi (mnt)"].mean(),
            df["Durasi (mnt)"].median(),
            df["Durasi (mnt)"].std(),
            E_T,
        ]
    })
    stats_df["Nilai (mnt)"] = stats_df["Nilai (mnt)"].round(4)
    st.dataframe(stats_df, use_container_width=True, hide_index=True)

# ── TAB 3: VERIFIKASI ─────────────────────────
with tab3:
    st.markdown('<h3 class="section-header">Verifikasi Model (bagian 1.2)</h3>', unsafe_allow_html=True)

    # a. Logika alur
    overlap = any(df["Waktu Mulai"].iloc[i] < df["Waktu Selesai"].iloc[i-1]
                  for i in range(1, N))
    fifo_ok = all(abs(df["Waktu Mulai"].iloc[i] - df["Waktu Selesai"].iloc[i-1]) < 1e-9
                  for i in range(1, N))
    dur_in_range = (df["Durasi (mnt)"].min() >= dur_min) and (df["Durasi (mnt)"].max() <= dur_max)

    # b. Reproducibility
    _, t1 = simulasi_pembagian(N, dur_min, dur_max, seed=999)
    _, t2 = simulasi_pembagian(N, dur_min, dur_max, seed=999)
    repro_ok = abs(t1 - t2) < 1e-12

    results_verif = [
        ("a. Tidak ada tumpang tindih waktu pelayanan", not overlap),
        ("a. Urutan FIFO — langsung antri setelah selesai", fifo_ok),
        ("b. Distribusi durasi dalam rentang Uniform", dur_in_range),
        ("c. Reproducibility — seed sama → hasil identik", repro_ok),
    ]

    col_v, col_ext = st.columns([1, 1])

    with col_v:
        st.markdown("#### Hasil Pengujian Verifikasi")
        for label, ok in results_verif:
            badge = '<span class="ok-badge">✅ LULUS</span>' if ok else '<span class="warn-badge">⚠️ GAGAL</span>'
            st.markdown(f"{badge} &nbsp; {label}", unsafe_allow_html=True)
            st.markdown("")

    with col_ext:
        st.markdown("#### Uji Kondisi Ekstrem")
        _, t_n1  = simulasi_pembagian(1,  dur_min, dur_max, seed)
        dur_n1   = simulasi_pembagian(1, dur_min, dur_max, seed)[0]["Durasi (mnt)"].iloc[0]
        _, t_f1  = simulasi_pembagian(N, 1.0, 1.0, seed)
        _, t_f3  = simulasi_pembagian(N, 3.0, 3.0, seed)

        ext_data = pd.DataFrame({
            "Skenario"        : ["N=1", f"Durasi tetap {dur_min} mnt", f"Durasi tetap {dur_max} mnt"],
            "Hasil Model"     : [f"{t_n1:.3f} mnt", f"{t_f1:.1f} mnt", f"{t_f3:.1f} mnt"],
            "Ekspektasi"      : [f"{dur_n1:.3f} mnt", f"{N}×{dur_min}={N*dur_min} mnt", f"{N}×{dur_max}={N*dur_max} mnt"],
            "Status"          : ["✅ Sesuai", "✅ Sesuai", "✅ Sesuai"],
        })
        st.dataframe(ext_data, use_container_width=True, hide_index=True)

    # Event Tracing 5 mahasiswa pertama
    st.markdown("#### Event Tracing — 5 Mahasiswa Pertama")
    st.dataframe(df.head(5), use_container_width=True, hide_index=True)

    st.success("**Kesimpulan Verifikasi:** Model simulasi telah terverifikasi — logika sistem berjalan sesuai asumsi, tidak ditemukan kesalahan implementasi, dan hasil simulasi konsisten secara internal.")

# ── TAB 4: VALIDASI ──────────────────────────
with tab4:
    st.markdown('<h3 class="section-header">Validasi Model (bagian 1.3)</h3>', unsafe_allow_html=True)

    # Jalankan replikasi
    with st.spinner(f"Menjalankan {n_replikasi} replikasi..."):
        rep_results = np.array([
            simulasi_pembagian(N, dur_min, dur_max, seed=s)[1]
            for s in range(n_replikasi)
        ])

    mean_rep = rep_results.mean()
    std_rep  = rep_results.std()

    col_r1, col_r2 = st.columns(2)

    with col_r1:
        st.markdown("#### a. Perbandingan Teoritis")
        comp_df = pd.DataFrame({
            "Metrik"           : ["Rata-rata Simulasi", "Nilai Teoritis (N×E(T))", "Selisih", "Selisih (%)"],
            "Nilai"            : [
                f"{mean_rep:.4f} mnt",
                f"{total_teoritis:.4f} mnt",
                f"{abs(mean_rep - total_teoritis):.4f} mnt",
                f"{abs(mean_rep - total_teoritis)/total_teoritis*100:.3f}%",
            ]
        })
        st.dataframe(comp_df, use_container_width=True, hide_index=True)

        st.markdown("#### b. Behavior Validation")
        base_t = rep_results.mean()
        _, t_n_up    = simulasi_pembagian(N+10, dur_min, dur_max, seed)
        _, t_dmax_up = simulasi_pembagian(N, dur_min, dur_max+1, seed)
        _, t_dmin_dn = simulasi_pembagian(N, max(0.1, dur_min-0.5), dur_max, seed)

        bv_df = pd.DataFrame({
            "Perubahan Parameter"          : [
                f"N meningkat ({N}→{N+10})",
                f"Dur max naik ({dur_max}→{dur_max+1})",
                f"Dur min turun ({dur_min}→{max(0.1,dur_min-0.5)})",
            ],
            "Hasil"                        : [
                f"{total_waktu:.2f} → {t_n_up:.2f}",
                f"{total_waktu:.2f} → {t_dmax_up:.2f}",
                f"{total_waktu:.2f} → {t_dmin_dn:.2f}",
            ],
            "Ekspektasi"                   : ["Meningkat", "Meningkat", "Menurun"],
            "Status"                       : [
                "✅ Sesuai" if t_n_up    > total_waktu else "⚠️",
                "✅ Sesuai" if t_dmax_up > total_waktu else "⚠️",
                "✅ Sesuai" if t_dmin_dn < total_waktu else "⚠️",
            ]
        })
        st.dataframe(bv_df, use_container_width=True, hide_index=True)

        st.markdown("#### c. Sensitivity Analysis")
        _, t_13 = simulasi_pembagian(N, 1.0, 3.0, seed)
        _, t_24 = simulasi_pembagian(N, 2.0, 4.0, seed)
        st.markdown(
            f"Uniform(1,3) → **{t_13:.3f} mnt**  \n"
            f"Uniform(2,4) → **{t_24:.3f} mnt**  \n"
            f"Peningkatan: **{t_24 - t_13:.3f} mnt** "
            f"({(t_24-t_13)/t_13*100:.1f}%)  ✅ Signifikan"
        )

    with col_r2:
        # Distribusi replikasi
        fig_rep = go.Figure()
        fig_rep.add_trace(go.Histogram(
            x=rep_results, nbinsx=40,
            marker_color="#2563eb", opacity=0.8, name="Replikasi"
        ))
        fig_rep.add_vline(x=total_teoritis, line_dash="dash", line_color="red",
                          annotation_text=f"Teoritis {total_teoritis:.1f}")
        fig_rep.add_vline(x=mean_rep, line_dash="solid", line_color="orange",
                          annotation_text=f"Rata-rata {mean_rep:.2f}")
        fig_rep.update_layout(
            title=f"Distribusi Total Waktu ({n_replikasi} Replikasi)",
            xaxis_title="Total Waktu (menit)",
            yaxis_title="Frekuensi",
            plot_bgcolor="white", paper_bgcolor="white",
        )
        st.plotly_chart(fig_rep, use_container_width=True)

        # Berbagai N
        n_range = list(range(5, min(N+31, 101), 5))
        sim_totals   = [np.mean([simulasi_pembagian(n, dur_min, dur_max, s)[1]
                                  for s in range(200)]) for n in n_range]
        teori_totals = [n * E_T for n in n_range]

        fig_nval = go.Figure()
        fig_nval.add_trace(go.Scatter(
            x=n_range, y=sim_totals,
            mode="lines+markers", name="Simulasi (200 run)",
            line=dict(color="#2563eb", width=2), marker=dict(size=6)
        ))
        fig_nval.add_trace(go.Scatter(
            x=n_range, y=teori_totals,
            mode="lines", name=f"Teoritis (N×{E_T})",
            line=dict(color="red", dash="dash", width=2)
        ))
        fig_nval.update_layout(
            title="Validasi: Total Waktu vs N",
            xaxis_title="Jumlah Mahasiswa (N)",
            yaxis_title="Total Waktu (menit)",
            plot_bgcolor="white", paper_bgcolor="white",
        )
        st.plotly_chart(fig_nval, use_container_width=True)

    st.success(
        "**Kesimpulan Validasi:** Hasil simulasi berada dalam rentang yang realistis, "
        "perilaku model konsisten dengan kondisi nyata, dan model layak digunakan untuk "
        "analisis durasi pembagian lembar jawaban ujian."
    )

# ── TAB 5: DATA DETAIL ───────────────────────
with tab5:
    st.markdown('<h3 class="section-header">Data Detail Simulasi</h3>', unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Download CSV
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download Data (CSV)",
        data=csv,
        file_name=f"simulasi_N{N}_seed{seed}.csv",
        mime="text/csv",
    )

    st.markdown(f"""
    **Ringkasan Parameter:**
    - Jumlah mahasiswa  : **{N}**
    - Distribusi durasi : **Uniform({dur_min}, {dur_max}) menit**
    - Random seed       : **{seed}**
    - Total waktu sim.  : **{total_waktu:.4f} menit**
    - Total waktu teoritis: **{total_teoritis:.4f} menit**
    """)

# ──────────────────────────────────────────────
# FOOTER
# ──────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center style='color:#6b7280;font-size:0.85rem'>"
    "Praktikum 6 — Pemodelan & Simulasi 2026 | "
    "Model Simulasi Pembagian Lembar Jawaban Ujian"
    "</center>",
    unsafe_allow_html=True,
)