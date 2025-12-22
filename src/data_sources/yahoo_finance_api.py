import os
import sys
from datetime import date, datetime, timedelta
from typing import Dict, Any, Tuple, Optional, List

# Add the sandbox runtime path to sys.path to import data_api
sys.path.append('/opt/.manus/.sandbox-runtime')
from data_api import ApiClient

from models.data_models import CMEQuote, DataItem, Metadata

# Map base symbols to Yahoo Finance continuous futures symbols
YAHOO_FINANCE_SYMBOLS = {
    "ZC": "ZC=F", "ZS": "ZS=F", "ZW": "ZW=F", "KE": "KE=F", 
    "ZM": "ZM=F", "ZL": "ZL=F", "SB": "SB=F", "KC": "KC=F", 
    "CC": "CC=F", "CT": "CT=F", "LE": "LE=F", 
    "GF": "GF=F", "HE": "HE=F"
}

# Simplified unit mapping (will be refined later)
UNIT_MAPPING = {
    "ZC": "USD/bu", "ZS": "USD/bu", "ZW": "USD/bu", "KE": "USD/bu", 
    "ZM": "USD/ton", "ZL": "USD/lb", "SB": "USD/lb", "KC": "USD/lb", 
    "CC": "USD/lb", "CT": "USD/lb", "LE": "USD/cwt", 
    "GF": "USD/cwt", "HE": "USD/cwt"
}

def fetch_yahoo_finance_data(run_date: date) -> Tuple[Dict[str, CMEQuote], Dict[str, Any]]:
    """
    Fetches continuous futures data from Yahoo Finance API.
    """
    client = ApiClient()
    quotes: Dict[str, CMEQuote] = {}
    quality_metrics = {"total": len(YAHOO_FINANCE_SYMBOLS), "gaps": 0, "errors": {}, "raw_data": {}}
    
    for base_symbol, yahoo_symbol in YAHOO_FINANCE_SYMBOLS.items():
        unit = UNIT_MAPPING.get(base_symbol, "N/A")
        
        try:
            # Fetch the latest daily data (1 day range, 1 day interval)
            response = client.call_api('YahooFinance/get_stock_chart', query={
                'symbol': yahoo_symbol,
                'region': 'US',
                'interval': '1d',
                'range': '5d', # Fetch 5 days to calculate W/W change later
                'includeAdjustedClose': True
            })
            
            if response and 'chart' in response and 'result' in response['chart'] and response['chart']['result']:
                result = response['chart']['result'][0]
                quotes_data = result['indicators']['quote'][0]
                timestamps = result['timestamp']
                
                # Get the latest close price (front month close)
                latest_index = len(quotes_data['close']) - 1
                close_value = quotes_data['close'][latest_index]
                
                # Get the previous close price for D/D change
                if latest_index > 0:
                    prev_close_value = quotes_data['close'][latest_index - 1]
                    dd_change_value = close_value - prev_close_value
                else:
                    dd_change_value = None
                    
                # Get the close price from 5 days ago for W/W change (approximation)
                ww_change_value = None
                if len(quotes_data['close']) >= 5:
                    close_5_days_ago = quotes_data['close'][latest_index - 4]
                    ww_change_value = close_value - close_5_days_ago
                
                # Use the latest timestamp
                latest_timestamp = datetime.fromtimestamp(timestamps[latest_index])
                
                metadata = Metadata(
                    source=f"Yahoo Finance ({yahoo_symbol})",
                    timestamp=latest_timestamp,
                    unit=unit
                )
                
                # Front Month Close
                front_month_item = DataItem(value=close_value, metadata=metadata)
                
                # D/D Change
                if dd_change_value is not None:
                    dd_change_item = DataItem(value=dd_change_value, metadata=metadata)
                else:
                    dd_change_item = DataItem.missing(source=metadata.source, unit="Change")
                    
                # W/W Change
                if ww_change_value is not None:
                    ww_change_item = DataItem(value=ww_change_value, metadata=metadata)
                else:
                    ww_change_item = DataItem.missing(source=metadata.source, unit="Change")
                
                # Curve Data (Continuous contracts don't have a curve, so we use the latest close for all C1-C5)
                # This is a simplification and will be flagged as a gap in the quality report
                curve_data: Dict[str, DataItem] = {}
                for i in range(5):
                    curve_data[f"C{i+1}"] = front_month_item
                    
                quotes[base_symbol] = CMEQuote(
                    symbol=base_symbol,
                    front_month_close=front_month_item,
                    dd_change=dd_change_item,
                    ww_change=ww_change_item,
                    curve=curve_data
                )
                
            else:
                raise ValueError("No chart data found in response.")
                
        except Exception as e:
            missing_item = DataItem.missing(source=f"Yahoo Finance ({yahoo_symbol})", unit=unit)
            quotes[base_symbol] = CMEQuote(
                symbol=base_symbol,
                front_month_close=missing_item,
                dd_change=DataItem.missing(source=missing_item.metadata.source, unit="Change"),
                ww_change=DataItem.missing(source=missing_item.metadata.source, unit="Change"),
                curve={f"C{i+1}": missing_item for i in range(5)}
            )
            quality_metrics["gaps"] += 1
            quality_metrics["errors"][base_symbol] = f"Failed to fetch or parse data: {str(e)}"
            
    return quotes, quality_metrics
