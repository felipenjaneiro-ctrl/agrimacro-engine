"""
Historical data management for AgriMacro Engine.
Stores and retrieves historical price and COT data for dashboard consumption.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from pathlib import Path


class HistoricalDataManager:
    """Manages historical price and COT data for the dashboard."""
    
    def __init__(self, output_dir: str):
        """
        Initialize the historical data manager.
        
        Args:
            output_dir: Base output directory where historical data is stored
        """
        self.output_dir = output_dir
        self.history_file = os.path.join(output_dir, "price_history.json")
        self.cot_history_file = os.path.join(output_dir, "cot_history.json")
    
    def load_price_history(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Load historical price data from file.
        
        Returns:
            Dictionary with commodity symbols as keys and list of price records as values
        """
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def load_cot_history(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Load historical COT data from file.
        
        Returns:
            Dictionary with commodity symbols as keys and list of COT records as values
        """
        if os.path.exists(self.cot_history_file):
            try:
                with open(self.cot_history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def add_price_record(self, symbol: str, price_data: Dict[str, Any], date: datetime) -> None:
        """
        Add a price record to the historical data.
        
        Args:
            symbol: Commodity symbol (e.g., 'ZC' for Corn)
            price_data: Dictionary containing price information
            date: Date of the price record
        """
        history = self.load_price_history()
        
        if symbol not in history:
            history[symbol] = []
        
        # Add new record
        record = {
            'date': date.isoformat(),
            'price': price_data.get('close', 0),
            'change_dd': price_data.get('change_dd', 0),
            'change_ww': price_data.get('change_ww', 0),
            'unit': price_data.get('unit', 'USD'),
        }
        
        history[symbol].append(record)
        
        # Keep only last 30 days of data
        history[symbol] = history[symbol][-30:]
        
        self._save_price_history(history)
    
    def add_cot_record(self, symbol: str, cot_data: Dict[str, Any], date: datetime) -> None:
        """
        Add a COT record to the historical data.
        
        Args:
            symbol: Commodity symbol (e.g., 'ZC' for Corn)
            cot_data: Dictionary containing COT positioning information
            date: Date of the COT record
        """
        history = self.load_cot_history()
        
        if symbol not in history:
            history[symbol] = []
        
        # Add new record
        record = {
            'date': date.isoformat(),
            'commercials': cot_data.get('commercials', 0),
            'funds': cot_data.get('funds', 0),
            'speculators': cot_data.get('speculators', 0),
            'other': cot_data.get('other', 0),
        }
        
        history[symbol].append(record)
        
        # Keep only last 30 records
        history[symbol] = history[symbol][-30:]
        
        self._save_cot_history(history)
    
    def get_price_history(self, symbol: str, days: int = 30) -> List[Dict[str, Any]]:
        """
        Get price history for a specific commodity.
        
        Args:
            symbol: Commodity symbol
            days: Number of days to retrieve (default 30)
        
        Returns:
            List of price records
        """
        history = self.load_price_history()
        records = history.get(symbol, [])
        return records[-days:] if records else []
    
    def get_cot_history(self, symbol: str, records: int = 30) -> List[Dict[str, Any]]:
        """
        Get COT history for a specific commodity.
        
        Args:
            symbol: Commodity symbol
            records: Number of records to retrieve (default 30)
        
        Returns:
            List of COT records
        """
        history = self.load_cot_history()
        cot_records = history.get(symbol, [])
        return cot_records[-records:] if cot_records else []
    
    def _save_price_history(self, history: Dict[str, List[Dict[str, Any]]]) -> None:
        """Save price history to file."""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving price history: {e}")
    
    def _save_cot_history(self, history: Dict[str, List[Dict[str, Any]]]) -> None:
        """Save COT history to file."""
        try:
            with open(self.cot_history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving COT history: {e}")
    
    def export_for_dashboard(self) -> Dict[str, Any]:
        """
        Export all historical data in a format suitable for the dashboard.
        
        Returns:
            Dictionary containing formatted historical data
        """
        price_history = self.load_price_history()
        cot_history = self.load_cot_history()
        
        # Format for dashboard consumption
        dashboard_data = {
            'price_history': price_history,
            'cot_history': cot_history,
            'last_updated': datetime.now().isoformat(),
        }
        
        return dashboard_data
