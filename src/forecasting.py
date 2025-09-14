#!/usr/bin/env python3
"""
L'Oréal Trend Analysis - Phase 5: Trend Lifecycle & Forecasting
Advanced trend prediction and ROI scoring system
"""

import pandas as pd
import numpy as np
import os
import json
from datetime import datetime, timedelta
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import warnings
warnings.filterwarnings('ignore')

# Time series and forecasting libraries
from scipy import stats
from scipy.signal import find_peaks
import matplotlib.pyplot as plt
import seaborn as sns

# Prophet for time series forecasting
try:
    from prophet import Prophet
    PROPHET_AVAILABLE = True
except ImportError:
    try:
        from fbprophet import Prophet
        PROPHET_AVAILABLE = True
    except ImportError:
        PROPHET_AVAILABLE = False

# Alternative forecasting methods
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import mean_absolute_error, mean_squared_error

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class TrendForecaster:
    """
    Advanced trend lifecycle and forecasting system.
    Implements Prophet forecasting, decay detection, and ROI scoring.
    """
    
    def __init__(self, data_path: str = "data/processed/segment_classified_data.csv"):
        """Initialize Trend Forecaster"""
        self.data_path = data_path
        self.df = None
        self.trend_data = {}
        self.forecasts = {}
        self.roi_scores = {}
        
        # Ensure output directories exist
        os.makedirs("data/processed", exist_ok=True)
        os.makedirs("models", exist_ok=True)
        os.makedirs("visualizations", exist_ok=True)
        
        # Initialize forecasting parameters
        self.forecast_horizon = 14  # days
        self.decay_threshold = 0.1  # 10% decline threshold
        
        logger.info("🚀 TrendForecaster initialized for Phase 5: Trend Lifecycle & Forecasting")
        
        if not PROPHET_AVAILABLE:
            logger.warning("⚠️ Prophet not available, using alternative forecasting methods")
    
    def load_data(self) -> pd.DataFrame:
        """Load the segment-classified dataset from Phase 4"""
        logger.info("📊 Loading segment-classified dataset...")
        
        try:
            self.df = pd.read_csv(self.data_path)
            
            # Convert timestamp column
            if 'publishedAt' in self.df.columns:
                self.df['publishedAt'] = pd.to_datetime(self.df['publishedAt'])
                self.df['date'] = self.df['publishedAt'].dt.date
            
            logger.info(f"✅ Dataset loaded: {self.df.shape[0]:,} rows × {self.df.shape[1]} columns")
            return self.df
            
        except Exception as e:
            logger.error(f"❌ Error loading dataset: {str(e)}")
            raise
    
    def prepare_trend_data(self) -> Dict:
        """Prepare time series data for trending hashtags and topics"""
        logger.info("📈 Preparing trend time series data...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_data() first.")
        
        trend_data = {}
        
        # 1. Hashtag trends
        logger.info("   🏷️ Processing hashtag trends...")
        hashtag_trends = self._extract_hashtag_trends()
        trend_data['hashtags'] = hashtag_trends
        
        # 2. Topic trends
        logger.info("   🔍 Processing topic trends...")
        topic_trends = self._extract_topic_trends()
        trend_data['topics'] = topic_trends
        
        # 3. Category trends
        logger.info("   📂 Processing category trends...")
        category_trends = self._extract_category_trends()
        trend_data['categories'] = category_trends
        
        # 4. Demographic trends
        logger.info("   👥 Processing demographic trends...")
        demographic_trends = self._extract_demographic_trends()
        trend_data['demographics'] = demographic_trends
        
        self.trend_data = trend_data
        
        logger.info(f"✅ Trend data preparation completed:")
        logger.info(f"   📊 Hashtag trends: {len(hashtag_trends)}")
        logger.info(f"   🔍 Topic trends: {len(topic_trends)}")
        logger.info(f"   📂 Category trends: {len(category_trends)}")
        logger.info(f"   👥 Demographic trends: {len(demographic_trends)}")
        
        return trend_data
    
    def _extract_hashtag_trends(self) -> Dict:
        """Extract daily hashtag mention trends"""
        hashtag_trends = {}
        
        if 'combined_hashtags' not in self.df.columns:
            return hashtag_trends
        
        # Get hashtag daily counts
        hashtag_daily = {}
        
        for idx, row in self.df.iterrows():
            date = row['date']
            hashtags = str(row.get('combined_hashtags', ''))
            engagement = row.get('engagement_rate', 0)
            views = row.get('viewCount', 0)
            
            if hashtags and hashtags != 'nan':
                for hashtag in hashtags.split('|'):
                    hashtag = hashtag.strip()
                    if hashtag:
                        if hashtag not in hashtag_daily:
                            hashtag_daily[hashtag] = {}
                        
                        if date not in hashtag_daily[hashtag]:
                            hashtag_daily[hashtag][date] = {
                                'mentions': 0,
                                'total_engagement': 0,
                                'total_views': 0
                            }
                        
                        hashtag_daily[hashtag][date]['mentions'] += 1
                        hashtag_daily[hashtag][date]['total_engagement'] += engagement
                        hashtag_daily[hashtag][date]['total_views'] += views
        
        # Convert to time series format for top hashtags
        hashtag_counts = {tag: sum(data[date]['mentions'] for date in data) 
                         for tag, data in hashtag_daily.items()}
        
        top_hashtags = sorted(hashtag_counts.items(), key=lambda x: x[1], reverse=True)[:20]
        
        for hashtag, _ in top_hashtags:
            daily_data = hashtag_daily[hashtag]
            
            # Create time series
            dates = sorted(daily_data.keys())
            if len(dates) >= 7:  # Minimum data points for forecasting
                ts_data = []
                for date in dates:
                    ts_data.append({
                        'ds': pd.to_datetime(date),
                        'y': daily_data[date]['mentions'],
                        'engagement': daily_data[date]['total_engagement'],
                        'views': daily_data[date]['total_views']
                    })
                
                hashtag_trends[hashtag] = pd.DataFrame(ts_data)
        
        return hashtag_trends
    
    def _extract_topic_trends(self) -> Dict:
        """Extract daily topic mention trends"""
        topic_trends = {}
        
        if 'topic_id' not in self.df.columns:
            return topic_trends
        
        # Group by topic and date
        topic_daily = self.df.groupby(['topic_id', 'date']).agg({
            'videoId': 'count',
            'engagement_rate': 'mean',
            'viewCount': 'sum'
        }).reset_index()
        
        for topic_id in self.df['topic_id'].unique():
            if topic_id == -1:  # Skip outlier topic
                continue
            
            topic_data = topic_daily[topic_daily['topic_id'] == topic_id].copy()
            topic_data = topic_data.sort_values('date')
            
            if len(topic_data) >= 7:  # Minimum data points
                topic_data['ds'] = pd.to_datetime(topic_data['date'])
                topic_data['y'] = topic_data['videoId']
                
                topic_trends[f'topic_{topic_id}'] = topic_data[['ds', 'y', 'engagement_rate', 'viewCount']]
        
        return topic_trends
    
    def _extract_category_trends(self) -> Dict:
        """Extract daily category trends"""
        category_trends = {}
        
        if 'primary_category' not in self.df.columns:
            return category_trends
        
        # Group by category and date
        category_daily = self.df.groupby(['primary_category', 'date']).agg({
            'videoId': 'count',
            'engagement_rate': 'mean',
            'viewCount': 'sum'
        }).reset_index()
        
        for category in self.df['primary_category'].unique():
            category_data = category_daily[category_daily['primary_category'] == category].copy()
            category_data = category_data.sort_values('date')
            
            if len(category_data) >= 7:  # Minimum data points
                category_data['ds'] = pd.to_datetime(category_data['date'])
                category_data['y'] = category_data['videoId']
                
                category_trends[category] = category_data[['ds', 'y', 'engagement_rate', 'viewCount']]
        
        return category_trends
    
    def _extract_demographic_trends(self) -> Dict:
        """Extract daily demographic trends"""
        demographic_trends = {}
        
        if 'predicted_demographic' not in self.df.columns:
            return demographic_trends
        
        # Group by demographic and date
        demo_daily = self.df.groupby(['predicted_demographic', 'date']).agg({
            'videoId': 'count',
            'engagement_rate': 'mean',
            'viewCount': 'sum'
        }).reset_index()
        
        for demographic in self.df['predicted_demographic'].unique():
            if demographic == 'Unknown':
                continue
            
            demo_data = demo_daily[demo_daily['predicted_demographic'] == demographic].copy()
            demo_data = demo_data.sort_values('date')
            
            if len(demo_data) >= 7:  # Minimum data points
                demo_data['ds'] = pd.to_datetime(demo_data['date'])
                demo_data['y'] = demo_data['videoId']
                
                demographic_trends[demographic] = demo_data[['ds', 'y', 'engagement_rate', 'viewCount']]
        
        return demographic_trends
    
    def generate_forecasts(self, horizon_days: int = 14) -> Dict:
        """
        Story 5.1: Prophet Forecasting Engine
        Generate trend forecasts for the next H days
        """
        logger.info(f"🔮 Generating forecasts for {horizon_days} days ahead...")
        
        if not self.trend_data:
            raise ValueError("Trend data not prepared. Call prepare_trend_data() first.")
        
        self.forecast_horizon = horizon_days
        forecasts = {}
        
        # Forecast each trend type
        for trend_type, trends in self.trend_data.items():
            logger.info(f"   📊 Forecasting {trend_type}...")
            
            type_forecasts = {}
            
            for trend_name, trend_df in trends.items():
                if len(trend_df) >= 7:  # Minimum data for forecasting
                    try:
                        forecast = self._forecast_trend(trend_df, horizon_days, trend_name)
                        if forecast is not None:
                            type_forecasts[trend_name] = forecast
                    except Exception as e:
                        logger.warning(f"   ⚠️ Forecasting failed for {trend_name}: {str(e)}")
            
            forecasts[trend_type] = type_forecasts
        
        self.forecasts = forecasts
        
        total_forecasts = sum(len(type_forecasts) for type_forecasts in forecasts.values())
        logger.info(f"✅ Forecasting completed: {total_forecasts} trends forecasted")
        
        return forecasts
    
    def _forecast_trend(self, trend_df: pd.DataFrame, horizon_days: int, trend_name: str) -> Optional[Dict]:
        """Forecast individual trend using Prophet or alternative methods"""
        
        if PROPHET_AVAILABLE:
            return self._prophet_forecast(trend_df, horizon_days, trend_name)
        else:
            return self._alternative_forecast(trend_df, horizon_days, trend_name)
    
    def _prophet_forecast(self, trend_df: pd.DataFrame, horizon_days: int, trend_name: str) -> Optional[Dict]:
        """Use Prophet for forecasting"""
        try:
            # Prepare data for Prophet
            prophet_df = trend_df[['ds', 'y']].copy()
            
            # Initialize Prophet model
            model = Prophet(
                daily_seasonality=True,
                weekly_seasonality=True,
                yearly_seasonality=False,
                interval_width=0.8
            )
            
            # Fit model
            model.fit(prophet_df)
            
            # Create future dataframe
            future = model.make_future_dataframe(periods=horizon_days)
            
            # Generate forecast
            forecast = model.predict(future)
            
            # Extract forecast metrics
            forecast_period = forecast.tail(horizon_days)
            
            # Calculate forecast accuracy on historical data
            historical_forecast = forecast.head(len(prophet_df))
            mae = mean_absolute_error(prophet_df['y'], historical_forecast['yhat'])
            mse = mean_squared_error(prophet_df['y'], historical_forecast['yhat'])
            
            return {
                'model_type': 'Prophet',
                'forecast_values': forecast_period['yhat'].tolist(),
                'forecast_dates': forecast_period['ds'].dt.strftime('%Y-%m-%d').tolist(),
                'lower_bound': forecast_period['yhat_lower'].tolist(),
                'upper_bound': forecast_period['yhat_upper'].tolist(),
                'trend_component': forecast_period['trend'].tolist(),
                'accuracy_metrics': {
                    'mae': float(mae),
                    'mse': float(mse),
                    'rmse': float(np.sqrt(mse))
                },
                'predicted_total': float(forecast_period['yhat'].sum()),
                'confidence_interval': 0.8
            }
            
        except Exception as e:
            logger.warning(f"   ⚠️ Prophet forecasting failed for {trend_name}: {str(e)}")
            return None
    
    def _alternative_forecast(self, trend_df: pd.DataFrame, horizon_days: int, trend_name: str) -> Optional[Dict]:
        """Alternative forecasting using polynomial regression"""
        try:
            # Prepare data
            X = np.arange(len(trend_df)).reshape(-1, 1)
            y = trend_df['y'].values
            
            # Use polynomial features
            poly_features = PolynomialFeatures(degree=2)
            X_poly = poly_features.fit_transform(X)
            
            # Fit model
            model = LinearRegression()
            model.fit(X_poly, y)
            
            # Generate future predictions
            future_X = np.arange(len(trend_df), len(trend_df) + horizon_days).reshape(-1, 1)
            future_X_poly = poly_features.transform(future_X)
            
            predictions = model.predict(future_X_poly)
            
            # Ensure non-negative predictions
            predictions = np.maximum(predictions, 0)
            
            # Calculate accuracy on historical data
            historical_pred = model.predict(X_poly)
            mae = mean_absolute_error(y, historical_pred)
            mse = mean_squared_error(y, historical_pred)
            
            # Generate forecast dates
            last_date = trend_df['ds'].max()
            forecast_dates = [(last_date + timedelta(days=i+1)).strftime('%Y-%m-%d') 
                            for i in range(horizon_days)]
            
            # Simple confidence intervals (±20% of prediction)
            lower_bound = predictions * 0.8
            upper_bound = predictions * 1.2
            
            return {
                'model_type': 'Polynomial',
                'forecast_values': predictions.tolist(),
                'forecast_dates': forecast_dates,
                'lower_bound': lower_bound.tolist(),
                'upper_bound': upper_bound.tolist(),
                'trend_component': predictions.tolist(),  # Same as forecast for polynomial
                'accuracy_metrics': {
                    'mae': float(mae),
                    'mse': float(mse),
                    'rmse': float(np.sqrt(mse))
                },
                'predicted_total': float(predictions.sum()),
                'confidence_interval': 0.6  # Lower confidence for alternative method
            }
            
        except Exception as e:
            logger.warning(f"   ⚠️ Alternative forecasting failed for {trend_name}: {str(e)}")
            return None
    
    def detect_trend_decay(self) -> Dict:
        """
        Story 5.2: Decay Detection System
        Detect declining trends and calculate decay probabilities
        """
        logger.info("📉 Detecting trend decay patterns...")
        
        if not self.trend_data:
            raise ValueError("Trend data not prepared. Call prepare_trend_data() first.")
        
        decay_analysis = {}
        
        for trend_type, trends in self.trend_data.items():
            logger.info(f"   📊 Analyzing {trend_type} decay...")
            
            type_decay = {}
            
            for trend_name, trend_df in trends.items():
                if len(trend_df) >= 7:
                    decay_metrics = self._analyze_trend_decay(trend_df, trend_name)
                    if decay_metrics:
                        type_decay[trend_name] = decay_metrics
            
            decay_analysis[trend_type] = type_decay
        
        logger.info("✅ Trend decay detection completed")
        
        return decay_analysis
    
    def _analyze_trend_decay(self, trend_df: pd.DataFrame, trend_name: str) -> Optional[Dict]:
        """Analyze individual trend for decay patterns"""
        try:
            values = trend_df['y'].values
            
            if len(values) < 7:
                return None
            
            # 1. Calculate derivatives (slope analysis)
            derivatives = np.diff(values)
            recent_derivatives = derivatives[-7:]  # Last week
            
            # 2. Detect negative growth inflection points
            negative_points = np.where(derivatives < 0)[0]
            recent_negative = len([d for d in recent_derivatives if d < 0])
            
            # 3. Calculate decay probability
            decay_probability = self._calculate_decay_probability(values, derivatives)
            
            # 4. Check "too late" threshold (10% decline from peak)
            peak_value = np.max(values)
            current_value = values[-1]
            decline_from_peak = (peak_value - current_value) / peak_value if peak_value > 0 else 0
            
            too_late = decline_from_peak > self.decay_threshold
            
            # 5. Trend phase identification
            trend_phase = self._identify_trend_phase(values, derivatives)
            
            # 6. Calculate momentum
            recent_momentum = np.mean(recent_derivatives) if len(recent_derivatives) > 0 else 0
            
            return {
                'decay_probability': float(decay_probability),
                'recent_negative_days': int(recent_negative),
                'decline_from_peak': float(decline_from_peak),
                'too_late_threshold': too_late,
                'trend_phase': trend_phase,
                'recent_momentum': float(recent_momentum),
                'peak_value': float(peak_value),
                'current_value': float(current_value),
                'negative_inflection_points': len(negative_points),
                'warning_level': self._get_warning_level(decay_probability, too_late, recent_negative)
            }
            
        except Exception as e:
            logger.warning(f"   ⚠️ Decay analysis failed for {trend_name}: {str(e)}")
            return None
    
    def _calculate_decay_probability(self, values: np.ndarray, derivatives: np.ndarray) -> float:
        """Calculate probability that trend is in decay phase"""
        
        # Factors contributing to decay probability
        factors = []
        
        # 1. Recent trend direction
        recent_trend = np.mean(derivatives[-5:]) if len(derivatives) >= 5 else 0
        if recent_trend < 0:
            factors.append(0.3)  # Strong negative signal
        elif recent_trend < np.mean(derivatives) * 0.5:
            factors.append(0.15)  # Weakening trend
        
        # 2. Volatility increase (sign of instability)
        recent_volatility = np.std(derivatives[-7:]) if len(derivatives) >= 7 else 0
        overall_volatility = np.std(derivatives)
        if recent_volatility > overall_volatility * 1.5:
            factors.append(0.2)
        
        # 3. Distance from peak
        peak_idx = np.argmax(values)
        days_since_peak = len(values) - peak_idx - 1
        if days_since_peak > 7:  # More than a week since peak
            factors.append(0.2)
        elif days_since_peak > 3:
            factors.append(0.1)
        
        # 4. Consecutive declining days
        consecutive_declines = 0
        for i in range(len(derivatives) - 1, -1, -1):
            if derivatives[i] < 0:
                consecutive_declines += 1
            else:
                break
        
        if consecutive_declines >= 3:
            factors.append(0.3)
        elif consecutive_declines >= 2:
            factors.append(0.15)
        
        return min(sum(factors), 1.0)  # Cap at 100%
    
    def _identify_trend_phase(self, values: np.ndarray, derivatives: np.ndarray) -> str:
        """Identify current phase of trend lifecycle"""
        
        if len(values) < 7:
            return 'insufficient_data'
        
        recent_trend = np.mean(derivatives[-5:]) if len(derivatives) >= 5 else 0
        overall_trend = np.mean(derivatives)
        
        peak_idx = np.argmax(values)
        current_idx = len(values) - 1
        
        # Phase classification
        if peak_idx == current_idx or current_idx - peak_idx <= 2:
            if recent_trend > 0:
                return 'growth'
            else:
                return 'peak'
        elif recent_trend > overall_trend * 0.5 and recent_trend > 0:
            return 'growth'
        elif abs(recent_trend) < overall_trend * 0.2:
            return 'plateau'
        elif recent_trend < 0:
            if recent_trend < overall_trend * -0.5:
                return 'decline'
            else:
                return 'maturity'
        else:
            return 'unknown'
    
    def _get_warning_level(self, decay_prob: float, too_late: bool, recent_negative: int) -> str:
        """Determine warning level for trend"""
        
        if too_late or decay_prob > 0.7:
            return 'high'
        elif decay_prob > 0.4 or recent_negative >= 5:
            return 'medium'
        elif decay_prob > 0.2 or recent_negative >= 3:
            return 'low'
        else:
            return 'none'
    
    def calculate_roi_scores(self) -> Dict:
        """
        Story 5.3: ROI Scoring Engine
        Calculate composite ROI scores for trend investment decisions
        """
        logger.info("💰 Calculating ROI scores for trends...")
        
        if not self.trend_data or not self.forecasts:
            raise ValueError("Trend data and forecasts required. Call prepare_trend_data() and generate_forecasts() first.")
        
        roi_scores = {}
        
        # Get decay analysis
        decay_analysis = self.detect_trend_decay()
        
        for trend_type, trends in self.trend_data.items():
            logger.info(f"   💹 Scoring {trend_type} ROI...")
            
            type_scores = {}
            
            for trend_name, trend_df in trends.items():
                if trend_name in self.forecasts.get(trend_type, {}):
                    roi_score = self._calculate_individual_roi(
                        trend_name, 
                        trend_df, 
                        self.forecasts[trend_type][trend_name],
                        decay_analysis.get(trend_type, {}).get(trend_name, {})
                    )
                    
                    if roi_score:
                        type_scores[trend_name] = roi_score
            
            roi_scores[trend_type] = type_scores
        
        self.roi_scores = roi_scores
        
        total_scores = sum(len(type_scores) for type_scores in roi_scores.values())
        logger.info(f"✅ ROI scoring completed: {total_scores} trends scored")
        
        return roi_scores
    
    def _calculate_individual_roi(self, trend_name: str, trend_df: pd.DataFrame, 
                                forecast: Dict, decay_metrics: Dict) -> Optional[Dict]:
        """Calculate ROI score for individual trend"""
        try:
            # Component 1: Current Velocity (momentum) - 30%
            recent_values = trend_df['y'].tail(7).values
            velocity_score = self._calculate_velocity_score(recent_values)
            
            # Component 2: Predicted Reach - 30%
            predicted_reach = forecast.get('predicted_total', 0)
            reach_score = self._calculate_reach_score(predicted_reach, trend_df['y'].sum())
            
            # Component 3: Engagement Quality - 20%
            if 'engagement_rate' in trend_df.columns:
                avg_engagement = trend_df['engagement_rate'].mean()
                engagement_score = min(avg_engagement * 100, 100)  # Scale to 0-100
            else:
                engagement_score = 50  # Default neutral score
            
            # Component 4: Lifecycle Stage - 20%
            lifecycle_score = self._calculate_lifecycle_score(decay_metrics)
            
            # Composite ROI Score
            roi_score = (
                velocity_score * 0.3 +
                reach_score * 0.3 +
                engagement_score * 0.2 +
                lifecycle_score * 0.2
            )
            
            # Risk assessment
            risk_level = self._assess_risk_level(decay_metrics, forecast)
            
            # Investment recommendation
            recommendation = self._generate_investment_recommendation(roi_score, risk_level)
            
            return {
                'roi_score': float(roi_score),
                'velocity_score': float(velocity_score),
                'reach_score': float(reach_score),
                'engagement_score': float(engagement_score),
                'lifecycle_score': float(lifecycle_score),
                'risk_level': risk_level,
                'recommendation': recommendation,
                'predicted_reach': float(predicted_reach),
                'current_momentum': float(np.mean(np.diff(recent_values)) if len(recent_values) > 1 else 0),
                'forecast_confidence': forecast.get('confidence_interval', 0.5)
            }
            
        except Exception as e:
            logger.warning(f"   ⚠️ ROI calculation failed for {trend_name}: {str(e)}")
            return None
    
    def _calculate_velocity_score(self, recent_values: np.ndarray) -> float:
        """Calculate velocity score based on recent momentum"""
        if len(recent_values) < 2:
            return 0
        
        # Calculate recent growth rate
        growth_rates = np.diff(recent_values) / (recent_values[:-1] + 1)
        avg_growth_rate = np.mean(growth_rates)
        
        # Normalize to 0-100 scale
        # Positive growth gets higher scores
        if avg_growth_rate > 0:
            velocity_score = min(avg_growth_rate * 1000, 100)  # Scale up small percentages
        else:
            velocity_score = max(50 + avg_growth_rate * 500, 0)  # Penalize negative growth
        
        return velocity_score
    
    def _calculate_reach_score(self, predicted_reach: float, historical_total: float) -> float:
        """Calculate reach score based on predicted vs historical performance"""
        if historical_total == 0:
            return 0
        
        # Compare predicted reach to historical performance
        reach_ratio = predicted_reach / (historical_total / len(self.trend_data))
        
        # Normalize to 0-100 scale
        reach_score = min(reach_ratio * 50, 100)  # Scale factor
        
        return reach_score
    
    def _calculate_lifecycle_score(self, decay_metrics: Dict) -> float:
        """Calculate lifecycle score based on trend phase and decay probability"""
        if not decay_metrics:
            return 50  # Neutral score
        
        trend_phase = decay_metrics.get('trend_phase', 'unknown')
        decay_probability = decay_metrics.get('decay_probability', 0.5)
        
        # Phase-based scoring
        phase_scores = {
            'growth': 90,
            'peak': 70,
            'plateau': 50,
            'maturity': 30,
            'decline': 10,
            'unknown': 40
        }
        
        base_score = phase_scores.get(trend_phase, 40)
        
        # Adjust for decay probability
        decay_penalty = decay_probability * 40  # Up to 40 point penalty
        
        lifecycle_score = max(base_score - decay_penalty, 0)
        
        return lifecycle_score
    
    def _assess_risk_level(self, decay_metrics: Dict, forecast: Dict) -> str:
        """Assess investment risk level"""
        
        risk_factors = 0
        
        # Decay-based risk factors
        if decay_metrics:
            if decay_metrics.get('decay_probability', 0) > 0.6:
                risk_factors += 2
            elif decay_metrics.get('decay_probability', 0) > 0.3:
                risk_factors += 1
            
            if decay_metrics.get('too_late_threshold', False):
                risk_factors += 2
            
            if decay_metrics.get('warning_level') == 'high':
                risk_factors += 2
            elif decay_metrics.get('warning_level') == 'medium':
                risk_factors += 1
        
        # Forecast-based risk factors
        confidence = forecast.get('confidence_interval', 0.5)
        if confidence < 0.6:
            risk_factors += 1
        
        # Risk level determination
        if risk_factors >= 4:
            return 'high'
        elif risk_factors >= 2:
            return 'medium'
        else:
            return 'low'
    
    def _generate_investment_recommendation(self, roi_score: float, risk_level: str) -> str:
        """Generate investment recommendation based on ROI and risk"""
        
        if roi_score >= 80 and risk_level == 'low':
            return 'strong_buy'
        elif roi_score >= 70 and risk_level in ['low', 'medium']:
            return 'buy'
        elif roi_score >= 50 and risk_level == 'low':
            return 'hold'
        elif roi_score >= 40 and risk_level in ['low', 'medium']:
            return 'watch'
        else:
            return 'avoid'
    
    def create_forecast_visualizations(self) -> Dict:
        """Create forecast visualization charts"""
        logger.info("📊 Creating forecast visualizations...")
        
        viz_paths = {}
        
        try:
            # Create visualizations for top trends
            for trend_type, forecasts in self.forecasts.items():
                if not forecasts:
                    continue
                
                # Sort by ROI score if available
                if trend_type in self.roi_scores:
                    sorted_trends = sorted(
                        forecasts.items(),
                        key=lambda x: self.roi_scores[trend_type].get(x[0], {}).get('roi_score', 0),
                        reverse=True
                    )[:5]  # Top 5 trends
                else:
                    sorted_trends = list(forecasts.items())[:5]
                
                if sorted_trends:
                    viz_path = self._create_trend_forecast_chart(trend_type, sorted_trends)
                    if viz_path:
                        viz_paths[trend_type] = viz_path
            
            logger.info("✅ Forecast visualizations created")
            
        except Exception as e:
            logger.warning(f"⚠️ Visualization creation failed: {str(e)}")
        
        return viz_paths
    
    def _create_trend_forecast_chart(self, trend_type: str, trends: List[Tuple]) -> Optional[str]:
        """Create forecast chart for trend type"""
        try:
            fig, axes = plt.subplots(len(trends), 1, figsize=(12, 4 * len(trends)))
            if len(trends) == 1:
                axes = [axes]
            
            for i, (trend_name, forecast) in enumerate(trends):
                ax = axes[i]
                
                # Get historical data
                historical_data = self.trend_data[trend_type][trend_name]
                
                # Plot historical data
                ax.plot(historical_data['ds'], historical_data['y'], 
                       label='Historical', color='blue', linewidth=2)
                
                # Plot forecast
                forecast_dates = pd.to_datetime(forecast['forecast_dates'])
                ax.plot(forecast_dates, forecast['forecast_values'], 
                       label='Forecast', color='red', linewidth=2, linestyle='--')
                
                # Plot confidence intervals
                ax.fill_between(forecast_dates, 
                              forecast['lower_bound'], 
                              forecast['upper_bound'],
                              alpha=0.3, color='red', label='Confidence Interval')
                
                # Add ROI score if available
                roi_info = ""
                if trend_type in self.roi_scores and trend_name in self.roi_scores[trend_type]:
                    roi_score = self.roi_scores[trend_type][trend_name]['roi_score']
                    recommendation = self.roi_scores[trend_type][trend_name]['recommendation']
                    roi_info = f" (ROI: {roi_score:.1f}, {recommendation})"
                
                ax.set_title(f'{trend_name}{roi_info}')
                ax.set_xlabel('Date')
                ax.set_ylabel('Mentions/Posts')
                ax.legend()
                ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            
            viz_path = f'visualizations/{trend_type}_forecasts.png'
            plt.savefig(viz_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return viz_path
            
        except Exception as e:
            logger.warning(f"   ⚠️ Chart creation failed for {trend_type}: {str(e)}")
            return None
    
    def run_full_forecasting_analysis(self) -> Dict:
        """
        Execute complete Phase 5 trend forecasting analysis
        """
        logger.info("🚀 Starting complete Phase 5 trend forecasting analysis...")
        
        try:
            # Load data and prepare trends
            self.load_data()
            trend_data = self.prepare_trend_data()
            
            # Generate forecasts
            forecasts = self.generate_forecasts(self.forecast_horizon)
            
            # Detect decay patterns
            decay_analysis = self.detect_trend_decay()
            
            # Calculate ROI scores
            roi_scores = self.calculate_roi_scores()
            
            # Create visualizations
            viz_paths = self.create_forecast_visualizations()
            
            # Compile final results
            final_results = {
                'trend_data_summary': {
                    'hashtags': len(trend_data.get('hashtags', {})),
                    'topics': len(trend_data.get('topics', {})),
                    'categories': len(trend_data.get('categories', {})),
                    'demographics': len(trend_data.get('demographics', {}))
                },
                'forecasts': forecasts,
                'decay_analysis': decay_analysis,
                'roi_scores': roi_scores,
                'visualizations': viz_paths,
                'summary': {
                    'processing_date': datetime.now().isoformat(),
                    'forecast_horizon_days': self.forecast_horizon,
                    'total_trends_analyzed': sum(len(trends) for trends in trend_data.values()),
                    'total_forecasts_generated': sum(len(forecasts) for forecasts in forecasts.values()),
                    'prophet_available': PROPHET_AVAILABLE
                }
            }
            
            # Clean data for JSON serialization
            def clean_for_json(obj):
                """Recursively clean data structures for JSON serialization"""
                if isinstance(obj, dict):
                    return {str(k): clean_for_json(v) for k, v in obj.items()}
                elif isinstance(obj, (list, tuple)):
                    return [clean_for_json(item) for item in obj]
                elif isinstance(obj, (datetime, pd.Timestamp)):
                    return obj.isoformat()
                elif isinstance(obj, (np.integer, np.floating, np.bool_)):
                    return obj.item()
                elif isinstance(obj, np.ndarray):
                    return obj.tolist()
                elif isinstance(obj, bool):
                    return bool(obj)
                elif pd.isna(obj):
                    return None
                else:
                    return obj
            
            cleaned_results = clean_for_json(final_results)
            
            # Save complete analysis
            with open("data/processed/phase5_forecasting_analysis.json", 'w') as f:
                json.dump(cleaned_results, f, indent=2)
            
            logger.info("🎉 Phase 5 trend forecasting analysis completed successfully!")
            logger.info(f"📊 Analyzed {final_results['summary']['total_trends_analyzed']} trends")
            logger.info(f"🔮 Generated {final_results['summary']['total_forecasts_generated']} forecasts")
            logger.info(f"💰 Calculated ROI scores for investment decisions")
            
            return final_results
            
        except Exception as e:
            logger.error(f"❌ Forecasting analysis failed: {str(e)}")
            raise

def main():
    """Main execution function for Phase 5"""
    forecaster = TrendForecaster()
    results = forecaster.run_full_forecasting_analysis()
    return results

if __name__ == "__main__":
    main()
