#!/usr/bin/env python3
"""
Streamlytics - Personal Netflix Data Analyzer
Main CLI interface for the application
"""

import os
import sys
import json
from datetime import datetime

# Import our custom modules
try:
    from data_io import load_netflix_data, clean_data
    from analysis import analyze_watch_patterns, generate_quick_insights
    from charts import create_all_charts, display_chart_menu
    from utils import pretty_print_table, duration_to_hours, setup_logger, log_run
except ImportError as e:
    print(f"Error importing required modules: {e}")
    print("Please make sure all project files are in the same directory.")
    sys.exit(1)

# Set up logging
logger = setup_logger()

def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header():
    """Print a nice header for the application"""
    header = """
    *********************************************
    *          STREAMLYTICS ANALYZER            *
    *   Your Personal Netflix Data Companion    *
    *********************************************
    """
    print(header)

def load_config():
    """Load configuration from config.json file"""
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
        return config
    except FileNotFoundError:
        print("Config file not found. Using default settings.")
        return {
            "default_file": "sample_data/netflix_viewing_history.csv",
            "min_duration": 5,
            "top_n": 10,
            "language": "all"
        }
    except json.JSONDecodeError:
        print("Error reading config file. Using default settings.")
        return {
            "default_file": "sample_data/netflix_viewing_history.csv",
            "min_duration": 5,
            "top_n": 10,
            "language": "all"
        }

def get_user_file_path(default_path):
    """Ask user for file path or use default"""
    print(f"\nDefault file path: {default_path}")
    choice = input("Press Enter to use default or provide a new path: ").strip()

    if choice == "":
        return default_path
    else:
        return choice

def load_data_step(config):
    """Step 1: Load and clean Netflix data"""
    print("\n" + "="*50)
    print("STEP 1: LOAD AND CLEAN NETFLIX DATA")
    print("="*50)

    file_path = get_user_file_path(config['default_file'])

    try:
        # Load the data
        df = load_netflix_data(file_path)
        print(f"✓ Raw data loaded: {len(df)} entries")

        # Clean the data
        df_clean = clean_data(df, min_duration=config['min_duration'])
        print(f"✓ Data cleaned: {len(df_clean)} entries after filtering")

        # Show date range if available
        if 'Date' in df_clean.columns and not df_clean.empty:
            start_date = df_clean['Date'].min().strftime('%Y-%m-%d')
            end_date = df_clean['Date'].max().strftime('%Y-%m-%d')
            print(f"✓ Date range: {start_date} to {end_date}")

        return df_clean

    except Exception as e:
        print(f"Error loading data: {e}")
        logger.error(f"Data loading failed: {e}")
        return None

def analyze_data_step(df, config):
    """Step 2: Analyze watch patterns"""
    print("\n" + "="*50)
    print("STEP 2: ANALYZE WATCH PATTERNS")
    print("="*50)

    if df is None or df.empty:
        print("No data available for analysis. Please load data first.")
        return None

    try:
        # Perform analysis
        analysis_results = analyze_watch_patterns(df, top_n=config['top_n'])

        # Generate and display quick insights
        insights = generate_quick_insights(analysis_results)
        print("\n👀 QUICK INSIGHTS:")
        for insight in insights:
            print(f"• {insight}")

        return analysis_results

    except Exception as e:
        print(f"Error during analysis: {e}")
        logger.error(f"Analysis failed: {e}")
        return None

def visualize_data_step(df, analysis_results, config):
    """Step 3: Visualize trends"""
    print("\n" + "="*50)
    print("STEP 3: VISUALIZE TRENDS")
    print("="*50)

    if df is None or df.empty:
        print("No data available for visualization. Please load data first.")
        return

    if analysis_results is None:
        print("No analysis results available. Please analyze data first.")
        return

    try:
        # Show chart menu and create selected charts
        display_chart_menu(df, analysis_results, config)

    except Exception as e:
        print(f"Error during visualization: {e}")
        logger.error(f"Visualization failed: {e}")

def export_data_step(df, analysis_results):
    """Step 4: Export reports"""
    print("\n" + "="*50)
    print("STEP 4: EXPORT REPORTS")
    print("="*50)

    if df is None or df.empty:
        print("No data available for export. Please load data first.")
        return

    try:
        # Create exports directory if it doesn't exist
        if not os.path.exists('exports'):
            os.makedirs('exports')

        # Create all charts and save to exports folder
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        create_all_charts(df, analysis_results, save_path=f'exports/report_{timestamp}')

        print("✓ Charts exported to 'exports' folder")

        # Option to export analysis data to CSV
        export_csv = input("\nWould you like to export analysis data to CSV? (y/n): ").lower()
        if export_csv.startswith('y'):
            csv_path = f'exports/analysis_{timestamp}.csv'
            analysis_results['watch_history'].to_csv(csv_path, index=False)
            print(f"✓ Analysis data exported to {csv_path}")

    except Exception as e:
        print(f"Error during export: {e}")
        logger.error(f"Export failed: {e}")

def main():
    """Main function to run the Netflix Data Analyzer"""
    # Initialize variables
    df = None
    analysis_results = None
    config = load_config()

    while True:
        clear_screen()
        print_header()

        # Display main menu
        print("\nMAIN MENU:")
        print("1. Load & Clean Data")
        print("2. Analyze Watch Patterns")
        print("3. Visualize Trends")
        print("4. Export Report")
        print("5. Quit")

        choice = input("\nPlease choose an option (1-5): ").strip()

        if choice == '1':
            df = load_data_step(config)
            input("\nPress Enter to continue...")

        elif choice == '2':
            analysis_results = analyze_data_step(df, config)
            input("\nPress Enter to continue...")

        elif choice == '3':
            visualize_data_step(df, analysis_results, config)
            input("\nPress Enter to continue...")

        elif choice == '4':
            export_data_step(df, analysis_results)
            # Log this run
            if df is not None:
                log_run(len(df), analysis_results is not None)
            input("\nPress Enter to continue...")

        elif choice == '5':
            print("\nThank you for using Streamlytics!")
            print("Goodbye! 👋")
            break

        else:
            print("Invalid choice. Please select a valid option.")
            input("Press Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
        logger.error(f"Unexpected error in main: {e}")
        sys.exit(1)