
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Hotel Performance Dashboard",
    page_icon="🏨",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp { background: #F3F6FB; }
.block-container { padding-top: 2rem; max-width: 1450px; }
[data-testid="stSidebar"] { background: #142746; }
[data-testid="stSidebar"] * { color: white; }

.hero {
    background: linear-gradient(120deg, #142746, #245B89);
    padding: 30px; border-radius: 18px; color: white;
    margin-bottom: 25px;
}
.hero h1 { color: white; font-size: 32px; margin: 5px 0; }
.hero p { color: #D9E8F8; margin-bottom: 0; }

div[data-testid="stMetric"] {
    background: white; padding: 20px;
    border: 1px solid #E1E8F0; border-radius: 15px;
    box-shadow: 0 4px 14px rgba(20,39,70,.05);
}
div[data-testid="stMetricLabel"] { color: #66758A; }
div[data-testid="stMetricValue"] {
    color: #183B67; font-weight: 800;
}
h2, h3 { color: #183B67; }
</style>
""", unsafe_allow_html=True)

def find_col(df, names):
    cols = {str(c).strip().lower(): c for c in df.columns}
    for name in names:
        if name.lower() in cols:
            return cols[name.lower()]
    return None

def fmt_num(n):
    return f"{n:,.2f}"

with st.sidebar:
    st.markdown("## 🏨 HOTEL ANALYTICS")
    st.caption("Booking & Revenue Intelligence")
    uploaded = st.file_uploader("Upload hotel CSV", type=["csv"])
    st.markdown("---")
    st.markdown("### Dashboard Menu")
    st.caption("Overview")
    st.caption("Cancellation Analysis")
    st.caption("ADR Analysis")
    st.caption("Booking Data")

st.markdown("""
<div class="hero">
    <div style="letter-spacing:2px;font-size:11px;color:#A9D4F5">
        HOTEL BUSINESS INTELLIGENCE
    </div>
    <h1>Hotel Performance Dashboard</h1>
    <p>Monitor reservations, cancellation trends, and daily room rates.</p>
</div>
""", unsafe_allow_html=True)

if uploaded is None:
    st.info("Upload file CSV melalui sidebar untuk menampilkan analisis hotel.")
    st.markdown("### Dashboard Overview")
    a, b, c = st.columns(3)
    a.info("**Booking Overview**\n\nTotal reservasi dan status booking.")
    b.info("**Cancellation Analysis**\n\nAnalisis tingkat pembatalan.")
    c.info("**ADR Insights**\n\nAnalisis rata-rata tarif kamar.")
    st.stop()

try:
    df = pd.read_csv(uploaded)
except Exception as e:
    st.error(f"File CSV gagal dibaca: {e}")
    st.stop()

if df.empty:
    st.warning("File CSV tidak memiliki data.")
    st.stop()

hotel_col = find_col(df, ["hotel", "hotel_name"])
cancel_col = find_col(df, ["is_canceled", "is_cancelled"])
adr_col = find_col(df, ["adr", "average_daily_rate"])
year_col = find_col(df, ["arrival_date_year", "arrival_year"])
segment_col = find_col(df, ["market_segment"])
deposit_col = find_col(df, ["deposit_type"])

data = df.copy()

if cancel_col:
    data["_cancel"] = (
        data[cancel_col].astype(str).str.strip().str.lower()
        .map({"1": 1, "0": 0, "yes": 1, "no": 0,
              "true": 1, "false": 0})
    )

if adr_col:
    data["_adr"] = pd.to_numeric(data[adr_col], errors="coerce")

if year_col:
    data["_year"] = pd.to_numeric(data[year_col], errors="coerce")

st.markdown("### 🔎 Filter Dashboard")
f1, f2 = st.columns(2)

with f1:
    if hotel_col:
        options = ["All Hotels"] + sorted(
            data[hotel_col].dropna().astype(str).unique().tolist()
        )
        selected_hotel = st.selectbox("Select Hotel", options)
    else:
        selected_hotel = "All Hotels"

with f2:
    if year_col and data["_year"].notna().any():
        years = ["All Years"] + sorted(
            data["_year"].dropna().astype(int).unique().tolist()
        )
        selected_year = st.selectbox("Select Year", years)
    else:
        selected_year = "All Years"

filtered = data.copy()

if hotel_col and selected_hotel != "All Hotels":
    filtered = filtered[
        filtered[hotel_col].astype(str) == selected_hotel
    ]

if year_col and selected_year != "All Years":
    filtered = filtered[filtered["_year"] == int(selected_year)]

total = len(filtered)
cancel_rate = None
avg_adr = None
completed_rate = None

if "_cancel" in filtered and filtered["_cancel"].notna().any():
    cancel_rate = filtered["_cancel"].mean() * 100
    completed_rate = 100 - cancel_rate

if "_adr" in filtered and filtered["_adr"].notna().any():
    avg_adr = filtered["_adr"].mean()

st.markdown("### 📊 Performance Overview")
k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Bookings", f"{total:,}")
k2.metric(
    "Cancellation Rate",
    f"{cancel_rate:.1f}%" if cancel_rate is not None else "N/A"
)
k3.metric(
    "Average ADR",
    fmt_num(avg_adr) if avg_adr is not None else "N/A"
)
k4.metric(
    "Completed Bookings",
    f"{completed_rate:.1f}%" if completed_rate is not None else "N/A"
)

st.markdown("---")
st.markdown("### 📈 Booking & Cancellation Analysis")

tab1, tab2, tab3 = st.tabs([
    "Cancellation", "ADR Analysis", "Booking Data"
])

with tab1:
    left, right = st.columns(2)

    with left:
        if hotel_col and "_cancel" in filtered:
            chart = (
                filtered.dropna(subset=["_cancel"])
                .groupby(hotel_col)["_cancel"].mean()
                .mul(100).reset_index(name="Rate")
            )
            fig = px.bar(
                chart, x=hotel_col, y="Rate",
                color=hotel_col, text_auto=".1f",
                title="Cancellation Rate by Hotel",
                color_discrete_sequence=["#245B89", "#65A6C9"]
            )
            fig.update_layout(
                showlegend=False, plot_bgcolor="white",
                paper_bgcolor="white", yaxis_title="Rate (%)",
                xaxis_title=""
            )
            st.plotly_chart(fig, use_container_width=True)

        elif "_cancel" in filtered:
            chart = pd.DataFrame({
                "Status": ["Not Cancelled", "Cancelled"],
                "Bookings": [
                    int((filtered["_cancel"] == 0).sum()),
                    int((filtered["_cancel"] == 1).sum())
                ]
            })
            fig = px.pie(
                chart, names="Status", values="Bookings",
                hole=0.55, title="Booking Status",
                color_discrete_sequence=["#245B89", "#E6A15A"]
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Kolom is_canceled tidak ditemukan.")

    with right:
        group_col = segment_col or deposit_col
        if group_col and "_cancel" in filtered:
            chart = (
                filtered.dropna(subset=["_cancel"])
                .groupby(group_col)["_cancel"].mean()
                .mul(100).reset_index(name="Rate")
                .sort_values("Rate", ascending=True)
                .tail(12)
            )
            fig = px.bar(
                chart, x="Rate", y=group_col,
                orientation="h", text_auto=".1f",
                title=f"Cancellation by {group_col}",
                color_discrete_sequence=["#4B83B5"]
            )
            fig.update_layout(
                plot_bgcolor="white", paper_bgcolor="white",
                xaxis_title="Rate (%)", yaxis_title=""
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Grafik segmen membutuhkan market_segment atau deposit_type.")

with tab2:
    if "_adr" in filtered and filtered["_adr"].notna().any():
        if year_col and filtered["_year"].notna().any():
            chart = (
                filtered.dropna(subset=["_adr", "_year"])
                .groupby("_year")["_adr"].mean().reset_index()
            )
            chart["_year"] = chart["_year"].astype(int).astype(str)
            fig = px.line(
                chart, x="_year", y="_adr", markers=True,
                title="Average Daily Rate by Year",
                labels={"_year": "Year", "_adr": "Average ADR"},
                color_discrete_sequence=["#245B89"]
            )
        else:
            fig = px.histogram(
                filtered.dropna(subset=["_adr"]),
                x="_adr", nbins=30,
                title="ADR Distribution",
                labels={"_adr": "Average Daily Rate"},
                color_discrete_sequence=["#4B83B5"]
            )

        fig.update_layout(
            plot_bgcolor="white", paper_bgcolor="white"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Kolom adr tidak ditemukan.")

with tab3:
    st.markdown(f"**Records:** {len(filtered):,}")
    st.dataframe(
        filtered.drop(
            columns=["_cancel", "_adr", "_year"],
            errors="ignore"
        ).head(200),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Filtered Data",
        filtered.drop(
            columns=["_cancel", "_adr", "_year"],
            errors="ignore"
        ).to_csv(index=False).encode("utf-8"),
        file_name="hotel_data_filtered.csv",
        mime="text/csv"
    )

st.markdown("---")
st.caption("Hotel Performance Dashboard | Hotel Booking Analytics")

