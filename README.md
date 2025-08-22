# 📺 Streamlytics - Personal Netflix Data Analyzer

Ever wondered how much time you've actually spent binge-watching Netflix? Which shows consumed most of your life? What your watching patterns look like over the years? 

**Streamlytics** is here to answer all these questions and more! This tool analyzes your personal Netflix viewing history and creates beautiful visualizations of your streaming habits.

## 🤔 What is Streamlytics?

Streamlytics is a command-line tool that takes your Netflix viewing history (which you can download directly from Netflix) and transforms it into meaningful insights and beautiful charts. Think of it as your personal Netflix data scientist!

**Perfect for**: Netflix addicts curious about their habits, data enthusiasts, students learning data analysis, or anyone who wants to see their streaming patterns visualized.

## ✨ What Can You Discover?

- **⏱️ Total Watch Time**: See exactly how many hours/days you've spent on Netflix
- **🏆 Top Shows & Movies**: Your most-watched content ranked
- **📅 Daily Patterns**: Which days you watch the most (spoiler: probably weekends!)
- **🔥 Binge Streaks**: Your longest consecutive watching periods
- **📊 Genre Preferences**: What types of content you gravitate towards
- **📈 Trends Over Time**: How your watching habits have evolved
- **🎭 Show Analysis**: Deep dive into specific series you've binged

## 🎯 Sample Insights You'll Get

```
📺 Netflix Data Loaded: 2,348 entries (2018-07-01 → 2025-08-15)

👀 Quick Insights:
• Total Watch Time: 1,142 hours (47 days of your life!)
• Top Show: "Stranger Things" (42 episodes watched)
• Favorite Day: Saturday (avg 3.2 hrs/day)
• Longest Binge: 7 days in a row (Nov 2020 - remember lockdown?)
• Most Active Month: December 2023 (holiday binge session)
• Average Session: 2.3 hours per sitting
```

## 📁 Project Structure

```
Streamlytics/
│── README.md           # This guide you're reading
│── requirements.txt    # Required Python packages
│── config.json         # Settings and preferences
│── main.py            # Main program with CLI menu
│── data_io.py         # Data loading and cleaning
│── analysis.py        # Core analysis functions
│── charts.py          # Visualization and chart creation
│── utils.py           # Helper functions and utilities
│── logs.csv           # Keeps track of your analysis sessions
└── sample_data/
    └── netflix_viewing_history.csv   # Sample data for testing
```

## 🚀 Quick Start Guide

### Step 1: Get Your Netflix Data
1. Go to [Netflix Account Settings](https://www.netflix.com/account)
2. Scroll down to "Privacy and Data Settings"
3. Click "Download your personal information"
4. Request "Viewing Activity" - Netflix will email you a link
5. Download the CSV file (usually named something like "ViewingActivity.csv")

### Step 2: Setup Streamlytics
1. Make sure Python 3.6+ is installed
2. Download this project
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Place your Netflix CSV file in the `sample_data/` folder

### Step 3: Run Analysis
```bash
python main.py
```

## 💡 How to Use

When you run Streamlytics, you'll see this menu:

```
*********************************************
*          STREAMLYTICS ANALYZER            *
*   Your Personal Netflix Data Companion    *
*********************************************

MAIN MENU:
1. Load & Clean Data
2. Analyze Watch Patterns
3. Visualize Trends
4. Export Report
5. Quit

Please choose an option (1-5): 
```

### Option 1: Load & Clean Data
- Loads your Netflix viewing history
- Cleans and standardizes the data
- Shows basic stats like date range and total entries
- Filters out very short viewing sessions (configurable)

### Option 2: Analyze Watch Patterns
- Calculates total watch time and viewing statistics
- Identifies your top shows and movies
- Finds your watching patterns by day/time
- Discovers your longest binge streaks
- Shows personalized insights about your habits

### Option 3: Visualize Trends
Choose from various chart types:
- **Daily Watch Hours**: Bar chart showing your viewing by day of week
- **Top Content**: Your most-watched shows and movies
- **Monthly Trends**: How your viewing changes throughout the year
- **Binge Analysis**: Visualize your longest viewing streaks
- **Time of Day**: When you watch most content

### Option 4: Export Report
- Saves all charts as PNG files in `exports/` folder
- Exports raw analysis data to CSV for further exploration
- Creates a complete visual report of your Netflix habits

## 📊 Sample Charts You'll Get

**Generated Charts (saved in exports/ folder):**
- `hours_by_day.png` - Your viewing habits by day of week
- `top_shows.png` - Bar chart of your most-watched content
- `monthly_trends.png` - Line chart of viewing over time
- `genre_distribution.png` - Pie chart of content types you prefer
- `binge_streaks.png` - Visualization of your longest viewing sessions

## ⚙️ Configuration Options

Edit `config.json` to customize your analysis:

```json
{
  "default_file": "sample_data/netflix_viewing_history.csv",
  "min_duration": 5,
  "top_n": 10,
  "language": "all"
}
```

- **min_duration**: Filter out viewing sessions shorter than X minutes
- **top_n**: How many top shows/movies to display
- **language**: Filter by content language (or "all" for everything)

## 🎓 Educational Value

Streamlytics is perfect for learning:
- **Data Analysis**: Real-world data cleaning and analysis with pandas
- **Data Visualization**: Creating meaningful charts with matplotlib/seaborn
- **Pattern Recognition**: Finding trends in personal behavior data
- **Python Programming**: CLI applications, file handling, data processing

## 🔍 Privacy & Data Security

- **Your data stays local**: Everything runs on your computer
- **No cloud uploads**: Netflix data never leaves your machine
- **Open source**: You can see exactly what the code does
- **Optional sharing**: Only export what you want to share

## 💻 System Requirements

- **Python 3.6 or newer**
- **Works on**: Windows, Mac, Linux, Chromebooks
- **Libraries**: pandas, matplotlib, seaborn, numpy (lightweight!)
- **Data size**: Handles years of Netflix history efficiently

## 🤔 Frequently Asked Questions

**Q: How do I get my Netflix data?**
A: Go to Netflix account settings → Privacy and Data Settings → Download your personal information → Request "Viewing Activity"

**Q: Is my data safe?**
A: Absolutely! Everything runs locally on your computer. No data is uploaded anywhere.

**Q: What if I don't have much Netflix history?**
A: The tool works with any amount of data! Even a few months of viewing can show interesting patterns.

**Q: Can I analyze other streaming services?**
A: Currently designed for Netflix data format, but the code can be adapted for other platforms.

## 🔮 Future Ideas

Planning to add:
- **Multi-platform support**: Disney+, Prime Video, Hulu data analysis
- **Advanced insights**: Seasonal preferences, mood-based watching patterns  
- **Comparison features**: Compare with friends' viewing habits (anonymized)
- **Recommendation engine**: Suggest content based on your patterns
- **Web interface**: Browser-based dashboard version

## 🎯 Sample Analysis Session

```bash
$ python main.py

Choose option: 1
✓ Raw data loaded: 2,348 entries
✓ Data cleaned: 2,190 entries after filtering
✓ Date range: 2018-07-01 to 2025-08-15

Choose option: 2
👀 QUICK INSIGHTS:
• You've watched 1,142 hours of Netflix (that's 47 full days!)
• Your top show is "The Office" with 89 episodes watched
• You watch most on Saturdays (average 3.2 hours)
• Your longest binge was 7 consecutive days in November 2020
• You prefer comedies (34% of your viewing time)

Choose option: 3
📊 Creating visualizations...
✓ Charts saved to exports/ folder

Choose option: 4
✓ Complete report exported!
Files saved:
- exports/netflix_report_20250822_143022/
- exports/analysis_data_20250822_143022.csv
```

## ⚠️ Important Notes

- Netflix data format may vary by region - the tool handles most variations
- Very recent viewing activity might take 24-48 hours to appear in downloads
- The tool respects your privacy - no data collection or external connections
- Results are for entertainment and insight purposes

## 🎭 Fun Ways to Use Your Results

- **Share insights** (not raw data) with friends and compare viewing habits
- **Create New Year resolutions** about screen time based on your patterns  
- **Discover forgotten gems** you watched years ago
- **Plan viewing schedules** based on your peak watching times
- **Understand seasonal patterns** in your entertainment choices

## 📝 Final Thoughts

We all know we spend a lot of time on Netflix, but seeing the actual numbers and patterns can be both fascinating and eye-opening! Streamlytics turns your viewing history into a story - the story of your entertainment journey over the years.

Whether you're proud of your binge-watching achievements or shocked by the total hours, remember that entertainment is important for mental health and relaxation. This tool is just a fun way to understand your digital habits better.

So go ahead, dive into your Netflix data, and prepare to be amazed (or maybe slightly concerned) by what you discover! 

Happy streaming and analyzing! 📺📊

---

> **Privacy Note**: This tool processes your personal Netflix data locally on your device. No information is sent to external servers or stored in the cloud.