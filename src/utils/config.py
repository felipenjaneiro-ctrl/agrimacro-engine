import os
from dotenv import load_dotenv

def load_environment_variables():
    """
    Loads environment variables from a .env file if present, and ensures
    required API keys are available in the environment.
    """
    load_dotenv()
    
    required_keys = [
        "FRED_API_KEY",
        "USDA_QUICKSTATS_KEY",
        "USDA_MMN_KEY",
        "CFTC_SOCRATA_APP_TOKEN",
        "NOAA_TOKEN",
        # TOMORROW_IO_KEY is optional
    ]
    
    missing_keys = [key for key in required_keys if not os.getenv(key)]
    
    if missing_keys:
        print(f"WARNING: The following required API keys are missing: {', '.join(missing_keys)}")
        print("Please ensure they are set as environment variables or in a .env file.")
        # We will not raise an error here, as the data source modules should handle missing keys
        # by returning DataItem.missing()
