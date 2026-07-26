#!/usr/bin/env python3
"""
Fetch a daily snapshot of prices and fundamentals for the growth watchlist
and regenerate the Cursor Canvas file with the data embedded.

Usage (from the workspace root):
    PYTHONPATH=./vendor python3 scripts/update_watchlist.py

Data sources:
    - Yahoo Finance via yfinance (stocks & ETFs)
    - CoinGecko (crypto)
"""

import json
import time
from pathlib import Path
from typing import Optional

import requests
import yfinance as yf

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "scripts" / "watchlist_template.tsx"
# Cursor-managed canvases directory; the IDE only detects files here.
OUTPUT = Path("/Users/gabe/.cursor/projects/Users-gabe-Desktop-DS-Projects-Claude-Code-Stock-Analysis/canvases/growth-watchlist-and-api-review.canvas.tsx")

STOCKS = [
    # (rank, ticker, company, sector, yf_ticker, rev_growth, driver)
    (1, "NVDA", "NVIDIA", "Semiconductors", "NVDA", "65.5%", "AI GPU / data center demand"),
    (2, "ANET", "Arista Networks", "Networking", "ANET", "28.6%", "AI networking / cloud Ethernet"),
    (3, "CRDO", "Credo Technology", "Semiconductors", "CRDO", "205.7%", "High-speed connectivity for AI clusters"),
    (4, "AVGO", "Broadcom", "Semiconductors", "AVGO", "23.9%", "Custom AI chips / VMware integration"),
    (5, "MA", "Mastercard", "Payments", "MA", "16.4%", "Cross-border payments / B2B services"),
    (6, "GOOGL", "Alphabet", "Internet", "GOOGL", "15.1%", "Cloud AI capex / Search monetization"),
    (7, "NFLX", "Netflix", "Streaming", "NFLX", "15.9%", "Ad-tier scaling / paid sharing"),
    (8, "MU", "Micron Technology", "Semiconductors", "MU", "48.9%", "HBM memory for AI accelerators"),
    (9, "PTC", "PTC Inc.", "Software", "PTC", "19.2%", "Industrial IoT / AR / CAD software"),
    (10, "LLY", "Eli Lilly", "Pharma", "LLY", "44.7%", "GLP-1 obesity / diabetes drugs"),
    (11, "DXCM", "DexCom", "MedTech", "DXCM", "15.6%", "CGM market expansion"),
    (12, "META", "Meta Platforms", "Internet", "META", "22.2%", "AI infra / Reels / ad automation"),
    (13, "ADI", "Analog Devices", "Semiconductors", "ADI", "16.9%", "Industrial / automotive analog chips"),
    (14, "YOU", "Clear Secure", "Software", "YOU", "16.9%", "Digital identity / airport security"),
    (15, "PLTR", "Palantir", "Software", "PLTR", "56.2%", "Government & enterprise AI platforms"),
    (16, "KNSL", "Kinsale Capital", "Insurance", "KNSL", "18.0%", "Specialty E&S insurance growth"),
    (17, "VRT", "Vertiv", "Electronics", "VRT", "27.7%", "Data center power & cooling"),
    (18, "ISRG", "Intuitive Surgical", "MedTech", "ISRG", "20.5%", "Da Vinci robot system upgrades"),
    (19, "EVER", "EverQuote", "Internet", "EVER", "38.5%", "Digital insurance marketplace"),
    (20, "DUOL", "Duolingo", "Software", "DUOL", "38.7%", "AI-driven language learning"),
    (21, "RMBS", "Rambus", "Semiconductors", "RMBS", "27.1%", "Memory IP / security chips"),
    (22, "ELTP", "Elite Pharmaceuticals", "Pharma", "ELTP", "48.4%", "Generic drug portfolio growth"),
    (23, "DAVE", "Dave Inc.", "Fintech", "DAVE", "59.7%", "Digital banking / cash advance"),
    (24, "BEIGF", "BeOne Medicines", "Biotech", "BEIGF", "40.2%", "Early-stage oncology pipeline"),
    (25, "ALL-PJ", "Allstate Corp", "Insurance", "ALL", "1,706%", "Rate hikes / underwriting turnaround"),
    (26, "ALAB", "Astera Labs", "Semiconductors", "ALAB", "115.1%", "Cloud connectivity / PCIe retimers"),
    (27, "RDDT", "Reddit", "Internet", "RDDT", "69.4%", "Ad platform / data licensing"),
    (28, "NOW", "ServiceNow", "Software", "NOW", "20.9%", "Enterprise workflow AI"),
    (29, "VEEV", "Veeva Systems", "Software", "VEEV", "16.3%", "Life sciences cloud software"),
    (30, "CRMD", "CorMedix", "Biotech", "CRMD", "617%", "Infection prevention therapies"),
    (31, "ELA", "Envela", "Consumer", "ELA", "33.6%", "Recommerce / luxury goods"),
    (32, "KRYS", "Krystal Biotech", "Biotech", "KRYS", "33.9%", "Gene therapy / dermatology"),
    (33, "ADUS", "Addus HomeCare", "Healthcare", "ADUS", "23.2%", "Home-based care services"),
    (34, "APH", "Amphenol", "Electronics", "APH", "51.7%", "Interconnects for AI / EV / defense"),
    (35, "SCCO", "Southern Copper", "Materials", "SCCO", "17.4%", "Copper demand / electrification"),
    (36, "ALNY", "Alnylam", "Biotech", "ALNY", "65.2%", "RNAi therapies / rare disease"),
    (37, "DELL", "Dell Technologies", "Technology Hardware", "DELL", "35.4%", "AI servers / PowerEdge / infrastructure"),
    (38, "BRK-B", "Berkshire Hathaway", "Conglomerate", "BRK-B", "50.2%", "Insurance / rising interest income"),
    (39, "FIVE", "Five Below", "Retail", "FIVE", "22.9%", "Value retail expansion"),
    (40, "NBIX", "Neurocrine Biosciences", "Biotech", "NBIX", "21.4%", "Neurology / endocrine therapies"),
    (41, "KLAC", "KLA", "Semiconductors", "KLAC", "23.9%", "Process control / yield management"),
    (42, "AMD", "Advanced Micro Devices", "Semiconductors", "AMD", "16,011%", "MI300 AI accelerators / data center"),
    (43, "HG", "Hamilton Insurance", "Insurance", "HG", "24.7%", "Bermuda reinsurance growth"),
    (44, "GRMN", "Garmin", "Technology", "GRMN", "15.1%", "Fitness / aviation / marine"),
    (45, "EAT", "Brinker International", "Restaurants", "EAT", "21.9%", "Chili's / Maggiano's turnaround"),
    (46, "BLLN", "BillionToOne", "Diagnostics", "BLLN", "100%", "Genetic testing / oncology liquid biopsy"),
    (47, "APPF", "AppFolio", "Software", "APPF", "19.7%", "Property management SaaS"),
    (48, "HCII", "HCI Group", "Insurance", "HCI", "20.1%", "Florida property insurance"),
    (49, "FMCB", "Farmers & Merchants Bancorp", "Banking", "FMCB", "27.5%", "Community banking / net interest"),
    (50, "ESTC", "Elastic", "Software", "ESTC", "17.3%", "Search / observability / security"),
]

ETFS = [
    (1, "QQQ", "Invesco QQQ Trust", "Large-Cap Growth", "$460.2B", "0.18%", "25.7%", "Nasdaq-100 tech leaders"),
    (2, "VUG", "Vanguard Growth ETF", "Large-Cap Growth", "$220.2B", "0.03%", "14.9%", "US large-cap growth"),
    (3, "SPYM", "SPDR Portfolio S&P 500 ETF", "Large-Cap Blend", "$159.6B", "0.02%", "18.9%", "Low-cost S&P 500 core"),
    (4, "IEMG", "iShares Core MSCI EM", "Emerging Markets", "$149.5B", "0.09%", "28.7%", "Broad emerging markets"),
    (5, "VGT", "Vanguard Information Technology", "Technology", "$138.6B", "0.09%", "36.1%", "US tech sector"),
    (6, "IWF", "iShares Russell 1000 Growth", "Large-Cap Growth", "$123.4B", "0.18%", "11.8%", "Russell 1000 growth"),
    (7, "IJR", "iShares Core S&P Small-Cap", "Small-Cap", "$109.9B", "0.06%", "29.2%", "S&P 600 small caps"),
    (8, "QQQM", "Invesco NASDAQ 100 ETF", "Large-Cap Growth", "$97.6B", "0.15%", "25.7%", "Low-cost Nasdaq-100"),
    (9, "IWM", "iShares Russell 2000", "Small-Cap", "$80.8B", "0.19%", "31.6%", "Broad US small caps"),
    (10, "VB", "Vanguard Small-Cap ETF", "Small-Cap", "$79.9B", "0.03%", "21.0%", "CRSP small-cap index"),
    (11, "VT", "Vanguard Total World Stock", "Global", "$77.7B", "0.06%", "19.5%", "Global equities"),
    (12, "IVW", "iShares S&P 500 Growth", "Large-Cap Growth", "$73.3B", "0.18%", "21.4%", "S&P 500 growth tilt"),
    (13, "SCHG", "Schwab Large-Cap Growth", "Large-Cap Growth", "$59.8B", "0.04%", "14.7%", "DJ large-cap growth"),
    (14, "IWR", "iShares Russell Midcap", "Mid-Cap", "$55.7B", "0.18%", "15.6%", "Russell mid-cap"),
    (15, "SPYG", "SPDR Portfolio S&P 500 Growth", "Large-Cap Growth", "$51.3B", "0.04%", "21.4%", "S&P 500 growth"),
    (16, "SOXX", "iShares Semiconductor ETF", "Semiconductors", "$46.1B", "0.34%", "128.1%", "US chipmakers"),
    (17, "VONG", "Vanguard Russell 1000 Growth", "Large-Cap Growth", "$43.8B", "0.06%", "11.8%", "Low-cost growth tilt"),
    (18, "DGRO", "iShares Core Dividend Growth", "Dividend Growth", "$42.2B", "0.08%", "18.3%", "Quality dividend growers"),
    (19, "VBR", "Vanguard Small-Cap Value", "Small-Cap Value", "$37.2B", "0.05%", "20.4%", "Small-cap value"),
    (20, "TQQQ", "ProShares UltraPro QQQ", "Leveraged", "$33.5B", "0.82%", "62.1%", "3x Nasdaq-100 daily"),
    (21, "MGK", "Vanguard Mega Cap Growth", "Large-Cap Growth", "$32.6B", "0.05%", "16.6%", "Mega-cap growth"),
    (22, "IUSG", "iShares Core S&P U.S. Growth", "Large-Cap Growth", "$31.5B", "0.04%", "21.5%", "Core US growth"),
    (23, "VXF", "Vanguard Extended Market", "Mid/Small-Cap", "$30.7B", "0.05%", "19.8%", "Mid & small-cap ex-S&P 500"),
    (24, "AVUV", "Avantis US Small-Cap Value", "Small-Cap Value", "$29.9B", "0.25%", "32.5%", "Small-cap value quality"),
    (25, "EEM", "iShares MSCI Emerging Markets", "Emerging Markets", "$28.1B", "0.72%", "31.5%", "Broad EM large/mid cap"),
    (26, "XLK", "Technology Select Sector SPDR", "Technology", "$114.6B", "0.08%", "39.3%", "S&P 500 tech sector"),
    (27, "SMH", "VanEck Semiconductor ETF", "Semiconductors", "$67.3B", "0.35%", "105.7%", "Global chipmakers"),
    (28, "VBK", "Vanguard Small-Cap Growth", "Small-Cap Growth", "$23.6B", "0.05%", "21.9%", "US small-cap growth"),
    (29, "ARKK", "ARK Innovation ETF", "Innovation", "$5.9B", "0.75%", "0.5%", "Disruptive tech active"),
    (30, "IGV", "iShares Expanded Tech-Software", "Software", "$13.6B", "0.39%", "19.7%", "Global software leaders"),
    (31, "CIBR", "First Trust NASDAQ Cybersecurity", "Cybersecurity", "$14.4B", "0.58%", "20.6%", "Cybersecurity leaders"),
    (32, "IWO", "iShares Russell 2000 Growth", "Small-Cap Growth", "$14.6B", "0.24%", "29.3%", "Small-cap growth"),
    (33, "ITA", "iShares US Aerospace & Defense", "Defense", "$13.6B", "0.38%", "20.3%", "Aerospace & defense"),
    (34, "GRID", "First Trust Clean Edge Smart Grid", "Infrastructure", "$11.4B", "0.56%", "26.3%", "Smart grid / energy transition"),
    (35, "FBTC", "Fidelity Wise Origin Bitcoin", "Crypto ETF", "$11.0B", "0.25%", "44.9%", "Spot Bitcoin"),
    (36, "AIRR", "First Trust RBA Industrial Renaissance", "Industrials", "$10.5B", "0.69%", "47.2%", "US industrial revival"),
    (37, "JGRO", "JPMorgan Active Growth ETF", "Active Growth", "$9.5B", "0.44%", "9.1%", "Active moat-driven growth"),
    (38, "ARTY", "iShares Future AI & Tech", "Innovation", "$3.4B", "0.47%", "65.6%", "AI & tech frontier"),
    (39, "XT", "iShares Exponential Technologies", "Innovation", "$3.8B", "0.46%", "20.1%", "Disruptive tech themes"),
    (40, "IYW", "iShares US Technology", "Technology", "$24.0B", "0.38%", "37.1%", "US tech giants"),
    (41, "FTEC", "Fidelity MSCI Info Tech", "Technology", "$19.8B", "0.08%", "36.7%", "MSCI tech index"),
    (42, "EWT", "iShares MSCI Taiwan", "Country/Theme", "$10.0B", "0.59%", "73.2%", "Taiwan chipmakers"),
    (43, "XSD", "SPDR S&P Semiconductor", "Semiconductors", "$2.8B", "0.35%", "97.9%", "Equal-weight chipmakers"),
    (44, "PSI", "Invesco Semiconductors", "Semiconductors", "$2.4B", "0.56%", "151.8%", "Dynamic chip factors"),
    (45, "SOXQ", "Invesco PHLX Semiconductor", "Semiconductors", "$2.4B", "0.19%", "120.1%", "PHLX semiconductor index"),
    (46, "QLD", "ProShares Ultra QQQ", "Leveraged", "$13.0B", "0.95%", "45.5%", "2x Nasdaq-100 daily"),
    (47, "TCHP", "T. Rowe Price Blue Chip Growth", "Active Growth", "$2.1B", "0.57%", "7.6%", "Active blue-chip growth"),
    (48, "FBCG", "Fidelity Blue Chip Growth", "Active Growth", "$6.9B", "0.57%", "23.5%", "Quality growth picks"),
    (49, "IXN", "iShares Global Tech", "Technology", "$8.8B", "0.39%", "45.2%", "Global tech"),
    (50, "ONEQ", "Fidelity Nasdaq Composite", "Technology", "$10.4B", "0.21%", "23.0%", "Nasdaq Composite"),
]

CRYPTOS = [
    # (rank, ticker, name, cg_id, category, thesis, risk)
    (1, "BTC", "Bitcoin", "bitcoin", "Core / Store of Value", "Benchmark asset; ETF inflows; institutional adoption", "Low"),
    (2, "ETH", "Ethereum", "ethereum", "Smart Contract Platform", "L2 fee accrual; spot ETF inflows; Pectra upgrade", "Medium"),
    (3, "SOL", "Solana", "solana", "Smart Contract Platform", "Staking ETF BSOL; Firedancer scaling; $1B+ app revenue", "Medium"),
    (4, "XRP", "XRP", "ripple", "Payments", "SEC case resolved; spot ETF filing catalyst", "Medium"),
    (5, "HYPE", "Hyperliquid", "hyperliquid", "DeFi / Derivatives", "Top protocol revenue; daily fee buybacks", "High"),
    (6, "AAVE", "Aave", "aave", "DeFi Lending", "DeFi lending leader; revenue directed to AAVE holders", "Medium"),
    (7, "UNI", "Uniswap", "uniswap", "DeFi DEX", "DEX leader; fee distribution catalyst", "Medium"),
    (8, "LINK", "Chainlink", "chainlink", "Infrastructure / Oracle", "RWA tokenization and DeFi oracle backbone", "Medium"),
    (9, "SUI", "Sui", "sui", "Smart Contract Platform", "High-beta L1 recovery; fast execution", "High"),
    (10, "TAO", "Bittensor", "bittensor", "AI / DePIN", "Decentralized AI subnets; training demand", "Very High"),
    (11, "ONDO", "Ondo Finance", "ondo-finance", "RWA", "Tokenized Treasuries / institutional securities", "High"),
    (12, "RENDER", "Render", "render-token", "AI / DePIN", "Decentralized GPU compute for AI rendering", "High"),
    (13, "AVAX", "Avalanche", "avalanche-2", "Smart Contract Platform", "Enterprise / RWA subnets; institutional adoption", "High"),
    (14, "BNB", "BNB", "binancecoin", "Exchange / Ecosystem", "Binance ecosystem; tokenized internet utility", "Medium"),
    (15, "TON", "TON", "the-open-network", "Smart Contract Platform", "Telegram mini-app funnel; 950M+ users", "High"),
    (16, "ARB", "Arbitrum", "arbitrum", "Layer 2", "Ethereum L2 scaling; DeFi / gaming ecosystem", "High"),
    (17, "OP", "Optimism", "optimism", "Layer 2", "Superchain vision; L2 fee accrual", "High"),
    (18, "NEAR", "NEAR", "near", "AI / Chain Abstraction", "AI agent SDKs; chain abstraction; tokenomics revamp", "High"),
    (19, "KAS", "Kaspa", "kaspa", "Smart Contract Platform", "Smart contracts post-Toccata fork; PoW scalability", "Very High"),
    (20, "PUMP", "Pump.fun", "pump-fun", "Memecoin Platform", "Solana launchpad revenue; high sensitivity to sentiment", "Very High"),
]


def fmt_price_stock(value: Optional[float]) -> str:
    if value is None or value != value:
        return "—"
    return f"${value:,.2f}"


def fmt_price_crypto(value: Optional[float]) -> str:
    if value is None or value != value:
        return "—"
    if value >= 10:
        return f"${value:,.2f}"
    if value >= 1:
        return f"${value:,.4f}"
    return f"${value:,.6f}"


def fmt_large(value: Optional[float]) -> str:
    if value is None or value != value:
        return "—"
    if value >= 1e12:
        return f"${value / 1e12:.2f}T"
    if value >= 1e9:
        return f"${value / 1e9:.2f}B"
    if value >= 1e6:
        return f"${value / 1e6:.2f}M"
    return f"${value:,.0f}"


def _get_stock_data(ticker: str) -> dict:
    info = yf.Ticker(ticker).info
    price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")
    mcap = info.get("marketCap")
    rev = info.get("totalRevenue")
    ni = info.get("netIncomeToCommon")
    return {
        "price": fmt_price_stock(price),
        "marketCap": fmt_large(mcap),
        "revenue": fmt_large(rev),
        "netIncome": fmt_large(ni),
    }


def fetch_stock(ticker: str) -> dict:
    """Return price/mktcap/revenue/netincome for a stock ticker with retry."""
    try:
        return _get_stock_data(ticker)
    except Exception as e:
        print(f"  yfinance error for {ticker}, retrying: {e}")
        time.sleep(1)
        try:
            return _get_stock_data(ticker)
        except Exception as e2:
            print(f"  yfinance retry failed for {ticker}: {e2}")
            return {"price": "—", "marketCap": "—", "revenue": "—", "netIncome": "—"}


def fetch_etf(ticker: str) -> str:
    try:
        info = yf.Ticker(ticker).info
        price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")
        return fmt_price_stock(price)
    except Exception as e:
        print(f"  yfinance error for ETF {ticker}, retrying: {e}")
        time.sleep(1)
        try:
            info = yf.Ticker(ticker).info
            price = info.get("currentPrice") or info.get("regularMarketPrice") or info.get("previousClose")
            return fmt_price_stock(price)
        except Exception as e2:
            print(f"  yfinance retry failed for ETF {ticker}: {e2}")
            return "—"


def fetch_crypto() -> dict:
    ids = ",".join([c[3] for c in CRYPTOS])
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "ids": ids,
        "order": "market_cap_desc",
        "per_page": "250",
        "page": "1",
        "sparkline": "false",
    }
    try:
        r = requests.get(url, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()
        return {c["id"]: c["current_price"] for c in data}
    except Exception as e:
        print(f"  CoinGecko error: {e}")
        return {}


def escape(s: str) -> str:
    return json.dumps(s)


def build_stock_data() -> str:
    print("Fetching stock fundamentals...")
    lines = []
    for rank, ticker, company, sector, yf_ticker, rev_growth, driver in STOCKS:
        data = fetch_stock(yf_ticker)
        line = (
            f"  {{ rank: {rank}, ticker: {escape(ticker)}, company: {escape(company)}, "
            f"sector: {escape(sector)}, price: {escape(data['price'])}, "
            f"marketCap: {escape(data['marketCap'])}, revenue: {escape(data['revenue'])}, "
            f"netIncome: {escape(data['netIncome'])}, revGrowth: {escape(rev_growth)}, "
            f"driver: {escape(driver)} }},"
        )
        lines.append(line)
        time.sleep(0.15)
    return "\n".join(lines)


def build_etf_data() -> str:
    print("Fetching ETF prices...")
    lines = []
    for rank, ticker, name, category, aum, er, y1, focus in ETFS:
        price = fetch_etf(ticker)
        line = (
            f"  {{ rank: {rank}, ticker: {escape(ticker)}, name: {escape(name)}, "
            f"price: {escape(price)}, category: {escape(category)}, aum: {escape(aum)}, "
            f"er: {escape(er)}, y1: {escape(y1)}, focus: {escape(focus)} }},"
        )
        lines.append(line)
        time.sleep(0.15)
    return "\n".join(lines)


def build_crypto_data() -> str:
    print("Fetching crypto prices...")
    prices = fetch_crypto()
    lines = []
    for rank, ticker, name, cg_id, category, thesis, risk in CRYPTOS:
        price = fmt_price_crypto(prices.get(cg_id))
        line = (
            f"  {{ rank: {rank}, ticker: {escape(ticker)}, name: {escape(name)}, "
            f"price: {escape(price)}, category: {escape(category)}, "
            f"thesis: {escape(thesis)}, risk: {escape(risk)} }},"
        )
        lines.append(line)
    return "\n".join(lines)


def main() -> None:
    if not TEMPLATE.exists():
        raise FileNotFoundError(f"Template not found: {TEMPLATE}")
    template = TEMPLATE.read_text()

    stock_data = build_stock_data()
    etf_data = build_etf_data()
    crypto_data = build_crypto_data()

    output = (
        template
        .replace("  /* STOCKS_DATA */", stock_data)
        .replace("  /* ETFS_DATA */", etf_data)
        .replace("  /* CRYPTOS_DATA */", crypto_data)
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(output)
    print(f"\nCanvas updated: {OUTPUT}")


if __name__ == "__main__":
    main()
