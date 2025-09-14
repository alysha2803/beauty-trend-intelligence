#!/usr/bin/env python3
"""
Advanced Prophet Forecasting for L'Oréal Beauty Trend Analysis
Enhanced implementation with proper validation, accuracy metrics, and trend classification
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from prophet import Prophet
from prophet.diagnostics import cross_validation, performance_metrics
from sklearn.metrics import mean_absolute_error, mean_squared_error
from scipy.signal import find_peaks
import warnings
import json
import os
from datetime import datetime
import logging

warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AdvancedTrendForecaster:
    """
    Advanced trend forecasting using Prophet with comprehensive validation
    """
    
    def __init__(self, data_path="data/raw/main_dataset.csv"):
        """Initialize the forecaster"""
        self.data_path = data_path
        self.df = None
        self.results = []
        self.visualizations_dir = "visualizations/advanced_forecasting"
        
        # Create visualizations directory
        os.makedirs(self.visualizations_dir, exist_ok=True)
        
        logger.info("🚀 Advanced Prophet Forecaster initialized")
    
    def load_and_prepare_data(self):
        """Load and prepare the dataset"""
        logger.info("📊 Loading and preparing data...")
        
        # Load dataset
        self.df = pd.read_csv(self.data_path)
        
        # Convert datetime and handle timezone
        self.df['publishedAt'] = pd.to_datetime(self.df['publishedAt'])
        
        # Calculate engagement velocity
        if self.df['publishedAt'].dt.tz is not None:
            now = pd.Timestamp.now(tz=self.df['publishedAt'].dt.tz)
        else:
            now = pd.Timestamp.now()
        
        self.df['days_since_publish'] = (now - self.df['publishedAt']).dt.days
        self.df['days_since_publish'] = self.df['days_since_publish'].replace(0, 1)
        self.df['views_per_day'] = self.df['viewCount'] / self.df['days_since_publish']
        
        logger.info(f"✅ Data prepared: {len(self.df):,} videos loaded")
        return self.df
    
    def extract_trending_keywords(self, top_n=20):
        """Extract trending keywords from high-velocity videos"""
        logger.info(f"🔍 Extracting top {top_n} trending keywords...")
        
        # Get top velocity videos
        top_videos = self.df.nlargest(top_n, 'views_per_day')
        
        # Extract keywords from titles
        all_titles = ' '.join(top_videos['title'].astype(str).str.lower())
        
        # Enhanced beauty-specific keywords to track
        beauty_keywords = [
            # Skincare trends
            'glass skin', 'korean beauty', 'k-beauty', 'skincare routine', 'skincare',
            'glowup', 'glow up', 'dewy skin', 'natural glow', 'clean girl', 'no makeup',
            'hydration', 'moisturizer', 'serum', 'vitamin c', 'retinol', 'niacinamide',
            
            # Makeup trends  
            'makeup tutorial', 'contour', 'highlight', 'foundation', 'concealer',
            'eyebrow', 'brows', 'lips', 'lipstick', 'eyeshadow', 'mascara',
            'matte makeup', 'glossy', 'nude makeup', 'smokey eye', 'winged liner',
            
            # Occasion makeup
            'wedding makeup', 'bridal', 'party makeup', 'date night', 'everyday makeup',
            'office makeup', 'summer makeup', 'winter makeup', 'holiday makeup',
            
            # Inclusive beauty
            'vitiligo', 'inclusive', 'diversity', 'melanin', 'dark skin', 'light skin',
            'acne', 'sensitive skin', 'mature skin', 'teen makeup',
            
            # Beauty tools & techniques
            'beauty blender', 'brush', 'primer', 'setting spray', 'powder',
            'color matching', 'undertone', 'warm tone', 'cool tone',
            
            # Trending hashtags (without #)
            'trending', 'viral', 'fyp', 'makeup hack', 'beauty hack', 'grwm',
            'get ready with me', 'transformation', 'before after'
        ]
        
        # Count keyword occurrences in high-velocity content
        keyword_counts = {}
        for keyword in beauty_keywords:
            count = all_titles.count(keyword)
            if count > 0:
                keyword_counts[keyword] = count
        
        # Sort by frequency
        trending_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)
        
        print("🔥 Top Trending Keywords from High-Velocity Videos:")
        for keyword, count in trending_keywords[:15]:
            print(f"   {keyword}: {count} mentions")
        
        return [keyword for keyword, count in trending_keywords[:10]]
    
    def track_keyword_over_time(self, keyword, frequency='W'):
        """Track how often a keyword appears in titles over time"""
        
        # Filter videos containing keyword
        keyword_mask = self.df['title'].str.contains(keyword, case=False, na=False)
        keyword_videos = self.df[keyword_mask].copy()
        
        if len(keyword_videos) == 0:
            logger.warning(f"No videos found for keyword: {keyword}")
            return None
        
        # Group by time period (W=weekly, M=monthly)
        keyword_videos['period'] = keyword_videos['publishedAt'].dt.to_period(frequency)
        
        # Count videos per period
        time_series = keyword_videos.groupby('period').agg({
            'videoId': 'count',  # Number of videos
            'viewCount': 'sum',  # Total views
            'views_per_day': 'mean'  # Average velocity
        }).rename(columns={'videoId': 'video_count'})
        
        # Convert to Prophet format - ensure timezone consistency
        prophet_data = pd.DataFrame({
            'ds': time_series.index.to_timestamp(),
            'y': time_series['video_count']
        })
        
        # Remove timezone info to avoid Prophet issues
        prophet_data['ds'] = prophet_data['ds'].dt.tz_localize(None)
        
        logger.info(f"📈 Keyword '{keyword}': {len(keyword_videos)} videos over {len(prophet_data)} periods")
        logger.info(f"   Date range: {prophet_data['ds'].min()} to {prophet_data['ds'].max()}")
        
        return prophet_data
    
    def time_series_split(self, data, split_date='2024-06-01'):
        """Split data chronologically for time series validation"""
        
        split_date = pd.to_datetime(split_date)
        
        train_data = data[data['ds'] < split_date].copy()
        test_data = data[data['ds'] >= split_date].copy()
        
        logger.info(f"📊 Train-Test Split:")
        logger.info(f"   Training: {train_data['ds'].min()} to {train_data['ds'].max()} ({len(train_data)} periods)")
        logger.info(f"   Testing: {test_data['ds'].min()} to {test_data['ds'].max()} ({len(test_data)} periods)")
        
        return train_data, test_data
    
    def calculate_accuracy_metrics(self, actual, predicted, keyword):
        """Calculate comprehensive accuracy metrics"""
        
        # Statistical Accuracy
        mae = mean_absolute_error(actual, predicted)
        rmse = np.sqrt(mean_squared_error(actual, predicted))
        
        # Avoid division by zero for MAPE
        non_zero_mask = actual != 0
        if non_zero_mask.sum() > 0:
            mape = np.mean(np.abs((actual[non_zero_mask] - predicted[non_zero_mask]) / actual[non_zero_mask])) * 100
        else:
            mape = float('inf')
        
        # Trend Direction Accuracy
        if len(actual) > 1:
            actual_direction = np.sign(np.diff(actual))
            predicted_direction = np.sign(np.diff(predicted))
            direction_accuracy = np.mean(actual_direction == predicted_direction) * 100
        else:
            direction_accuracy = 0
        
        # Peak Detection
        actual_peaks, _ = find_peaks(actual, height=np.mean(actual))
        predicted_peaks, _ = find_peaks(predicted, height=np.mean(predicted))
        
        if len(actual_peaks) > 0 and len(predicted_peaks) > 0:
            peak_timing_error = np.min([abs(ap - pp) for ap in actual_peaks for pp in predicted_peaks])
        else:
            peak_timing_error = float('inf')
        
        results = {
            'keyword': keyword,
            'mae': mae,
            'rmse': rmse,
            'mape': mape,
            'direction_accuracy': direction_accuracy,
            'peak_timing_error': peak_timing_error,
            'data_points': len(actual)
        }
        
        return results
    
    def classify_trend_stage(self, forecast_data, periods_ahead=4):
        """Classify if trend is Emerging, Peak, or Declining"""
        
        # Get recent and future predictions
        recent_values = forecast_data['yhat'].iloc[-periods_ahead*2:-periods_ahead].mean()
        future_values = forecast_data['yhat'].iloc[-periods_ahead:].mean()
        
        # Calculate trend direction and magnitude
        trend_change = (future_values - recent_values) / recent_values if recent_values != 0 else 0
        
        # Classification thresholds
        if trend_change > 0.15:  # 15% growth
            return "🚀 EMERGING - Hop on now!"
        elif trend_change < -0.10:  # 10% decline
            return "📉 DECLINING - Too late!"
        else:
            return "🎯 PEAK - Optimal timing!"
    
    def create_visualizations(self, keyword, train_data, test_data, test_predictions, forecast, model, trend_stage):
        """Create comprehensive visualizations"""
        
        # Plot results
        plt.figure(figsize=(15, 12))
        
        # Plot 1: Actual vs Predicted
        plt.subplot(3, 1, 1)
        plt.plot(train_data['ds'], train_data['y'], 'bo-', label='Training Data', alpha=0.7, markersize=4)
        plt.plot(test_data['ds'], test_data['y'], 'ro-', label='Actual Test', linewidth=3, markersize=6)
        plt.plot(test_data['ds'], test_predictions, 'go-', label='Predicted', linewidth=3, markersize=6)
        plt.title(f'Trend Prediction: "{keyword}" - {trend_stage}', fontsize=14, fontweight='bold')
        plt.legend(fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.ylabel('Video Count', fontsize=12)
        
        # Plot 2: Full forecast with confidence intervals
        plt.subplot(3, 1, 2)
        model.plot(forecast, ax=plt.gca())
        plt.title(f'Prophet Forecast with Confidence Intervals', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.ylabel('Video Count', fontsize=12)
        
        # Plot 3: Trend components
        plt.subplot(3, 1, 3)
        # Plot trend component
        plt.plot(forecast['ds'], forecast['trend'], 'b-', linewidth=2, label='Trend')
        if 'yearly' in forecast.columns:
            plt.plot(forecast['ds'], forecast['yearly'], 'r-', linewidth=2, label='Yearly Seasonality')
        if 'weekly' in forecast.columns:
            plt.plot(forecast['ds'], forecast['weekly'], 'g-', linewidth=2, label='Weekly Seasonality')
        plt.title('Trend Components Breakdown', fontsize=14, fontweight='bold')
        plt.legend(fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.ylabel('Component Value', fontsize=12)
        plt.xlabel('Date', fontsize=12)
        
        plt.tight_layout()
        
        # Save visualization
        filename = f"{self.visualizations_dir}/trend_analysis_{keyword.replace(' ', '_')}.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        # Create separate components plot
        fig = model.plot_components(forecast, figsize=(15, 10))
        fig.suptitle(f'Detailed Trend Components for "{keyword}"', fontsize=16, fontweight='bold')
        
        # Save components visualization
        components_filename = f"{self.visualizations_dir}/components_{keyword.replace(' ', '_')}.png"
        plt.savefig(components_filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        return filename, components_filename
    
    def train_and_validate_prophet(self, keywords=None, split_date='2024-06-01'):
        """Complete Prophet training and validation pipeline"""
        logger.info("🚀 Starting Advanced Prophet Training and Validation")
        
        # Load data if not already loaded
        if self.df is None:
            self.load_and_prepare_data()
        
        # Extract keywords if not provided
        if keywords is None:
            keywords = self.extract_trending_keywords(top_n=30)[:8]  # Top 8 for comprehensive analysis
        
        results = []
        
        for i, keyword in enumerate(keywords, 1):
            logger.info(f"\n{'='*80}")
            logger.info(f"ANALYZING KEYWORD {i}/{len(keywords)}: '{keyword.upper()}'")
            logger.info(f"{'='*80}")
            
            # Track keyword over time
            trend_data = self.track_keyword_over_time(keyword, frequency='W')
            
            if trend_data is None or len(trend_data) < 10:
                logger.warning(f"Insufficient data for keyword: {keyword}")
                continue
            
            # Train-test split
            train_data, test_data = self.time_series_split(trend_data, split_date)
            
            if len(train_data) < 5 or len(test_data) < 2:
                logger.warning(f"Insufficient train/test data for keyword: {keyword}")
                continue
            
            try:
                # Initialize and train Prophet model
                model = Prophet(
                    yearly_seasonality=True,
                    weekly_seasonality=True,
                    daily_seasonality=False,
                    seasonality_mode='multiplicative',
                    changepoint_prior_scale=0.05,  # More flexible to trend changes
                    seasonality_prior_scale=10.0   # Strong seasonality
                )
                
                model.fit(train_data)
                
                # Create future dataframe for prediction
                future = model.make_future_dataframe(periods=len(test_data), freq='W')
                forecast = model.predict(future)
                
                # Extract test period predictions
                test_predictions = forecast.iloc[-len(test_data):]['yhat'].values
                test_actual = test_data['y'].values
                
                # Calculate accuracy metrics
                accuracy = self.calculate_accuracy_metrics(test_actual, test_predictions, keyword)
                
                # Classify trend stage
                trend_stage = self.classify_trend_stage(forecast)
                accuracy['trend_stage'] = trend_stage
                
                # Create visualizations
                viz_files = self.create_visualizations(
                    keyword, train_data, test_data, test_predictions, forecast, model, trend_stage
                )
                accuracy['visualization_files'] = viz_files
                
                results.append(accuracy)
                
                # Print results
                logger.info(f"\n📊 ACCURACY RESULTS:")
                logger.info(f"   MAE: {accuracy['mae']:.2f}")
                logger.info(f"   RMSE: {accuracy['rmse']:.2f}")
                logger.info(f"   MAPE: {accuracy['mape']:.1f}%")
                logger.info(f"   Direction Accuracy: {accuracy['direction_accuracy']:.1f}%")
                logger.info(f"   Peak Timing Error: {accuracy['peak_timing_error']:.1f} periods")
                logger.info(f"   Trend Stage: {trend_stage}")
                
            except Exception as e:
                logger.error(f"Error processing {keyword}: {str(e)}")
                continue
        
        # Save results and create summary
        self.results = results
        return self.generate_summary_report(results)
    
    def generate_summary_report(self, results):
        """Generate comprehensive summary report"""
        
        if not results:
            logger.warning("No valid results obtained. Check your data and keywords.")
            return None
        
        results_df = pd.DataFrame(results)
        
        # Calculate summary statistics
        summary = {
            'total_keywords_analyzed': len(results),
            'average_mape': results_df['mape'].mean(),
            'average_direction_accuracy': results_df['direction_accuracy'].mean(),
            'average_peak_timing_error': results_df['peak_timing_error'].mean(),
            'trend_stage_distribution': results_df['trend_stage'].value_counts().to_dict(),
            'best_performing_keyword': results_df.loc[results_df['direction_accuracy'].idxmax()]['keyword'],
            'most_accurate_keyword': results_df.loc[results_df['mape'].idxmin()]['keyword'],
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        # Save detailed results
        results_path = "data/processed/advanced_prophet_results.json"
        with open(results_path, 'w') as f:
            # Convert numpy types to native Python types for JSON serialization
            serializable_results = []
            for result in results:
                serializable_result = {}
                for key, value in result.items():
                    if isinstance(value, (np.integer, np.floating)):
                        serializable_result[key] = float(value)
                    elif isinstance(value, np.ndarray):
                        serializable_result[key] = value.tolist()
                    else:
                        serializable_result[key] = value
                serializable_results.append(serializable_result)
            
            json.dump({
                'summary': summary,
                'detailed_results': serializable_results
            }, f, indent=2, default=str)
        
        # Print summary
        logger.info(f"\n{'='*100}")
        logger.info("🎯 COMPREHENSIVE SUMMARY RESULTS - ALL KEYWORDS")
        logger.info(f"{'='*100}")
        
        logger.info(f"\n📊 PERFORMANCE METRICS:")
        logger.info(f"   Keywords Analyzed: {summary['total_keywords_analyzed']}")
        logger.info(f"   Average MAPE: {summary['average_mape']:.1f}% (Good if < 20%)")
        logger.info(f"   Average Direction Accuracy: {summary['average_direction_accuracy']:.1f}% (Good if > 70%)")
        logger.info(f"   Average Peak Timing Error: {summary['average_peak_timing_error']:.1f} periods (Good if < 5)")
        
        logger.info(f"\n🏆 TOP PERFORMERS:")
        logger.info(f"   Best Direction Accuracy: {summary['best_performing_keyword']}")
        logger.info(f"   Most Accurate (Lowest MAPE): {summary['most_accurate_keyword']}")
        
        logger.info(f"\n🎯 TREND STAGE DISTRIBUTION:")
        for stage, count in summary['trend_stage_distribution'].items():
            logger.info(f"   {stage}: {count} keywords")
        
        logger.info(f"\n📁 FILES GENERATED:")
        logger.info(f"   Results: {results_path}")
        logger.info(f"   Visualizations: {self.visualizations_dir}/")
        
        return results_df, summary

def main():
    """Main execution function"""
    
    # Initialize forecaster
    forecaster = AdvancedTrendForecaster()
    
    # Run complete analysis
    results = forecaster.train_and_validate_prophet(split_date='2024-06-01')
    
    if results is not None:
        logger.info("✅ Advanced Prophet Analysis completed successfully!")
    else:
        logger.error("❌ Analysis failed. Please check your data.")

if __name__ == "__main__":
    main()
