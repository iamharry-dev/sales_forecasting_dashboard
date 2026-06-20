import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.data_generator import generate_sales_data, generate_forecast_data
from src.forecaster import SalesForecaster
from src.utils import format_forecast_output

st.set_page_config(page_title="Sales Forecasting Dashboard", layout="wide")

st.title("📈 Sales Forecasting Dashboard")
st.markdown("*Predict future sales — make data-driven decisions*")

@st.cache_data
def load_data():
    return generate_sales_data(365)

@st.cache_resource
def train_forecaster():
    df = load_data()
    forecaster = SalesForecaster()
    forecaster.train_prophet_style(df)
    forecaster.train_arima(df)
    metrics = forecaster.evaluate(df)
    return forecaster, metrics

df = load_data()
forecaster, metrics = train_forecaster()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Avg Daily Sales", f"₹{df['sales'].mean():,.0f}")
col2.metric("Total Sales (Year)", f"₹{df['sales'].sum():,.0f}")
col3.metric("Growth Rate", f"{((df.tail(30)['sales'].mean() - df.head(30)['sales'].mean()) / df.head(30)['sales'].mean()) * 100:+.1f}%")
col4.metric("Best Day", f"₹{df['sales'].max():,.0f}")

st.divider()

st.subheader("📊 Historical Sales Trend")
fig = px.line(df, x='date', y='sales', title='Daily Sales Over Time')
fig.add_hline(y=df['sales'].mean(), line_dash="dash", line_color="red", annotation_text="Average")
st.plotly_chart(fig, use_container_width=True)

col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📅 Sales by Day of Week")
    daily_avg = df.groupby('day_of_week')['sales'].mean().reindex(
        ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    )
    fig = px.bar(x=daily_avg.index, y=daily_avg.values, color=daily_avg.values,
                 color_continuous_scale='Blues')
    st.plotly_chart(fig, use_container_width=True)

with col_right:
    st.subheader("📈 Monthly Trend")
    monthly = df.groupby('month')['sales'].sum()
    fig = px.line(x=monthly.index, y=monthly.values, markers=True)
    st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("🔮 Sales Forecast")

forecast_days = st.slider("Forecast Days", 7, 90, 30)
forecasts = forecaster.forecast(forecast_days)
insights = forecaster.get_insights(df)

hw_forecast = forecasts.get('holtwinters', pd.Series())
forecast_df = pd.DataFrame({
    'date': pd.date_range(start=df['date'].max() + pd.Timedelta(days=1), periods=forecast_days),
    'forecast': hw_forecast.values if len(hw_forecast) > 0 else [insights['avg_daily_sales']] * forecast_days
})

fig = go.Figure()
fig.add_trace(go.Scatter(x=df['date'].tail(60), y=df['sales'].tail(60),
                         name='Historical', mode='lines'))
fig.add_trace(go.Scatter(x=forecast_df['date'], y=forecast_df['forecast'],
                         name='Forecast', mode='lines', line=dict(dash='dash')))
fig.update_layout(title='30-Day Sales Forecast', height=400)
st.plotly_chart(fig, use_container_width=True)

report = format_forecast_output(forecast_df, insights)
st.code(report, language=None)

st.divider()

st.subheader("📊 Model Performance")
metrics_df = pd.DataFrame(metrics).T
st.dataframe(metrics_df.style.format('{:.2f}').background_gradient(cmap='RdYlGn_r'))
