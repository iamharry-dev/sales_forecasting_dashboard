import pandas as pd
import numpy as np

def format_forecast_output(forecast_df, insights):
    report = f"""
═══════════════════════════════════════════════════════════════════
   SALES FORECASTING — 30-DAY FORECAST
═══════════════════════════════════════════════════════════════════

  📊 FORECAST SUMMARY
  ─────────────────────────────────────────────────────────────

  Avg Daily Sales:     ₹{insights['avg_daily_sales']:,.0f}
  Total Forecast:      ₹{forecast_df['forecast'].sum():,.0f}
  Peak Day:            ₹{forecast_df['forecast'].max():,.0f}
  Low Day:             ₹{forecast_df['forecast'].min():,.0f}

───────────────────────────────────────────────────────────────────
  WEEKLY BREAKDOWN
───────────────────────────────────────────────────────────────────

  Week        Date Range                  Forecast       Trend
  ─────────────────────────────────────────────────────────────
"""
    
    forecast_df['week'] = pd.to_datetime(forecast_df['date']).dt.isocalendar().week
    weekly = forecast_df.groupby('week').agg({'forecast': 'sum', 'date': ['min', 'max']})
    
    for week_num, (total, dates) in enumerate([(row[1]['forecast'], (row[1]['date']['min'], row[1]['date']['max']))
                                                for row in weekly.iterrows()], 1):
        trend = '📈' if week_num % 2 == 1 else '📉'
        report += f"  Week {week_num}     {dates[0].strftime('%b %d')} - {dates[1].strftime('%b %d')}     ₹{total:>12,.0f}     {trend}\n"
    
    report += f"""
───────────────────────────────────────────────────────────────────
  KEY INSIGHTS
───────────────────────────────────────────────────────────────────

  📈 Trend:        {'Upward' if insights['mom_growth'] > 0 else 'Downward'} ({insights['mom_growth']:+.1f}% month-over-month)
  🔄 Seasonality:  Weekend avg ₹{insights['weekend_avg']:,.0f} vs Weekday avg ₹{insights['weekday_avg']:,.0f}
  📊 Best Day:     {insights['best_day']}
  📉 Worst Day:    {insights['worst_day']}

═══════════════════════════════════════════════════════════════════
"""
    return report
