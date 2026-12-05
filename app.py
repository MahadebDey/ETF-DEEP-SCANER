
from datetime import datetime, timezone, timedelta
from typing import Dict, List

import pandas as pd
import streamlit as st
import yfinance as yf

IST = timezone(timedelta(hours=5, minutes=30))

# All 27 Equity ETFs from NSE MW-ETF-04-Dec-2026 with Volume >= 10,00,000 (excluding Gold/Silver/Debt)
ETF_SECTOR_MAP: Dict[str, str] = {
    "PVTBANIETF": "Private Bank",
    "PVTBANKADD": "Private Bank",
    "PVTBANK": "Private Bank",
    "BANK10ADD": "Banking",
    "BANKBEES": "Banking",
    "PSUBANK": "PSU Bank",
    "PSUBNKBEES": "PSU Bank",
    "PSUBANKADD": "PSU Bank",
    "ITBEES": "IT",
    "NIFTYBEES": "Nifty 50",
    "GROWWNIFTY": "Nifty 50",
    "NIFTYCASE": "Nifty 50",
    "LOWVOL1": "Nifty 100 Low Vol",
    "MIDCAPETF": "Midcap 150",
    "MID150CASE": "Midcap 150",
    "HDFCSML250": "Smallcap 250",
    "SML100CASE": "Smallcap 100",
    "METALIETF": "Metals",
    "METAL": "Metals",
    "PHARMABEES": "Pharma",
    "GROWWPOWER": "Power",
    "FMCGIETF": "FMCG",
    "INSUREIETF": "Insurance",
    "SBIDEFETF": "Defence",
    "MODEFENCE": "Defence",
    "MOCAPITAL": "Capital Markets",
    "MOREALTY": "Realty",
}
DEFAULT_ETF_UNIVERSE = list(ETF_SECTOR_MAP.keys())

st.set_page_config(
    page_title="₹500 Multi-Sector ETF Dip Scanner",
    page_icon="📈",
    layout="wide",
)

st.title("📈 ₹500 Multi-Sector ETF Dip Scanner")
st.caption(
    "27 High-Volume NSE Equity ETFs (10L+ Vol • Excl. Gold/Silver • 1.0%–1.5% Dip • 2–3 Distinct Sectors)"
)


def fetch_etf_snapshots(symbols: List[str]) -> List[Dict]:
    """Fetch latest NSE ETF prices & volumes from Yahoo Finance (.NS)."""
    results = []
    for sym in symbols:
        yf_sym = f"{sym}.NS"
        try:
            hist = yf.Ticker(yf_sym).history(period="5d")
            if len(hist) < 2:
                continue
            prev_close = float(hist["Close"].iloc[-2])
            ltp = float(hist["Close"].iloc[-1])
            volume = int(hist["Volume"].iloc[-1])
            if ltp <= 0 or prev_close <= 0:
                continue

            pct_change = ((ltp - prev_close) / prev_close) * 100.0
            results.append(
                {
                    "symbol": sym,
                    "sector": ETF_SECTOR_MAP.get(sym, "Other"),
                    "ltp": ltp,
                    "prev_close": prev_close,
                    "pct_change": pct_change,
                    "volume": volume,
                }
            )
        except Exception:
            continue
    return results


def select_diverse_sector_etfs(
    snapshots: List[Dict],
    budget: float,
    min_drop: float,
    max_drop: float,
    min_volume: int,
    max_sectors: int,
) -> List[Dict]:
    """Select up to 2–3 qualifying ETFs from distinct sectors and allocate budget."""
    candidates = []
    for item in snapshots:
        drop_pct = -item["pct_change"]
        if min_drop <= drop_pct <= max_drop and item["volume"] >= min_volume and item["ltp"] <= budget:
            enriched = dict(item)
            enriched["drop_pct"] = drop_pct
            candidates.append(enriched)

    if not candidates:
        return []

    candidates.sort(key=lambda x: (x["volume"], x["drop_pct"]), reverse=True)

    picked: List[Dict] = []
    used_sectors = set()
    for c in candidates:
        sec = c.get("sector", "Other")
        if sec in used_sectors:
            continue
        used_sectors.add(sec)
        picked.append(c)
        if len(picked) >= max_sectors:
            break

    for p in picked:
        p["qty"] = 0
        p["est_cost"] = 0.0

    remaining = budget
    added = True
    while added and remaining > 0:
        added = False
        for p in picked:
            if p["ltp"] <= remaining:
                p["qty"] += 1
                p["est_cost"] = round(p["est_cost"] + p["ltp"], 2)
                remaining = round(remaining - p["ltp"], 2)
                added = True

    return [p for p in picked if p["qty"] >= 1]


def highlight_recommended(row: pd.Series) -> List[str]:
    """Highlight recommended ETF rows in green."""
    if row["Status"] == "🌟 Recommended":
        return ["background-color: #d1fae5; color: #065f46; font-weight: 600;"] * len(row)
    if row["Status"] == "✅ Eligible":
        return ["background-color: #ecfdf5; color: #065f46;"] * len(row)
    return [""] * len(row)


# ------------------------------------------------------------------------------
# Sidebar: Filter & Auto-Refresh Settings
# ------------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Filter & Auto-Update")
    auto_refresh = st.toggle("🔄 Auto-Update (Every 60 sec)", value=True)
    budget = st.number_input("Daily Budget (₹)", min_value=100, max_value=50000, value=500, step=50)
    min_drop = st.number_input("Min Dip (%)", min_value=0.1, max_value=10.0, value=1.0, step=0.1)
    max_drop = st.number_input("Max Dip (%)", min_value=0.2, max_value=15.0, value=1.5, step=0.1)
    min_volume = st.number_input(
        "Min Volume (Default: 10 Lakh)",
        min_value=10000,
        max_value=50000000,
        value=1000000,
        step=100000,
    )
    max_sectors = st.slider("Max Distinct Sectors Per Day", min_value=1, max_value=5, value=3)

    selected_etfs = st.multiselect(
        "ETF Watchlist (NSE)",
        options=DEFAULT_ETF_UNIVERSE,
        default=DEFAULT_ETF_UNIVERSE,
    )

    st.info(
        "इसमें किसी Shoonya लॉगिन या टोकन की ज़रूरत नहीं है। "
        "हरे रंग (Green) में दिखने वाले ETFs आज के Recommended Picks हैं—इन्हें Shoonya ऐप में मैनुअल खरीदें।"
    )


@st.fragment(run_every=60)
def live_scanner_panel() -> None:
    col_btn, col_time = st.columns([1, 3])
    with col_btn:
        manual_refresh = st.button("🔄 Refresh Now", type="primary", use_container_width=True)

    if not selected_etfs:
        st.warning("कृपया Sidebar में कम से कम 1 ETF चुनें।")
        return

    if manual_refresh or auto_refresh or "snapshots" not in st.session_state:
        with st.spinner("27 हाई-वॉल्यूम NSE Equity ETFs अपडेट हो रहे हैं..."):
            st.session_state["snapshots"] = fetch_etf_snapshots(selected_etfs)
            st.session_state["last_updated"] = datetime.now(IST).strftime("%d %b %Y, %I:%M:%S %p IST")

    snapshots = st.session_state.get("snapshots", [])
    last_updated = st.session_state.get("last_updated", "—")

    with col_time:
        mode_label = "Auto-Update ON (60s)" if auto_refresh else "Auto-Update OFF"
        st.info(f"🕒 **Last Updated:** {last_updated}  •  **{mode_label}**")

    if not snapshots:
        st.error("मार्केट डेटा नहीं मिल पाया। कृपया थोड़ी देर बाद Refresh करें।")
        return

    picks = select_diverse_sector_etfs(
        snapshots,
        budget=budget,
        min_drop=min_drop,
        max_drop=max_drop,
        min_volume=min_volume,
        max_sectors=max_sectors,
    )
    picked_symbols = {p["symbol"] for p in picks}

    rows = []
    for s in snapshots:
        drop_pct = -s["pct_change"]
        in_range = min_drop <= drop_pct <= max_drop
        has_vol = s["volume"] >= min_volume
        is_picked = s["symbol"] in picked_symbols
        status = "🌟 Recommended" if is_picked else ("✅ Eligible" if (in_range and has_vol) else "—")

        rows.append(
            {
                "ETF Symbol": s["symbol"],
                "Sector": s["sector"],
                "LTP (₹)": round(s["ltp"], 2),
                "Prev Close (₹)": round(s["prev_close"], 2),
                "Change (%)": round(s["pct_change"], 2),
                "Volume": s["volume"],
                "Status": status,
            }
        )

    df = pd.DataFrame(rows).sort_values(by=["Change (%)", "Volume"], ascending=[True, False])

    m1, m2, m3 = st.columns(3)
    m1.metric("ETFs Scanned", len(df))
    m2.metric("10L+ Vol & Dip Matches", int(df["Status"].isin(["🌟 Recommended", "✅ Eligible"]).sum()))
    m3.metric("Distinct Sectors Picked", len(picks))

    st.subheader("🎯 आज के अलग-अलग सेक्टर के Recommended ETFs")
    if picks:
        cols = st.columns(len(picks))
        total_cost = 0.0
        for col, p in zip(cols, picks):
            total_cost += p["est_cost"]
            with col:
                st.success(
                    f"**{p['symbol']}** ({p['sector']})\n\n"
                    f"• LTP: **₹{p['ltp']:.2f}**\n"
                    f"• Dip: **-{p['drop_pct']:.2f}%**\n"
                    f"• Volume: **{p['volume']:,}**\n"
                    f"• Buy: **{p['qty']} Qty** (≈ ₹{p['est_cost']:.2f})"
                )
        st.caption(f"💰 कुल अनुमानित निवेश: **₹{total_cost:.2f}** (₹{budget} दैनिक बजट में से)")
    else:
        st.info(
            f"आज कोई भी {min_volume:,}+ वॉल्यूम वाला ETF {min_drop}%–{max_drop}% डिप रेंज में नहीं मिला।"
        )

    st.subheader("📊 All Tracked NSE Sectoral & Broad ETFs (Green = Recommended)")
    styled_df = df.style.apply(highlight_recommended, axis=1).format(
        {
            "LTP (₹)": "{:.2f}",
            "Prev Close (₹)": "{:.2f}",
            "Change (%)": "{:+.2f}%",
            "Volume": "{:,}",
        }
    )
    st.dataframe(styled_df, use_container_width=True, hide_index=True)


live_scanner_panel() 
