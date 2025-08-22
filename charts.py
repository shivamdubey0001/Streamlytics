#!/usr/bin/env python3
"""
Streamlytics - Data Visualization Module
Creates charts and visualizations from Netflix viewing data
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os
from datetime import datetime
import logging
import matplotlib.dates as mdates
from matplotlib.ticker import FuncFormatter

# Set up logging
logger = logging.getLogger(__name__)

# Set visual style
plt.style.use('default')
sns.set_palette("husl")

def setup_plot(title, figsize=(10, 6)):
    """
    Set up a matplotlib plot with consistent styling

    Args:
        title (str): Plot title
        figsize (tuple): Figure size (width, height)

    Returns:
        tuple: (figure, axis) objects
    """
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    ax.grid(True, alpha=0.3)
    return fig, ax

def save_plot(fig, filename, save_path=None):
    """
    Save plot to file with proper formatting

    Args:
        fig: matplotlib figure object
        filename (str): Name for the saved file
        save_path (str): Directory to save the plot
    """
    try:
        if save_path:
            os.makedirs(save_path, exist_ok=True)
            filepath = os.path.join(save_path, filename)
        else:
            filepath = filename

        fig.tight_layout()
        fig.savefig(filepath, dpi=300, bbox_inches='tight', facecolor='white')
        logger.info(f"Plot saved: {filepath}")
    except Exception as e:
        logger.error(f"Error saving plot {filename}: {str(e)}")

def hours_formatter(x, pos):
    """Format numbers as hours for plot labels"""
    return f'{x:.0f}h'

def create_daily_watch_chart(daily_stats, save_path=None):
    """
    Create bar chart of watch time by day of week

    Args:
        daily_stats (pandas.DataFrame): Daily statistics from analysis
        save_path (str): Directory to save the chart
    """
    if daily_stats.empty:
        logger.warning("No data available for daily watch chart")
        return None

    try:
        fig, ax = setup_plot('Watch Time by Day of Week', figsize=(10, 6))

        # Define order of days
        days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        daily_stats = daily_stats.reindex(days_order)

        # Create bar plot
        bars = ax.bar(daily_stats.index, daily_stats['Total_Hours'], 
                     color=sns.color_palette("husl", len(daily_stats)))

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                   f'{height:.1f}h', ha='center', va='bottom', fontweight='bold')

        ax.set_ylabel('Total Watch Hours', fontweight='bold')
        ax.set_xlabel('Day of Week', fontweight='bold')
        ax.tick_params(axis='x', rotation=45)

        # Format y-axis to show hours
        ax.yaxis.set_major_formatter(FuncFormatter(hours_formatter))

        # Highlight the favorite day
        favorite_day = daily_stats['Total_Hours'].idxmax()
        favorite_idx = list(daily_stats.index).index(favorite_day)
        bars[favorite_idx].set_edgecolor('red')
        bars[favorite_idx].set_linewidth(2)

        save_plot(fig, 'watch_time_by_day.png', save_path)
        plt.close(fig)
        return fig

    except Exception as e:
        logger.error(f"Error creating daily watch chart: {str(e)}")
        return None

def create_genre_distribution_chart(genre_stats, top_n=5, save_path=None):
    """
    Create pie chart of genre distribution

    Args:
        genre_stats (pandas.DataFrame): Genre statistics from analysis
        top_n (int): Number of top genres to show
        save_path (str): Directory to save the chart
    """
    if genre_stats.empty or len(genre_stats) < 2:
        logger.warning("Not enough data for genre distribution chart")
        return None

    try:
        fig, ax = setup_plot('Top Genres Distribution', figsize=(8, 8))

        # Get top N genres and group others
        top_genres = genre_stats.head(top_n).copy()
        other_percentage = 100 - top_genres['Percentage'].sum()

        if other_percentage > 0:
            other_row = pd.DataFrame({
                'Genre': ['Other'],
                'Total_Hours': [genre_stats['Total_Hours'].iloc[top_n:].sum()],
                'Percentage': [other_percentage]
            })
            plot_data = pd.concat([top_genres, other_row])
        else:
            plot_data = top_genres

        # Create pie chart
        colors = sns.color_palette("husl", len(plot_data))
        wedges, texts, autotexts = ax.pie(plot_data['Percentage'], 
                                         labels=plot_data['Genre'],
                                         autopct='%1.1f%%',
                                         colors=colors,
                                         startangle=90)

        # Style the labels
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')

        ax.axis('equal')  # Equal aspect ratio ensures pie is drawn as circle

        # Add legend with hours information
        legend_labels = [f'{row.Genre}: {row.Total_Hours:.1f}h' for _, row in plot_data.iterrows()]
        ax.legend(wedges, legend_labels, title="Genres", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))

        save_plot(fig, 'genre_distribution.png', save_path)
        plt.close(fig)
        return fig

    except Exception as e:
        logger.error(f"Error creating genre distribution chart: {str(e)}")
        return None

def create_top_content_chart(top_content, save_path=None):
    """
    Create horizontal bar chart of top content

    Args:
        top_content (pandas.DataFrame): Top content statistics from analysis
        save_path (str): Directory to save the chart
    """
    if top_content.empty:
        logger.warning("No data available for top content chart")
        return None

    try:
        fig, ax = setup_plot('Most Watched Content', figsize=(12, 8))

        # Sort for horizontal bar chart
        top_content = top_content.sort_values('Total_Hours', ascending=True)

        # Create horizontal bar plot
        bars = ax.barh(top_content['Clean_Title'], top_content['Total_Hours'],
                      color=sns.color_palette("husl", len(top_content)))

        # Add value labels
        for i, (value, count) in enumerate(zip(top_content['Total_Hours'], top_content['View_Count'])):
            ax.text(value + 0.1, i, f'{value:.1f}h ({count} views)', 
                   va='center', fontweight='bold')

        ax.set_xlabel('Total Watch Hours', fontweight='bold')
        ax.set_ylabel('Content Title', fontweight='bold')

        # Format x-axis to show hours
        ax.xaxis.set_major_formatter(FuncFormatter(hours_formatter))

        # Add grid
        ax.grid(True, alpha=0.3, axis='x')

        save_plot(fig, 'top_content.png', save_path)
        plt.close(fig)
        return fig

    except Exception as e:
        logger.error(f"Error creating top content chart: {str(e)}")
        return None

def create_monthly_trend_chart(monthly_stats, save_path=None):
    """
    Create line chart of monthly watch time trends

    Args:
        monthly_stats (pandas.DataFrame): Monthly statistics from analysis
        save_path (str): Directory to save the chart
    """
    if monthly_stats.empty or len(monthly_stats) < 2:
        logger.warning("Not enough data for monthly trend chart")
        return None

    try:
        fig, ax = setup_plot('Monthly Watch Time Trends', figsize=(12, 6))

        # Convert Period index to datetime for plotting
        monthly_stats.index = monthly_stats.index.to_timestamp()

        # Create line plot with markers
        ax.plot(monthly_stats.index, monthly_stats['Total_Hours'], 
               marker='o', linewidth=2.5, markersize=8, color='#2E86AB')

        # Fill under the line
        ax.fill_between(monthly_stats.index, monthly_stats['Total_Hours'], 
                       alpha=0.3, color='#2E86AB')

        # Format x-axis for dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=max(1, len(monthly_stats)//6)))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')

        ax.set_ylabel('Total Watch Hours', fontweight='bold')
        ax.set_xlabel('Month', fontweight='bold')

        # Format y-axis to show hours
        ax.yaxis.set_major_formatter(FuncFormatter(hours_formatter))

        # Add value annotations
        for i, (date, value) in enumerate(zip(monthly_stats.index, monthly_stats['Total_Hours'])):
            if i % 2 == 0:  # Annotate every other point to avoid clutter
                ax.annotate(f'{value:.1f}h', 
                           (date, value),
                           textcoords="offset points", 
                           xytext=(0,10), 
                           ha='center',
                           fontweight='bold')

        save_plot(fig, 'monthly_trends.png', save_path)
        plt.close(fig)
        return fig

    except Exception as e:
        logger.error(f"Error creating monthly trend chart: {str(e)}")
        return None

def create_device_usage_chart(device_stats, save_path=None):
    """
    Create donut chart of device usage

    Args:
        device_stats (pandas.DataFrame): Device statistics from analysis
        save_path (str): Directory to save the chart
    """
    if device_stats.empty:
        logger.warning("No data available for device usage chart")
        return None

    try:
        fig, ax = setup_plot('Viewing by Device Type', figsize=(8, 8))

        # Create donut chart
        colors = sns.color_palette("husl", len(device_stats))
        wedges, texts, autotexts = ax.pie(device_stats['Percentage'], 
                                         labels=device_stats.index,
                                         autopct='%1.1f%%',
                                         colors=colors,
                                         startangle=90,
                                         wedgeprops=dict(width=0.3))

        # Style the labels
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')

        ax.axis('equal')

        # Add center circle to make it a donut
        centre_circle = plt.Circle((0,0), 0.70, fc='white')
        fig.gca().add_artist(centre_circle)

        # Add legend with hours information
        legend_labels = [f'{device}: {row.Total_Hours:.1f}h' 
                        for device, row in device_stats.iterrows()]
        ax.legend(wedges, legend_labels, title="Devices", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))

        save_plot(fig, 'device_usage.png', save_path)
        plt.close(fig)
        return fig

    except Exception as e:
        logger.error(f"Error creating device usage chart: {str(e)}")
        return None

def create_binge_streak_chart(streaks, save_path=None):
    """
    Create visualization of binge watching streaks

    Args:
        streaks (list): List of binge streaks from analysis
        save_path (str): Directory to save the chart
    """
    if not streaks or len(streaks) == 0:
        logger.warning("No binge streak data available for chart")
        return None

    try:
        fig, ax = setup_plot('Binge Watching Streaks', figsize=(12, 6))

        # Prepare data for visualization
        streak_data = []
        for streak in streaks:
            if streak['length_days'] > 1:  # Only show meaningful streaks
                streak_data.append({
                    'start': pd.to_datetime(streak['start_date']),
                    'end': pd.to_datetime(streak['end_date']),
                    'length': streak['length_days']
                })

        if not streak_data:
            logger.warning("No meaningful binge streaks to visualize")
            return None

        # Create timeline visualization
        for i, streak in enumerate(streak_data):
            ax.plot([streak['start'], streak['end']], [i, i], 
                   linewidth=10, solid_capstyle='butt',
                   color=sns.color_palette("husl", len(streak_data))[i])

            # Add streak length label
            mid_point = streak['start'] + (streak['end'] - streak['start']) / 2
            ax.text(mid_point, i + 0.2, f"{streak['length']} days", 
                   ha='center', fontweight='bold', fontsize=10)

        # Format the plot
        ax.set_yticks(range(len(streak_data)))
        ax.set_yticklabels([f"Streak {i+1}" for i in range(len(streak_data))])
        ax.set_xlabel('Date', fontweight='bold')

        # Format x-axis for dates
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=1))
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')

        # Add grid
        ax.grid(True, alpha=0.3, axis='x')

        save_plot(fig, 'binge_streaks.png', save_path)
        plt.close(fig)
        return fig

    except Exception as e:
        logger.error(f"Error creating binge streak chart: {str(e)}")
        return None

def create_all_charts(df, analysis_results, save_path=None):
    """
    Create all available charts from the analysis results

    Args:
        df (pandas.DataFrame): Cleaned Netflix data
        analysis_results (dict): Comprehensive analysis results
        save_path (str): Directory to save all charts
    """
    logger.info("Creating all charts from analysis results")

    charts_created = []

    try:
        # Daily watch chart
        if 'daily_analysis' in analysis_results and 'daily_stats' in analysis_results['daily_analysis']:
            fig = create_daily_watch_chart(analysis_results['daily_analysis']['daily_stats'], save_path)
            if fig:
                charts_created.append('Daily Watch Time')

        # Genre distribution chart
        if 'genre_analysis' in analysis_results and 'top_genres' in analysis_results['genre_analysis']:
            fig = create_genre_distribution_chart(
                analysis_results['genre_analysis']['top_genres'], 
                top_n=5, 
                save_path=save_path
            )
            if fig:
                charts_created.append('Genre Distribution')

        # Top content chart
        if 'top_content' in analysis_results and not analysis_results['top_content'].empty:
            fig = create_top_content_chart(analysis_results['top_content'], save_path)
            if fig:
                charts_created.append('Top Content')

        # Monthly trend chart
        if 'monthly_analysis' in analysis_results and 'monthly_stats' in analysis_results['monthly_analysis']:
            fig = create_monthly_trend_chart(
                analysis_results['monthly_analysis']['monthly_stats'], 
                save_path
            )
            if fig:
                charts_created.append('Monthly Trends')

        # Device usage chart
        if 'device_analysis' in analysis_results and 'device_stats' in analysis_results['device_analysis']:
            fig = create_device_usage_chart(
                analysis_results['device_analysis']['device_stats'], 
                save_path
            )
            if fig:
                charts_created.append('Device Usage')

        # Binge streak chart
        if 'binge_analysis' in analysis_results and 'streaks' in analysis_results['binge_analysis']:
            fig = create_binge_streak_chart(
                analysis_results['binge_analysis']['streaks'], 
                save_path
            )
            if fig:
                charts_created.append('Binge Streaks')

        logger.info(f"Created {len(charts_created)} charts: {', '.join(charts_created)}")
        return charts_created

    except Exception as e:
        logger.error(f"Error creating all charts: {str(e)}")
        return []

def display_chart_menu(df, analysis_results, config):
    """
    Display interactive menu for chart selection and display

    Args:
        df (pandas.DataFrame): Cleaned Netflix data
        analysis_results (dict): Comprehensive analysis results
        config (dict): Configuration settings
    """
    if not analysis_results:
        print("No analysis results available. Please analyze data first.")
        return

    chart_options = {
        '1': ('Daily Watch Time', 'daily_analysis', 'daily_stats'),
        '2': ('Genre Distribution', 'genre_analysis', 'top_genres'),
        '3': ('Top Content', 'top_content', None),
        '4': ('Monthly Trends', 'monthly_analysis', 'monthly_stats'),
        '5': ('Device Usage', 'device_analysis', 'device_stats'),
        '6': ('Binge Streaks', 'binge_analysis', 'streaks'),
        '7': ('All Charts', 'all', None)
    }

    while True:
        print("\n" + "="*50)
        print("CHART SELECTION MENU")
        print("="*50)
        print("Available Charts:")
        for key, (name, _, _) in chart_options.items():
            print(f"{key}. {name}")
        print("8. Back to Main Menu")

        choice = input("\nSelect a chart to display (1-8): ").strip()

        if choice == '8':
            break

        if choice in chart_options:
            chart_name, analysis_key, stats_key = chart_options[choice]

            if choice == '7':  # All Charts
                created = create_all_charts(df, analysis_results)
                if created:
                    print(f"\n✓ Created {len(created)} charts: {', '.join(created)}")
                else:
                    print("\n❌ No charts could be created from the available data.")

            else:
                # Check if required data is available
                if analysis_key not in analysis_results or (stats_key and stats_key not in analysis_results[analysis_key]):
                    print(f"\n❌ No data available for {chart_name} chart.")
                    continue

                # Create individual chart
                chart_funcs = {
                    '1': create_daily_watch_chart,
                    '2': lambda stats, path: create_genre_distribution_chart(stats, top_n=5, save_path=path),
                    '3': create_top_content_chart,
                    '4': create_monthly_trend_chart,
                    '5': create_device_usage_chart,
                    '6': create_binge_streak_chart
                }

                data = analysis_results[analysis_key][stats_key] if stats_key else analysis_results[analysis_key]
                fig = chart_funcs[choice](data)

                if fig:
                    print(f"\n✓ {chart_name} chart displayed successfully!")
                    plt.show()  # Show the chart
                else:
                    print(f"\n❌ Could not create {chart_name} chart.")

        else:
            print("Invalid choice. Please select a valid option.")

        input("\nPress Enter to continue...")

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

    # Create sample analysis results
    sample_analysis = {
        'top_content': pd.DataFrame({
            'Clean_Title': ['Stranger Things', 'Money Heist', 'The Crown'],
            'Total_Hours': [4.0, 3.5, 3.0],
            'View_Count': [5, 7, 3]
        }),
        'daily_analysis': {
            'daily_stats': pd.DataFrame({
                'Total_Hours': [2.0, 2.5, 3.0, 2.8, 3.5, 4.0, 4.5]
            }, index=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])
        }
    }

    print("Testing chart creation with sample data...")

    # Test individual chart functions
    create_daily_watch_chart(sample_analysis['daily_analysis']['daily_stats'])
    create_top_content_chart(sample_analysis['top_content'])

    print("Sample charts created successfully!")