import {
  Stack,
  H1,
  H2,
  H3,
  Text,
  Table,
  Card,
  CardHeader,
  CardBody,
  Grid,
  Stat,
  Row,
  Pill,
  Callout,
  Divider,
} from "cursor/canvas";
import { useCanvasState } from "cursor/canvas";

const TABS = ["Stocks", "ETFs", "Crypto", "Data APIs"] as const;

type Tab = (typeof TABS)[number];

const STOCKS = [
  /* STOCKS_DATA */
];

const ETFS = [
  /* ETFS_DATA */
];

const CRYPTOS = [
  /* CRYPTOS_DATA */
];

const APIS = [
  {
    provider: "Alpaca",
    cost: "Free (data only)",
    freeTier: "5 req/sec; no hard daily cap",
    assets: "US stocks, ETFs",
    realtime: "Yes",
    supports: "Price, daily bars (fundamentals limited)",
    notes: "Best free price feed for stocks/ETFs; no crypto; use yfinance/FMP for fundamentals",
  },
  {
    provider: "Twelve Data",
    cost: "Free; paid from $29/mo",
    freeTier: "800 calls/day; 8 calls/min",
    assets: "Stocks, ETFs, crypto, forex",
    realtime: "Delayed (free)",
    supports: "Price, market cap, fundamentals, earnings",
    notes: "One API for all asset classes; slow free rate limit",
  },
  {
    provider: "Finnhub",
    cost: "Free; paid ~$50/mo",
    freeTier: "300 calls/day; 60 calls/min; WS 50 symbols",
    assets: "Stocks, ETFs, forex, crypto",
    realtime: "Yes (limited)",
    supports: "Price, market cap, financial statements",
    notes: "Real-time + fundamentals; non-commercial free tier",
  },
  {
    provider: "Databento",
    cost: "Free tier; paid negotiated",
    freeTier: "250,000 messages/month",
    assets: "Stocks, futures, options, crypto",
    realtime: "Yes",
    supports: "Price, ticks, order book",
    notes: "Commercial-friendly; high-volume raw data; no fundamentals",
  },
  {
    provider: "CoinGecko",
    cost: "Free; paid plans from ~$129/mo",
    freeTier: "10,000+ coins; ~10-30 calls/min",
    assets: "Crypto only",
    realtime: "Yes",
    supports: "Price, market cap, volume, historical",
    notes: "One /coins/markets call can fetch all 20 tokens",
  },
  {
    provider: "CoinMarketCap",
    cost: "Free; paid plans available",
    freeTier: "15,000 credits/mo; 50 req/min",
    assets: "Crypto only",
    realtime: "Yes",
    supports: "Price, market cap, volume, metadata",
    notes: "Clear monthly credit budget; good for crypto dashboards",
  },
  {
    provider: "Polygon.io",
    cost: "From $99/mo",
    freeTier: "None",
    assets: "Stocks, ETFs, crypto, forex",
    realtime: "Yes",
    supports: "Price, market cap, aggregates",
    notes: "Most reliable paid consolidated price feed; fundamentals via separate provider",
  },
];

function formatStockRows() {
  return STOCKS.map((s) => [
    s.rank.toString(),
    s.ticker,
    s.company,
    s.sector,
    s.price,
    s.marketCap,
    s.revenue,
    s.netIncome,
    s.revGrowth,
    s.driver,
  ]);
}

function formatEtfRows() {
  return ETFS.map((e) => [
    e.rank.toString(),
    e.ticker,
    e.name,
    e.price,
    e.category,
    e.aum,
    e.er,
    e.y1,
    e.focus,
  ]);
}

function formatCryptoRows() {
  return CRYPTOS.map((c) => [
    c.rank.toString(),
    c.ticker,
    c.name,
    c.price,
    c.category,
    c.thesis,
    c.risk,
  ]);
}

function formatApiRows() {
  return APIS.map((a) => [
    a.provider,
    a.cost,
    a.freeTier,
    a.assets,
    a.realtime,
    a.supports,
    a.notes,
  ]);
}

export default function GrowthWatchlistCanvas() {
  const [activeTab, setActiveTab] = useCanvasState<Tab>("activeTab", "Stocks");

  return (
    <Stack gap={16} style={{ padding: 16, maxWidth: 1600, margin: "0 auto" }}>
      <H1>Growth Watchlist & Data API Review</H1>
      <Text tone="secondary">
        Research snapshot with live prices and fundamentals. Updated daily by
        fetching from Yahoo Finance (stocks/ETFs) and CoinGecko (crypto).
      </Text>

      <Callout tone="warning" title="Not financial advice">
        Prices and fundamentals are a snapshot from free data providers and can
        be delayed. Do your own due diligence before investing.
      </Callout>

      <Grid columns={4} gap={12}>
        <Stat value="50" label="High-growth stocks" tone="info" />
        <Stat value="50" label="Growth / thematic ETFs" tone="info" />
        <Stat value="20" label="Crypto candidates" tone="info" />
        <Stat value="7" label="Data API options" tone="info" />
      </Grid>

      <Row gap={8} align="center" wrap>
        <Pill active={activeTab === "Stocks"} onClick={() => setActiveTab("Stocks")}>Stocks</Pill>
        <Pill active={activeTab === "ETFs"} onClick={() => setActiveTab("ETFs")}>ETFs</Pill>
        <Pill active={activeTab === "Crypto"} onClick={() => setActiveTab("Crypto")}>Crypto</Pill>
        <Pill active={activeTab === "Data APIs"} onClick={() => setActiveTab("Data APIs")}>Data APIs</Pill>
      </Row>

      {activeTab === "Stocks" && (
        <Stack gap={12}>
          <H2>Top 50 High-Growth Stocks</H2>
          <Text tone="secondary">
            Ranked by a revenue-growth screen. Price, market cap, revenue, and net
            income are fetched from Yahoo Finance.
          </Text>
          <Card>
            <CardHeader trailing={`${STOCKS.length} tickers`}>Growth stocks</CardHeader>
            <CardBody style={{ padding: 0 }}>
              <Table
                headers={["#", "Ticker", "Company", "Sector", "Price", "Mkt Cap", "Revenue", "Net Income", "Rev Growth", "Key Driver"]}
                rows={formatStockRows()}
                columnAlign={["left", "left", "left", "left", "right", "right", "right", "right", "right", "left"]}
                striped
                stickyHeader
              />
            </CardBody>
          </Card>
        </Stack>
      )}

      {activeTab === "ETFs" && (
        <Stack gap={12}>
          <H2>Top 50 Growth-Oriented ETFs</H2>
          <Text tone="secondary">
            Core growth and thematic funds. Current ETF price is fetched from
            Yahoo Finance; AUM, ER, and 1Y return are from fund databases.
          </Text>
          <Card>
            <CardHeader trailing={`${ETFS.length} tickers`}>ETFs</CardHeader>
            <CardBody style={{ padding: 0 }}>
              <Table
                headers={["#", "Ticker", "Name", "Price", "Category", "AUM", "ER", "1Y", "Focus"]}
                rows={formatEtfRows()}
                columnAlign={["left", "left", "left", "right", "left", "right", "right", "right", "left"]}
                striped
                stickyHeader
              />
            </CardBody>
          </Card>
        </Stack>
      )}

      {activeTab === "Crypto" && (
        <Stack gap={12}>
          <H2>Top 20 High-Growth Cryptocurrencies</H2>
          <Text tone="secondary">
            Mix of core benchmarks, revenue-generating DeFi, high-beta L1s, and
            AI / RWA themes. Prices are fetched from CoinGecko.
          </Text>
          <Card>
            <CardHeader trailing={`${CRYPTOS.length} tokens`}>Cryptocurrencies</CardHeader>
            <CardBody style={{ padding: 0 }}>
              <Table
                headers={["#", "Ticker", "Name", "Price", "Category", "Thesis", "Risk"]}
                rows={formatCryptoRows()}
                columnAlign={["left", "left", "left", "right", "left", "left", "left"]}
                striped
                stickyHeader
              />
            </CardBody>
          </Card>
        </Stack>
      )}

      {activeTab === "Data APIs" && (
        <Stack gap={12}>
          <H2>Cheap Data API Options for Daily Refresh</H2>
          <Text tone="secondary">
            For daily closing prices, market cap, revenue, and net income on
            50 stocks + 50 ETFs + 20 cryptos, the cheapest path is usually a
            free stock API + a free crypto API.
          </Text>
          <Card>
            <CardHeader trailing="daily price + fundamentals">API comparison</CardHeader>
            <CardBody style={{ padding: 0 }}>
              <Table
                headers={["Provider", "Cost", "Free Tier", "Assets", "Real-Time", "Supports", "Notes"]}
                rows={formatApiRows()}
                columnAlign={["left", "left", "left", "left", "left", "left", "left"]}
                striped
                stickyHeader
              />
            </CardBody>
          </Card>

          <Divider />

          <H3>Recommended free daily-fetch architecture</H3>
          <Grid columns={2} gap={12}>
            <Card>
              <CardHeader>Option A: Best coverage, zero cost</CardHeader>
              <CardBody>
                <Text>
                  Use <strong>Alpaca</strong> or <strong>yfinance</strong> for US
                  stocks and ETFs (price, market cap, revenue, net income) and
                  use <strong>CoinGecko</strong> or <strong>CoinMarketCap</strong>
                  for crypto prices (one bulk call covers all 20 tokens).
                </Text>
              </CardBody>
            </Card>
            <Card>
              <CardHeader>Option B: One API for everything</CardHeader>
              <CardBody>
                <Text>
                  Use <strong>Twelve Data</strong> free tier. It covers stocks,
                  ETFs, and crypto, plus fundamentals, but the 8 calls/minute
                  limit means fetching 120 symbols takes ~15 minutes. Good for a
                  scheduled batch job.
                </Text>
              </CardBody>
            </Card>
            <Card>
              <CardHeader>Option C: Production / high volume</CardHeader>
              <CardBody>
                <Text>
                  Use <strong>Databento</strong> for commercial, high-throughput
                  price data. 250k messages/month free tier is enough for 120
                  daily symbols plus real-time ticks.
                </Text>
              </CardBody>
            </Card>
            <Card>
              <CardHeader>Option D: Cleanest paid option</CardHeader>
              <CardBody>
                <Text>
                  Use <strong>Polygon.io</strong> (~$99/mo). It is the most
                  reliable paid source for consolidated real-time stocks, ETFs,
                  and crypto, including fundamentals.
                </Text>
              </CardBody>
            </Card>
          </Grid>
        </Stack>
      )}
    </Stack>
  );
}
