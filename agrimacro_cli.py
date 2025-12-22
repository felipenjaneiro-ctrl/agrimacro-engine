import argparse
import sys
import os
from datetime import datetime

# Add src directory to path for imports
# Assuming the script is run from the agrimacro_engine directory
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import the main run function from the core module
try:
    from agrimacro_engine import run
except ImportError:
    # Fallback for when the file is run directly from the project root
    from src.agrimacro_engine import run

def main():
    """
    Command Line Interface for the AgriMacro Daily Premium Engine.
    """
    parser = argparse.ArgumentParser(description="AgriMacro Daily Premium Engine CLI.")
    parser.add_argument("command", choices=["run"], help="The command to execute.")
    parser.add_argument("--date", type=str, help="Run date in YYYY-MM-DD format. Defaults to today.")
    parser.add_argument("--tz", type=str, default="America/New_York", help="Timezone for the run. Defaults to America/New_York.")
    
    args = parser.parse_args()
    
    if args.command == "run":
        run(args.date, args.tz)

if __name__ == '__main__':
    main()
