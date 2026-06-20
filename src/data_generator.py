import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_sales_data(days=365):
    np.random.seed(42)
    
    dates = [datetime(2025, 6, 21) + timedelta(days=i) for i in range(days)]
    
    base_sales = 200000
    trend = np.linspace(0, 50000, days)
    weekly_seasonality = 15000 * np.sin(2 * np.pi * np.arange(days) / 7)
    monthly_seasonality = 25000 * np.sin(2 * np.pi * np.arange(days) / 30)
    noise = np.random.normal(0, 10000, days)
    
    sales = base_sales + trend + weekly_seasonality + monthly_seasonality + noise
    sales = np.maximum(sales, 50000)
    
    data = {
        'date': dates,
        'sales': sales.astype(int),
        'orders': np.random.randint(50, 200, days),
        'avg_order_value': (sales / np.random.randint(50, 200, days)).astype(int)
    }
    
    df = pd.DataFrame(data)
    
    df['day_of_week'] = df['date'].dt.day_name()
    df['month'] = df['date'].dt.month_name()
    df['week'] = df['date'].dt.isocalendar().week.astype(int)
    df['is_weekend'] = df['date'].dt.dayofweek >= 5
    
    return df

def generate_forecast_data(historical_df, forecast_days=30):
    np.random.seed(42)
    
    last_date = historical_df['date'].max()
    forecast_dates = [last_date + timedelta(days=i+1) for i in range(forecast_days)]
    
    base_sales = historical_df['sales'].tail(30).mean()
    trend = np.linspace(0, 10000, forecast_days)
    weekly = 12000 * np.sin(2 * np.pi * np.arange(forecast_days) / 7)
    noise = np.random.normal(0, 8000, forecast_days)
    
    forecast_sales = base_sales + trend + weekly + noise
    forecast_sales = np.maximum(forecast_sales, 50000)
    
    lower_bound = forecast_sales * 0.85
    upper_bound = forecast_sales * 1.15
    
    forecast_df = pd.DataFrame({
        'date': forecast_dates,
        'forecast': forecast_sales.astype(int),
        'lower_bound': lower_bound.astype(int),
        'upper_bound': upper_bound.astype(int)
    })
    
    return forecast_df
