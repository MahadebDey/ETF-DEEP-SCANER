
from datetime import datetime, timezone, timedelta
from typing import Dict, List

import pandas as pd
import streamlit as st
import yfinance as yf

IST = timezone(timedelta(hours=5, minutes=30))

# All 146 Equity & Global ETFs from MW-ETF-04-Dec-2026.csv with Volume >= 50,000
# (Excluding Gold, Silver, and Debt/Liquid ETFs)
ETF_SECTOR_MAP: Dict[str, str] = {
    "PVTBANIETF": "Nifty Private Bank",
    "PVTBANKADD": "Nifty Private Bank",
    "ITBEES": "Nifty IT",
    "PSUBANK": "Nifty PSU Bank",
    "BANK10ADD": "BSE Top 10 Banks",
    "NIFTYBEES": "Nifty 50",
    "METALIETF": "Nifty Metal",
    "PHARMABEES": "Nifty Pharma",
    "PSUBNKBEES": "Nifty PSU Bank",
    "PSUBANKADD": "Nifty PSU Bank",
    "GROWWPOWER": "BSE Power",
    "MIDCAPETF": "Nifty Midcap 150",
    "METAL": "Nifty Metal",
    "LOWVOL1": "NIFTY 100 Low Volatility 30",
    "MID150CASE": "Nifty Midcap 150",
    "FMCGIETF": "Nifty FMCG",
    "INSUREIETF": "BSE Insurance",
    "SBIDEFETF": "BSE India Defence",
    "HDFCSML250": "Nifty Smallcap 250",
    "MODEFENCE": "Nifty India Defence",
    "GROWWNIFTY": "Nifty 50",
    "SML100CASE": "Nifty Smallcap100",
    "PVTBANK": "Nifty Private Bank",
    "BANKBEES": "Nifty Bank",
    "NIFTYCASE": "Nifty 50",
    "MOCAPITAL": "Nifty Capital Market",
    "MOREALTY": "Nifty Realty",
    "BANKIETF": "Nifty Bank",
    "GROWWRAIL": "Nifty India Railways PSU",
    "OILIETF": "Nifty Oil & Gas",
    "BANKPSU": "Nifty PSU Bank",
    "MID150BEES": "Nifty Midcap 150",
    "JUNIORBEES": "Nifty Next 50",
    "SMALLCAP": "Nifty Smallcap 250 Momentum Quality 100",
    "MOMENTUM30": "Nifty 200 Momentum 30",
    "MONIFTY500": "Nifty 500",
    "BFSI": "Nifty Financial Services",
    "MIDCAPIETF": "Nifty Midcap 150",
    "MAFANG": "Global Indices",
    "IT": "Nifty IT",
    "TOP100CASE": "Nifty 100",
    "BANKNIFTY1": "Nifty Bank",
    "SBINIFTY50": "Nifty 50",
    "BANKBETF": "Nifty Bank",
    "HEALTHY": "Nifty Healthcare",
    "HDFCMID150": "Nifty Midcap 150",
    "GROWWCAPM": "Nifty Capital Market",
    "BSLNIFTY": "Nifty 50",
    "NV20IETF": "Nifty 50 Value 20",
    "MOSMALL250": "Nifty Smallcap 250",
    "MON100": "Global Indices",
    "ALPHA": "NIFTY Alpha 50",
    "ITIETF": "Nifty IT",
    "MIDCAPBETA": "Nifty Midcap 150",
    "CPSEETF": "Nifty CPSE",
    "ABSLPSE": "Nifty PSE",
    "HDFCPVTBAN": "Nifty Private Bank",
    "NIFTYIETF": "Nifty 50",
    "AONENIFTY": "Nifty 50",
    "ALPL30IETF": "Nifty Alpha Low-Volatility 30",
    "ITETF": "Nifty IT",
    "MOM30IETF": "Nifty 200 Momentum 30",
    "NEXT50IETF": "Nifty Next 50",
    "HDFCNIFIT": "Nifty IT",
    "MAHKTECH": "Global Indices",
    "GROWWHOSPI": "BSE Hospitals",
    "SMALL250": "Nifty Smallcap 250",
    "TOP15IETF": "Nifty Top 15 Equal Weight",
    "MIDSELIETF": "BSE Midcap Select",
    "FINIETF": "Nifty Financial Services Ex-Bank",
    "GROWWRLTY": "Nifty Realty",
    "GROWWDEFNC": "Nifty India Defence",
    "ELM250": "Nifty LargeMidcap 250",
    "CHEMICAL": "Nifty Chemicals",
    "INTERNET": "Nifty India Internet",
    "GROWWNET": "Nifty India Internet",
    "LOWVOLIETF": "Nifty 100 Low Volatility 30",
    "MOM100": "Nifty Midcap 100",
    "GROWWMETAL": "Nifty Metal",
    "INFRAIETF": "Nifty Infrastructure",
    "MOMMIDCAP": "BSE Midcap 150 Momentum 30",
    "AUTOIETF": "Nifty Auto",
    "BANKBETA": "Nifty Bank",
    "ALPHAETF": "Nifty 200 Alpha 30",
    "MULTICAP": "Nifty 500 Multicap 50:25:25",
    "HYBRIDETF": "Equity/Debt",
    "MIDCAP": "NIFTY Midcap 50",
    "HDFCPSUBK": "Nifty PSU Bank",
    "ICICIB22": "BSE BHARAT 22",
    "HEALTHIETF": "Nifty Healthcare",
    "AONETOTAL": "Nifty Total Market",
    "MIDSMALL": "Nifty MidSmallcap400 Momentum Quality 100",
    "PSUBNKIETF": "Nifty PSU Bank",
    "MOMENTUM50": "Nifty 500 Momentum 50",
    "HDFCMOMENT": "Nifty 200 Momentum 30",
    "DEFENCE": "BSE India Defence",
    "MASPTOP50": "Global Indices",
    "NIFTYETF": "Nifty 50",
    "ITADD": "Nifty IT",
    "VAL30IETF": "Nifty 200 Value 30",
    "BSE500IETF": "BSE 500",
    "FLEXIADD": "Nifty 500 Flexicap Quality 30",
    "MOBANK10": "BSE Top 10 Banks",
    "AUTOBEES": "Nifty Auto",
    "HDFCNIFBAN": "Nifty Bank",
    "ENERGY": "Nifty Energy",
    "DIVOPPBEES": "Nifty Dividend Opportunities 50",
    "POWERIETF": "BSE Power Index",
    "CONSUMER": "Nifty India New Age Consumption",
    "NIFTYAXIS": "Nifty 50",
    "NIFTYJBLK": "Nifty 50",
    "TNIDETF": "Nifty Private Bank",
    "TOP10ADD": "Nifty Top 10 Equal Weight",
    "EVIETF": "Nifty EV and New Age Automotive",
    "AONETMMQ50": "Nifty Total Market Momentum Quality 50",
    "ECAPINSURE": "BSE Capital Markets & Insurance",
    "CEMNTGROWW": "Nifty Cements",
    "GROWWEV": "Nifty EV and New Age Automotive",
    "MONQ50": "Global Indices",
    "HDFCGROWTH": "Nifty Growth Sectors 15",
    "MOHEALTH": "BSE Healthcare",
    "ITBETA": "Nifty IT",
    "GROWWMOM50": "Nifty 500 Momentum 50",
    "HDFCNIFTY": "Nifty 50",
    "MOENERGY": "Nifty Energy",
    "MOVALUE": "BSE Enhanced Value",
    "MIDQ50ADD": "Nifty Midcap 150 Quality 50",
    "TOP20": "Nifty Top 20 Equal Weight",
    "GROWWSC250": "Nifty Smallcap 250",
    "NIFTY1": "Nifty 50",
    "EQUAL200": "BSE 200 Equal Weight",
    "SBIBANKNIF": "Nifty Bank",
    "EMULTIMQ": "Nifty 500 Multicap Momentum Quality 50",
    "QUAL30IETF": "Nifty 200 Quality 30",
    "SELECTIPO": "BSE Select IPO",
    "FMCGADD": "Nifty FMCG",
    "HEALTHADD": "Nifty Healthcare",
    "MID150": "Nifty Midcap 150",
    "ABSLBANETF": "Nifty Bank",
    "NV20": "Nifty 50 Value 20",
    "SBIPSUBNK": "BSE PSU Bank",
    "HDFCSENSEX": "BSE Sensex",
    "GROWWPSUBK": "Nifty PSU Bank",
    "NIF500BETA": "Nifty 500",
    "EVINDIA": "Nifty EV and New Age Automotive",
    "HNGSNGBEES": "Global Indices",
}
DEFAULT_ETF_UNIVERSE = list(ETF_SECTOR_MAP.keys())

st.set_page_config(
    page_title="₹500 Multi-Sector ETF Dip Scanner",
    page_icon="📈",
    layout="wide",
)

st.title("📈 ₹500 Multi-Sector ETF Dip Scanner")
st.caption(
    "146 NSE Equity & Global ETFs (50K+ Vol • Excl. Gold/Silver/Debt • 1.0%–1.5% Dip • 2–3 Distinct Sectors)"
)


def fetch_etf_snapshots(symbols: List[str]) -> List[Dict]:
    """Batch-fetch latest NSE ETF prices & volumes from Yahoo Finance (.NS) in parallel."""
    if not symbols:
        return []
    yf_tickers = [f"{sym}.NS" for sym in symbols]
    results = []
    try:
        data = yf.download(
            tickers=yf_tickers,
            period="5d",
            group_by="ticker",
            threads=True,
            progress=False,
        )
    except Exception:
        return []

    single_mode = len(yf_tickers) == 1
    for sym, yf_sym in zip(symbols, yf_tickers):
        try:
            hist = data if single_mode else data[yf_sym]
            hist = hist.dropna(subset=["Close"])
            if len(hist) < 2:
                continue
            prev_close = float(hist["Close"].iloc[-2])
            ltp = float(hist["Close"].iloc[-1])
            vol_val = hist["Volume"].iloc[-1]
            volume = int(vol_val) if pd.notna(vol_val) else 0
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
        "Min Volume (Default: 50,000)",
        min_value=5000,
        max_value=50000000,
        value=50000,
        step=10000,
    )
    max_sectors = st.slider("Max Distinct Sectors Per Day", min_value=1, max_value=5, value=3)

    selected_etfs = st.multiselect(
        "ETF Watchlist (146 NSE ETFs)",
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
        with st.spinner(f"{len(selected_etfs)} NSE ETFs बैच-अपडेट हो रहे हैं..."):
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
    m2.metric("Vol & Dip Matches", int(df["Status"].isin(["🌟 Recommended", "✅ Eligible"]).sum()))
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

    st.subheader("📊 All Tracked NSE ETFs (Green = Recommended)")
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
