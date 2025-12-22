import os
from datetime import date, datetime
from typing import Dict, Any, Tuple, List, Optional
from bs4 import BeautifulSoup
import requests
import re

from models.data_models import CMEQuote, DataItem, Metadata

# Define the commodity universe and their symbols
COMMODITY_UNIVERSE = {
    "ZC": "Corn", "ZS": "Soybeans", "ZW": "CBOT Wheat", "KE": "KC Wheat", 
    "ZM": "Soymeal", "ZL": "Soyoil", "SB": "Sugar", "KC": "Coffee", 
    "CC": "Cocoa", "CT": "Cotton", "LE": "Live Cattle", 
    "GF": "Feeder Cattle", "HE": "Lean Hogs"
}

# Mapping of base symbols to their quote page URL slugs
PRODUCT_URL_SLUGS = {
    "ZC": "/markets/agriculture/grains/corn.quotes.html",
    "ZS": "/markets/agriculture/oilseeds/soybean.quotes.html",
    "ZW": "/markets/agriculture/grains/wheat.quotes.html",
    "KE": "/markets/agriculture/grains/kc-wheat.quotes.html",
    "ZM": "/markets/agriculture/oilseeds/soybean-meal.quotes.html",
    "ZL": "/markets/agriculture/oilseeds/soybean-oil.quotes.html",
    "SB": "/markets/agriculture/lumber-and-softs/sugar-no11.html",
    "KC": "/markets/agriculture/lumber-and-softs/coffee.html",
    "CC": "/markets/agriculture/lumber-and-softs/cocoa.html",
    "CT": "/markets/agriculture/lumber-and-softs/cotton.html",

    "LE": "/markets/agriculture/livestock/live-cattle.quotes.html",
    "GF": "/markets/agriculture/livestock/feeder-cattle.quotes.html",
    "HE": "/markets/agriculture/livestock/lean-hogs.quotes.html",
}

CME_BASE_URL = "https://www.cmegroup.com"

def _parse_cme_price(price_str: str) -> Optional[float]:
    """
    Converts CME price string (e.g., 443'2, 1059'4, 301.3) to a float.
    Handles fractional parts for grains (e.g., 443'2 = 443 + 2/8).
    """
    if not price_str or price_str in ['-', 'N/A']:
        return None
    
    price_str = price_str.strip()
    
    # Handle Grains/Oilseeds format (e.g., 443'2, 1059'4)
    if "'" in price_str:
        try:
            parts = price_str.split("'")
            whole = float(parts[0])
            fractional = float(parts[1])
            # Grains are typically in 8ths (e.g., 443'2 is 443 and 2/8)
            return whole + (fractional / 8.0)
        except ValueError:
            return None
    
    # Handle Livestock/Softs/Others format (e.g., 231.150, 48.36)
    try:
        return float(price_str)
    except ValueError:
        return None

def _parse_change_cme_price(change_str: str) -> Optional[float]:
    """
    Converts CME change string (e.g., -1'2, +0.575, -1.0) to a float.
    """
    if not change_str or change_str in ['-', 'UNCH']:
        return 0.0
    
    change_str = change_str.strip()
    sign = 1.0
    if change_str.startswith('+'):
        change_str = change_str[1:]
    elif change_str.startswith('-'):
        sign = -1.0
        change_str = change_str[1:]
        
    value = _parse_cme_price(change_str)
    return value * sign if value is not None else None

def _scrape_product_page(base_symbol: str) -> Dict[str, Dict[str, str]]:
    """
    Scrapes the quotes table from an individual commodity's quote page.
    """
    url_slug = PRODUCT_URL_SLUGS.get(base_symbol)
    if not url_slug:
        print(f"Error: No URL slug found for {base_symbol}")
        return {}
        
    url = CME_BASE_URL + url_slug
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"Error fetching CME page for {base_symbol}: {e}")
        return {}

    soup = BeautifulSoup(response.content, 'lxml')
    quote_data: Dict[str, Dict[str, str]] = {}
    
    # The table is usually the first one with a tbody containing the contract months
    table = soup.find('table')
    
    if table:
        for row in table.find('tbody').find_all('tr'):
            cols = row.find_all('td')
            # The columns are: Month, Options, Chart, Last, Change, Prior Settle, Open, High, Low, Volume, Updated
            # We need at least 5 columns to get the data we need (Month, Last, Change)
            if len(cols) >= 5: 
                
                # The Month column (index 0) contains the contract symbol (e.g., 'MAR 2026 ZCH6')
                month_text = cols[0].text.strip()
                symbol_match = re.search(r'([A-Z]{1,2}[A-Z0-9]{1,2})', month_text)
                
                if symbol_match:
                    symbol = symbol_match.group(1)
                    
                    # Check if the extracted symbol matches the base symbol (e.g., ZC in ZCH6)
                    if symbol[:2] == base_symbol:
                        
                        # Extract data from the columns: Last (index 3), Change (index 4)
                        last_price = cols[3].text.strip()
                        change_text = cols[4].text.strip()
                        
                        # Extract the change value from the change text (e.g., '-1'2 (-0.28%)' -> '-1'2')
                        change_match = re.search(r'([+-]?[0-9\.\']+)', change_text)
                        change = change_match.group(1) if change_match else change_text
                        
                        quote_data[symbol] = {
                            "symbol": symbol,
                            "base_symbol": base_symbol,
                            "month_text": month_text,
                            "last": last_price,
                            "change": change,
                            "source": url,
                            "timestamp": datetime.now().isoformat()
                        }
                        
    return quote_data

def fetch_cme_data(run_date: date) -> Tuple[Dict[str, CMEQuote], Dict[str, Any]]:
    """
    Fetches delayed CME futures data for the commodity universe by scraping
    individual product quote pages.
    """
    quotes: Dict[str, CMEQuote] = {}
    quality_metrics = {"total": len(COMMODITY_UNIVERSE), "gaps": 0, "errors": {}, "raw_data": {}}
    
    for base_symbol, name in COMMODITY_UNIVERSE.items():
        
        raw_quotes = _scrape_product_page(base_symbol)
        
        if not raw_quotes:
            # Failed to scrape the page or no data found
            unit = "N/A"
            missing_item = DataItem.missing(source=CME_BASE_URL + PRODUCT_URL_SLUGS.get(base_symbol, ""), unit=unit)
            quotes[base_symbol] = CMEQuote(
                symbol=base_symbol,
                front_month_close=missing_item,
                dd_change=missing_item,
                ww_change=missing_item,
                curve={f"C{i+1}": missing_item for i in range(5)}
            )
            quality_metrics["gaps"] += 1
            quality_metrics["errors"][base_symbol] = f"Commodity {name} ({base_symbol}) not found or failed to scrape from product page."
            continue
            
        # Group the raw quotes by base symbol (should only be one)
        grouped_quotes: Dict[str, List[Dict[str, str]]] = {base_symbol: list(raw_quotes.values())}
        
        # Sort by the full symbol, which implicitly sorts by month and year
        sorted_quotes = sorted(grouped_quotes[base_symbol], key=lambda x: x['symbol'])
        
        # 1. Front Month Data
        front_month_quote = sorted_quotes[0]
        close_value = _parse_cme_price(front_month_quote["last"])
        change_value = _parse_change_cme_price(front_month_quote["change"])
        
        # Determine unit (simplified for now)
        unit = "USD/bu" if base_symbol in ["ZC", "ZS", "ZW", "KE"] else "USD/lb"
        if base_symbol in ["ZM"]: unit = "USD/ton" # Soymeal is typically per ton
        if base_symbol in ["ZL"]: unit = "USD/lb" # Soyoil is typically per lb
        if base_symbol in ["SB", "KC", "CC", "CT", "OJ"]: unit = "USD/unit" # Softs are varied
        if base_symbol in ["LE", "GF", "HE"]: unit = "USD/cwt" # Livestock is typically per cwt
        
        if close_value is not None:
            metadata = Metadata(
                source=front_month_quote["source"],
                timestamp=datetime.fromisoformat(front_month_quote["timestamp"]),
                unit=unit
            )
            front_month_item = DataItem(value=close_value, metadata=metadata)
            dd_change_item = DataItem(value=change_value, metadata=metadata)
        else:
            front_month_item = DataItem.missing(source=front_month_quote["source"], unit=unit)
            dd_change_item = DataItem.missing(source=front_month_quote["source"], unit="Change")
            quality_metrics["gaps"] += 1
            quality_metrics["errors"][base_symbol] = f"Failed to parse front-month price for {name} ({base_symbol})"
            
        # 2. Curve Data (C1-C5)
        curve_data: Dict[str, DataItem] = {}
        for i in range(5):
            if i < len(sorted_quotes):
                quote = sorted_quotes[i]
                curve_value = _parse_cme_price(quote["last"])
                
                if curve_value is not None:
                    curve_data[f"C{i+1}"] = DataItem(
                        value=curve_value,
                        metadata=Metadata(
                            source=quote["source"],
                            timestamp=datetime.fromisoformat(quote["timestamp"]),
                            unit=unit
                        )
                    )
                else:
                    curve_data[f"C{i+1}"] = DataItem.missing(source=quote["source"], unit=unit)
                    quality_metrics["gaps"] += 1
                    quality_metrics["errors"][f"{base_symbol}-C{i+1}"] = f"Failed to parse curve price for {name} ({quote['month_text']})"
            else:
                curve_data[f"C{i+1}"] = DataItem.missing(source=front_month_quote["source"], unit=unit)
                
        # 3. W/W Change (N/A for now, requires historical data)
        ww_change_item = DataItem.missing(source=front_month_quote["source"], unit="Change")
        
        quotes[base_symbol] = CMEQuote(
            symbol=base_symbol,
            front_month_close=front_month_item,
            dd_change=dd_change_item,
            ww_change=ww_change_item,
            curve=curve_data
        )
            
    return quotes, quality_metrics
