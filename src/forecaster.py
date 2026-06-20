import pandas as pd
import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_absolute_error, mean_squared_error
import warnings
warnings.filterwarnings('ignore')

class SalesForecaster:
    def __init__(self):
        self.models = {}
        self.forecasts = {}
        
    def train_prophet_style(self, df):
        ts = df.set_index('date')['sales']
        
        model = ExponentialSmoothing(
            ts,
            trend='add',
            seasonal='add',
            seasonal_periods=7
        ).fit()
        
        self.models['holtwinters'] = model
        return model
    
    def train_arima(self, df, order=(5, 1, 2)):
        ts = df.set_index('date')['sales']
        
        model = ARIMA(ts, order=order).fit()
        self.models['arima'] = model
        return model
    
    def forecast(self, steps=30):
        forecasts = {}
        
        if 'holtwinters' in self.models:
            hw_forecast = self.models['holtwinters'].forecast(steps)
            forecasts['holtwinters'] = hw_forecast
        
        if 'arima' in self.models:
            arima_forecast = self.models['arima'].forecast(steps)
            forecasts['arima'] = arima_forecast
        
        self.forecasts = forecasts
        return forecasts
    
    def evaluate(self, df, test_size=30):
        ts = df.set_index('date')['sales']
        train = ts[:-test_size]
        test = ts[-test_size:]
        
        metrics = {}
        
        if 'holtwinters' in self.models:
            hw_pred = self.models['holtwinters'].forecast(test_size)
            metrics['holtwinters'] = {
                'mae': mean_absolute_error(test, hw_pred),
                'mape': np.mean(np.abs((test - hw_pred) / test)) * 100,
                'rmse': np.sqrt(mean_squared_error(test, hw_pred))
            }
        
        if 'arima' in self.models:
            arima_pred = self.models['arima'].forecast(test_size)
            metrics['arima'] = {
                'mae': mean_absolute_error(test, arima_pred),
                'mape': np.mean(np.abs((test - arima_pred) / test)) * 100,
                'rmse': np.sqrt(mean_squared_error(test, arima_pred))
            }
        
        return metrics
    
    def get_insights(self, df):
        insights = {
            'avg_daily_sales': df['sales'].mean(),
            'total_sales': df['sales'].sum(),
            'best_day': df.loc[df['sales'].idxmax(), 'date'].strftime('%Y-%m-%d'),
            'worst_day': df.loc[df['sales'].idxmin(), 'date'].strftime('%Y-%m-%d'),
            'weekday_avg': df[df['is_weekend'] == False]['sales'].mean(),
            'weekend_avg': df[df['is_weekend'] == True]['sales'].mean(),
            'mom_growth': ((df.tail(30)['sales'].mean() - df.head(30)['sales'].mean()) / df.head(30)['sales'].mean()) * 100
        }
        return insights
