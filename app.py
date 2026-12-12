import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard_data import daily_totals, hourly_profile, load_data, shift_totals, weekly_forecast

st.set_page_config(page_title="Ramalan Transaksi Outlet", layout="wide")
forecast, profile, metadata = st.cache_data(load_data)()
methods = {method["key"]: method for method in metadata["models"]}
selected = metadata["selected"]

st.title("Ramalan Transaksi Outlet")
st.caption("Simulasi perencanaan shift berdasarkan empat minggu uji pada September 2025.")

outlet_col, week_col = st.columns([1, 2])
with outlet_col:
    outlet = st.selectbox("Outlet", sorted(forecast["outlet"].unique()))
with week_col:
    origins = sorted(forecast["origin"].unique(), reverse=True)
    origin = st.selectbox(
        "Periode 7 hari",
        origins,
        format_func=lambda start: f"{start:%d/%m/%Y} – {start + pd.Timedelta(days=6):%d/%m/%Y}",
    )

week = weekly_forecast(forecast, outlet, origin)
dates = pd.DatetimeIndex(sorted(week["date"].unique()))
cutoff = origin - pd.Timedelta(days=1)
st.caption(f"Riwayat yang tersedia saat ramalan dibuat berakhir pada {cutoff:%d/%m/%Y}.")
planning, evaluation = st.tabs(["Rencana Shift", "Evaluasi Model"])

with planning:
    st.subheader("Perkiraan transaksi per shift")
    st.caption(f"Metode pilihan berdasarkan MAE validasi: {methods[selected]['label']}.")
    shifts = shift_totals(week, selected)
    total_col, hourly_col = st.columns(2)
    total_col.metric("Perkiraan transaksi 7 hari", f"{shifts['Total'].sum():.1f}")
    hourly_col.metric("Rata-rata ramalan per jam buka", f"{week[selected].mean():.2f}")

    table = shifts.reset_index()
    table["Tanggal"] = table["Tanggal"].dt.strftime("%d/%m/%Y")
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            column: st.column_config.NumberColumn(format="%.1f")
            for column in ["Pagi", "Siang", "Malam", "Total"]
        },
    )
    st.download_button(
        "Unduh perkiraan shift (CSV)",
        table.to_csv(index=False, float_format="%.2f"),
        file_name=f"perkiraan-shift-{outlet}-{origin:%Y-%m-%d}.csv",
        mime="text/csv",
    )
    st.caption("Pagi 07.00–10.59 · Siang 11.00–16.59 · Malam 17.00–22.59. Setiap total hanya mencakup jam buka outlet.")
    st.info("Baseline terpilih memberi ramalan yang sama untuk setiap jam buka dalam satu outlet pada minggu yang dipilih. Gunakan pola historis di bawah untuk melihat jam yang biasanya ramai. Penentuan jumlah staf memerlukan data kapasitas layanan.")

    st.subheader("Pola transaksi historis")
    st.caption("Rata-rata per hari dalam seminggu dan jam, dihitung dari transaksi sebelum periode ramalan.")
    heat = hourly_profile(profile, outlet, origin, dates)
    history_chart = go.Figure(
        go.Heatmap(
            x=heat.columns.tolist(),
            y=[f"{hour:02d}.00" for hour in heat.index],
            z=heat.to_numpy(),
            colorscale=[[0, "#edf5ee"], [0.45, "#68ac91"], [1, "#17483e"]],
            colorbar={"title": "Transaksi"},
            hoverongaps=False,
            hovertemplate="%{x}, %{y}<br>Rata-rata %{z:.2f} transaksi<extra></extra>",
        )
    )
    history_chart.update_layout(height=450, margin=dict(l=0, r=0, t=12, b=0), plot_bgcolor="#e9e9e9")
    history_chart.update_yaxes(autorange="reversed", dtick=1)
    st.plotly_chart(history_chart, width="stretch")
    st.caption("Kotak abu-abu menunjukkan jam di luar jadwal buka outlet.")

with evaluation:
    st.subheader("Perbandingan metode")
    st.caption("Hasil gabungan tiga outlet. Model dipilih dari validasi. Data uji September digunakan untuk mengukur hasil setelah pemilihan.")
    metric_table = pd.DataFrame(metadata["models"]).sort_values("mae_validation")
    metric_table["Dipilih"] = metric_table["key"].eq(selected).map({True: "Ya", False: ""})
    metric_labels = {
        "label": "Metode",
        "kind": "Jenis",
        "mae_validation": "MAE validasi/jam",
        "mae_hour": "MAE uji/jam",
        "rmse_hour": "RMSE uji/jam",
        "bias_hour": "Bias uji/jam",
        "mae_shift": "MAE uji/shift",
        "mape_shift": "MAPE uji/shift (%)",
    }
    st.dataframe(
        metric_table[list(metric_labels) + ["Dipilih"]].rename(columns=metric_labels),
        hide_index=True,
        width="stretch",
        column_config={
            metric_labels[column]: st.column_config.NumberColumn(format="%.2f")
            for column in list(metric_labels)[2:]
        },
    )
    st.caption("Bias positif berarti ramalan rata-rata terlalu tinggi. MAPE per shift hanya dihitung saat total transaksi aktual lebih dari nol.")
    st.subheader("Transaksi aktual dan ramalan per hari")
    choices = list(methods)
    comparison = st.selectbox("Metode untuk grafik", choices, index=choices.index(selected), format_func=lambda key: methods[key]["label"])
    daily = daily_totals(week, comparison)
    chart = go.Figure()
    chart.add_trace(go.Scatter(x=daily.index, y=daily["actual"], name="Aktual", mode="lines+markers", line={"color": "#273b58"}))
    chart.add_trace(go.Scatter(x=daily.index, y=daily[comparison], name="Ramalan", mode="lines+markers", line={"color": "#2b856e", "dash": "dash"}))
    chart.update_layout(yaxis_title="Transaksi", height=350, margin=dict(l=0, r=0, t=15, b=0), legend={"orientation": "h"})
    chart.update_xaxes(tickformat="%d/%m", dtick=86_400_000)
    chart.update_yaxes(rangemode="tozero")
    st.plotly_chart(chart, width="stretch")

st.divider()
st.caption(f"Sumber data: [Anonymous Transactional Dataset]({metadata['source']}). Data historis Januari–September 2025.")
