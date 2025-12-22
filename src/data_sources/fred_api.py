import os
import requests
from datetime import date, timedelta, datetime
from typing import Dict, Any, Tuple, Optional

from models.data_models import DataItem, Metadata

FRED_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"
FRED_API_KEY = os.getenv("FRED_API_KEY")

# FRED Series IDs for the required data
FRED_SERIES_IDS = {
    "USD_BRL": "DEXBZUS", # Brazil / U.S. Foreign Exchange Rate
    "USD_INDEX_TW": "TWEXB", # Trade Weighted U.S. Dollar Index: Broad
}

def _fetch_fred_series(series_id: str, api_key: str) -> Optional[float]:
    """Fetches the latest observation for a given FRED series ID."""
    params = {
        "series_id": series_id,
        "api_key": api_key,
        "file_type": "json",
        "observation_start": (date.today() - timedelta(days=7)).strftime("%Y-%m-%d"),
        "sort_order": "desc",
        "limit": 1
    }
    
    try:
        response = requests.get(FRED_BASE_URL, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data and 'observations' in data and data['observations']:
            latest_observation = data['observations'][0]
            value = latest_observation.get('value')
            if value and value != '.':
                return float(value)
            
    except requests.RequestException as e:
        print(f"Error fetching FRED series {series_id}: {e}")
    except Exception as e:
        print(f"Error parsing FRED response for {series_id}: {e}")
        
    return None

def fetch_fred_data(run_date: date) -> Tuple[Dict[str, DataItem], Dict[str, Any]]:
    """
    Fetches Macro and FX data from the FRED API.
    """
    data: Dict[str, DataItem] = {}
    quality_metrics = {"total": len(FRED_SERIES_IDS), "gaps": 0, "errors": {}}
    
    if not FRED_API_KEY:
        print("FRED_API_KEY not found. Returning N/A for all FRED data.")
        for key in FRED_SERIES_IDS:
            data[key] = DataItem.missing(source="FRED", unit="N/A")
            quality_metrics["gaps"] += 1
            quality_metrics["errors"][key] = "FRED_API_KEY missing"
        return data, quality_metrics

    for key, series_id in FRED_SERIES_IDS.items():
        value = _fetch_fred_series(series_id, FRED_API_KEY)
        
        unit = "BRL/USD" if key == "USD_BRL" else "Index"
        
        if value is not None:
            metadata = Metadata(
                source=f"FRED ({series_id})",
                timestamp=datetime.now(),
                unit=unit
            )
            data[key] = DataItem(value=value, metadata=metadata)
        else:
            data[key] = DataItem.missing(source=f"FRED ({series_id})", unit=unit)
            quality_metrics["gaps"] += 1
            quality_metrics["errors"][key] = f"Failed to fetch latest value for {series_id}"
            
    return data, quality_metrics
