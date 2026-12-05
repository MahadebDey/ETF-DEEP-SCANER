import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

# --- CONFIG & CONSTANTS ---
# Comprehensive list of high-liquidity Indian ETFs (Volume > 1M avg) covering diverse sectors
HIGH_VOLUME_ETFS = {
    "Nifty 50": "NIFTYBEES.NS",
    "Next 50": "JUNIORBEES.NS",
    "Bank Nifty": "BANKBEES.NS",
    "IT": "ITBEES.NS",
    "Midcap 150": "MID150BEES.NS",
    "PSU Bank": "PSUBNKBEES.NS",
    "Auto": "AUTOBEES.NS",
    "Pharma": "PHARMABEES.NS",
    "Commodities/CPSE": "CPSEETF.NS",
    "Consumption": "CONSUMBEES.NS",
    "Private Bank": "PVTBANIETF.NS",
    "Metal": "METALIETF.NS",
    "Defence": "SBIDEFETF.NS",
    "Smallcap 250": "HDFCSML250.NS",
    "Healthcare": "HEALTHIETF.NS"
}

def fetch_etf_data(tickers):
    """Fetch daily market data from Yahoo Finance."""
    data = []
    for sector, ticker in tickers.items():
        try:
            ticker_obj = yf.Ticker(ticker)
            hist = ticker_obj.history(period="5d")
            if len(hist) < 2:
                continue
            
            current_price = hist['Close'].iloc[-1]
            prev_close = hist['Close'].iloc[-2]
            volume = hist['Volume'].iloc[-1]
            change_pct = ((current_price - prev_close) / prev_close) * 100
            
            data.append({
                "Sector": sector,
                "Ticker": ticker,
                "LTP": round(current_price, 2),
                "Prev Close": round(prev_close, 2),
                "Change (%)": round(change_pct, 2),
                "Volume": volume
            })
        except Exception as e:
            continue
    return pd.DataFrame(data)

# --- STREAMLIT UI ---
st.set_page_config(page_title="Diversified ETF Dip Scanner", layout="wide")
st.title("🧺 Diversified ETF Daily Dip Scanner")
st.markdown("Tracks high-volume ETFs across multiple sectors to identify the deepest daily drops for manual SIP execution.")

# Sidebar Parameters
st.sidebar.header("Strategy Settings")
daily_budget = st.sidebar.number_input("Daily Investment Budget (INR)", min_value=100, value=500, step=100)
min_volume = st.sidebar.number_input("Minimum Daily Volume", value=1000000, step=100000)
num_sectors = st.sidebar.slider("Number of Sectors to Pick", min_value=1, max_value=4, value=3)

if st.button("Scan Market"):
    df = fetch_etf_data(HIGH_VOLUME_ETFS)
    
    if not df.empty:
        # Filter by volume
        df_filtered = df[df['Volume'] >= min_volume].copy()
        
        # Sort by most negative change
        df_sorted = df_filtered.sort_values(by="Change (%)", ascending=True)
        
        st.subheader("Market Summary")
        st.dataframe(df_sorted.style.format({
            "LTP": "{:.2f}",
            "Prev Close": "{:.2f}",
            "Change (%)": "{:.2f}%",
            "Volume": "{:,}"
        }), use_container_width=True, hide_index=True)
        
        # Select top N distinct sectors
        selected_picks = []
        seen_sectors = set()
        for _, row in df_sorted.iterrows():
            if row['Sector'] not in seen_sectors:
                seen_sectors.add(row['Sector'])
                selected_picks.append(row)
                if len(selected_picks) == num_sectors:
                    break
        
        st.divider()
        st.subheader(f"🎯 Top {num_sectors} Sector Picks for Today's SIP")
        
        if selected_picks:
            cols = st.columns(len(selected_picks))
            split_budget = daily_budget / len(selected_picks)
            
            for i, pick in enumerate(selected_picks):
                qty = int(split_budget // pick['LTP'])
                with cols[i]:
                    st.metric(label=pick['Sector'], value=f"₹{pick['LTP']}", delta=f"{pick['Change (%)']}%")
                    st.write(f"**Ticker:** {pick['Ticker']}")
                    st.write(f"**Volume:** {pick['Volume']:,}")
                    st.info(f"Allocate **₹{split_budget:.0f}** to buy **{qty} qty**")
        else:
            st.warning("No ETFs met the criteria.")
    else:
        st.error("Failed to fetch data. Please check connection.")
