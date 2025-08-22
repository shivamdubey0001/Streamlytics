#!/usr/bin/env python3
"""
Streamlytics - Data Input/Output Module
Handles loading, parsing, and cleaning Netflix viewing data
"""

import pandas as pd
import numpy as np
import json
import re
import os
from datetime import datetime
import logging

# Set up logging
logger = logging.getLogger(__name__)

def load_netflix_data(file_path):
    """
    Load Netflix data from CSV or JSON file

    Args:
        file_path (str): Path to the Netflix data file

    Returns:
        pandas.DataFrame: Raw Netflix data

    Raises:
        FileNotFoundError: If the file doesn't exist
        ValueError: If the file format is not supported
    """
    logger.info(f"Attempting to load data from: {file_path}")

    # Check if file exists
    if not os.path.exists(file_path):
        error_msg = f"File not found: {file_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)

    # Determine file type and load accordingly
    try:
        if file_path.lower().endswith('.csv'):
            df = pd.read_csv(file_path)
            logger.info(f"CSV file loaded successfully with {len(df)} rows")

        elif file_path.lower().endswith('.json'):
            with open(file_path, 'r') as f:
                data = json.load(f)

            # Netflix JSON structure varies - try to find viewing activity
            if 'viewingActivity' in data:
                df = pd.DataFrame(data['viewingActivity'])
            elif 'ViewingActivity' in data:
                df = pd.DataFrame(data['ViewingActivity'])
            else:
                # Try to find any key that might contain viewing data
                for key in data.keys():
                    if isinstance(data[key], list) and len(data[key]) > 0:
                        if 'title' in data[key][0] or 'Title' in data[key][0]:
                            df = pd.DataFrame(data[key])
                            break
                else:
                    raise ValueError("Could not find viewing data in JSON file")

            logger.info(f"JSON file loaded successfully with {len(df)} rows")

        else:
            error_msg = "Unsupported file format. Please use CSV or JSON."
            logger.error(error_msg)
            raise ValueError(error_msg)

        return df

    except Exception as e:
        logger.error(f"Error loading file {file_path}: {str(e)}")
        raise

def standardize_column_names(df):
    """
    Standardize column names across different Netflix data formats

    Args:
        df (pandas.DataFrame): Raw Netflix data

    Returns:
        pandas.DataFrame: Data with standardized column names
    """
    logger.info("Standardizing column names")

    # Create a copy to avoid modifying the original
    df_clean = df.copy()

    # Map common column names to standard names
    column_mapping = {
        # Title columns
        'Title': 'Title',
        'title': 'Title',
        'Show Title': 'Title',
        'Video Title': 'Title',

        # Date columns
        'Date': 'Date',
        'Start Time': 'Date',
        'startTime': 'Date',

        # Duration columns
        'Duration': 'Duration',
        'duration': 'Duration',

        # Device columns
        'Device': 'Device',
        'deviceType': 'Device',

        # Profile columns
        'Profile': 'Profile',
        'profileName': 'Profile',

        # Supplemental info
        'Supplemental Video Type': 'SupplementalType',
        'SupplementalVideoType': 'SupplementalType',
        'Bookmark': 'Bookmark',
        'Latest Bookmark': 'Bookmark',
        'Country': 'Country'
    }

    # Rename columns
    new_columns = []
    for col in df_clean.columns:
        if col in column_mapping:
            new_columns.append(column_mapping[col])
        else:
            new_columns.append(col)

    df_clean.columns = new_columns

    # Log the changes
    logger.info(f"Original columns: {list(df.columns)}")
    logger.info(f"Standardized columns: {list(df_clean.columns)}")

    return df_clean

def parse_duration(duration_str):
    """
    Parse duration string into minutes

    Args:
        duration_str (str): Duration string in various formats

    Returns:
        int: Duration in minutes, or None if parsing fails
    """
    if pd.isna(duration_str):
        return None

    # Convert to string if it's not already
    duration_str = str(duration_str).strip().lower()

    try:
        # Handle different duration formats
        if 'h' in duration_str and 'm' in duration_str:
            # Format: "1h30m"
            hours = int(re.search(r'(\d+)h', duration_str).group(1))
            minutes = int(re.search(r'(\d+)m', duration_str).group(1))
            return hours * 60 + minutes

        elif 'h' in duration_str:
            # Format: "2h"
            hours = int(re.search(r'(\d+)h', duration_str).group(1))
            return hours * 60

        elif 'm' in duration_str:
            # Format: "45m"
            minutes = int(re.search(r'(\d+)m', duration_str).group(1))
            return minutes

        elif ':' in duration_str:
            # Format: "01:30:00" or "01:30"
            parts = duration_str.split(':')
            if len(parts) == 3:
                # HH:MM:SS
                hours, minutes, seconds = map(int, parts)
                return hours * 60 + minutes + (1 if seconds >= 30 else 0)
            elif len(parts) == 2:
                # MM:SS (sometimes used for short videos)
                minutes, seconds = map(int, parts)
                return minutes + (1 if seconds >= 30 else 0)

        else:
            # Try to parse as plain number (assume minutes)
            try:
                return int(float(duration_str))
            except:
                return None

    except (AttributeError, ValueError):
        logger.warning(f"Could not parse duration: {duration_str}")
        return None

def extract_genre(title):
    """
    Extract genre from title if available (e.g., "Movie: Action")

    Args:
        title (str): Title string that may contain genre

    Returns:
        str: Extracted genre or "Unknown"
    """
    if pd.isna(title):
        return "Unknown"

    title_str = str(title)

    # Common patterns Netflix uses
    patterns = [
        r'([^:]+):\s*[^:]+$',  # "Genre: Title" pattern
        r'\(([^)]+)\)\s*$',    # "(Genre)" at the end
    ]

    for pattern in patterns:
        match = re.search(pattern, title_str)
        if match:
            genre = match.group(1).strip()
            # Filter out some common non-genre patterns
            if genre not in ['TV', 'Movie', 'Trailer', 'Teaser']:
                return genre

    return "Unknown"

def clean_data(df, min_duration=5):
    """
    Clean and preprocess Netflix data

    Args:
        df (pandas.DataFrame): Raw Netflix data
        min_duration (int): Minimum duration in minutes to include

    Returns:
        pandas.DataFrame: Cleaned and processed data
    """
    logger.info(f"Starting data cleaning with min_duration={min_duration}")

    if df.empty:
        logger.warning("Empty DataFrame passed to clean_data")
        return df

    # Standardize column names first
    df_clean = standardize_column_names(df)

    # Handle missing values
    initial_count = len(df_clean)

    # Drop rows with missing essential columns
    essential_cols = ['Title', 'Date']
    for col in essential_cols:
        if col in df_clean.columns:
            df_clean = df_clean.dropna(subset=[col])

    logger.info(f"Removed {initial_count - len(df_clean)} rows with missing essential data")

    # Parse dates
    if 'Date' in df_clean.columns:
        df_clean['Date'] = pd.to_datetime(df_clean['Date'], errors='coerce')
        # Remove rows with invalid dates
        df_clean = df_clean.dropna(subset=['Date'])
        logger.info(f"Parsed dates, {len(df_clean)} rows remaining")

    # Parse durations
    if 'Duration' in df_clean.columns:
        df_clean['Duration_Minutes'] = df_clean['Duration'].apply(parse_duration)
        # Filter by minimum duration
        before_filter = len(df_clean)
        df_clean = df_clean[df_clean['Duration_Minutes'] >= min_duration]
        logger.info(f"Filtered {before_filter - len(df_clean)} rows with duration < {min_duration} minutes")
    else:
        logger.warning("No Duration column found in data")
        df_clean['Duration_Minutes'] = 0

    # Extract genres
    df_clean['Genre'] = df_clean['Title'].apply(extract_genre)

    # Extract year from date if available
    if 'Date' in df_clean.columns:
        df_clean['Year'] = df_clean['Date'].dt.year
        df_clean['Month'] = df_clean['Date'].dt.month
        df_clean['DayOfWeek'] = df_clean['Date'].dt.day_name()

    # Clean title by removing genre information if present
    def clean_title(title):
        if pd.isna(title):
            return "Unknown"

        title_str = str(title)
        # Remove genre prefix (e.g., "Action: John Wick" -> "John Wick")
        if ':' in title_str:
            parts = title_str.split(':', 1)
            if len(parts) > 1 and parts[0].strip() in ['Movie', 'TV Show', 'Trailer']:
                return parts[1].strip()

        return title_str.strip()

    df_clean['Clean_Title'] = df_clean['Title'].apply(clean_title)

    logger.info(f"Data cleaning complete. Final dataset has {len(df_clean)} rows")

    return df_clean.reset_index(drop=True)

# Example usage and test
if __name__ == "__main__":
    # Simple test
    test_data = pd.DataFrame({
        'Title': ['Stranger Things', 'Movie: Action: John Wick', 'Trailer: Dark'],
        'Date': ['2023-01-01', '2023-01-02', '2023-01-03'],
        'Duration': ['1h30m', '2h05m', '2m']
    })

    print("Original data:")
    print(test_data)

    cleaned = clean_data(test_data, min_duration=5)
    print("\nCleaned data:")
    print(cleaned)