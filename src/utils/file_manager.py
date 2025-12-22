import os
import json
from datetime import date
from typing import Any, Dict

from models.data_models import ReportData, DataQualitySummary

# Use current working directory as base (works in GitHub Actions)
BASE_DIR = os.getcwd()
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
RAW_DATA_DIR = os.path.join(BASE_DIR, "data", "raw")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

def get_run_paths(run_date: date) -> Dict[str, str]:
    """Generates the file paths for a specific run date."""
    date_str = run_date.strftime("%Y-%m-%d")
    
    output_path = os.path.join(OUTPUT_DIR, date_str)
    raw_path = os.path.join(RAW_DATA_DIR, date_str)
    log_path = os.path.join(LOGS_DIR, date_str)
    
    os.makedirs(output_path, exist_ok=True)
    os.makedirs(raw_path, exist_ok=True)
    os.makedirs(log_path, exist_ok=True)
    
    return {
        "output_dir": output_path,
        "raw_dir": raw_path,
        "log_dir": log_path,
        "report_md": os.path.join(output_path, "report_pt.md"),
        "report_html": os.path.join(output_path, "report_pt.html"),
        "report_json": os.path.join(output_path, "report_data.json"),
        "quality_json": os.path.join(output_path, "data_quality.json"),
        "run_log": os.path.join(log_path, "run.log"),
    }

def save_raw_data(run_date: date, source: str, data: Any, filename: str = "data") -> str:
    """Saves raw data fetched from a source."""
    paths = get_run_paths(run_date)
    # If filename is provided, use it. Otherwise, construct a default name.
    if filename == "data":
        file_name = f"{source}_data.json"
    else:
        file_name = f"{source}_{filename}"
        
    file_path = os.path.join(paths["raw_dir"], file_name)
    
    try:
        if isinstance(data, (dict, list)):
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        elif isinstance(data, str):
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(data)
        else:
            raise TypeError(f"Unsupported data type for raw save: {type(data)}")
        return file_path
    except Exception as e:
        print(f"Error saving raw data for {source}: {e}")
        return ""

def save_report_outputs(run_date: date, report_content: str, lang: str):
    """Saves the final report outputs (MD and HTML)."""
    paths = get_run_paths(run_date)
    
    if lang == 'pt':
        md_path = os.path.join(paths["output_dir"], "report_pt.md")
    else:
        md_path = os.path.join(paths["output_dir"], "report_en.md")
        
    # Save the Markdown report
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    # Generate and Save HTML report (Simple conversion for now)
    # A more robust HTML generation will be needed for the final website/app
    html_content = f"<html><head><title>AgriMacro Daily Report {run_date} ({lang.upper()})</title></head><body><pre>{report_content}</pre></body></html>"
    with open(md_path.replace(".md", ".html"), "w", encoding="utf-8") as f:
        f.write(html_content)
