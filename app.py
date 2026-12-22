
from __future__ import annotations

import json
from pathlib import Path
from datetime import timedelta
from html import escape
from textwrap import wrap

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------------------------------------------------------------------------
# Page Config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="RetailPulse | Online Retail Analytics",
    page_icon=":material/insights:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Human, Accessible Design Tokens (WCAG AA Contrast)
# ---------------------------------------------------------------------------
PALETTE = {
    "canvas": "#F3F6F8",        # Warm neutral stone-white
    "surface": "#FFFFFF",       # Pure white cards
    "surface_alt": "#E9EEF2",   # Soft warm recessed background
    "ink": "#15293C",           # Deep warm charcoal (primary text)
    "ink_secondary": "#43556A", # Warm muted stone (secondary text, >7:1 contrast)
    "ink_muted": "#52657A",     # Subtle labels
    "border": "#D8E2E8",        # Soft hairline border
    "primary": "#16766A",       # Calm slate navy
    "secondary": "#395AA8",     # Grounded sage teal
    "warm": "#9A5B10",          # Muted ochre / amber
    "danger": "#BE444A",        # Muted brick red (cancellations)
    "neutral_series": "#64748B",
}
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
VARIABLE_LABELS = {"TotalPrice": "Transaction value (£)", "Quantity": "Quantity (units)", "UnitPrice": "Unit price (£)"}

DATA_PATH = Path(__file__).with_name("online_retail_cleaned.csv")
REPORT_PATH = Path(__file__).with_name("data_quality_report.json")

# Crisp Lucide-style 16px SVG icons (stroke-based, zero emojis)
ICONS = {
    "revenue": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="2" x2="12" y2="22"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    "orders": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"/><line x1="3" y1="6" x2="21" y2="6"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',
    "ticket": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="2"/><line x1="2" y1="10" x2="22" y2="10"/></svg>',
    "users": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "alert": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
    "calendar": '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
    "globe": '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>',
    "layers": '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "check": '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    "rows": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>',
    "copy": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>',
    "info": '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
}

# ---------------------------------------------------------------------------
# Dashboard styling is shared with the native Streamlit theme.
st.html("""
<style>
.kpi-card { padding: 0.9rem 0.2rem 0.8rem; min-height: 112px; }
.kpi-head { display:flex; align-items:center; justify-content:space-between; gap:0.4rem; }
.kpi-label { font-size:0.85rem; font-weight:600; color:#43556A; }
.kpi-icon { width:30px; height:30px; flex:0 0 30px; border-radius:8px; display:grid; place-items:center; background:var(--icon-bg); color:var(--icon-fg); }
.kpi-value { font-size:clamp(1.45rem,2.2vw,2rem); font-weight:700; letter-spacing:-0.035em; color:#15293C; font-variant-numeric:tabular-nums; line-height:1.25; margin-top:.65rem; }
.kpi-sub { font-size:.78rem; color:#52657A; margin-top:0.3rem; }
.kpi-card:hover .kpi-icon { transform:translateY(-2px); transition:transform 160ms ease; }
.section-heading { color:#15293C; font-size:1.05rem; font-weight:650; margin-bottom:0.15rem; }
.section-caption { color:#52657A; font-size:.85rem; line-height:1.4; }
.insight-callout { display:flex; gap:.75rem; align-items:flex-start; padding:.9rem 1rem; border-radius:10px; background:#E7F4F0; color:#174C44; line-height:1.5; font-size:.9rem; }
.insight-callout svg { flex-shrink:0; margin-top:3px; }
.page-header { padding:.3rem 0 .9rem; }
.header-title { font-size:clamp(1.8rem,3vw,2.8rem); font-weight:700; letter-spacing:-.035em; line-height:1.1; color:#15293C; margin:0; }
.header-subtitle { color:#52657A; max-width:65ch; font-size:.95rem; margin:.55rem 0 0; }
.meta-row { display:flex; gap:.55rem 1rem; flex-wrap:wrap; margin-top:.9rem; }
.meta-chip { display:inline-flex; align-items:center; gap:.35rem; color:#40566A; font-size:.81rem; font-weight:550; }
.meta-chip svg { color:#16766A; }
@media(prefers-reduced-motion:reduce) { .kpi-card:hover .kpi-icon { transform:none; transition:none; } }
</style>
""")


# ---------------------------------------------------------------------------
# UI Helpers
# ---------------------------------------------------------------------------
def apply_chart_theme(fig: go.Figure, height: int = 360, margin_t: int = 28) -> go.Figure:
    """Apply calm, readable, WCAG-friendly Plotly theme."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=13, color=PALETTE["ink"]),
        margin=dict(l=76, r=28, t=max(44, margin_t), b=70, pad=4),
        hoverlabel=dict(
            bgcolor="#15293C",
            font_size=12,
            font_family="Inter, sans-serif",
            font_color="#FFFFFF",
            bordercolor="#15293C",
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=12, color=PALETTE["ink_secondary"]),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=PALETTE["border"],
        showticklabels=True,
        automargin=True,
        ticks="outside",
        ticklen=3,
        tickcolor=PALETTE["ink_muted"],
        tickfont=dict(size=12, color=PALETTE["ink"]),
        title_font=dict(size=13, color=PALETTE["ink"]),
        title_standoff=14,
        ticklabeloverflow="allow",
        separatethousands=True,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#E1E9EE",
        griddash="dot",
        linecolor=PALETTE["border"],
        showticklabels=True,
        automargin=True,
        ticks="outside",
        ticklen=3,
        tickcolor=PALETTE["ink_muted"],
        tickfont=dict(size=12, color=PALETTE["ink"]),
        title_font=dict(size=13, color=PALETTE["ink"]),
        title_standoff=14,
        ticklabeloverflow="allow",
        separatethousands=True,
    )
    # Pie charts have no Cartesian axes and need space for the circle and legend.
    if all(trace.type == "pie" for trace in fig.data) and fig.data:
        fig.update_layout(margin=dict(l=18, r=18, t=24, b=60))
    return fig


CHART_CONFIG = {"displaylogo": False, "scrollZoom": False,
                "modeBarButtonsToRemove": ["lasso2d", "select2d"], "responsive": True}


def show_chart(fig: go.Figure, *, alt: str) -> None:
    st.plotly_chart(fig, width="stretch", theme=None, alt=alt, config=CHART_CONFIG)


def clear_chart_selection() -> None:
    st.session_state.update(linked_country=None, linked_product=None)
    st.session_state.linked_revision += 1


def clear_chart_dimension(dimension: str) -> None:
    st.session_state[f"linked_{dimension}"] = None
    st.session_state.linked_revision += 1


def show_linked_bar(fig: go.Figure, *, dimension: str, alt: str) -> None:
    """Link a bar selection to the dashboard while leaving other bars available."""
    state_key = f"linked_{dimension}"
    chart_key = f"linked_chart_{dimension}_{st.session_state.linked_revision}"
    selected = st.session_state[state_key]

    def on_bar_selected() -> None:
        points = st.session_state[chart_key]["selection"]["points"]
        value = str(points[-1]["y"]) if points else None
        if st.session_state[state_key] != value:
            st.session_state[state_key] = value
            # Recreate both selection widgets so a past event cannot reapply an old filter.
            st.session_state.linked_revision += 1

    fig.update_layout(clickmode="event+select", dragmode="zoom")
    for trace in fig.data:
        positions = [i for i, name in enumerate(trace.y) if name == selected]
        trace.update(
            selectedpoints=positions or None,
            selected=dict(marker=dict(opacity=1)),
            unselected=dict(marker=dict(opacity=0.30)),
        )
    st.plotly_chart(fig, width="stretch", theme=None, alt=alt, config=CHART_CONFIG,
                    key=chart_key, on_select=on_bar_selected, selection_mode="points")


def render_kpi(label: str, value: str, subtext: str, icon_key: str, bg: str, fg: str) -> str:
    return f"""
    <div class="kpi-card">
        <div class="kpi-head">
            <span class="kpi-label">{label}</span>
            <span class="kpi-icon" style="--icon-bg:{bg}; --icon-fg:{fg};">{ICONS[icon_key]}</span>
        </div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{subtext}</div>
    </div>
    """


def format_gbp(val: float) -> str:
    abs_val = abs(val)
    sign = "-" if val < 0 else ""
    if abs_val >= 1_000_000:
        return f"{sign}£{abs_val / 1_000_000:.2f}M"
    if abs_val >= 1_000:
        return f"{sign}£{abs_val / 1_000:.1f}K"
    return f"{sign}£{abs_val:,.2f}"


# ---------------------------------------------------------------------------
# Cached Data Loaders
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading dataset...")
def load_cleaned_data(source: Path | object) -> pd.DataFrame:
    df = pd.read_csv(source, parse_dates=["InvoiceDate"], dtype={"StockCode": str})
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["DateOnly"] = df["InvoiceDate"].dt.date
    df["CustomerID"] = df["CustomerID"].astype(str)
    df["StockCode"] = df["StockCode"].astype(str)
    return df


@st.cache_data
def load_quality_report(path: Path) -> dict | None:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return None


# ---------------------------------------------------------------------------
# Main Application
# ---------------------------------------------------------------------------
def main() -> None:
    audit = load_quality_report(REPORT_PATH)

    if DATA_PATH.exists():
        df = load_cleaned_data(DATA_PATH)
    else:
        st.markdown(
            """
            <div class="page-header">
                <div class="header-title">Online Retail Sales and Customer Dashboard</div>
                <p class="header-subtitle">Upload <code>online_retail_cleaned.csv</code> below or run <code>python preprocess.py</code> in your project folder to populate the dashboard.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        uploaded = st.file_uploader("Upload cleaned dataset (CSV)", type=["csv"])
        if uploaded is not None:
            df = load_cleaned_data(uploaded)
        else:
            st.info(
                "1. Download `Online Retail.xlsx` from "
                "[UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail).\n"
                "2. Run `python preprocess.py` to generate `online_retail_cleaned.csv` and `data_quality_report.json`.\n"
                "3. Refresh this page or upload `online_retail_cleaned.csv` above."
            )
            st.stop()

    st.title("RetailPulse")
    st.caption("Online retail analytics using the UCI dataset from December 2010 to December 2011 · [Dataset source: UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail)")
    min_date = df["DateOnly"].min()
    max_date = df["DateOnly"].max()
    all_countries = sorted(df["Country"].dropna().unique().tolist())
    st.session_state.setdefault("linked_country", None)
    st.session_state.setdefault("linked_product", None)
    st.session_state.setdefault("linked_revision", 0)

    def set_dates():
        preset = st.session_state.date_preset
        if preset == "Full period":
            st.session_state.date_range = (min_date, max_date)
        elif preset in ("Last 30 days", "Last 90 days"):
            days = {"Last 30 days": 30, "Last 90 days": 90}[preset]
            st.session_state.date_range = (max(min_date, max_date - timedelta(days=days - 1)), max_date)

    def custom_dates():
        st.session_state.date_preset = "Custom"

    def reset_filters():
        st.session_state.update(date_preset="Full period", date_range=(min_date, max_date),
                                order_status="Completed", markets=[], exclude_outliers=False)
        clear_chart_selection()

    with st.expander("Filters & date range", icon=":material/tune:", expanded=False):
        with st.container(horizontal=True, vertical_alignment="bottom"):
            st.segmented_control("Period", ["Full period", "Last 30 days", "Last 90 days", "Custom"],
                                 default="Full period", key="date_preset", on_change=set_dates)
            st.button("Reset filters", icon=":material/restart_alt:", on_click=reset_filters)
        f1, f2 = st.columns(2)
        with f1:
            date_range = st.date_input("Invoice dates", value=(min_date, max_date), min_value=min_date,
                                       max_value=max_date, key="date_range", on_change=custom_dates)
            selected_countries = st.multiselect("Markets", all_countries, placeholder="All markets", key="markets")
        with f2:
            status_option = st.segmented_control("Order status", ["Completed", "All", "Cancelled"],
                                                 default="Completed", key="order_status") or "Completed"
            exclude_outliers = st.toggle("Exclude extreme IQR outliers", key="exclude_outliers",
                                         help="Hide wholesale bulk lines flagged beyond 1.5 × IQR on TotalPrice.")
    if len(date_range) != 2:
        st.info("Select an end date to complete your date range.")
        st.stop()
    start_date, end_date = date_range

    # Apply global filters
    mask = (df["DateOnly"] >= start_date) & (df["DateOnly"] <= end_date)
    if status_option != "All":
        mask &= df["OrderStatus"] == status_option
    if selected_countries:
        mask &= df["Country"].isin(selected_countries)
    if exclude_outliers:
        mask &= ~df["IsOutlier"]

    # The two ranking charts omit their own selection so the user can switch bars.
    # All other transactional charts use both selections together.
    linked_country = st.session_state.linked_country
    linked_product = st.session_state.linked_product
    # Use the most frequent description as the display name for each unique stock code.
    product_labels = (df.groupby(["StockCode", "Description"], sort=True).size()
                      .reset_index(name="Frequency")
                      .sort_values(["Frequency", "Description"], ascending=[False, True])
                      .drop_duplicates("StockCode").set_index("StockCode")["Description"].to_dict())
    if linked_product is not None and linked_product not in product_labels:
        clear_chart_dimension("product")
        linked_product = None
    chart_base = df.loc[mask]
    product_data = chart_base if linked_country is None else chart_base[chart_base["Country"] == linked_country]
    country_data = chart_base if linked_product is None else chart_base[chart_base["StockCode"] == linked_product]
    dff = product_data if linked_product is None else product_data[product_data["StockCode"] == linked_product]

    with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
        if linked_country or linked_product:
            selection_labels = []
            if linked_country:
                selection_labels.append(f"Country {linked_country}")
            if linked_product:
                selection_labels.append(f"Product {product_labels.get(linked_product, linked_product)} ({linked_product})")
            st.markdown("**Chart selection** " + " and ".join(escape(label) for label in selection_labels))
        else:
            st.caption("Click a country or product bar to filter the connected charts.")
        st.button("Clear chart selection", key="clear_chart_selection", icon=":material/filter_alt_off:",
                  on_click=clear_chart_selection, disabled=not (linked_country or linked_product))

    base_mask = (df["DateOnly"] >= start_date) & (df["DateOnly"] <= end_date)
    if selected_countries:
        base_mask &= df["Country"].isin(selected_countries)
    if linked_country:
        base_mask &= df["Country"] == linked_country
    if linked_product:
        base_mask &= df["StockCode"] == linked_product
    df_window = df.loc[base_mask]

    if dff.empty:
        st.warning("No transactions match these filters. Clear the chart selection or adjust Filters & date range.")
        st.stop()

    # -----------------------------------------------------------------------
    # Editorial Page Header with Crisp Vector Status Chips
    # -----------------------------------------------------------------------
    country_count = dff["Country"].nunique()
    country_label = "1 market" if country_count == 1 else f"{country_count} markets"
    outlier_label = "Outliers Hidden" if exclude_outliers else "All Order Sizes"

    st.markdown(
        f"""<div class="meta-row">
        <span class="meta-chip">{ICONS['calendar']} {start_date:%d %b %Y} to {end_date:%d %b %Y}</span>
        <span class="meta-chip">{ICONS['globe']} {country_label}</span>
        <span class="meta-chip">{ICONS['check']} {status_option}</span>
        <span class="meta-chip">{ICONS['layers']} {len(dff):,} records</span>
        <span class="meta-chip">{ICONS['info']} {outlier_label}</span>
        </div>""", unsafe_allow_html=True,
    )

    # -----------------------------------------------------------------------
    # Navigation Tabs (Native Material Vector Icons — Zero Emojis)
    # -----------------------------------------------------------------------
    tab_overview, tab_products, tab_eda, tab_quality = st.tabs(
        [
            ":material/monitoring: Overview",
            ":material/public: Markets",
            ":material/analytics: Distributions",
            ":material/fact_check: Data quality",
        ]
    )

    # =======================================================================
    # TAB 1: OVERVIEW & TRENDS
    # =======================================================================
    with tab_overview:
        total_revenue = dff["TotalPrice"].sum()
        total_invoices = dff["InvoiceNo"].nunique()
        known_customers = dff.loc[dff["CustomerID"] != "Guest", "CustomerID"].nunique()
        guest_share = 100.0 * (dff["CustomerID"] == "Guest").mean()
        avg_order_value = total_revenue / total_invoices if total_invoices else 0.0
        total_days = max((dff["InvoiceDate"].max() - dff["InvoiceDate"].min()).days, 1)
        rev_per_day = total_revenue / total_days
        total_inv_win = df_window["InvoiceNo"].nunique()
        cancel_inv_win = df_window.loc[df_window["OrderStatus"] == "Cancelled", "InvoiceNo"].nunique()
        cancel_rate = (100.0 * cancel_inv_win / total_inv_win) if total_inv_win else 0.0

        metrics = st.grid(5, min_column_width=165, border=True, gap="small")
        with metrics.cell():
            st.markdown(render_kpi("Total Value", format_gbp(total_revenue), f"Avg {format_gbp(rev_per_day)} per day", "revenue", "#EEF2F6", PALETTE["primary"]), unsafe_allow_html=True)
        with metrics.cell():
            st.markdown(render_kpi("Unique Orders", f"{total_invoices:,}", f"{len(dff):,} line items", "orders", "#ECF3F2", PALETTE["secondary"]), unsafe_allow_html=True)
        with metrics.cell():
            st.markdown(render_kpi("Avg. Order Value", format_gbp(avg_order_value), "Per unique invoice", "ticket", "#E9EEF2", PALETTE["ink_secondary"]), unsafe_allow_html=True)
        with metrics.cell():
            st.markdown(render_kpi("Known Customers", f"{known_customers:,}", f"{guest_share:.1f}% guest rows", "users", "#FBF4E9", PALETTE["warm"]), unsafe_allow_html=True)
        with metrics.cell():
            st.markdown(render_kpi("Cancellation Rate", f"{cancel_rate:.1f}%", f"{cancel_inv_win:,} in date/market window", "alert", "#F9EEEE", PALETTE["danger"]), unsafe_allow_html=True)

        st.space("small")

        # Row 1: Line Chart + Donut Chart
        col_line, col_donut = st.columns([1.8, 1])

        with col_line:
            with st.container(border=True):
                hc1, hc2 = st.columns([1.35, 1.3])
                with hc1:
                    st.markdown('<div class="section-heading">Transaction value over time</div>', unsafe_allow_html=True)
                    st.markdown('<div class="section-caption">Track sales patterns and seasonal peaks</div>', unsafe_allow_html=True)
                with hc2:
                    granularity = st.segmented_control(
                        "Granularity",
                        options=["Monthly", "Weekly", "Daily"],
                        default="Monthly",
                        label_visibility="collapsed",
                    ) or "Monthly"
                if granularity == "Monthly":
                    dff_t = dff.assign(Period=dff["InvoiceDate"].dt.to_period("M").dt.to_timestamp())
                elif granularity == "Weekly":
                    dff_t = dff.assign(Period=dff["InvoiceDate"].dt.to_period("W").dt.start_time)
                else:
                    dff_t = dff.assign(Period=dff["InvoiceDate"].dt.floor("D"))

                trend_df = (
                    dff_t.groupby(["Period", "OrderStatus"], as_index=False)["TotalPrice"]
                    .sum()
                    .sort_values("Period")
                )
                fig_line = px.line(
                    trend_df,
                    x="Period",
                    y="TotalPrice",
                    color="OrderStatus",
                    markers=(granularity != "Daily"),
                    labels={"Period": "Date", "TotalPrice": "Transaction Value (£)", "OrderStatus": "Status"},
                    color_discrete_map={"Completed": PALETTE["primary"], "Cancelled": PALETTE["danger"]},
                )
                fig_line.update_traces(line=dict(width=3), marker=dict(size=6))
                if status_option == "Completed":
                    fig_line.update_traces(fill="tozeroy", fillcolor="rgba(22,118,106,0.10)")
                fig_line.update_yaxes(tickprefix="£", title_text="Transaction value (£)", tickformat="~s", nticks=6)
                fig_line.update_xaxes(title_text="Date", tickformat="%b %Y" if granularity == "Monthly" else "%d %b<br>%Y", nticks=6)
                fig_line.update_layout(hovermode="x unified", showlegend=status_option == "All")
                apply_chart_theme(fig_line, height=386, margin_t=30)
                show_chart(fig_line, alt="Transaction value by date and order status. Hover for individual period totals.")

        with col_donut:
            with st.container(border=True):
                st.markdown('<div class="section-heading">UK vs. international share</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-caption">Share of gross transaction value</div>', unsafe_allow_html=True)
                region_share = (
                    dff.assign(AbsValue=dff["TotalPrice"].abs())
                    .groupby("RegionGroup", as_index=False)["AbsValue"]
                    .sum()
                )
                fig_donut = px.pie(
                    region_share,
                    names="RegionGroup",
                    values="AbsValue",
                    hole=0.64,
                    color="RegionGroup",
                    color_discrete_map={"United Kingdom": PALETTE["primary"], "International": PALETTE["secondary"]},
                )
                fig_donut.update_traces(
                    marker=dict(line=dict(color="white", width=2)),
                    textposition="inside",
                    textinfo="percent",
                    hovertemplate="<b>%{label}</b><br>£%{value:,.2f} (%{percent})<extra></extra>",
                )
                fig_donut.add_annotation(
                    text=f"<b>{format_gbp(region_share['AbsValue'].sum())}</b><br><span style='font-size:11px;color:#52657A'>Gross Value</span>",
                    showarrow=False,
                    font=dict(size=14, color=PALETTE["ink"]),
                )
                apply_chart_theme(fig_donut, height=386, margin_t=24)
                fig_donut.update_layout(legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center", yanchor="top"))
                show_chart(fig_donut, alt="Gross transaction value split between United Kingdom and international markets.")

        # Row 2: Product Bar Chart
        with st.container(border=True):
            pc1, pc2 = st.columns([2.2, 1])
            with pc1:
                st.markdown('<div class="section-heading">Product performance</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-caption">Ranked by unique stock code; the most frequent description is displayed. Click a bar to filter the dashboard.</div>', unsafe_allow_html=True)
            with pc2:
                top_n_prod = st.slider("Products shown", min_value=5, max_value=20, value=10, key="top_n_prod")

            rank_by = st.segmented_control("Rank products by", ["TotalValue", "Units", "Orders"],
                                           format_func={"TotalValue": "Value (£)", "Units": "Units", "Orders": "Orders"}.get,
                                           default="TotalValue") or "TotalValue"
            query = st.text_input("Find products", placeholder="Search product name or stock code")
            if linked_product:
                st.button("Clear product selection", key="clear_product_selection", icon=":material/close:",
                          on_click=clear_chart_dimension, args=("product",))
            search_mask = (product_data["Description"].str.contains(query, case=False, regex=False, na=False)
                           | product_data["StockCode"].str.contains(query, case=False, regex=False, na=False))
            matching = product_data[product_data["StockCode"].isin(product_data.loc[search_mask, "StockCode"])]
            top_prod = (
                matching.groupby("StockCode", as_index=False)
                .agg(TotalValue=("TotalPrice", "sum"), Units=("Quantity", "sum"), Orders=("InvoiceNo", "nunique"))
                .sort_values(rank_by, ascending=False)
                .head(top_n_prod)
                .sort_values(rank_by, ascending=True)
            )
            top_prod["Description"] = top_prod["StockCode"].map(product_labels).fillna(top_prod["StockCode"])
            fig_prod = px.bar(
                top_prod,
                x=rank_by,
                y="StockCode",
                orientation="h",
                color=rank_by,
                color_continuous_scale=["#B6DCD5", "#499D90", "#16766A"],
                labels={"TotalValue": "Transaction value (£)", "StockCode": "Stock code", "Description": "Product", "Orders": "Orders", "Units": "Units"},
                hover_data={"Description": True, "Units": ":,", "Orders": ":,", "TotalValue": ":,.2f"},
            )
            fig_prod.update_layout(showlegend=False, coloraxis_showscale=False)
            apply_chart_theme(fig_prod, height=max(350, len(top_prod) * 42 + 116), margin_t=20)
            product_codes = top_prod["StockCode"].tolist()
            product_names = [f"{product_labels.get(code, code)} ({code})" for code in product_codes]
            fig_prod.update_yaxes(
                title_text="Product",
                type="category",
                tickmode="array",
                tickvals=product_codes,
                ticktext=["<br>".join(escape(part) for part in wrap(str(name), width=26)) for name in product_names],
                showgrid=False,
            )
            fig_prod.update_layout(margin=dict(l=194, r=32, b=70))
            fig_prod.update_xaxes(showgrid=True, gridcolor="#E1E9EE", tickprefix="£" if rank_by == "TotalValue" else "", tickformat="~s", nticks=5)
            if top_prod.empty:
                st.info("No products match your search. Try a different description.")
            else:
                show_linked_bar(fig_prod, dimension="product", alt="Interactive product ranking by stock code. Click a product bar to filter the dashboard.")
                with st.expander("Product ranking table"):
                    st.dataframe(
                        top_prod.sort_values(rank_by, ascending=False)[["StockCode", "Description", "TotalValue", "Units", "Orders"]],
                        hide_index=True, width="stretch",
                        column_config={"StockCode": "Stock code", "Description": "Product", "TotalValue": st.column_config.NumberColumn("Value (£)", format="£%.2f")},
                    )

        if linked_product or not top_prod.empty:
            if linked_product:
                best_row = {"Description": f"{product_labels.get(linked_product, linked_product)} ({linked_product})", "TotalValue": total_revenue, "Units": dff["Quantity"].sum()}
                summary_label = "is the selected product, with"
            else:
                best_row = top_prod.iloc[-1]
                summary_label = "leads the selected product ranking, with"
            peak_period = trend_df.groupby("Period")["TotalPrice"].sum().idxmax()
            peak_fmt = pd.to_datetime(peak_period).strftime("%b %Y" if granularity == "Monthly" else "%d %b %Y")
            st.markdown(
                f"""
                <div class="insight-callout">
                    {ICONS['info']}
                    <div>
                        <strong>Summary:</strong> Under the current filters, <b>{escape(str(best_row['Description']))}</b> {summary_label}
                        <b>{format_gbp(best_row['TotalValue'])}</b> ({int(best_row['Units']):,} units), and peak transaction value occurred in <b>{peak_fmt}</b>.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # =======================================================================
    # TAB 2: PRODUCTS & MARKETS
    # =======================================================================
    with tab_products:
        country_summary = (
            country_data.groupby("Country", as_index=False)
            .agg(
                TotalValue=("TotalPrice", "sum"),
                Orders=("InvoiceNo", "nunique"),
                Customers=("CustomerID", lambda s: s[s != "Guest"].nunique()),
                Units=("Quantity", "sum"),
            )
            .sort_values("TotalValue", ascending=False)
        )

        with st.container(border=True):
            mc1, mc2, mc3 = st.columns([1.8, 1.1, 1.1])
            with mc1:
                st.markdown('<div class="section-heading">Regional Market Comparison</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-caption">Click a country bar to filter the connected charts. Exclude the UK to compare exports.</div>', unsafe_allow_html=True)
            with mc2:
                market_metric = st.selectbox("Rank by metric", options=["TotalValue", "Orders", "Units", "Customers"], format_func={"TotalValue": "Value (£)", "Orders": "Orders", "Units": "Units", "Customers": "Customers"}.get)
            with mc3:
                hide_uk = st.toggle("Exclude United Kingdom", value=False)

            if linked_country:
                st.button("Clear country selection", key="clear_country_selection", icon=":material/close:",
                          on_click=clear_chart_dimension, args=("country",))
            c_df = country_summary[country_summary["Country"] != "United Kingdom"] if hide_uk else country_summary
            c_top = c_df.sort_values(market_metric, ascending=False).head(12).sort_values(market_metric, ascending=True)
            metric_labels = {"TotalValue": "Transaction Value (£)", "Orders": "Unique Orders", "Units": "Units Sold", "Customers": "Known Customers"}

            fig_country = px.bar(
                c_top,
                x=market_metric,
                y="Country",
                orientation="h",
                color=market_metric,
                color_continuous_scale=["#CAD7F2", "#7391CD", "#395AA8"],
                labels={market_metric: metric_labels[market_metric], "Country": "Country"},
                hover_data={"TotalValue": ":,.2f", "Orders": ":,", "Customers": ":,", "Units": ":,"},
            )
            fig_country.update_layout(showlegend=False, coloraxis_showscale=False)
            apply_chart_theme(fig_country, height=max(360, len(c_top) * 31 + 112), margin_t=20)
            fig_country.update_layout(margin=dict(l=148, r=30, b=70))
            fig_country.update_xaxes(showgrid=True, gridcolor="#E1E9EE", tickprefix="£" if market_metric == "TotalValue" else "", tickformat="~s", nticks=6)
            fig_country.update_yaxes(showgrid=False, tickmode="array", tickvals=c_top["Country"].tolist())
            if c_top.empty:
                st.info("No export markets match your filters. Include the United Kingdom or choose other markets.")
            else:
                show_linked_bar(fig_country, dimension="country", alt="Interactive country ranking. Click a country bar to filter the dashboard.")

        with st.container(border=True):
            st.markdown('<div class="section-heading">Order activity by weekday and hour</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Identifies peak ordering windows for operations and campaigns</div>', unsafe_allow_html=True)
            heatmap_df = (
                dff.groupby(["DayOfWeek", "Hour"], as_index=False)["InvoiceNo"]
                .nunique()
                .rename(columns={"InvoiceNo": "UniqueOrders"})
            )
            heatmap_pivot = (
                heatmap_df.pivot(index="DayOfWeek", columns="Hour", values="UniqueOrders")
                .reindex(index=DAY_ORDER, columns=range(24))
                .fillna(0)
            )
            fig_heat = px.imshow(
                heatmap_pivot,
                aspect="auto",
                color_continuous_scale=["#F3F6F8", "#C7E6E0", "#53A99B", "#16766A"],
                labels={"x": "Hour of day (24h)", "y": "Weekday", "color": "Orders"},
            )
            apply_chart_theme(fig_heat, height=365, margin_t=18)
            fig_heat.update_layout(margin=dict(l=116, r=80))
            fig_heat.update_xaxes(tickmode="array", tickvals=list(range(0, 24, 3)), ticktext=[f"{hour:02d}:00" for hour in range(0, 24, 3)])
            fig_heat.update_yaxes(showgrid=False, tickmode="array", tickvals=DAY_ORDER)
            fig_heat.update_coloraxes(colorbar=dict(thickness=14, tickfont=dict(size=12), title_text="Orders"))
            show_chart(fig_heat, alt="Order counts by weekday and hour, with darker cells indicating higher activity.")

        with st.container(border=True):
            st.markdown('<div class="section-heading">Country Summary Table</div>', unsafe_allow_html=True)
            st.dataframe(
                c_df.loc[c_df["Country"] == linked_country].sort_values(market_metric, ascending=False) if linked_country else c_df.sort_values(market_metric, ascending=False),
                width="stretch",
                hide_index=True,
                column_config={
                    "TotalValue": st.column_config.NumberColumn("Total Value (£)", format="accounting"),
                    "Orders": st.column_config.NumberColumn("Orders", format="%,d"),
                    "Customers": st.column_config.NumberColumn("Known Customers", format="%,d"),
                    "Units": st.column_config.NumberColumn("Units Sold", format="%,d"),
                },
            )

    # =======================================================================
    # TAB 3: EDA & DISTRIBUTIONS
    # =======================================================================
    with tab_eda:
        with st.container(border=True):
            st.markdown('<div class="section-heading">Descriptive Statistics</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Central tendency, dispersion, and skewness across numeric variables</div>', unsafe_allow_html=True)
            desc = dff[["Quantity", "UnitPrice", "TotalPrice"]].describe().T
            desc["skewness"] = dff[["Quantity", "UnitPrice", "TotalPrice"]].skew()
            st.dataframe(
                desc[["count", "mean", "std", "min", "25%", "50%", "75%", "max", "skewness"]].rename(index=VARIABLE_LABELS, columns={"count": "Count", "mean": "Mean", "std": "Std. dev.", "min": "Min", "50%": "Median", "max": "Max", "skewness": "Skewness"}).round(2),
                width="stretch",
            )

        sample_df = dff.sample(min(len(dff), 8000), random_state=42)

        ec1, ec2 = st.columns([1.2, 1])
        with ec1:
            selected_var = st.selectbox(
                "Distribution Variable",
                options=["TotalPrice", "Quantity", "UnitPrice"],
                format_func=VARIABLE_LABELS.get,
                index=0,
            )
        with ec2:
            use_log = st.toggle(
                "Log scale on Scatter axes",
                value=False,
                help="Improves readability when retail baskets sit alongside large wholesale orders.",
            )

        dist_grid = st.grid(2, min_column_width=420, gap="small")

        with dist_grid.cell():
            with st.container(border=True):
                st.markdown(f'<div class="section-heading">Histogram of {VARIABLE_LABELS[selected_var]}</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-caption">Shows the middle 96% of values for easier comparison</div>', unsafe_allow_html=True)
                lo = sample_df[selected_var].quantile(0.02)
                hi = sample_df[selected_var].quantile(0.98)
                h_df = sample_df[(sample_df[selected_var] >= lo) & (sample_df[selected_var] <= hi)]
                fig_hist = px.histogram(
                    h_df,
                    x=selected_var,
                    nbins=42,
                    color_discrete_sequence=[PALETTE["primary"]],
                    labels={selected_var: VARIABLE_LABELS[selected_var]},
                )
                fig_hist.update_layout(yaxis_title="Transactions", bargap=0.06)
                apply_chart_theme(fig_hist, height=390, margin_t=18)
                fig_hist.update_xaxes(tickprefix="£" if selected_var != "Quantity" else "", nticks=6)
                fig_hist.update_yaxes(tickformat=",d", nticks=6)
                show_chart(fig_hist, alt="Frequency of the selected transaction variable, trimmed to the central 96 percent.")

        with dist_grid.cell():
            with st.container(border=True):
                st.markdown(f'<div class="section-heading">Box plot of {VARIABLE_LABELS[selected_var]} by country</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-caption">Median, interquartile range, and wholesale outliers</div>', unsafe_allow_html=True)
                zoom_box = st.toggle("Focus on typical values", value=True, key="box_focus",
                                     help="Zooms the vertical axis only; the box statistics and outliers are calculated from the same sample.")
                top5 = dff["Country"].value_counts().head(5).index.tolist()
                b_df = sample_df[sample_df["Country"].isin(top5)]
                fig_box = px.box(
                    b_df,
                    x="Country",
                    y=selected_var,
                    color="Country",
                    points="outliers",
                    labels={selected_var: VARIABLE_LABELS[selected_var], "Country": "Country"},
                    color_discrete_sequence=[
                        PALETTE["primary"],
                        PALETTE["secondary"],
                        PALETTE["warm"],
                        PALETTE["neutral_series"],
                        PALETTE["danger"],
                    ],
                )
                fig_box.update_layout(showlegend=False)
                apply_chart_theme(fig_box, height=390, margin_t=18)
                fig_box.update_xaxes(tickangle=-25, tickmode="array", tickvals=top5)
                fig_box.update_yaxes(tickprefix="£" if selected_var != "Quantity" else "", tickformat="~s", nticks=6)
                fig_box.update_layout(margin=dict(b=92))
                if zoom_box and not b_df.empty:
                    low, high = b_df[selected_var].quantile([0.02, 0.98]).tolist()
                    if np.isfinite(low) and np.isfinite(high) and high > low:
                        padding = (high - low) * 0.08
                        fig_box.update_yaxes(range=[low - padding, high + padding])
                        st.caption("Axis focused on the central 96% of sampled values. Turn off the focus to view all outliers.")
                show_chart(fig_box, alt="Distribution of the selected variable across the five largest countries by transaction count.")

        relationship_grid = st.grid(2, min_column_width=420, gap="small")

        with relationship_grid.cell():
            with st.container(border=True):
                st.markdown('<div class="section-heading">Quantity vs. unit price</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-caption">Up to 8,000 transactions show how quantity relates to price</div>', unsafe_allow_html=True)
                sc_df = sample_df.copy()
                if use_log:
                    sc_df = sc_df[(sc_df["UnitPrice"] > 0) & (sc_df["Quantity"] > 0)]
                fig_scatter = px.scatter(
                    sc_df,
                    x="UnitPrice",
                    y="Quantity",
                    color="OrderStatus",
                    opacity=0.58,
                    log_x=use_log,
                    log_y=use_log,
                    color_discrete_map={"Completed": PALETTE["secondary"], "Cancelled": PALETTE["danger"]},
                    labels={"UnitPrice": "Unit Price (£)", "Quantity": "Quantity (Units)", "OrderStatus": "Status"},
                    hover_data=["Description", "Country", "TotalPrice"],
                )
                apply_chart_theme(fig_scatter, height=410, margin_t=18)
                fig_scatter.update_layout(showlegend=status_option == "All")
                fig_scatter.update_xaxes(tickprefix="£", nticks=6)
                fig_scatter.update_yaxes(nticks=6)
                if use_log:
                    st.caption("Log axes include only positive prices and quantities.")
                if sc_df.empty:
                    st.info("No sampled transactions have positive prices and quantities. Turn off the log scale to see the filtered records.")
                else:
                    show_chart(fig_scatter, alt="Relationship between unit price and quantity in sampled transactions, coloured by order status.")

        with relationship_grid.cell():
            with st.container(border=True):
                st.markdown('<div class="section-heading">Correlation Matrix (Pearson r)</div>', unsafe_allow_html=True)
                st.markdown('<div class="section-caption">Linear relationships among key numeric fields</div>', unsafe_allow_html=True)
                corr = dff[["Quantity", "UnitPrice", "TotalPrice", "Hour"]].corr().round(3)
                fig_corr = px.imshow(
                    corr,
                    text_auto=".2f",
                    aspect="auto",
                    labels={"x": "Variable", "y": "Variable", "color": "Pearson r"},
                    zmin=-1,
                    zmax=1,
                    color_continuous_scale=["#BE444A", "#F3F6F8", "#16766A"],
                )
                apply_chart_theme(fig_corr, height=410, margin_t=18)
                corr_fields = ["Quantity", "UnitPrice", "TotalPrice", "Hour"]
                corr_labels = ["Quantity", "Unit<br>price", "Total<br>value", "Hour"]
                fig_corr.update_xaxes(tickmode="array", tickvals=corr_fields, ticktext=corr_labels)
                fig_corr.update_yaxes(showgrid=False, tickmode="array", tickvals=corr_fields, ticktext=corr_labels)
                fig_corr.update_layout(margin=dict(l=95, r=55, b=78))
                fig_corr.update_coloraxes(colorbar=dict(thickness=12, tickvals=[-1, -0.5, 0, 0.5, 1], title_text="r"))
                show_chart(fig_corr, alt="Pearson correlation coefficients between numeric transaction fields.")

    # =======================================================================
    # TAB 4: DATA QUALITY AUDIT
    # =======================================================================
    with tab_quality:
        if audit:
            st.caption("This audit compares the original and cleaned datasets. The CSV export follows the active filters and chart selections.")
            quality_metrics = st.grid(4, min_column_width=165, border=True, gap="small")
            with quality_metrics.cell():
                st.markdown(render_kpi("Raw Rows", f"{audit['raw_rows']:,}", f"{audit['raw_cols']} original columns", "rows", "#EEF2F6", PALETTE["primary"]), unsafe_allow_html=True)
            with quality_metrics.cell():
                st.markdown(render_kpi("Cleaned Rows", f"{audit['cleaned_rows']:,}", f"{audit['rows_removed']:,} removed", "check", "#ECF3F2", PALETTE["secondary"]), unsafe_allow_html=True)
            with quality_metrics.cell():
                st.markdown(render_kpi("Exact Duplicates", f"{audit['exact_duplicates']:,}", "Dropped during cleaning", "copy", "#FBF4E9", PALETTE["warm"]), unsafe_allow_html=True)
            with quality_metrics.cell():
                st.markdown(render_kpi("Cancelled Lines Retained", f"{audit['cancelled_kept_rows']:,}", f"{audit['cancelled_rows']:,} cancellation flags before cleaning", "alert", "#F9EEEE", PALETTE["danger"]), unsafe_allow_html=True)

            st.space("small")

            audit_grid = st.grid(2, min_column_width=470, gap="small")
            with audit_grid.cell():
                with st.container(border=True):
                    st.markdown('<div class="section-heading">Missing Values Before vs. After Cleaning</div>', unsafe_allow_html=True)
                    missing_rows = [
                        {
                            "Column": col,
                            "Before": before_val,
                            "After": audit["missing_after"].get(col, 0),
                        }
                        for col, before_val in audit["missing_before"].items()
                    ]
                    m_df = pd.DataFrame(missing_rows).melt(id_vars="Column", var_name="Stage", value_name="Count")
                    fig_miss = px.bar(
                        m_df,
                        x="Count",
                        y="Column",
                        orientation="h",
                        color="Stage",
                        barmode="group",
                        color_discrete_map={"Before": PALETTE["danger"], "After": PALETTE["secondary"]},
                        labels={"Count": "Missing rows", "Column": "Dataset field"},
                    )
                    apply_chart_theme(fig_miss, height=430, margin_t=35)
                    fig_miss.update_layout(margin=dict(l=140, r=26, b=70), legend_title_text="")
                    fig_miss.update_xaxes(showgrid=True, gridcolor="#E1E9EE", tickformat="~s", nticks=5)
                    fig_miss.update_yaxes(showgrid=False, categoryorder="total ascending")
                    show_chart(fig_miss, alt="Missing field counts before and after dataset cleaning.")

            with audit_grid.cell():
                with st.container(border=True):
                    st.markdown('<div class="section-heading">IQR Outlier Summary (Completed)</div>', unsafe_allow_html=True)
                    outlier_rows = [
                        {
                            "Variable": k,
                            "Q1": v["q1"],
                            "Q3": v["q3"],
                            "Upper Fence": v["upper_fence"],
                            "Outliers": f"{v['outlier_count']:,} ({v['outlier_pct']}%)",
                        }
                        for k, v in audit["outliers_completed"].items()
                    ]
                    st.dataframe(pd.DataFrame(outlier_rows), width="stretch", hide_index=True)
                    st.markdown(
                        f"""
                        <div class="insight-callout" style="margin-top:0.85rem;">
                            {ICONS['info']}
                            <div>
                                <strong>Audit note:</strong> Valid cancelled lines and wholesale outliers remain available for comparison; invalid observations were removed.
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        else:
            st.info("Run `python preprocess.py` to generate `data_quality_report.json` and view the full before/after audit charts.")

        st.download_button(
            label="Download Filtered Dataset (CSV)",
            icon=":material/download:",
            data=lambda: dff.to_csv(index=False).encode("utf-8"),
            on_click="ignore",
            file_name="online_retail_filtered.csv",
            mime="text/csv",
            type="primary",
        )


if __name__ == "__main__":
    main()
