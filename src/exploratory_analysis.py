#!/usr/bin/env python3
"""
L'Oréal Trend Analysis - Phase 2: Exploratory Data Analysis
Comprehensive EDA for content creator insights and trend pattern analysis
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.offline as pyo
import json
from datetime import date
import os
from datetime import datetime, timedelta
import pytz
from typing import Dict, List, Tuple, Optional
import logging
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ExploratoryAnalyzer:
    """
    Comprehensive exploratory data analysis for L'Oréal trend identification.
    Generates insights for content creators and identifies trending patterns.
    """
    
    def __init__(self, data_path: str = "data/processed/clean_data.csv"):
        """Initialize ExploratoryAnalyzer with clean dataset"""
        self.data_path = data_path
        self.df = None
        self.insights = {}
        self.visualizations = {}
        
        # Ensure output directories exist
        os.makedirs("data/processed", exist_ok=True)
        os.makedirs("visualizations", exist_ok=True)
        
        logger.info("🚀 ExploratoryAnalyzer initialized for Phase 2: EDA")
    
    def load_data(self) -> pd.DataFrame:
        """Load the clean dataset from Phase 1"""
        logger.info("📊 Loading clean dataset from Phase 1...")
        
        try:
            self.df = pd.read_csv(self.data_path)
            
            # Convert timestamp column back to datetime
            if 'publishedAt' in self.df.columns:
                self.df['publishedAt'] = pd.to_datetime(self.df['publishedAt'])
            
            logger.info(f"✅ Dataset loaded: {self.df.shape[0]:,} rows × {self.df.shape[1]} columns")
            return self.df
            
        except Exception as e:
            logger.error(f"❌ Error loading dataset: {str(e)}")
            raise
    
    def analyze_content_creator_insights(self) -> Dict:
        """
        Story 2.1: Content Creator Intelligence
        Generate optimal content strategy insights
        """
        logger.info("🎨 Analyzing content creator insights...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_data() first.")
        
        insights = {}
        
        # 1. Optimal video duration analysis
        logger.info("   📏 Analyzing optimal video duration...")
        duration_analysis = self._analyze_duration_engagement()
        insights['optimal_duration'] = duration_analysis
        
        # 2. Ideal hashtag count analysis
        logger.info("   🏷️ Analyzing ideal hashtag count...")
        hashtag_analysis = self._analyze_hashtag_engagement()
        insights['optimal_hashtags'] = hashtag_analysis
        
        # 3. Best posting times analysis
        logger.info("   🕐 Analyzing best posting times...")
        timing_analysis = self._analyze_posting_timing()
        insights['optimal_timing'] = timing_analysis
        
        # 4. Top performing hashtags
        logger.info("   🏆 Identifying top performing hashtags...")
        top_hashtags = self._analyze_top_hashtags()
        insights['top_hashtags'] = top_hashtags
        
        # 5. Engagement rate patterns
        logger.info("   📈 Analyzing engagement patterns...")
        engagement_patterns = self._analyze_engagement_patterns()
        insights['engagement_patterns'] = engagement_patterns
        
        # Save insights
        self.insights['content_creator'] = insights
        
        # Create visualizations
        self._create_duration_engagement_viz()
        self._create_hashtag_performance_viz()
        
        # Save insights as JSON
        self._save_content_creator_insights()
        
        logger.info("✅ Content creator insights analysis completed")
        return insights
    
    def analyze_trend_patterns(self) -> Dict:
        """
        Story 2.2: Trend Pattern Analyzer
        Analyze hashtag trends and velocity over time
        """
        logger.info("📊 Analyzing trend patterns...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_data() first.")
        
        patterns = {}
        
        # 1. Daily hashtag mention counts
        logger.info("   📅 Calculating daily hashtag mentions...")
        daily_mentions = self._calculate_daily_hashtag_mentions()
        patterns['daily_mentions'] = daily_mentions
        
        # 2. Hashtag velocity metrics
        logger.info("   🚀 Computing hashtag velocity metrics...")
        velocity_metrics = self._calculate_hashtag_velocity()
        patterns['velocity_metrics'] = velocity_metrics
        
        # 3. Trending hashtags ranking
        logger.info("   🏆 Creating trending hashtags ranking...")
        trending_ranking = self._create_trending_ranking()
        patterns['trending_ranking'] = trending_ranking
        
        # 4. Temporal patterns analysis
        logger.info("   🕒 Analyzing temporal patterns...")
        temporal_patterns = self._analyze_temporal_patterns()
        patterns['temporal_patterns'] = temporal_patterns
        
        # Create time-series visualizations
        self._create_trend_visualizations()
        
        # Save patterns
        self.insights['trend_patterns'] = patterns
        
        logger.info("✅ Trend pattern analysis completed")
        return patterns
    
    def categorize_content(self) -> Dict:
        """
        Story 2.3: Content Categorization Engine
        Categorize content by topics and analyze performance
        """
        logger.info("🏷️ Categorizing content by topics...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_data() first.")
        
        # Define category keywords
        category_keywords = {
            'Beauty': ['makeup', 'skincare', 'cosmetic', 'lipstick', 'foundation', 'beauty', 'mascara', 'eyeshadow'],
            'Lifestyle': ['daily', 'routine', 'vlog', 'life', 'lifestyle', 'morning', 'night'],
            'Health': ['wellness', 'fitness', 'workout', 'healthy', 'health', 'exercise', 'nutrition'],
            'Fashion': ['fashion', 'style', 'outfit', 'clothing', 'trend', 'look'],
            'Hair': ['hair', 'hairstyle', 'haircare', 'shampoo', 'conditioner', 'styling']
        }
        
        # Categorize content
        categories = []
        for idx, row in self.df.iterrows():
            text_content = f"{str(row.get('title', ''))} {str(row.get('combined_hashtags', ''))}".lower()
            
            matched_categories = []
            for category, keywords in category_keywords.items():
                if any(keyword in text_content for keyword in keywords):
                    matched_categories.append(category)
            
            # Default to 'Other' if no matches
            if not matched_categories:
                matched_categories = ['Other']
            
            categories.append('|'.join(matched_categories))
        
        self.df['content_categories'] = categories
        
        # Analyze performance by category
        category_performance = self._analyze_category_performance()
        
        # Save categorization results
        self.insights['content_categories'] = category_performance
        
        logger.info("✅ Content categorization completed")
        return category_performance
    
    def generate_statistical_analysis(self) -> Dict:
        """
        Story 2.4: Statistical Insights Generator
        Generate comprehensive statistical analysis
        """
        logger.info("📊 Generating statistical analysis...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_data() first.")
        
        stats = {}
        
        # 1. Feature correlation analysis
        logger.info("   🔗 Computing feature correlations...")
        correlation_analysis = self._compute_correlations()
        stats['correlations'] = correlation_analysis
        
        # 2. Viral vs non-viral analysis
        logger.info("   🚀 Analyzing viral vs non-viral content...")
        viral_analysis = self._analyze_viral_content()
        stats['viral_analysis'] = viral_analysis
        
        # 3. Distribution analysis
        logger.info("   📈 Analyzing feature distributions...")
        distribution_analysis = self._analyze_distributions()
        stats['distributions'] = distribution_analysis
        
        # Create statistical visualizations
        self._create_correlation_heatmap()
        self._create_viral_analysis_viz()
        
        # Save statistical analysis
        self.insights['statistical_analysis'] = stats
        
        logger.info("✅ Statistical analysis completed")
        return stats
    
    def _analyze_duration_engagement(self) -> Dict:
        """Analyze relationship between video duration and engagement"""
        duration_stats = {}
        
        # Group by duration category
        if 'duration_category' in self.df.columns and 'engagement_rate' in self.df.columns:
            duration_groups = self.df.groupby('duration_category').agg({
                'engagement_rate': ['mean', 'median', 'std', 'count'],
                'viewCount': ['mean', 'median'],
                'likeCount': ['mean', 'median']
            }).round(4)
            
            # Flatten MultiIndex columns for JSON serialization
            duration_groups.columns = ['_'.join(col).strip() if isinstance(col, tuple) else col for col in duration_groups.columns.values]
            duration_stats['by_category'] = duration_groups.to_dict()
            
            # Find optimal duration (after flattening columns)
            if 'engagement_rate_mean' in duration_groups.columns:
                avg_engagement = duration_groups['engagement_rate_mean']
                optimal_category = avg_engagement.idxmax()
                duration_stats['optimal_category'] = optimal_category
                duration_stats['optimal_engagement_rate'] = float(avg_engagement.max())
        
        # Analyze specific duration ranges
        if 'duration_seconds' in self.df.columns:
            # Create duration bins
            self.df['duration_bin'] = pd.cut(self.df['duration_seconds'], 
                                           bins=[0, 15, 30, 60, 120, 300, float('inf')],
                                           labels=['0-15s', '15-30s', '30-60s', '1-2min', '2-5min', '5min+'])
            
            bin_stats = self.df.groupby('duration_bin').agg({
                'engagement_rate': 'mean',
                'viewCount': 'mean'
            }).round(4)
            
            duration_stats['by_bins'] = bin_stats.to_dict()
        
        return duration_stats
    
    def _analyze_hashtag_engagement(self) -> Dict:
        """Analyze relationship between hashtag count and engagement"""
        hashtag_stats = {}
        
        if 'hashtag_count' in self.df.columns and 'engagement_rate' in self.df.columns:
            # Group by hashtag count ranges
            self.df['hashtag_range'] = pd.cut(self.df['hashtag_count'], 
                                            bins=[0, 1, 3, 5, 10, float('inf')],
                                            labels=['0-1', '2-3', '4-5', '6-10', '10+'])
            
            hashtag_groups = self.df.groupby('hashtag_range').agg({
                'engagement_rate': ['mean', 'median', 'count'],
                'viewCount': 'mean'
            }).round(4)
            
            # Flatten MultiIndex columns for JSON serialization
            hashtag_groups.columns = ['_'.join(col).strip() if isinstance(col, tuple) else col for col in hashtag_groups.columns.values]
            hashtag_stats['by_range'] = hashtag_groups.to_dict()
            
            # Find optimal hashtag count
            if 'engagement_rate_mean' in hashtag_groups.columns:
                avg_engagement = hashtag_groups['engagement_rate_mean']
                optimal_range = avg_engagement.idxmax()
                hashtag_stats['optimal_range'] = optimal_range
                hashtag_stats['optimal_engagement_rate'] = float(avg_engagement.max())
        
        return hashtag_stats
    
    def _analyze_posting_timing(self) -> Dict:
        """Analyze optimal posting times"""
        timing_stats = {}
        
        if 'publishedAt' in self.df.columns:
            # Extract time features
            self.df['hour'] = self.df['publishedAt'].dt.hour
            self.df['day_of_week'] = self.df['publishedAt'].dt.day_name()
            self.df['month'] = self.df['publishedAt'].dt.month
            
            # Analyze by hour of day
            hourly_stats = self.df.groupby('hour').agg({
                'engagement_rate': 'mean',
                'viewCount': 'mean'
            }).round(4)
            
            timing_stats['by_hour'] = hourly_stats.to_dict()
            
            # Find best hours
            best_hours = hourly_stats['engagement_rate'].nlargest(3)
            timing_stats['best_hours'] = best_hours.to_dict()
            
            # Analyze by day of week
            daily_stats = self.df.groupby('day_of_week').agg({
                'engagement_rate': 'mean',
                'viewCount': 'mean'
            }).round(4)
            
            timing_stats['by_day'] = daily_stats.to_dict()
            
            # Find best days
            best_days = daily_stats['engagement_rate'].nlargest(3)
            timing_stats['best_days'] = best_days.to_dict()
        
        return timing_stats
    
    def _analyze_top_hashtags(self) -> Dict:
        """Identify top performing hashtags"""
        top_hashtags = {}
        
        if 'combined_hashtags' in self.df.columns:
            # Extract all hashtags
            all_hashtags = []
            hashtag_performance = {}
            
            for idx, row in self.df.iterrows():
                if pd.notna(row['combined_hashtags']) and row['combined_hashtags']:
                    hashtags = row['combined_hashtags'].split('|')
                    for hashtag in hashtags:
                        if hashtag.strip():
                            all_hashtags.append({
                                'hashtag': hashtag.strip(),
                                'engagement_rate': row.get('engagement_rate', 0),
                                'viewCount': row.get('viewCount', 0),
                                'likeCount': row.get('likeCount', 0)
                            })
            
            # Create hashtag performance dataframe
            hashtag_df = pd.DataFrame(all_hashtags)
            
            if not hashtag_df.empty:
                # Calculate performance metrics per hashtag
                hashtag_perf = hashtag_df.groupby('hashtag').agg({
                    'engagement_rate': ['mean', 'count'],
                    'viewCount': 'mean',
                    'likeCount': 'mean'
                }).round(4)
                
                # Flatten MultiIndex columns
                hashtag_perf.columns = ['_'.join(col).strip() if isinstance(col, tuple) else col for col in hashtag_perf.columns.values]
                
                # Filter hashtags with at least 5 occurrences
                if 'engagement_rate_count' in hashtag_perf.columns:
                    hashtag_perf = hashtag_perf[hashtag_perf['engagement_rate_count'] >= 5]
                
                # Sort by engagement rate
                if 'engagement_rate_mean' in hashtag_perf.columns:
                    hashtag_perf = hashtag_perf.sort_values('engagement_rate_mean', ascending=False)
                
                    # Get top 20
                    top_20 = hashtag_perf.head(20)
                    top_hashtags['top_20_by_engagement'] = top_20.to_dict()
                
                    # Get top by frequency
                    top_by_freq = hashtag_perf.sort_values('engagement_rate_count', ascending=False).head(20)
                    top_hashtags['top_20_by_frequency'] = top_by_freq.to_dict()
        
        return top_hashtags
    
    def _analyze_engagement_patterns(self) -> Dict:
        """Analyze engagement rate patterns"""
        patterns = {}
        
        if 'engagement_rate' in self.df.columns:
            # Basic statistics
            patterns['basic_stats'] = {
                'mean': float(self.df['engagement_rate'].mean()),
                'median': float(self.df['engagement_rate'].median()),
                'std': float(self.df['engagement_rate'].std()),
                'min': float(self.df['engagement_rate'].min()),
                'max': float(self.df['engagement_rate'].max())
            }
            
            # Percentile analysis
            percentiles = [10, 25, 50, 75, 90, 95, 99]
            patterns['percentiles'] = {}
            for p in percentiles:
                patterns['percentiles'][f'p{p}'] = float(self.df['engagement_rate'].quantile(p/100))
            
            # Engagement rate distribution
            patterns['distribution'] = {
                'low_engagement': len(self.df[self.df['engagement_rate'] < 0.01]),
                'medium_engagement': len(self.df[(self.df['engagement_rate'] >= 0.01) & (self.df['engagement_rate'] < 0.05)]),
                'high_engagement': len(self.df[self.df['engagement_rate'] >= 0.05])
            }
        
        return patterns
    
    def _calculate_daily_hashtag_mentions(self) -> Dict:
        """Calculate daily hashtag mention counts"""
        daily_mentions = {}
        
        if 'publishedAt' in self.df.columns and 'combined_hashtags' in self.df.columns:
            # Create date column
            self.df['date'] = self.df['publishedAt'].dt.date
            
            # Count daily hashtag mentions
            daily_counts = self.df.groupby('date').agg({
                'hashtag_count': 'sum',
                'videoId': 'count'
            }).rename(columns={'videoId': 'video_count'})
            
            # Convert date keys to strings for JSON serialization
            daily_counts_dict = {}
            for col in daily_counts.columns:
                daily_counts_dict[col] = {str(k): v for k, v in daily_counts[col].to_dict().items()}
            
            daily_mentions['daily_counts'] = daily_counts_dict
            
            # Calculate moving averages
            daily_counts['hashtag_7day_avg'] = daily_counts['hashtag_count'].rolling(7).mean()
            daily_counts['hashtag_30day_avg'] = daily_counts['hashtag_count'].rolling(30).mean()
            
            daily_mentions['moving_averages'] = {
                '7day_avg': {str(k): v for k, v in daily_counts['hashtag_7day_avg'].to_dict().items()},
                '30day_avg': {str(k): v for k, v in daily_counts['hashtag_30day_avg'].to_dict().items()}
            }
        
        return daily_mentions
    
    def _calculate_hashtag_velocity(self) -> Dict:
        """Calculate hashtag velocity and growth metrics"""
        velocity_metrics = {}
        
        # This would require more sophisticated time-series analysis
        # For now, provide basic growth rate calculations
        if 'publishedAt' in self.df.columns:
            # Group by week and calculate growth
            self.df['week'] = self.df['publishedAt'].dt.to_period('W')
            
            weekly_stats = self.df.groupby('week').agg({
                'hashtag_count': 'sum',
                'engagement_rate': 'mean',
                'viewCount': 'sum'
            })
            
            # Calculate week-over-week growth
            weekly_stats['hashtag_growth'] = weekly_stats['hashtag_count'].pct_change()
            weekly_stats['engagement_growth'] = weekly_stats['engagement_rate'].pct_change()
            
            # Convert Period keys to strings for JSON serialization
            weekly_growth_dict = {}
            for col in weekly_stats.columns:
                weekly_growth_dict[col] = {str(k): v for k, v in weekly_stats[col].to_dict().items()}
            
            velocity_metrics['weekly_growth'] = weekly_growth_dict
        
        return velocity_metrics
    
    def _create_trending_ranking(self) -> Dict:
        """Create trending hashtags ranking"""
        trending = {}
        
        if 'combined_hashtags' in self.df.columns and 'publishedAt' in self.df.columns:
            # Get recent data (last 30 days)
            recent_date = self.df['publishedAt'].max() - timedelta(days=30)
            recent_df = self.df[self.df['publishedAt'] >= recent_date]
            
            # Extract hashtags from recent data
            recent_hashtags = []
            for idx, row in recent_df.iterrows():
                if pd.notna(row['combined_hashtags']) and row['combined_hashtags']:
                    hashtags = row['combined_hashtags'].split('|')
                    for hashtag in hashtags:
                        if hashtag.strip():
                            recent_hashtags.append({
                                'hashtag': hashtag.strip(),
                                'engagement_rate': row.get('engagement_rate', 0),
                                'viewCount': row.get('viewCount', 0)
                            })
            
            if recent_hashtags:
                hashtag_df = pd.DataFrame(recent_hashtags)
                
                # Calculate trending score (frequency * avg engagement)
                hashtag_trends = hashtag_df.groupby('hashtag').agg({
                    'engagement_rate': ['mean', 'count'],
                    'viewCount': 'mean'
                })
                
                # Calculate trending score
                hashtag_trends['trending_score'] = (
                    hashtag_trends[('engagement_rate', 'mean')] * 
                    hashtag_trends[('engagement_rate', 'count')]
                )
                
                # Get top 20 trending
                top_trending = hashtag_trends.sort_values('trending_score', ascending=False).head(20)
                trending['top_20_trending'] = top_trending.to_dict()
        
        return trending
    
    def _analyze_temporal_patterns(self) -> Dict:
        """Analyze temporal patterns in content"""
        temporal = {}
        
        if 'publishedAt' in self.df.columns:
            # Monthly patterns
            monthly_stats = self.df.groupby(self.df['publishedAt'].dt.month).agg({
                'engagement_rate': 'mean',
                'hashtag_count': 'mean',
                'viewCount': 'mean'
            }).round(4)
            
            temporal['monthly_patterns'] = monthly_stats.to_dict()
            
            # Seasonal analysis (if we have enough data)
            self.df['season'] = self.df['publishedAt'].dt.month.map({
                12: 'Winter', 1: 'Winter', 2: 'Winter',
                3: 'Spring', 4: 'Spring', 5: 'Spring',
                6: 'Summer', 7: 'Summer', 8: 'Summer',
                9: 'Fall', 10: 'Fall', 11: 'Fall'
            })
            
            seasonal_stats = self.df.groupby('season').agg({
                'engagement_rate': 'mean',
                'hashtag_count': 'mean'
            }).round(4)
            
            temporal['seasonal_patterns'] = seasonal_stats.to_dict()
        
        return temporal
    
    def _analyze_category_performance(self) -> Dict:
        """Analyze performance by content category"""
        category_perf = {}
        
        if 'content_categories' in self.df.columns:
            # Expand multi-category entries
            category_rows = []
            for idx, row in self.df.iterrows():
                categories = row['content_categories'].split('|')
                for category in categories:
                    category_rows.append({
                        'category': category.strip(),
                        'engagement_rate': row.get('engagement_rate', 0),
                        'viewCount': row.get('viewCount', 0),
                        'hashtag_count': row.get('hashtag_count', 0)
                    })
            
            category_df = pd.DataFrame(category_rows)
            
            # Calculate performance by category
            category_stats = category_df.groupby('category').agg({
                'engagement_rate': ['mean', 'median', 'count'],
                'viewCount': 'mean',
                'hashtag_count': 'mean'
            }).round(4)
            
            # Flatten MultiIndex columns
            category_stats.columns = ['_'.join(col).strip() if isinstance(col, tuple) else col for col in category_stats.columns.values]
            
            category_perf['performance_by_category'] = category_stats.to_dict()
            
            # Find best performing categories
            if 'engagement_rate_mean' in category_stats.columns:
                best_categories = category_stats.sort_values('engagement_rate_mean', ascending=False)
                category_perf['best_performing'] = best_categories.head(5).to_dict()
        
        return category_perf
    
    def _compute_correlations(self) -> Dict:
        """Compute feature correlations"""
        correlations = {}
        
        # Select numeric columns for correlation
        numeric_cols = ['hashtag_count', 'engagement_rate', 'duration_seconds', 
                       'viewCount', 'likeCount', 'commentCount']
        
        available_cols = [col for col in numeric_cols if col in self.df.columns]
        
        if len(available_cols) >= 2:
            corr_matrix = self.df[available_cols].corr()
            correlations['correlation_matrix'] = corr_matrix.to_dict()
            
            # Find strongest correlations
            corr_pairs = []
            for i in range(len(available_cols)):
                for j in range(i+1, len(available_cols)):
                    corr_value = corr_matrix.iloc[i, j]
                    corr_pairs.append({
                        'feature1': available_cols[i],
                        'feature2': available_cols[j],
                        'correlation': float(corr_value)
                    })
            
            # Sort by absolute correlation
            corr_pairs.sort(key=lambda x: abs(x['correlation']), reverse=True)
            correlations['strongest_correlations'] = corr_pairs[:10]
        
        return correlations
    
    def _analyze_viral_content(self) -> Dict:
        """Analyze viral vs non-viral content characteristics"""
        viral_analysis = {}
        
        if 'engagement_rate' in self.df.columns:
            # Define viral threshold (top 10%)
            viral_threshold = self.df['engagement_rate'].quantile(0.9)
            
            self.df['is_viral'] = self.df['engagement_rate'] >= viral_threshold
            
            # Compare viral vs non-viral
            viral_comparison = self.df.groupby('is_viral').agg({
                'hashtag_count': 'mean',
                'duration_seconds': 'mean',
                'viewCount': 'mean',
                'likeCount': 'mean',
                'engagement_rate': 'mean'
            }).round(4)
            
            viral_analysis['viral_vs_nonviral'] = viral_comparison.to_dict()
            
            # Viral content characteristics
            viral_content = self.df[self.df['is_viral']]
            
            if len(viral_content) > 0:
                viral_analysis['viral_characteristics'] = {
                    'count': len(viral_content),
                    'percentage': float(len(viral_content) / len(self.df) * 100),
                    'avg_hashtags': float(viral_content['hashtag_count'].mean()),
                    'avg_duration': float(viral_content['duration_seconds'].mean()) if 'duration_seconds' in viral_content.columns else None,
                    'avg_engagement': float(viral_content['engagement_rate'].mean())
                }
        
        return viral_analysis
    
    def _analyze_distributions(self) -> Dict:
        """Analyze feature distributions"""
        distributions = {}
        
        numeric_cols = ['hashtag_count', 'engagement_rate', 'duration_seconds', 'viewCount']
        
        for col in numeric_cols:
            if col in self.df.columns:
                distributions[col] = {
                    'mean': float(self.df[col].mean()),
                    'std': float(self.df[col].std()),
                    'skewness': float(self.df[col].skew()),
                    'kurtosis': float(self.df[col].kurtosis()),
                    'min': float(self.df[col].min()),
                    'max': float(self.df[col].max())
                }
        
        return distributions
    
    def _create_duration_engagement_viz(self):
        """Create duration vs engagement visualization"""
        if 'duration_category' in self.df.columns and 'engagement_rate' in self.df.columns:
            fig = px.box(self.df, x='duration_category', y='engagement_rate',
                        title='Video Duration vs Engagement Rate',
                        labels={'duration_category': 'Duration Category',
                               'engagement_rate': 'Engagement Rate'})
            
            fig.update_layout(
                xaxis_title="Duration Category",
                yaxis_title="Engagement Rate",
                title_x=0.5
            )
            
            # Save as HTML
            fig.write_html("visualizations/duration_engagement.html")
            logger.info("📊 Saved duration_engagement.html")
    
    def _create_hashtag_performance_viz(self):
        """Create hashtag performance visualization"""
        if 'hashtag_count' in self.df.columns and 'engagement_rate' in self.df.columns:
            # Sample data for performance (avoid overplotting)
            sample_df = self.df.sample(min(5000, len(self.df)))
            
            fig = px.scatter(sample_df, x='hashtag_count', y='engagement_rate',
                           title='Hashtag Count vs Engagement Rate',
                           labels={'hashtag_count': 'Number of Hashtags',
                                  'engagement_rate': 'Engagement Rate'})
            
            fig.update_layout(
                xaxis_title="Number of Hashtags",
                yaxis_title="Engagement Rate",
                title_x=0.5
            )
            
            # Save as HTML
            fig.write_html("visualizations/hashtag_performance.html")
            logger.info("📊 Saved hashtag_performance.html")
    
    def _create_trend_visualizations(self):
        """Create trend pattern visualizations"""
        if 'publishedAt' in self.df.columns:
            # Daily posting volume
            daily_posts = self.df.groupby(self.df['publishedAt'].dt.date).size()
            
            fig = px.line(x=daily_posts.index, y=daily_posts.values,
                         title='Daily Posting Volume Over Time',
                         labels={'x': 'Date', 'y': 'Number of Posts'})
            
            fig.update_layout(
                xaxis_title="Date",
                yaxis_title="Number of Posts",
                title_x=0.5
            )
            
            fig.write_html("visualizations/daily_posting_volume.html")
            logger.info("📊 Saved daily_posting_volume.html")
    
    def _create_correlation_heatmap(self):
        """Create correlation heatmap"""
        numeric_cols = ['hashtag_count', 'engagement_rate', 'duration_seconds', 
                       'viewCount', 'likeCount', 'commentCount']
        
        available_cols = [col for col in numeric_cols if col in self.df.columns]
        
        if len(available_cols) >= 2:
            corr_matrix = self.df[available_cols].corr()
            
            fig = px.imshow(corr_matrix, 
                           title='Feature Correlation Heatmap',
                           color_continuous_scale='RdBu_r',
                           aspect='auto')
            
            fig.update_layout(title_x=0.5)
            fig.write_html("visualizations/correlation_heatmap.html")
            logger.info("📊 Saved correlation_heatmap.html")
    
    def _create_viral_analysis_viz(self):
        """Create viral content analysis visualization"""
        if 'is_viral' in self.df.columns:
            # Viral vs non-viral comparison
            viral_comparison = self.df.groupby('is_viral').agg({
                'hashtag_count': 'mean',
                'viewCount': 'mean',
                'engagement_rate': 'mean'
            }).reset_index()
            
            viral_comparison['is_viral'] = viral_comparison['is_viral'].map({True: 'Viral', False: 'Non-Viral'})
            
            fig = px.bar(viral_comparison, x='is_viral', y='engagement_rate',
                        title='Viral vs Non-Viral Content Engagement',
                        labels={'is_viral': 'Content Type',
                               'engagement_rate': 'Average Engagement Rate'})
            
            fig.update_layout(title_x=0.5)
            fig.write_html("visualizations/viral_analysis.html")
            logger.info("📊 Saved viral_analysis.html")
    
    def _save_content_creator_insights(self):
        """Save content creator insights as JSON"""
        insights_path = "data/processed/content_creator_insights.json"
        
        def json_serializer(obj):
            if isinstance(obj, (date, datetime)):
                return obj.isoformat()
            elif hasattr(obj, 'item'):  # numpy types
                return obj.item()
            elif hasattr(obj, 'tolist'):  # numpy arrays
                return obj.tolist()
            return str(obj)
        
        with open(insights_path, 'w') as f:
            json.dump(self.insights['content_creator'], f, indent=2, default=json_serializer)
        
        logger.info(f"💾 Saved content creator insights to: {insights_path}")
    
    def run_full_analysis(self) -> Dict:
        """
        Execute complete Phase 2 exploratory data analysis
        """
        logger.info("🚀 Starting complete Phase 2 exploratory data analysis...")
        
        try:
            # Load data
            self.load_data()
            
            # Execute all analysis steps
            content_insights = self.analyze_content_creator_insights()
            trend_patterns = self.analyze_trend_patterns()
            content_categories = self.categorize_content()
            statistical_analysis = self.generate_statistical_analysis()
            
            # Compile final results
            final_results = {
                'content_creator_insights': content_insights,
                'trend_patterns': trend_patterns,
                'content_categories': content_categories,
                'statistical_analysis': statistical_analysis,
                'summary': {
                    'total_videos_analyzed': len(self.df),
                    'date_range': {
                        'start': str(self.df['publishedAt'].min()) if 'publishedAt' in self.df.columns else None,
                        'end': str(self.df['publishedAt'].max()) if 'publishedAt' in self.df.columns else None
                    },
                    'visualizations_created': [
                        'duration_engagement.html',
                        'hashtag_performance.html',
                        'daily_posting_volume.html',
                        'correlation_heatmap.html',
                        'viral_analysis.html'
                    ]
                }
            }
            
            # Clean data for JSON serialization
            def clean_for_json(obj):
                """Recursively clean data structures for JSON serialization"""
                if isinstance(obj, dict):
                    return {str(k): clean_for_json(v) for k, v in obj.items()}
                elif isinstance(obj, (list, tuple)):
                    return [clean_for_json(item) for item in obj]
                elif isinstance(obj, (date, datetime)):
                    return obj.isoformat()
                elif hasattr(obj, 'item'):  # numpy types
                    return obj.item()
                elif hasattr(obj, 'tolist'):  # numpy arrays
                    return obj.tolist()
                elif pd.isna(obj):
                    return None
                else:
                    return obj
            
            cleaned_results = clean_for_json(final_results)
            
            with open("data/processed/phase2_complete_analysis.json", 'w') as f:
                json.dump(cleaned_results, f, indent=2)
            
            logger.info("🎉 Phase 2 exploratory data analysis completed successfully!")
            logger.info(f"📊 Analyzed {len(self.df):,} videos")
            logger.info(f"📈 Created 5 interactive visualizations")
            
            return final_results
            
        except Exception as e:
            logger.error(f"❌ Analysis failed: {str(e)}")
            raise

def main():
    """Main execution function for Phase 2"""
    analyzer = ExploratoryAnalyzer()
    results = analyzer.run_full_analysis()
    return results

if __name__ == "__main__":
    main()
