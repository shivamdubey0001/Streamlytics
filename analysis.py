#!/usr/bin/env python3
"""
Streamlytics - Data Analysis Module
Performs statistical analysis on Netflix viewing data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import logging
from collections import defaultdict

# Set up logging
logger = logging.getLogger(__name__)

def calculate_total_watch_time(df):
    """
    Calculate total watch time in hours

    Args:
        df (pandas.DataFrame): Cleaned Netflix data with Duration_Minutes column

    Returns:
        float: Total watch time in hours
    """
    if df.empty or 'Duration_Minutes' not in df.columns:
        logger.warning("Cannot calculate watch time - missing data or Duration_Minutes column")
        return 0.0

    total_minutes = df['Duration_Minutes'].sum()
    total_hours = round(total_minutes / 60, 2)

    logger.info(f"Total watch time calculated: {total_hours} hours")
    return total_hours

def find_top_content(df, top_n=10, content_type='all'):
    """
    Find most watched shows/movies

    Args:
        df (pandas.DataFrame): Cleaned Netflix data
        top_n (int): Number of top items to return
        content_type (str): 'all', 'movie', or 'show'

    Returns:
        pandas.DataFrame: Top content with watch statistics
    """
    if df.empty or 'Clean_Title' not in df.columns:
        logger.warning("Cannot find top content - missing data or Clean_Title column")
        return pd.DataFrame()

    try:
        # Filter by content type if specified
        if content_type.lower() == 'movie':
            filtered_df = df[df['Title'].str.contains('Movie', case=False, na=False)]
        elif content_type.lower() == 'show':
            filtered_df = df[~df['Title'].str.contains('Movie', case=False, na=False)]
        else:
            filtered_df = df

        # Group by title and calculate statistics
        content_stats = filtered_df.groupby('Clean_Title').agg({
            'Duration_Minutes': 'sum',
            'Date': 'count'
        }).rename(columns={'Duration_Minutes': 'Total_Minutes', 'Date': 'View_Count'})

        # Calculate hours and sort
        content_stats['Total_Hours'] = round(content_stats['Total_Minutes'] / 60, 2)
        content_stats = content_stats.sort_values('Total_Minutes', ascending=False)

        # Get top N
        top_content = content_stats.head(top_n).reset_index()

        logger.info(f"Top {top_n} content identified")
        return top_content

    except Exception as e:
        logger.error(f"Error finding top content: {str(e)}")
        return pd.DataFrame()

def analyze_genre_trends(df, top_n=5):
    """
    Analyze viewing patterns by genre

    Args:
        df (pandas.DataFrame): Cleaned Netflix data with Genre column
        top_n (int): Number of top genres to return

    Returns:
        dict: Genre analysis results
    """
    if df.empty or 'Genre' not in df.columns:
        logger.warning("Cannot analyze genres - missing data or Genre column")
        return {}

    try:
        # Calculate genre statistics
        genre_stats = df.groupby('Genre').agg({
            'Duration_Minutes': 'sum',
            'Date': 'count'
        }).rename(columns={'Duration_Minutes': 'Total_Minutes', 'Date': 'View_Count'})

        # Calculate hours and percentages
        genre_stats['Total_Hours'] = round(genre_stats['Total_Minutes'] / 60, 2)
        total_hours = genre_stats['Total_Hours'].sum()
        genre_stats['Percentage'] = round((genre_stats['Total_Hours'] / total_hours) * 100, 2)

        # Sort and get top genres
        genre_stats = genre_stats.sort_values('Total_Hours', ascending=False)
        top_genres = genre_stats.head(top_n).reset_index()

        logger.info(f"Genre trends analyzed. Top genre: {top_genres.iloc[0]['Genre']}")
        return {
            'top_genres': top_genres,
            'genre_stats': genre_stats,
            'unique_genres': len(genre_stats)
        }

    except Exception as e:
        logger.error(f"Error analyzing genre trends: {str(e)}")
        return {}

def analyze_daily_patterns(df):
    """
    Analyze viewing patterns by day of week

    Args:
        df (pandas.DataFrame): Cleaned Netflix data with Date column

    Returns:
        dict: Daily analysis results
    """
    if df.empty or 'Date' not in df.columns:
        logger.warning("Cannot analyze daily patterns - missing data or Date column")
        return {}

    try:
        # Ensure we have DayOfWeek column
        if 'DayOfWeek' not in df.columns:
            df['DayOfWeek'] = df['Date'].dt.day_name()

        # Define order of days
        days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

        # Calculate daily statistics
        daily_stats = df.groupby('DayOfWeek').agg({
            'Duration_Minutes': 'sum',
            'Date': 'count'
        }).rename(columns={'Duration_Minutes': 'Total_Minutes', 'Date': 'View_Count'})

        # Calculate hours and average per day
        daily_stats['Total_Hours'] = round(daily_stats['Total_Minutes'] / 60, 2)
        daily_stats['Avg_Minutes_Per_View'] = round(daily_stats['Total_Minutes'] / daily_stats['View_Count'], 2)

        # Reindex to ensure all days are included in correct order
        daily_stats = daily_stats.reindex(days_order)

        # Find favorite day (most watched)
        favorite_day = daily_stats['Total_Hours'].idxmax()

        logger.info(f"Daily patterns analyzed. Favorite day: {favorite_day}")
        return {
            'daily_stats': daily_stats,
            'favorite_day': favorite_day,
            'total_days': len(df['Date'].dt.date.unique())
        }

    except Exception as e:
        logger.error(f"Error analyzing daily patterns: {str(e)}")
        return {}

def analyze_binge_streaks(df):
    """
    Find binge watching streaks (consecutive days with viewing activity)

    Args:
        df (pandas.DataFrame): Cleaned Netflix data with Date column

    Returns:
        dict: Binge streak analysis results
    """
    if df.empty or 'Date' not in df.columns:
        logger.warning("Cannot analyze binge streaks - missing data or Date column")
        return {}

    try:
        # Get unique dates with viewing activity
        unique_dates = sorted(df['Date'].dt.date.unique())

        if not unique_dates:
            return {'longest_streak': 0, 'streaks': []}

        # Find consecutive date streaks
        streaks = []
        current_streak = 1
        current_start = unique_dates[0]

        for i in range(1, len(unique_dates)):
            delta = (unique_dates[i] - unique_dates[i-1]).days

            if delta == 1:
                # Consecutive day
                current_streak += 1
            else:
                # Streak broken
                streaks.append({
                    'start_date': current_start,
                    'end_date': unique_dates[i-1],
                    'length_days': current_streak
                })
                current_streak = 1
                current_start = unique_dates[i]

        # Add the final streak
        streaks.append({
            'start_date': current_start,
            'end_date': unique_dates[-1],
            'length_days': current_streak
        })

        # Find the longest streak
        streaks.sort(key=lambda x: x['length_days'], reverse=True)
        longest_streak = streaks[0] if streaks else {'length_days': 0}

        logger.info(f"Binge streaks analyzed. Longest streak: {longest_streak['length_days']} days")
        return {
            'longest_streak': longest_streak,
            'streaks': streaks,
            'total_streaks': len(streaks)
        }

    except Exception as e:
        logger.error(f"Error analyzing binge streaks: {str(e)}")
        return {}

def analyze_monthly_trends(df):
    """
    Analyze monthly viewing patterns

    Args:
        df (pandas.DataFrame): Cleaned Netflix data with Date column

    Returns:
        dict: Monthly analysis results
    """
    if df.empty or 'Date' not in df.columns:
        logger.warning("Cannot analyze monthly trends - missing data or Date column")
        return {}

    try:
        # Extract year-month for grouping
        df['YearMonth'] = df['Date'].dt.to_period('M')

        # Calculate monthly statistics
        monthly_stats = df.groupby('YearMonth').agg({
            'Duration_Minutes': 'sum',
            'Date': 'count'
        }).rename(columns={'Duration_Minutes': 'Total_Minutes', 'Date': 'View_Count'})

        # Calculate hours
        monthly_stats['Total_Hours'] = round(monthly_stats['Total_Minutes'] / 60, 2)

        # Find busiest month
        busiest_month = monthly_stats['Total_Hours'].idxmax()

        logger.info(f"Monthly trends analyzed. Busiest month: {busiest_month}")
        return {
            'monthly_stats': monthly_stats,
            'busiest_month': busiest_month,
            'total_months': len(monthly_stats)
        }

    except Exception as e:
        logger.error(f"Error analyzing monthly trends: {str(e)}")
        return {}

def analyze_device_usage(df):
    """
    Analyze viewing by device type

    Args:
        df (pandas.DataFrame): Cleaned Netflix data with Device column

    Returns:
        dict: Device usage analysis results
    """
    if df.empty or 'Device' not in df.columns:
        logger.warning("Cannot analyze device usage - missing data or Device column")
        return {}

    try:
        # Calculate device statistics
        device_stats = df.groupby('Device').agg({
            'Duration_Minutes': 'sum',
            'Date': 'count'
        }).rename(columns={'Duration_Minutes': 'Total_Minutes', 'Date': 'View_Count'})

        # Calculate hours and percentages
        device_stats['Total_Hours'] = round(device_stats['Total_Minutes'] / 60, 2)
        total_hours = device_stats['Total_Hours'].sum()
        device_stats['Percentage'] = round((device_stats['Total_Hours'] / total_hours) * 100, 2)

        # Sort and get top devices
        device_stats = device_stats.sort_values('Total_Hours', ascending=False)

        logger.info(f"Device usage analyzed. Top device: {device_stats.index[0]}")
        return {
            'device_stats': device_stats,
            'top_device': device_stats.index[0],
            'unique_devices': len(device_stats)
        }

    except Exception as e:
        logger.error(f"Error analyzing device usage: {str(e)}")
        return {}

def analyze_watch_patterns(df, top_n=10):
    """
    Main function to analyze all watch patterns

    Args:
        df (pandas.DataFrame): Cleaned Netflix data
        top_n (int): Number of top items to return in various analyses

    Returns:
        dict: Comprehensive analysis results
    """
    logger.info("Starting comprehensive watch pattern analysis")

    if df.empty:
        logger.warning("Empty DataFrame passed to analyze_watch_patterns")
        return {}

    try:
        results = {
            'basic_stats': {
                'total_views': len(df),
                'total_watch_hours': calculate_total_watch_time(df),
                'date_range': {
                    'start': df['Date'].min(),
                    'end': df['Date'].max()
                } if 'Date' in df.columns else {}
            },
            'top_content': find_top_content(df, top_n),
            'genre_analysis': analyze_genre_trends(df, top_n),
            'daily_analysis': analyze_daily_patterns(df),
            'binge_analysis': analyze_binge_streaks(df),
            'monthly_analysis': analyze_monthly_trends(df),
            'device_analysis': analyze_device_usage(df),
            'watch_history': df  # Include the cleaned data for further processing
        }

        logger.info("Comprehensive analysis completed successfully")
        return results

    except Exception as e:
        logger.error(f"Error in comprehensive analysis: {str(e)}")
        return {}

def generate_quick_insights(analysis_results):
    """
    Generate human-readable insights from analysis results

    Args:
        analysis_results (dict): Results from analyze_watch_patterns

    Returns:
        list: List of insight strings
    """
    insights = []

    if not analysis_results:
        return ["No data available for insights."]

    try:
        basic = analysis_results.get('basic_stats', {})
        top_content = analysis_results.get('top_content', pd.DataFrame())
        genre = analysis_results.get('genre_analysis', {})
        daily = analysis_results.get('daily_analysis', {})
        binge = analysis_results.get('binge_analysis', {})

        # Total watch time insight
        total_hours = basic.get('total_watch_hours', 0)
        if total_hours > 0:
            total_days = round(total_hours / 24, 1)
            insights.append(f"Total Watch Time: {total_hours} hours ({total_days} days!)")

        # Top content insight
        if not top_content.empty:
            top_show = top_content.iloc[0]['Clean_Title']
            top_views = top_content.iloc[0]['View_Count']
            insights.append(f"Top Content: '{top_show}' ({top_views} episodes)")

        # Genre insight
        if genre and 'top_genres' in genre and not genre['top_genres'].empty:
            top_genre = genre['top_genres'].iloc[0]['Genre']
            insights.append(f"Favorite Genre: {top_genre}")

        # Daily pattern insight
        if daily and 'favorite_day' in daily:
            insights.append(f"Favorite Day: {daily['favorite_day']}")

        # Binge streak insight
        if binge and 'longest_streak' in binge:
            streak = binge['longest_streak']
            if streak['length_days'] > 0:
                insights.append(f"Longest Binge: {streak['length_days']} days in a row")

        # Add more insights based on available data
        if basic.get('total_views', 0) > 0:
            avg_duration = round(basic['total_watch_hours'] * 60 / basic['total_views'], 2)
            insights.append(f"Average Session: {avg_duration} minutes")

        if daily and 'daily_stats' in daily:
            avg_daily = round(daily['daily_stats']['Total_Hours'].mean(), 1)
            insights.append(f"Daily Average: {avg_daily} hours")

        logger.info(f"Generated {len(insights)} quick insights")
        return insights

    except Exception as e:
        logger.error(f"Error generating insights: {str(e)}")
        return ["Error generating insights from data."]

# Example usage and test
if __name__ == "__main__":
    # Create sample data for testing
    sample_dates = pd.date_range(start='2023-01-01', end='2023-01-15', freq='D')
    sample_data = pd.DataFrame({
        'Clean_Title': ['Stranger Things'] * 5 + ['The Crown'] * 3 + ['Money Heist'] * 7,
        'Duration_Minutes': [45, 50, 55, 48, 52, 60, 58, 62, 40, 45, 50, 55, 60, 50, 55],
        'Date': sample_dates,
        'Genre': ['Thriller'] * 5 + ['Drama'] * 3 + ['Action'] * 7,
        'Device': ['iPhone'] * 8 + ['TV'] * 7
    })

    print("Sample data:")
    print(sample_data.head())

    # Test analysis functions
    results = analyze_watch_patterns(sample_data, top_n=3)

    print("\nQuick Insights:")
    insights = generate_quick_insights(results)
    for insight in insights:
        print(f"• {insight}")