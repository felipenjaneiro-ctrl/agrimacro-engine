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
        date_str: Optional date string (YYYY-MM-DD) to override the run date.
        tz_str: Timezone string for the run time.
    """
    load_environment_variables()
    
    # 1. Determine Run Date
    if date_str:
        run_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    else:
        # Use current date in the specified timezone
        # NOTE: pytz will be needed for proper timezone handling
        run_date = datetime.now().date() # Placeholder for now

    print(f"--- AgriMacro Daily Premium Engine Run: {run_date} ---")

    # Initialize data structures
    report_data = ReportData(report_date=run_date, commodity_quotes={}, macro_fx={}, cot_positioning={}, usda_noaa_data={}, brazil_data={})
    data_quality = DataQualitySummary(
        total_data_points=0,
        data_gap_count=0,
        missing_sources={},
        parsing_errors={},
        last_successful_fetch=datetime.min,
        skipped_items={}
    )

    # 2. Data Ingestion (Phase 3 & 4)
        # A) Futures Data (Yahoo Finance API)
    print("Fetching Futures Data (Yahoo Finance API)...")
    cme_quotes, cme_quality = fetch_yahoo_finance_data(run_date)
    report_data.commodity_quotes.update(cme_quotes)
    data_quality.total_data_points += cme_quality['total']
    data_quality.data_gap_count += cme_quality['gaps']
    data_quality.parsing_errors.update(cme_quality['errors'])    # save_raw_data(run_date, 'cme', cme_quality['raw_data']) # Example raw data saving

    # B) Macro + FX (FRED API)
    print("Fetching FRED Macro/FX Data...")
    fred_data, fred_quality = fetch_fred_data(run_date)
    report_data.macro_fx.update(fred_data)
    data_quality.total_data_points += fred_quality['total']
    data_quality.data_gap_count += fred_quality['gaps']
    data_quality.parsing_errors.update(fred_quality['errors'])

    # C) COT Positioning (CFTC Socrata)
    print("Fetching CFTC COT Data...")
    cot_data, cot_quality = fetch_cftc_data(run_date)
    report_data.cot_positioning.update(cot_data)
    data_quality.total_data_points += cot_quality['total']
    data_quality.data_gap_count += cot_quality['gaps']
    data_quality.parsing_errors.update(cot_quality['errors'])

    # D) USDA/NOAA Data - Placeholder
    print("Fetching USDA/NOAA Data...")
    usda_noaa_data, usda_noaa_quality = fetch_usda_noaa_data(run_date)
    report_data.usda_noaa_data.update(usda_noaa_data)
    data_quality.total_data_points += usda_noaa_quality['total']
    data_quality.data_gap_count += usda_noaa_quality['gaps']
    data_quality.parsing_errors.update(usda_noaa_quality['errors'])

    # D) Global/Brazil Data - Placeholder
    # print("Fetching Global/Brazil Data...")
    # ...

    # 3. Report Logic and Calculations (Phase 5)
    print("Generating Report Calculations...")
    report_data, report_metrics = generate_report_content(report_data)
    
    # 4. Output Generation and Saving
    print("Saving Outputs...")
    
    # Generate Data Quality Summary
    pt_quality_summary = _generate_data_quality_summary(data_quality.model_dump(), 'pt')
    en_quality_summary = _generate_data_quality_summary(data_quality.model_dump(), 'en')
    
    # Append Data Quality Summary to reports
    pt_report_final = report_data.calculated_metrics["pt_report_content"] + "\n" + pt_quality_summary
    en_report_final = report_data.calculated_metrics["en_report_content"] + "\n" + en_quality_summary
    
    save_report_outputs(run_date, pt_report_final, "pt")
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
    for symbol, commodity_data in report_data.commodity_quotes.items():
        price_info = {
            'close': commodity_data.get('front_month_close', {}).get('value', 0),
            'change_dd': commodity_data.get('dd_change', {}).get('value', 0),
            'change_ww': commodity_data.get('ww_change', {}).get('value', 0),
            'unit': commodity_data.get('front_month_close', {}).get('metadata', {}).get('unit', 'USD'),
        }
        hist_manager.add_price_record(symbol, price_info, datetime.now())
    
    # Store COT history
    for symbol, cot_data in report_data.cot_positioning.items():
        if cot_data and isinstance(cot_data, dict):
            cot_info = {
                'commercials': cot_data.get('commercials', 0),
                'funds': cot_data.get('funds', 0),
                'speculators': cot_data.get('speculators', 0),
                'other': cot_data.get('other', 0),
            }
            hist_manager.add_cot_record(symbol, cot_info, datetime.now())
    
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
