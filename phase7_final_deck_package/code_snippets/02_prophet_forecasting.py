# L'Oréal Trend Analysis - Advanced Prophet Forecasting
# Key: AI-powered trend lifecycle prediction with business intelligence

import pandas as pd
import numpy as np
from prophet import Prophet
from prophet.diagnostics import cross_validation, performance_metrics
from sklearn.metrics import mean_absolute_error, mean_squared_error

class AdvancedTrendForecaster:
    """Advanced trend forecasting using Prophet with comprehensive validation"""
    
    def __init__(self, data_path="data/raw/main_dataset.csv"):
        self.data_path = data_path
        self.results = []
        
    def forecast_keyword_trend(self, keyword, df):
        """Forecast trend for a specific keyword with business classification"""
        
        # Prepare time series data for Prophet
        keyword_data = df[df['combined_hashtags'].str.contains(keyword, case=False, na=False)]
        
        if len(keyword_data) < 10:  # Minimum data requirement
            return None
            
        # Aggregate by date
        daily_data = keyword_data.groupby('date').agg({
            'views': 'sum',
            'likes': 'sum',
            'video_id': 'count'
        }).reset_index()
        
        # Prepare Prophet format (ds, y)
        prophet_df = pd.DataFrame({
            'ds': pd.to_datetime(daily_data['date']),
            'y': daily_data['views']  # Using views as target metric
        })
        
        # Initialize and fit Prophet model
        model = Prophet(
            changepoint_prior_scale=0.05,  # Detect trend changes
            seasonality_prior_scale=10.0,  # Enhanced seasonality
            yearly_seasonality=True,
            weekly_seasonality=True,
            daily_seasonality=False
        )
        
        model.fit(prophet_df)
        
        # Create future dataframe (30 days forecast)
        future = model.make_future_dataframe(periods=30)
        forecast = model.predict(future)
        
        # Calculate accuracy metrics using cross-validation
        cv_results = cross_validation(model, initial='30 days', period='7 days', horizon='7 days')
        performance = performance_metrics(cv_results)
        
        # Business intelligence: Classify trend stage
        recent_trend = forecast['trend'].tail(7).mean()
        previous_trend = forecast['trend'].tail(14).head(7).mean()
        growth_rate = ((recent_trend - previous_trend) / previous_trend) * 100
        
        # AI-powered trend classification
        if growth_rate > 15:
            stage = "emerging"
            recommendation = "🚀 Hop on now! High growth potential"
        elif -10 <= growth_rate <= 15:
            stage = "peak"
            recommendation = "🎯 Optimal timing! Stable performance"
        else:
            stage = "declining"
            recommendation = "📉 Too late! Consider exit strategy"
        
        return {
            'keyword': keyword,
            'trend_stage': stage,
            'growth_rate': growth_rate,
            'business_recommendation': recommendation,
            'accuracy_metrics': {
                'mape': performance['mape'].mean(),
                'rmse': performance['rmse'].mean()
            },
            'forecast_data': forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].to_dict('records'),
            'confidence': min(100, max(0, 100 - performance['mape'].mean()))
        }
    
    def analyze_beauty_trends(self):
        """Analyze comprehensive beauty trend keywords"""
        
        # Load and prepare data
        df = pd.read_csv(self.data_path)
        df['date'] = pd.to_datetime(df['upload_date'])
        
        # Beauty-specific trending keywords
        beauty_keywords = [
            'skincare', 'makeup', 'beauty', 'cosmetics', 'foundation',
            'lipstick', 'eyeshadow', 'mascara', 'concealer', 'blush',
            'contour', 'highlight', 'eyebrow', 'eyeliner', 'primer',
            'serum', 'moisturizer', 'cleanser', 'toner', 'sunscreen',
            'anti-aging', 'acne', 'sensitive skin', 'dry skin', 'oily skin',
            'natural', 'organic', 'cruelty-free', 'vegan', 'clean beauty',
            'k-beauty', 'glass skin', 'dewy', 'matte', 'glowing',
            'bridal', 'party', 'everyday', 'no-makeup', 'bold'
        ]
        
        # Forecast each keyword
        results = []
        for keyword in beauty_keywords:
            result = self.forecast_keyword_trend(keyword, df)
            if result:
                results.append(result)
        
        # Sort by growth rate (emerging trends first)
        results.sort(key=lambda x: x['growth_rate'], reverse=True)
        
        return {
            'forecasting_results': results,
            'total_keywords_analyzed': len(beauty_keywords),
            'successful_forecasts': len(results),
            'emerging_trends': len([r for r in results if r['trend_stage'] == 'emerging']),
            'analysis_timestamp': datetime.now().isoformat()
        }

# Usage example:
# forecaster = AdvancedTrendForecaster()
# results = forecaster.analyze_beauty_trends()
