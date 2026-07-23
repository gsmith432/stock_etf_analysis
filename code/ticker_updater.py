import pandas as pd
import csv
from typing import Dict, List, Tuple, Optional
import re


class TickerUpdater:
    """
    Updates tickers.csv by finding and adding missing tickers for assets.
    """
    
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        
        # Known stock ticker mappings (company name -> ticker)
        self.stock_mappings = {
            'meta': 'META',
            'facebook': 'META',
            'google': 'GOOGL',
            'alphabet': 'GOOGL',
            'apple': 'AAPL',
            'microsoft': 'MSFT',
            'tesla': 'TSLA',
            'amazon': 'AMZN',
            'nvidia': 'NVDA',
            'netflix': 'NFLX',
            'disney': 'DIS',
            'coca cola': 'KO',
            'coca-cola': 'KO',
            'walmart': 'WMT',
            'jpmorgan': 'JPM',
            'jp morgan': 'JPM',
            'visa': 'V',
            'mastercard': 'MA',
            'boeing': 'BA',
            'intel': 'INTC',
            'amd': 'AMD',
            'paypal': 'PYPL',
            'salesforce': 'CRM',
            'oracle': 'ORCL',
            'adobe': 'ADBE',
            'pfizer': 'PFE',
            'johnson & johnson': 'JNJ',
            'procter & gamble': 'PG',
            'exxon mobil': 'XOM',
            'chevron': 'CVX',
            'home depot': 'HD',
            'mcdonalds': 'MCD',
            'verizon': 'VZ',
            'at&t': 'T',
            'ibm': 'IBM',
            'general electric': 'GE',
            'ford': 'F',
            'general motors': 'GM',
            'caterpillar': 'CAT',
            'united health': 'UNH',
            'unitedhealth': 'UNH',
            
            # Popular ETFs (100 most popular)
            'spdr s&p 500 etf': 'SPY',
            'spy': 'SPY',
            's&p 500 etf': 'SPY',
            's&p 500': 'SPY',
            'invesco qqq trust': 'QQQ',
            'qqq': 'QQQ',
            'nasdaq 100 etf': 'QQQ',
            'vanguard total stock market etf': 'VTI',
            'vti': 'VTI',
            'total stock market': 'VTI',
            'ishares core s&p 500 etf': 'IVV',
            'ivv': 'IVV',
            'vanguard s&p 500 etf': 'VOO',
            'voo': 'VOO',
            'vanguard total bond market etf': 'BND',
            'bnd': 'BND',
            'total bond market': 'BND',
            'ishares msci emerging markets etf': 'EEM',
            'eem': 'EEM',
            'emerging markets etf': 'EEM',
            'ishares russell 2000 etf': 'IWM',
            'iwm': 'IWM',
            'russell 2000 etf': 'IWM',
            'small cap etf': 'IWM',
            'vanguard ftse developed markets etf': 'VEA',
            'vea': 'VEA',
            'developed markets etf': 'VEA',
            'ishares core msci eafe etf': 'IEFA',
            'iefa': 'IEFA',
            'eafe etf': 'IEFA',
            'financial select sector spdr fund': 'XLF',
            'xlf': 'XLF',
            'financial sector etf': 'XLF',
            'technology select sector spdr fund': 'XLK',
            'xlk': 'XLK',
            'technology sector etf': 'XLK',
            'tech sector etf': 'XLK',
            'energy select sector spdr fund': 'XLE',
            'xle': 'XLE',
            'energy sector etf': 'XLE',
            'health care select sector spdr fund': 'XLV',
            'xlv': 'XLV',
            'healthcare sector etf': 'XLV',
            'health care etf': 'XLV',
            'healthcare etf': 'XLV',
            'ark innovation etf': 'ARKK',
            'arkk': 'ARKK',
            'ark invest': 'ARKK',
            'innovation etf': 'ARKK',
            'ishares 20+ year treasury bond etf': 'TLT',
            'tlt': 'TLT',
            'long term treasury': 'TLT',
            '20 year treasury': 'TLT',
            'spdr gold shares': 'GLD',
            'gld': 'GLD',
            'gold etf': 'GLD',
            'vaneck vectors gold miners etf': 'GDX',
            'gdx': 'GDX',
            'gold miners etf': 'GDX',
            'ishares biotechnology etf': 'IBB',
            'ibb': 'IBB',
            'biotech etf': 'IBB',
            'biotechnology etf': 'IBB',
            'real estate select sector spdr fund': 'XLRE',
            'xlre': 'XLRE',
            'real estate etf': 'XLRE',
            'reit etf': 'XLRE',
            'vanguard real estate etf': 'VNQ',
            'vnq': 'VNQ',
            'ishares core msci total international stock etf': 'IXUS',
            'ixus': 'IXUS',
            'total international stock': 'IXUS',
            'vanguard mid cap etf': 'VO',
            'vo': 'VO',
            'mid cap etf': 'VO',
            'vanguard small cap etf': 'VB',
            'vb': 'VB',
            'ishares core s&p mid cap etf': 'IJH',
            'ijh': 'IJH',
            'ishares core s&p small cap etf': 'IJR',
            'ijr': 'IJR',
            'utilities select sector spdr fund': 'XLU',
            'xlu': 'XLU',
            'utilities sector etf': 'XLU',
            'consumer discretionary select sector spdr fund': 'XLY',
            'xly': 'XLY',
            'consumer discretionary etf': 'XLY',
            'consumer staples select sector spdr fund': 'XLP',
            'xlp': 'XLP',
            'consumer staples etf': 'XLP',
            'industrial select sector spdr fund': 'XLI',
            'xli': 'XLI',
            'industrial sector etf': 'XLI',
            'materials select sector spdr fund': 'XLB',
            'xlb': 'XLB',
            'materials sector etf': 'XLB',
            'communication services select sector spdr fund': 'XLC',
            'xlc': 'XLC',
            'communication services etf': 'XLC',
            'ishares msci kokusai etf': 'TOK',
            'tok': 'TOK',
            'ishares core s&p total us stock market etf': 'ITOT',
            'itot': 'ITOT',
            'vanguard value etf': 'VTV',
            'vtv': 'VTV',
            'value etf': 'VTV',
            'vanguard growth etf': 'VUG',
            'vug': 'VUG',
            'growth etf': 'VUG',
            'ishares core u.s. aggregate bond etf': 'AGG',
            'agg': 'AGG',
            'aggregate bond etf': 'AGG',
            'ishares tips bond etf': 'SCHP',
            'schp': 'SCHP',
            'tips etf': 'SCHP',
            'inflation protected etf': 'SCHP',
            'vanguard dividend appreciation etf': 'VIG',
            'vig': 'VIG',
            'dividend appreciation etf': 'VIG',
            'vanguard high dividend yield etf': 'VYM',
            'vym': 'VYM',
            'high dividend yield etf': 'VYM',
            'dividend etf': 'VYM',
            'ishares select dividend etf': 'DVY',
            'dvy': 'DVY',
            'select dividend etf': 'DVY',
            'schwab us broad market etf': 'SCHB',
            'schb': 'SCHB',
            'broad market etf': 'SCHB',
            'schwab us large cap etf': 'SCHX',
            'schx': 'SCHX',
            'large cap etf': 'SCHX',
            'schwab us mid cap etf': 'SCHM',
            'schm': 'SCHM',
            'schwab us small cap etf': 'SCHA',
            'scha': 'SCHA',
            'invesco s&p 500 equal weight etf': 'RSP',
            'rsp': 'RSP',
            'equal weight s&p 500': 'RSP',
            'ishares msci acwi etf': 'ACWI',
            'acwi': 'ACWI',
            'all country world index': 'ACWI',
            'global stock etf': 'ACWI',
            'ishares core msci emerging markets imi etf': 'IEMG',
            'iemg': 'IEMG',
            'emerging markets imi': 'IEMG',
            'vanguard emerging markets stock etf': 'VWO',
            'vwo': 'VWO',
            'emerging markets stock': 'VWO',
            'ishares china large cap etf': 'FXI',
            'fxi': 'FXI',
            'china etf': 'FXI',
            'ishares msci japan etf': 'EWJ',
            'ewj': 'EWJ',
            'japan etf': 'EWJ',
            'ishares msci europe etf': 'EZU',
            'ezu': 'EZU',
            'europe etf': 'EZU',
            'spider portfolio s&p 500 etf': 'SPLG',
            'splg': 'SPLG',
            'ark genomics revolution etf': 'ARKG',
            'arkg': 'ARKG',
            'genomics etf': 'ARKG',
            'ark fintech innovation etf': 'ARKF',
            'arkf': 'ARKF',
            'fintech etf': 'ARKF',
            'ark autonomous technology & robotics etf': 'ARKQ',
            'arkq': 'ARKQ',
            'robotics etf': 'ARKQ',
            'autonomous technology etf': 'ARKQ',
            'ark next generation internet etf': 'ARKW',
            'arkw': 'ARKW',
            'internet etf': 'ARKW',
            'next generation internet': 'ARKW',
            'first trust nasdaq cybersecurity etf': 'CIBR',
            'cibr': 'CIBR',
            'cybersecurity etf': 'CIBR',
            'global x robotics & artificial intelligence etf': 'BOTZ',
            'botz': 'BOTZ',
            'ai etf': 'BOTZ',
            'artificial intelligence etf': 'BOTZ',
            'vaneck vectors semiconductor etf': 'SMH',
            'smh': 'SMH',
            'semiconductor etf': 'SMH',
            'chip etf': 'SMH',
            'invesco solar etf': 'TAN',
            'tan': 'TAN',
            'solar etf': 'TAN',
            'clean energy etf': 'TAN',
            'first trust cloud computing etf': 'SKYY',
            'skyy': 'SKYY',
            'cloud computing etf': 'SKYY',
            'ishares global clean energy etf': 'ICLN',
            'icln': 'ICLN',
            'global clean energy': 'ICLN',
            'renewable energy etf': 'ICLN'
        }
        
        # Known crypto ID mappings (name -> coingecko ID)
        self.crypto_mappings = {
            'bitcoin': 'bitcoin',
            'btc': 'bitcoin',
            'ethereum': 'ethereum',
            'eth': 'ethereum',
            'solana': 'solana',
            'sol': 'solana',
            'xrp': 'ripple',
            'ripple': 'ripple',
            'cardano': 'cardano',
            'ada': 'cardano',
            'dogecoin': 'dogecoin',
            'doge': 'dogecoin',
            'polygon': 'matic-network',
            'matic': 'matic-network',
            'chainlink': 'chainlink',
            'link': 'chainlink',
            'avalanche': 'avalanche-2',
            'avax': 'avalanche-2',
            'polkadot': 'polkadot',
            'dot': 'polkadot',
            'litecoin': 'litecoin',
            'ltc': 'litecoin',
            'bitcoin cash': 'bitcoin-cash',
            'bch': 'bitcoin-cash',
            'stellar': 'stellar',
            'xlm': 'stellar',
            'cosmos': 'cosmos',
            'atom': 'cosmos',
            'tron': 'tron',
            'trx': 'tron',
            'monero': 'monero',
            'xmr': 'monero',
            'ethereum classic': 'ethereum-classic',
            'etc': 'ethereum-classic',
            'algorand': 'algorand',
            'algo': 'algorand',
            'vechain': 'vechain',
            'vet': 'vechain',
            'filecoin': 'filecoin',
            'fil': 'filecoin',
            'hedera': 'hedera-hashgraph',
            'hbar': 'hedera-hashgraph',
            'near': 'near',
            'near protocol': 'near',
            'internet computer': 'internet-computer',
            'icp': 'internet-computer',
            'the graph': 'the-graph',
            'grt': 'the-graph',
            'sandbox': 'the-sandbox',
            'sand': 'the-sandbox',
            'decentraland': 'decentraland',
            'mana': 'decentraland',
            'axie infinity': 'axie-infinity',
            'axs': 'axie-infinity'
        }
    
    def read_csv(self) -> List[List[str]]:
        """Read CSV file and return as list of rows."""
        try:
            with open(self.csv_path, 'r', newline='', encoding='utf-8') as file:
                reader = csv.reader(file)
                return [row for row in reader]
        except FileNotFoundError:
            print(f"Error: File {self.csv_path} not found")
            return []
        except Exception as e:
            print(f"Error reading CSV: {str(e)}")
            return []
    
    def write_csv(self, rows: List[List[str]]) -> None:
        """Write rows back to CSV file."""
        try:
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerows(rows)
            print(f"Successfully updated {self.csv_path}")
        except Exception as e:
            print(f"Error writing CSV: {str(e)}")
    
    def normalize_name(self, name: str) -> str:
        """Normalize asset name for matching."""
        if not name:
            return ""
        return re.sub(r'[^\w\s-]', '', name.lower().strip())
    
    def find_ticker(self, asset_name: str) -> Optional[str]:
        """
        Find appropriate ticker for given asset name.
        Returns ticker if found, None otherwise.
        """
        if not asset_name:
            return None
            
        normalized = self.normalize_name(asset_name)
        
        # Check crypto mappings first (since they're more specific)
        if normalized in self.crypto_mappings:
            return self.crypto_mappings[normalized]
        
        # Check stock mappings
        if normalized in self.stock_mappings:
            return self.stock_mappings[normalized]
        
        # Check for partial matches in stock names
        for key, ticker in self.stock_mappings.items():
            if key in normalized or normalized in key:
                return ticker
        
        # Check for partial matches in crypto names
        for key, crypto_id in self.crypto_mappings.items():
            if key in normalized or normalized in key:
                return crypto_id
        
        return None
    
    def identify_missing_tickers(self) -> List[Tuple[int, str]]:
        """
        Identify rows with missing or empty tickers.
        Returns list of (row_index, asset_name) tuples.
        """
        rows = self.read_csv()
        missing = []
        
        for i, row in enumerate(rows):
            # Skip header row
            if i == 0:
                continue
                
            # Check if row has at least 2 columns and ticker is missing/empty
            if len(row) >= 2:
                asset_name = row[0].strip() if row[0] else ""
                ticker = row[1].strip() if row[1] else ""
                
                if asset_name and not ticker:
                    missing.append((i, asset_name))
        
        return missing
    
    def update_missing_tickers(self) -> None:
        """
        Main function to update CSV with missing tickers.
        """
        print(f"Checking {self.csv_path} for missing tickers...")
        
        rows = self.read_csv()
        if not rows:
            return
        
        missing_tickers = self.identify_missing_tickers()
        
        if not missing_tickers:
            print("No missing tickers found!")
            return
        
        print(f"Found {len(missing_tickers)} assets with missing tickers:")
        
        updated_count = 0
        for row_index, asset_name in missing_tickers:
            print(f"  - {asset_name}")
            
            # Find appropriate ticker
            ticker = self.find_ticker(asset_name)
            
            if ticker:
                # Ensure row has enough columns
                while len(rows[row_index]) < 2:
                    rows[row_index].append("")
                
                # Update ticker
                rows[row_index][1] = ticker
                print(f"    → Added ticker: {ticker}")
                updated_count += 1
            else:
                print(f"    → No ticker found for '{asset_name}'")
        
        if updated_count > 0:
            self.write_csv(rows)
            print(f"\nUpdated {updated_count} tickers successfully!")
        else:
            print("\nNo tickers were updated.")
    
    def add_new_asset(self, asset_name: str, ticker: str = None) -> None:
        """
        Add a new asset to the CSV file.
        """
        rows = self.read_csv()
        
        if not ticker:
            ticker = self.find_ticker(asset_name)
        
        # Create new row with proper column count
        new_row = [asset_name, ticker or "", "", "", "", "", ""]
        rows.append(new_row)
        
        self.write_csv(rows)
        print(f"Added new asset: {asset_name} -> {ticker or 'NO_TICKER_FOUND'}")
    
    def display_current_status(self) -> None:
        """
        Display current status of all assets in CSV.
        """
        rows = self.read_csv()
        if not rows:
            return
        
        print(f"\nCurrent status of {self.csv_path}:")
        print("-" * 50)
        
        for i, row in enumerate(rows):
            if i == 0:  # Header
                print(f"{'Asset':<20} | {'Ticker':<15}")
                print("-" * 37)
                continue
            
            asset = row[0] if len(row) > 0 else ""
            ticker = row[1] if len(row) > 1 else ""
            
            status = "✓" if ticker else "✗"
            print(f"{asset:<20} | {ticker:<15} {status}")


def main():
    """
    Main function to run ticker updater.
    """
    csv_path = "/Users/gabe/Desktop/DS_Projects/Claude_Code_Stock_Analysis/data_files/tickers.csv"
    updater = TickerUpdater(csv_path)
    
    # Display current status
    updater.display_current_status()
    
    # Update missing tickers
    updater.update_missing_tickers()
    
    # Display final status
    print("\n" + "="*50)
    updater.display_current_status()


if __name__ == "__main__":
    main()