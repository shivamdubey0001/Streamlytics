#!/usr/bin/env python3
"""
Streamlytics - Utility Functions Module
Helper functions for logging, formatting, and other utilities
"""

import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import json
import os
from typing import Any, Dict, List, Optional, Union

def setup_logger(name: str = 'streamlytics', log_level: int = logging.INFO) -> logging.Logger:
    """
    Set up and configure a logger with consistent formatting

    Args:
        name (str): Name for the logger
        log_level (int): Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)

    Returns:
        logging.Logger: Configured logger instance
    """
    logger = logging.getLogger(name)

    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger

    logger.setLevel(log_level)

    # Create console handler with formatting
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)

    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)

    # Add handler to logger
    logger.addHandler(console_handler)

    return logger

def timer(func):
    """
    Decorator to measure and log function execution time

    Args:
        func: Function to be timed

    Returns:
        Wrapped function with timing functionality
    """
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()

        elapsed_time = end_time - start_time
        logger = setup_logger()
        logger.debug(f"Function '{func.__name__}' executed in {elapsed_time:.2f} seconds")

        return result
    return wrapper

def safe_json_load(file_path: str, default: Any = None) -> Any:
    """
    Safely load JSON data from a file with error handling

    Args:
        file_path (str): Path to the JSON file
        default (Any): Default value to return if loading fails

    Returns:
        Any: Loaded JSON data or default value
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError) as e:
        logger = setup_logger()
        logger.warning(f"Failed to load JSON from {file_path}: {e}")
        return default

def safe_json_save(data: Any, file_path: str, indent: int = 2) -> bool:
    """
    Safely save data to a JSON file with error handling

    Args:
        data (Any): Data to save as JSON
        file_path (str): Path to save the JSON file
        indent (int): Indentation for JSON formatting

    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False, default=str)

        return True
    except (IOError, TypeError) as e:
        logger = setup_logger()
        logger.error(f"Failed to save JSON to {file_path}: {e}")
        return False

def duration_to_hours(minutes: Union[int, float, str]) -> float:
    """
    Convert duration in minutes to hours with safe parsing

    Args:
        minutes (Union[int, float, str]): Duration in minutes

    Returns:
        float: Duration in hours, or 0.0 if conversion fails
    """
    try:
        if pd.isna(minutes):
            return 0.0

        minutes_float = float(minutes)
        return round(minutes_float / 60, 2)
    except (ValueError, TypeError):
        logger = setup_logger()
        logger.warning(f"Could not convert duration to hours: {minutes}")
        return 0.0

def duration_to_days(minutes: Union[int, float, str]) -> float:
    """
    Convert duration in minutes to days with safe parsing

    Args:
        minutes (Union[int, float, str]): Duration in minutes

    Returns:
        float: Duration in days, or 0.0 if conversion fails
    """
    try:
        if pd.isna(minutes):
            return 0.0

        minutes_float = float(minutes)
        return round(minutes_float / (60 * 24), 2)
    except (ValueError, TypeError):
        logger = setup_logger()
        logger.warning(f"Could not convert duration to days: {minutes}")
        return 0.0

def format_large_number(number: Union[int, float]) -> str:
    """
    Format large numbers with commas for better readability

    Args:
        number (Union[int, float]): Number to format

    Returns:
        str: Formatted number string
    """
    try:
        return f"{number:,.0f}"
    except (ValueError, TypeError):
        logger = setup_logger()
        logger.warning(f"Could not format number: {number}")
        return str(number)

def pretty_print_table(data: pd.DataFrame, 
                      title: str = "", 
                      max_rows: int = 10, 
                      max_colwidth: int = 40) -> None:
    """
    Pretty print a pandas DataFrame in a readable format

    Args:
        data (pd.DataFrame): DataFrame to display
        title (str): Table title
        max_rows (int): Maximum number of rows to display
        max_colwidth (int): Maximum column width for truncation
    """
    if data.empty:
        print("No data to display.")
        return

    # Create a copy to avoid modifying the original
    display_data = data.copy().head(max_rows)

    # Truncate long text in columns
    for col in display_data.columns:
        if display_data[col].dtype == 'object':
            display_data[col] = display_data[col].astype(str).str.slice(0, max_colwidth)

    # Print title
    if title:
        print(f"\n{title}")
        print("=" * min(80, len(title)))

    # Display the table
    print(display_data.to_string(index=False))

    # Show row count if truncated
    if len(data) > max_rows:
        print(f"\n... and {len(data) - max_rows} more rows")

def format_timedelta(delta: timedelta) -> str:
    """
    Format a timedelta into a human-readable string

    Args:
        delta (timedelta): Time difference to format

    Returns:
        str: Human-readable time difference
    """
    total_seconds = int(delta.total_seconds())

    if total_seconds < 60:
        return f"{total_seconds} seconds"
    elif total_seconds < 3600:
        minutes = total_seconds // 60
        return f"{minutes} minutes"
    elif total_seconds < 86400:
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        return f"{hours} hours {minutes} minutes"
    else:
        days = total_seconds // 86400
        hours = (total_seconds % 86400) // 3600
        return f"{days} days {hours} hours"

def validate_date_string(date_str: str, date_format: str = "%Y-%m-%d") -> bool:
    """
    Validate if a string is a valid date in the specified format

    Args:
        date_str (str): Date string to validate
        date_format (str): Expected date format

    Returns:
        bool: True if valid date, False otherwise
    """
    try:
        datetime.strptime(date_str, date_format)
        return True
    except (ValueError, TypeError):
        return False

def safe_divide(numerator: Union[int, float], denominator: Union[int, float], default: float = 0.0) -> float:
    """
    Safe division with zero division protection

    Args:
        numerator (Union[int, float]): Numerator
        denominator (Union[int, float]): Denominator
        default (float): Default value if denominator is zero

    Returns:
        float: Result of division or default value
    """
    try:
        if denominator == 0:
            return default
        return numerator / denominator
    except (TypeError, ZeroDivisionError):
        return default

def progress_bar(iteration: int, total: int, prefix: str = '', suffix: str = '', length: int = 50, fill: str = '█') -> None:
    """
    Display a progress bar in the console

    Args:
        iteration (int): Current iteration
        total (int): Total iterations
        prefix (str): Prefix string
        suffix (str): Suffix string
        length (int): Character length of the bar
        fill (str): Bar fill character
    """
    percent = ("{0:.1f}").format(100 * (iteration / float(total)))
    filled_length = int(length * iteration // total)
    bar = fill * filled_length + '-' * (length - filled_length)

    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end='\r')

    # Print new line on completion
    if iteration == total:
        print()

def log_run(rows_loaded: int, analysis_success: bool, error_message: str = "") -> None:
    """
    Log a run to the history CSV file

    Args:
        rows_loaded (int): Number of rows loaded
        analysis_success (bool): Whether analysis was successful
        error_message (str): Error message if any
    """
    log_entry = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'rows_loaded': rows_loaded,
        'analysis_success': analysis_success,
        'error_message': error_message[:200]  # Truncate long error messages
    }

    # Convert to DataFrame for easy CSV handling
    log_df = pd.DataFrame([log_entry])

    # Append to CSV file (create if it doesn't exist)
    try:
        if os.path.exists('logs.csv'):
            log_df.to_csv('logs.csv', mode='a', header=False, index=False)
        else:
            log_df.to_csv('logs.csv', index=False)
    except Exception as e:
        logger = setup_logger()
        logger.error(f"Failed to log run: {e}")

def read_run_history() -> pd.DataFrame:
    """
    Read the run history from the CSV file

    Returns:
        pd.DataFrame: History of runs
    """
    try:
        if os.path.exists('logs.csv'):
            return pd.read_csv('logs.csv')
        else:
            return pd.DataFrame(columns=['timestamp', 'rows_loaded', 'analysis_success', 'error_message'])
    except Exception as e:
        logger = setup_logger()
        logger.error(f"Failed to read run history: {e}")
        return pd.DataFrame()

def get_file_size(file_path: str) -> str:
    """
    Get human-readable file size

    Args:
        file_path (str): Path to the file

    Returns:
        str: Human-readable file size
    """
    try:
        size_bytes = os.path.getsize(file_path)

        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0

        return f"{size_bytes:.1f} TB"
    except OSError:
        return "Unknown"

def backup_file(file_path: str) -> bool:
    """
    Create a backup of a file with timestamp

    Args:
        file_path (str): Path to the file to backup

    Returns:
        bool: True if backup successful, False otherwise
    """
    try:
        if not os.path.exists(file_path):
            return False

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = f"{file_path}.backup_{timestamp}"

        import shutil
        shutil.copy2(file_path, backup_path)

        logger = setup_logger()
        logger.info(f"Created backup: {backup_path}")
        return True
    except Exception as e:
        logger = setup_logger()
        logger.error(f"Failed to create backup: {e}")
        return False

def format_insight(insight_type: str, value: Any, comparison: Optional[Any] = None) -> str:
    """
    Format an insight in a human-readable way

    Args:
        insight_type (str): Type of insight (e.g., 'total_watch_time', 'top_show')
        value (Any): The main value for the insight
        comparison (Optional[Any]): Comparison value if applicable

    Returns:
        str: Formatted insight string
    """
    if insight_type == 'total_watch_time':
        days = value / 24
        return f"Total Watch Time: {value:.1f} hours ({days:.1f} days!)"

    elif insight_type == 'top_show':
        return f"Top Show: '{value[0]}' ({value[1]} episodes)"

    elif insight_type == 'favorite_day':
        return f"Favorite Day: {value}"

    elif insight_type == 'binge_streak':
        return f"Longest Binge: {value} days in a row"

    elif insight_type == 'average_session':
        return f"Average Session: {value:.1f} minutes"

    elif insight_type == 'daily_average':
        return f"Daily Average: {value:.1f} hours"

    else:
        return f"{insight_type.replace('_', ' ').title()}: {value}"

# Example usage and test
if __name__ == "__main__":
    # Test the utility functions
    logger = setup_logger('test_utils')
    logger.info("Testing utility functions...")

    # Test duration conversion
    print(f"120 minutes = {duration_to_hours(120)} hours")
    print(f"2880 minutes = {duration_to_days(2880)} days")

    # Test number formatting
    print(f"Formatted number: {format_large_number(1234567)}")

    # Test safe division
    print(f"Safe division: {safe_divide(10, 3):.2f}")
    print(f"Safe division by zero: {safe_divide(10, 0)}")

    # Test table printing
    test_df = pd.DataFrame({
        'Show': ['Stranger Things', 'The Crown', 'Money Heist'],
        'Hours': [42.5, 38.2, 35.7],
        'Episodes': [34, 30, 41]
    })
    pretty_print_table(test_df, "Test TV Shows")

    # Test timing decorator
    @timer
    def test_function():
        time.sleep(0.1)
        return "Done"

    test_function()

    logger.info("Utility functions test completed!")