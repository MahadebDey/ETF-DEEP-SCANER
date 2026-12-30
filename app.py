from datetime import datetime, timezone, timedelta
from typing import Dict, List

import pandas as pd
import streamlit as st
import yfinance as yf

IST = timezone(timedelta(hours=5, minutes=30))

# All 225 Non-Debt NSE ETFs from MW-ETF-04-Dec-2026.csv (Volume >= 20,000, incl. Gold & Silver)
ETF_SECTOR_MAP: Dict[str, str] = {
    "TATSILV": "SILVER",
    "TATAGOLD": "GOLD",
    "SILVERBEES": "SILVER",
    "GOLDBEES": "GOLD",
    "PVTBANIETF": "Nifty Private Bank",
    "SILVERADD": "SILVER",
    "PVTBANKADD": "Nifty Private Bank",
    "SILVER1": "SILVER",
    "GOLDCASE": "GOLD",
    "ITBEES": "Nifty IT",
    "HDFCSILVER": "SILVER",
    "GOLDADD": "GOLD",
    "SILVERCASE": "SILVER",
    "GOLDIETF": "GOLD",
    "PSUBANK": "Nifty PSU Bank",
    "BANK10ADD": "BSE Top 10 Banks",
    "NIFTYBEES": "Nifty 50",
    "SILVERIETF": "SILVER",
    "SBIGOLD": "GOLD",
    "GROWWSLVR": "SILVER",
    "METALIETF": "Nifty Metal",
    "IVZSILVER": "SILVER",
    "PHARMABEES": "Nifty Pharma",
    "PSUBNKBEES": "Nifty PSU Bank",
    "HDFCGOLD": "GOLD",
    "GOLD1": "GOLD",
    "PSUBANKADD": "Nifty PSU Bank",
    "SILVERBETA": "SILVER",
    "GROWWGOLD": "GOLD",
    "SILVER": "SILVER",
    "GOLDETF": "GOLD",
    "GROWWPOWER": "BSE Power",
    "MIDCAPETF": "Nifty Midcap 150",
    "METAL": "Nifty Metal",
    "SBISILVER": "SILVER",
    "LOWVOL1": "NIFTY 100 Low Volatility 30",
    "MID150CASE": "Nifty Midcap 150",
    "AONESILVER": "SILVER",
    "FMCGIETF": "Nifty FMCG",
    "INSUREIETF": "BSE Insurance",
    "SILVERAXIS": "SILVER",
    "SBIDEFETF": "BSE India Defence",
    "HDFCSML250": "Nifty Smallcap 250",
    "MODEFENCE": "Nifty India Defence",
    "GROWWNIFTY": "Nifty 50",
    "SML100CASE": "Nifty Smallcap100",
    "PVTBANK": "Nifty Private Bank",
    "BANKBEES": "Nifty Bank",
    "NIFTYCASE": "Nifty 50",
    "EGOLD": "GOLD",
    "MOCAPITAL": "Nifty Capital Market",
    "MOREALTY": "Nifty Realty",
    "BANKIETF": "Nifty Bank",
    "GROWWRAIL": "Nifty India Railways PSU",
    "OILIETF": "Nifty Oil & Gas",
    "GOLDAXIS": "GOLD",
    "BANKPSU": "Nifty PSU Bank",
    "MID150BEES": "Nifty Midcap 150",
    "JUNIORBEES": "Nifty Next 50",
    "SMALLCAP": "Nifty Smallcap 250 Momentum Quality 100",
    "MOMENTUM30": "Nifty 200 Momentum 30",
    "MONIFTY500": "Nifty 500",
    "BFSI": "Nifty Financial Services",
    "MIDCAPIETF": "Nifty Midcap 150",
    "MAFANG": "GLOBAL INDICES",
    "IT": "NIFTY IT",
    "TOP100CASE": "Nifty 100",
    "BANKNIFTY1": "Nifty Bank",
    "SBINIFTY50": "Nifty 50",
    "BANKBETF": "Nifty Bank",
    "HEALTHY": "Nifty Healthcare",
    "HDFCMID150": "Nifty Midcap 150",
    "AONEGOLD": "GOLD",
    "GROWWCAPM": "Nifty Capital Market",
    "BSLNIFTY": "Nifty 50",
    "NV20IETF": "Nifty 50 Value 20",
    "MOSMALL250": "Nifty Smallcap 250",
    "GOLDBETA": "GOLD",
    "MON100": "GLOBAL INDICES",
    "ALPHA": "NIFTY Alpha 50",
    "ITIETF": "Nifty IT",
    "MIDCAPBETA": "Nifty Midcap 150",
    "CPSEETF": "Nifty CPSE",
    "ABSLPSE": "Nifty PSE",
    "HDFCPVTBAN": "Nifty Private Bank",
    "SILVERAG": "SILVER",
    "NIFTYIETF": "Nifty 50",
    "AONENIFTY": "Nifty 50",
    "ALPL30IETF": "Nifty Alpha Low-Volatility 30",
    "ITETF": "Nifty IT",
    "MOM30IETF": "Nifty 200 Momentum 30",
    "NEXT50IETF": "Nifty Next 50",
    "HDFCNIFIT": "Nifty IT",
    "MAHKTECH": "GLOBAL INDICES",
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
    "LICMFGOLD": "GOLD",
    "GROWWMETAL": "Nifty Metal",
    "INFRAIETF": "Nifty Infrastructure",
    "MOMMIDCAP": "BSE Midcap 150 Momentum 30",
    "AUTOIETF": "Nifty Auto",
    "BANKBETA": "Nifty Bank",
    "ALPHAETF": "Nifty 200 Alpha 30",
    "SILVER001": "SILVER",
    "MULTICAP": "Nifty 500 Multicap 50:25:25",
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
    "MASPTOP50": "GLOBAL INDICES",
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
    "BSLGOLDETF": "GOLD",
    "SILVERBND": "SILVER",
    "NIFTYAXIS": "Nifty 50",
    "NIFTYJBLK": "Nifty 50",
    "TNIDETF": "Nifty Private Bank",
    "TOP10ADD": "Nifty Top 10 Equal Weight",
    "EVIETF": "Nifty EV and New Age Automotive",
    "AONETMMQ50": "Nifty Total Market Momentum Quality 50",
    "ECAPINSURE": "BSE Capital Markets & Insurance",
    "CEMNTGROWW": "Nifty Cements",
    "GROWWEV": "Nifty EV and New Age Automotive",
    "MONQ50": "GLOBAL INDICES",
    "HDFCGROWTH": "Nifty Growth Sectors 15",
    "MOHEALTH": "BSE Healthcare",
    "ITBETA": "Nifty IT",
    "GROWWMOM50": "Nifty 500 Momentum 50",
    "HDFCNIFTY": "Nifty 50",
    "IVZINGOLD": "GOLD",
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
    "QGOLDHALF": "GOLD",
    "SELECTIPO": "BSE Select IPO",
    "FMCGADD": "Nifty FMCG",
    "HEALTHADD": "Nifty Healthcare",
    "MID150": "Nifty Midcap 150",
    "ABSLBANETF": "Nifty Bank",
    "MOSILVER": "SILVER",
    "NV20": "Nifty 50 Value 20",
    "SBIPSUBNK": "BSE PSU Bank",
    "HDFCSENSEX": "BSE Sensex",
    "GROWWPSUBK": "Nifty PSU Bank",
    "NIF500BETA": "Nifty 500",
    "EVINDIA": "Nifty EV and New Age Automotive",
    "HNGSNGBEES": "GLOBAL INDICES",
    "HDFCNIF100": "Nifty 100",
    "INFRA": "Nifty India Infrastructure & Logistics",
    "CONSUMBEES": "Nifty India Consumption",
    "PHARMAIETF": "Nifty Pharma",
    "HDFCNIMEG": "Nifty Metal",
    "HDFCNEXT50": "Nifty Next 50",
    "SMALLIETF": "Nifty Smallcap 250",
    "ESILVER": "SILVER",
    "SBIVALETF": "Nifty 200 Value 30",
    "SBISMLETF": "Nifty Smallcap 250",
    "MIDBANKADD": "BSE MidSmall Private Banks",
    "MOLOWVOL": "Nifty Midcap 100",
    "COMMOIETF": "Nifty Commodities",
    "GROWWN200": "Nifty 200",
    "NIF100IETF": "Nifty 100",
    "NIFTYQLITY": "Nifty 200 Quality 30",
    "SENSEXETF": "BSE Sensex",
    "EBANK10": "BSE Top 10 Banks",
    "SBIQUALITY": "Nifty 200 Quality 30",
    "HEALTHCARE": "Nifty 500 Healthcare",
    "GROWWLOVOL": "Nifty 500 Low Volatility 50",
    "MOREIT": "Nifty REITs & Realty",
    "IVZINNIFTY": "Nifty 50",
    "ABSL10BANK": "BSE Top 10 Banks",
    "SILVER360": "SILVER",
    "HDFCBSE500": "BSE 500",
    "MOMETAL": "Nifty Metal",
    "SBIMIDMOM": "Nifty Midcap 150 Momentum 50",
    "GROWWCHEM": "Nifty Chemicals",
    "NEXT50BETA": "Nifty Next 50",
    "NIF100BEES": "Nifty 100",
    "QUALITY30": "Nifty 200 Quality 30",
    "NIFTY100EW": "Nifty 100 Equal Weight",
    "VALUEAXIS": "Nifty 500 Value 50",
    "INSURADD": "BSE Insurance Index",
    "MNC": "Nifty MNC",
    "MOMENTUM": "Nifty 200 Momentum 30",
    "TECH": "Nifty IT",
    "MOGOLD": "GOLD",
    "NEXT50": "Nifty Next 50",
    "BIRLATOTAL": "BSE Total Market",
    "BANKETF": "Nifty Bank",
    "VALUE": "Nifty 500 Value 50",
    "NXT100CASE": "Nifty Next 100",
}
DEFAULT_ETF_UNIVERSE = list(ETF_SECTOR_MAP.keys())

st.set_page_config(
    page_title="Daily ETF Dip Scanner (Incl. Gold & Silver)",
    page_icon="📈",
    layout="wide",
)

st.title("📈 Daily ETF Dip Scanner (Incl. Gold & Silver)")
st.caption(
    f"{len(DEFAULT_ETF_UNIVERSE)} Non-Debt NSE ETFs (Equity + Global + Gold + Silver • Volume ≥ 20K • Deepest Dip First)"
)


def fetch_etf_snapshots(symbols: List[str]) -> List[Dict]:
    """Batch-fetch latest NSE ETF prices & volumes from Yahoo Finance (.NS)."""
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


def select_dip_etfs(
    snapshots: List[Dict],
    budget: float,
    min_drop: float,
    min_volume: int,
    max_picks: int,
    exclude_symbols: set,
) -> List[Dict]:
    """Select deepest-falling non-Debt ETFs above min_drop & min_volume (distinct sectors)."""
    candidates = []
    for item in snapshots:
        if item["symbol"].upper() in exclude_symbols:
            continue
        drop_pct = -item["pct_change"]
        if drop_pct >= min_drop and item["volume"] >= min_volume and item["ltp"] <= budget:
            enriched = dict(item)
            enriched["drop_pct"] = drop_pct
            candidates.append(enriched)

    if not candidates:
        return []

    # Sort by DEEPEST DROP first, then highest volume ("Jo sabse zyada gira wo buy karna hai")
    candidates.sort(key=lambda x: (x["drop_pct"], x["volume"]), reverse=True)

    picked: List[Dict] = []
    used_sectors = set()
    for c in candidates:
        sec = c.get("sector", "Other")
        if max_picks > 1 and sec in used_sectors:
            continue
        used_sectors.add(sec)
        picked.append(c)
        if len(picked) >= max_picks:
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
    if row["Status"] == "🌟 Buy Today":
        return ["background-color: #d1fae5; color: #065f46; font-weight: 600;"] * len(row)
    if row["Status"] == "✅ Eligible":
        return ["background-color: #ecfdf5; color: #065f46;"] * len(row)
    return [""] * len(row)


# ------------------------------------------------------------------------------
# Sidebar: Strategy Rules ("Points To Remember")
# ------------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Filter & Auto-Update")
    auto_refresh = st.toggle("🔄 Auto-Update (Every 60 sec)", value=True)
    budget = st.number_input("Daily Budget (₹)", min_value=100, max_value=100000, value=500, step=50)
    min_drop = st.number_input("Min Dip (%) — Slide Rule: 2.0%", min_value=0.1, max_value=15.0, value=2.0, step=0.1)
    min_volume = st.number_input(
        "Min Volume — Slide Rule: 20,000",
        min_value=1000,
        max_value=50000000,
        value=20000,
        step=5000,
    )
    max_picks = st.slider("ETFs to Buy Per Day (Slide Rule: 1)", min_value=1, max_value=3, value=1)
    exclude_raw = st.text_input(
        "Yesterday's ETF (Skip Today)",
        value="",
        placeholder="e.g. GOLDBEES, ITBEES",
        help="कल खरीदा हुआ ETF यहाँ लिखें ताकि आज वह दोबारा पिक न हो।",
    )
    exclude_symbols = {s.strip().upper() for s in exclude_raw.split(",") if s.strip()}

    selected_etfs = st.multiselect(
        f"ETF Watchlist ({len(DEFAULT_ETF_UNIVERSE)} ETFs incl. Gold/Silver)",
        options=DEFAULT_ETF_UNIVERSE,
        default=DEFAULT_ETF_UNIVERSE,
    )

    st.info(
        "• दोपहर 3:00 PM के बाद चेक करें और Shoonya में मैनुअल Buy करें।\n"
        "• हरे रंग (Green) में सबसे ज़्यादा गिरे हुए योग्य ETFs दिखेंगे।\n"
        "• कोई Debt/Liquid ETF शामिल नहीं है।"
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
        with st.spinner(f"{len(selected_etfs)} NSE ETFs (Gold/Silver सहित) अपडेट हो रहे हैं..."):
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

    picks = select_dip_etfs(
        snapshots,
        budget=budget,
        min_drop=min_drop,
        min_volume=min_volume,
        max_picks=max_picks,
        exclude_symbols=exclude_symbols,
    )
    picked_symbols = {p["symbol"] for p in picks}

    rows = []
    for s in snapshots:
        drop_pct = -s["pct_change"]
        in_range = drop_pct >= min_drop
        has_vol = s["volume"] >= min_volume
        is_excluded = s["symbol"].upper() in exclude_symbols
        is_picked = s["symbol"] in picked_symbols

        if is_picked:
            status = "🌟 Buy Today"
        elif is_excluded:
            status = "⏭️ Skipped"
        elif in_range and has_vol:
            status = "✅ Eligible"
        else:
            status = "—"

        rows.append(
            {
                "ETF Symbol": s["symbol"],
                "Category / Sector": s["sector"],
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
    m2.metric("Dip ≥ {:.1f}% & Vol ≥ {:,}".format(min_drop, min_volume), int(df["Status"].isin(["🌟 Buy Today", "✅ Eligible"]).sum()))
    m3.metric("Top Pick Today", picks[0]["symbol"] if picks else "Leave for the day")

    st.subheader("🎯 आज का Recommended ETF (सबसे ज़्यादा गिरा हुआ)")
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
            f"आज कोई भी {min_volume:,}+ वॉल्यूम वाला गैर-Debt ETF **{min_drop}% या उससे ज़्यादा** नहीं गिरा — "
            f"**Leave for the day (आज कोई खरीद न करें)।**"
        )

    st.subheader("📊 All Tracked NSE ETFs incl. Gold & Silver (Green = Recommended)")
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
