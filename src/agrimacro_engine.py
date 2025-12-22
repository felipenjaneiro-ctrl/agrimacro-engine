import os
import json
import argparse
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

from models.data_models import ReportData, DataQualitySummary
from data_sources.yahoo_finance_api import fetch_yahoo_finance_data
from data_sources.fred_api import fetch_fred_data
from data_sources.cftc_socrata import fetch_cftc_data
from data_sources.usda_noaa_api import fetch_usda_noaa_data
from report_logic.report_generator import generate_report_content, _generate_data_quality_summary
from utils.file_manager import save_raw_data, save_report_outputs
from utils.config import load_environment_variables
from utils.historical_data import HistoricalDataManager

def run(date_str: Optional[str] = None, tz_str: str = "America/New_York"):
    """
    Main execution function for the AgriMacro Daily Premium Engine.
    
    Args:
        date_str: Optional date in YYYY-MM-DD format. Defaults to today.
        tz_str: Timezone string. Defaults to America/New_York.
    """
    # Load environment variables
    load_environment_variables()
    
    # Determine run date
    if date_str:
        run_date = datetime.strptime(date_str, "%Y-%m-%d")
    else:
        run_date = datetime.now()
    
    print(f"--- AgriMacro Daily Premium Engine Run: {run_date.strftime('%Y-%m-%d')} ---")
    
    # Fetch data from all sources
    print("Fetching Futures Data (Yahoo Finance API)...")
    yahoo_data = fetch_yahoo_finance_data()
    
    print("Fetching FRED Macro/FX Data...")
    fred_data = fetch_fred_data()
    
    print("Fetching CFTC COT Data...")
    cftc_data = fetch_cftc_data()
    
    print("Fetching USDA/NOAA Data...")
    usda_noaa_data = fetch_usda_noaa_data()
    
    # Generate report
    print("Generating Report Calculations...")
    report_data, data_quality = generate_report_content(
        run_date=run_date,
        yahoo_data=yahoo_data,
        fred_data=fred_data,
        cftc_data=cftc_data,
        usda_noaa_data=usda_noaa_data,
        tz_str=tz_str
    )
    
    # Save outputs
    print("Saving Outputs...")
    
    # Save Portuguese report
    pt_report_final = report_data.model_dump()
    save_report_outputs(run_date, pt_report_final, "pt")
    
    # Save English report
    en_report_final = report_data.model_dump()
    save_report_outputs(run_date, en_report_final, "en")
    
    # Save full data as JSON to output directory (for website consumption)
    from utils.file_manager import get_run_paths
    import json
    paths = get_run_paths(run_date)
    
    # Save full_data.json to output directory
    full_data_path = os.path.join(paths["output_dir"], "full_data.json")
    with open(full_data_path, "w", encoding="utf-8") as f:
        json.dump(report_data.model_dump(), f, indent=4, ensure_ascii=False, default=str)
    
    # Save data_quality.json to output directory
    quality_path = os.path.join(paths["output_dir"], "data_quality.json")
    with open(quality_path, "w", encoding="utf-8") as f:
        json.dump(data_quality.model_dump(), f, indent=4, ensure_ascii=False, default=str)
    
    # Save historical data for dashboard
    hist_manager = HistoricalDataManager(paths["output_dir"])
    
    # Store price history
    try:
        for symbol, commodity_data in report_data.commodity_quotes.items():
            # Convert Pydantic object to dict if needed
            if hasattr(commodity_data, 'model_dump'):
                commodity_dict = commodity_data.model_dump()
            elif isinstance(commodity_data, dict):
                commodity_dict = commodity_data
            else:
                continue
            
            price_info = {
                'close': commodity_dict.get('front_month_close', {}).get('value', 0),
                'change_dd': commodity_dict.get('dd_change', {}).get('value', 0),
                'change_ww': commodity_dict.get('ww_change', {}).get('value', 0),
                'unit': 'USD',
            }
            hist_manager.add_price_record(symbol, price_info, datetime.now())
    except Exception as e:
        print(f"Warning: Could not store price history: {e}")
    
    # Store COT history
    try:
        for symbol, cot_data in report_data.cot_positioning.items():
            if cot_data:
                if hasattr(cot_data, 'model_dump'):
                    cot_dict = cot_data.model_dump()
                elif isinstance(cot_data, dict):
                    cot_dict = cot_data
                else:
                    continue
                
                cot_info = {
                    'commercials': cot_dict.get('commercials', 0),
                    'funds': cot_dict.get('funds', 0),
                    'speculators': cot_dict.get('speculators', 0),
                    'other': cot_dict.get('other', 0),
                }
                hist_manager.add_cot_record(symbol, cot_info, datetime.now())
    except Exception as e:
        print(f"Warning: Could not store COT history: {e}")
    
    # Export historical data for dashboard
    dashboard_history = hist_manager.export_for_dashboard()
    history_path = os.path.join(paths["output_dir"], "history.json")
    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(dashboard_history, f, indent=4, ensure_ascii=False, default=str)
    
    print("Run Complete.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="AgriMacro Daily Premium Engine CLI.")
    parser.add_argument("--date", type=str, help="Run date in YYYY-MM-DD format.")
    parser.add_argument("--tz", type=str, default="America/New_York", help="Timezone for the run.")
    args = parser.parse_args()
    
    # Simple CLI wrapper for testing
    # The actual run will be triggered by the GitHub Action
    # run(args.date, args.tz)
    
    # For initial testing in the sandbox:
    run()
