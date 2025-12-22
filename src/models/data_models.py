from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime

class Metadata(BaseModel):
    """Metadata for a single data point, ensuring auditability."""
    source: str = Field(..., description="The source of the data (e.g., CME, FRED, CONAB).")
    timestamp: datetime = Field(..., description="The date and time the data was fetched or is valid for.")
    unit: str = Field(..., description="The unit of the value (e.g., USD/bu, BRL/sc, %)")
    data_gap: bool = Field(False, description="True if the data is missing or estimated (must be False per rules).")

class DataItem(BaseModel):
    """A single numeric value with its required metadata."""
    value: Optional[float] = Field(None, description="The numeric value. None if data_gap is True.")
    metadata: Metadata

    @classmethod
    def missing(cls, source: str, unit: str) -> 'DataItem':
        """Helper to create a missing data item with a DATA GAP flag."""
        return cls(
            value=None,
            metadata=Metadata(
                source=source,
                timestamp=datetime.now(),
                unit=unit,
                data_gap=True
            )
        )

class CMEQuote(BaseModel):
    """Data structure for a single CME commodity quote."""
    symbol: str
    front_month_close: DataItem
    dd_change: DataItem
    ww_change: DataItem
    curve: Dict[str, DataItem] = Field(..., description="Dictionary of curve months (e.g., 'C1', 'C2') to DataItem.")

class ReportData(BaseModel):
    """The complete data model for the AgriMacro Daily Premium Report."""
    report_date: datetime
    commodity_quotes: Dict[str, CMEQuote] = Field(..., description="Quotes for all covered commodities.")
    macro_fx: Dict[str, DataItem] = Field(..., description="Macro and FX data (e.g., USD/BRL, USD Index).")
    cot_positioning: Dict[str, DataItem] = Field(..., description="COT data (e.g., Net Spec Position).")
    usda_noaa_data: Dict[str, DataItem] = Field(..., description="USDA and NOAA data (e.g., WASS, MMN, Weather).")
    brazil_data: Dict[str, DataItem] = Field(..., description="CONAB, CEPEA, IMEA data.")
    # Add placeholders for other sections like AMCI, AG-Risk, Spreads, etc.
    # These will be calculated and populated by the report logic module.
    calculated_metrics: Dict[str, Any] = Field({}, description="Calculated metrics like spreads, margins, AMCI, AG-Risk.")

class DataQualitySummary(BaseModel):
    """Summary of data quality for the run."""
    total_data_points: int
    data_gap_count: int
    missing_sources: Dict[str, str] = Field(..., description="List of sources that failed to fetch.")
    parsing_errors: Dict[str, str] = Field(..., description="List of parsing errors encountered.")
    last_successful_fetch: datetime
    skipped_items: Dict[str, str] = Field(..., description="Items skipped due to missing dependencies.")

# Update the __init__.py to expose the models
# This will be done in the next step.
