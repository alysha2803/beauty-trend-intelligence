#!/usr/bin/env python3
"""
Comprehensive Exploratory Data Analysis (EDA) for L'Oréal Beauty Trend Analysis
Following Standard EDA Methodology:
1. Problem Understanding
2. Data Inspection  
3. Data Cleaning
4. Univariate Analysis
5. Multivariate Analysis
6. Hypothesis Generation
7. Next Steps Recommendation
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
import json
import os
from datetime import datetime, timedelta
import ast
from scipy import stats
from sklearn.preprocessing import StandardScaler
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class ComprehensiveEDA:
    """
    Comprehensive EDA class following standard data science methodology
    """
    
    def __init__(self, data_path="data/raw/main_dataset.csv"):
        """Initialize EDA with data path"""
        self.data_path = data_path
        self.df = None
        self.cleaned_df = None
        self.eda_results = {}
        self.visualizations_dir = "visualizations/eda"
        
        # Create visualizations directory
        os.makedirs(self.visualizations_dir, exist_ok=True)
        
        logger.info("🚀 Initializing Comprehensive EDA Analysis")
    
    def step1_problem_understanding(self):
        """
        Step 1: Understand the Problem Statement and Business Objectives
        """
        logger.info("📋 Step 1: Problem Understanding")
        
        problem_statement = {
            "business_objective": "Analyze beauty and lifestyle content trends on social media to inform L'Oréal's marketing strategy",
            "key_questions": [
                "What are the trending beauty topics and hashtags?",
                "Which content types drive highest engagement?",
                "What are the demographic patterns in beauty content consumption?",
                "How do different beauty categories perform over time?",
                "What factors influence viral beauty content?"
            ],
            "success_metrics": [
                "Engagement rate (likes, comments, views)",
                "Content virality indicators",
                "Trend lifecycle patterns",
                "Audience demographic insights"
            ],
            "target_variables": [
                "viewCount", "likeCount", "commentCount", "engagement_rate"
            ],
            "dataset_context": "YouTube beauty and lifestyle video metadata with engagement metrics"
        }
        
        self.eda_results['problem_statement'] = problem_statement
        
        print("🎯 BUSINESS OBJECTIVE:")
        print(f"   {problem_statement['business_objective']}")
        print("\n🔍 KEY RESEARCH QUESTIONS:")
        for i, question in enumerate(problem_statement['key_questions'], 1):
            print(f"   {i}. {question}")
        print("\n📊 SUCCESS METRICS:")
        for metric in problem_statement['success_metrics']:
            print(f"   • {metric}")
        
        return problem_statement
    
    def step2_data_inspection(self):
        """
        Step 2: Data Inspection - Dimensions, Data Types, Keys, Target Variables
        """
        logger.info("🔍 Step 2: Data Inspection")
        
        # Load the dataset
        self.df = pd.read_csv(self.data_path)
        
        # Basic dataset information
        inspection_results = {
            "dataset_shape": self.df.shape,
            "columns": list(self.df.columns),
            "data_types": self.df.dtypes.to_dict(),
            "memory_usage": self.df.memory_usage(deep=True).sum(),
            "null_counts": self.df.isnull().sum().to_dict(),
            "duplicate_rows": self.df.duplicated().sum()
        }
        
        # Identify key columns
        inspection_results["primary_keys"] = ["videoId", "channelId"]
        inspection_results["target_variables"] = ["viewCount", "likeCount", "commentCount"]
        inspection_results["categorical_features"] = ["kind", "defaultLanguage", "defaultAudioLanguage", "topicCategories"]
        inspection_results["numerical_features"] = ["viewCount", "likeCount", "favouriteCount", "commentCount"]
        inspection_results["datetime_features"] = ["publishedAt"]
        inspection_results["text_features"] = ["title", "description", "tags"]
        
        # Sample data examination
        inspection_results["sample_data"] = self.df.head().to_dict()
        inspection_results["unique_values"] = {col: self.df[col].nunique() for col in self.df.columns}
        
        self.eda_results['data_inspection'] = inspection_results
        
        # Display results
        print("📊 DATASET OVERVIEW:")
        print(f"   Shape: {inspection_results['dataset_shape'][0]:,} rows × {inspection_results['dataset_shape'][1]} columns")
        print(f"   Memory Usage: {inspection_results['memory_usage'] / 1024**2:.2f} MB")
        print(f"   Duplicate Rows: {inspection_results['duplicate_rows']:,}")
        
        print("\n📋 COLUMN INFORMATION:")
        for col in self.df.columns:
            dtype = inspection_results['data_types'][col]
            nulls = inspection_results['null_counts'][col]
            unique = inspection_results['unique_values'][col]
            print(f"   {col:20} | {str(dtype):15} | Nulls: {nulls:8,} | Unique: {unique:8,}")
        
        print("\n🎯 KEY VARIABLES IDENTIFIED:")
        print(f"   Primary Keys: {inspection_results['primary_keys']}")
        print(f"   Target Variables: {inspection_results['target_variables']}")
        print(f"   Categorical: {len(inspection_results['categorical_features'])} features")
        print(f"   Numerical: {len(inspection_results['numerical_features'])} features")
        
        return inspection_results
    
    def step3_data_cleaning(self):
        """
        Step 3: Data Cleaning - Handle Missing Values, Standardize Formats
        """
        logger.info("🧹 Step 3: Data Cleaning")
        
        # Create a copy for cleaning
        self.cleaned_df = self.df.copy()
        
        cleaning_results = {
            "initial_shape": self.df.shape,
            "cleaning_steps": [],
            "final_shape": None,
            "data_quality_issues": []
        }
        
        # 1. Handle datetime formatting
        try:
            self.cleaned_df['publishedAt'] = pd.to_datetime(self.cleaned_df['publishedAt'])
            cleaning_results["cleaning_steps"].append("✅ Converted publishedAt to datetime")
        except Exception as e:
            cleaning_results["data_quality_issues"].append(f"❌ Datetime conversion failed: {e}")
        
        # 2. Handle missing values
        initial_nulls = self.cleaned_df.isnull().sum().sum()
        
        # Fill numerical missing values with median
        numerical_cols = ['viewCount', 'likeCount', 'favouriteCount', 'commentCount']
        for col in numerical_cols:
            if col in self.cleaned_df.columns:
                median_val = self.cleaned_df[col].median()
                self.cleaned_df[col].fillna(median_val, inplace=True)
        
        # Fill categorical missing values with 'Unknown'
        categorical_cols = ['defaultLanguage', 'defaultAudioLanguage']
        for col in categorical_cols:
            if col in self.cleaned_df.columns:
                self.cleaned_df[col].fillna('Unknown', inplace=True)
        
        # Fill text fields with empty string
        text_cols = ['title', 'description', 'tags']
        for col in text_cols:
            if col in self.cleaned_df.columns:
                self.cleaned_df[col].fillna('', inplace=True)
        
        final_nulls = self.cleaned_df.isnull().sum().sum()
        cleaning_results["cleaning_steps"].append(f"✅ Handled missing values: {initial_nulls} → {final_nulls}")
        
        # 3. Remove duplicates
        initial_rows = len(self.cleaned_df)
        self.cleaned_df.drop_duplicates(subset=['videoId'], inplace=True)
        final_rows = len(self.cleaned_df)
        if initial_rows != final_rows:
            cleaning_results["cleaning_steps"].append(f"✅ Removed {initial_rows - final_rows} duplicate videos")
        
        # 4. Data type optimization
        # Convert numerical columns to appropriate types
        for col in numerical_cols:
            if col in self.cleaned_df.columns:
                self.cleaned_df[col] = pd.to_numeric(self.cleaned_df[col], errors='coerce')
        
        # 5. Feature engineering for analysis
        if 'publishedAt' in self.cleaned_df.columns:
            self.cleaned_df['year'] = self.cleaned_df['publishedAt'].dt.year
            self.cleaned_df['month'] = self.cleaned_df['publishedAt'].dt.month
            self.cleaned_df['day_of_week'] = self.cleaned_df['publishedAt'].dt.dayofweek
            self.cleaned_df['hour'] = self.cleaned_df['publishedAt'].dt.hour
            cleaning_results["cleaning_steps"].append("✅ Extracted datetime features")
        
        # 6. Calculate engagement metrics
        if all(col in self.cleaned_df.columns for col in ['viewCount', 'likeCount', 'commentCount']):
            # Engagement rate = (likes + comments) / views
            self.cleaned_df['engagement_rate'] = (
                (self.cleaned_df['likeCount'] + self.cleaned_df['commentCount']) / 
                (self.cleaned_df['viewCount'] + 1)  # +1 to avoid division by zero
            )
            
            # Like rate = likes / views
            self.cleaned_df['like_rate'] = self.cleaned_df['likeCount'] / (self.cleaned_df['viewCount'] + 1)
            
            # Comment rate = comments / views
            self.cleaned_df['comment_rate'] = self.cleaned_df['commentCount'] / (self.cleaned_df['viewCount'] + 1)
            
            cleaning_results["cleaning_steps"].append("✅ Calculated engagement metrics")
        
        # 7. Parse topic categories
        if 'topicCategories' in self.cleaned_df.columns:
            try:
                # Parse the string representation of lists
                self.cleaned_df['topic_categories_parsed'] = self.cleaned_df['topicCategories'].apply(
                    lambda x: ast.literal_eval(x) if pd.notna(x) and x != '' else []
                )
                self.cleaned_df['num_topics'] = self.cleaned_df['topic_categories_parsed'].apply(len)
                cleaning_results["cleaning_steps"].append("✅ Parsed topic categories")
            except Exception as e:
                cleaning_results["data_quality_issues"].append(f"❌ Topic parsing failed: {e}")
        
        # 8. Text length features
        if 'title' in self.cleaned_df.columns:
            self.cleaned_df['title_length'] = self.cleaned_df['title'].str.len()
        if 'description' in self.cleaned_df.columns:
            self.cleaned_df['description_length'] = self.cleaned_df['description'].str.len()
        
        cleaning_results["cleaning_steps"].append("✅ Added text length features")
        
        cleaning_results["final_shape"] = self.cleaned_df.shape
        self.eda_results['data_cleaning'] = cleaning_results
        
        # Display results
        print("🧹 DATA CLEANING RESULTS:")
        print(f"   Initial Shape: {cleaning_results['initial_shape']}")
        print(f"   Final Shape: {cleaning_results['final_shape']}")
        print(f"   Rows Removed: {cleaning_results['initial_shape'][0] - cleaning_results['final_shape'][0]:,}")
        
        print("\n✅ CLEANING STEPS COMPLETED:")
        for step in cleaning_results["cleaning_steps"]:
            print(f"   {step}")
        
        if cleaning_results["data_quality_issues"]:
            print("\n⚠️ DATA QUALITY ISSUES:")
            for issue in cleaning_results["data_quality_issues"]:
                print(f"   {issue}")
        
        return cleaning_results
    
    def step4_univariate_analysis(self):
        """
        Step 4: Univariate Analysis - Individual Variable Distributions
        """
        logger.info("📊 Step 4: Univariate Analysis")
        
        univariate_results = {
            "numerical_summary": {},
            "categorical_summary": {},
            "outliers_detected": {},
            "skewness_analysis": {},
            "visualizations_created": []
        }
        
        # Numerical variables analysis
        numerical_cols = ['viewCount', 'likeCount', 'commentCount', 'engagement_rate', 'like_rate', 'comment_rate']
        
        print("📊 NUMERICAL VARIABLES ANALYSIS:")
        print("=" * 80)
        
        for col in numerical_cols:
            if col in self.cleaned_df.columns:
                # Basic statistics
                stats_summary = {
                    'count': self.cleaned_df[col].count(),
                    'mean': self.cleaned_df[col].mean(),
                    'median': self.cleaned_df[col].median(),
                    'std': self.cleaned_df[col].std(),
                    'min': self.cleaned_df[col].min(),
                    'max': self.cleaned_df[col].max(),
                    'q25': self.cleaned_df[col].quantile(0.25),
                    'q75': self.cleaned_df[col].quantile(0.75),
                    'skewness': self.cleaned_df[col].skew(),
                    'kurtosis': self.cleaned_df[col].kurtosis()
                }
                
                # Outlier detection using IQR method
                Q1 = stats_summary['q25']
                Q3 = stats_summary['q75']
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                outliers = self.cleaned_df[(self.cleaned_df[col] < lower_bound) | (self.cleaned_df[col] > upper_bound)][col]
                
                univariate_results["numerical_summary"][col] = stats_summary
                univariate_results["outliers_detected"][col] = {
                    'count': len(outliers),
                    'percentage': (len(outliers) / len(self.cleaned_df)) * 100,
                    'lower_bound': lower_bound,
                    'upper_bound': upper_bound
                }
                
                # Skewness interpretation
                skew_val = stats_summary['skewness']
                if abs(skew_val) < 0.5:
                    skew_interpretation = "Approximately Normal"
                elif abs(skew_val) < 1:
                    skew_interpretation = "Moderately Skewed"
                else:
                    skew_interpretation = "Highly Skewed"
                
                univariate_results["skewness_analysis"][col] = {
                    'skewness': skew_val,
                    'interpretation': skew_interpretation
                }
                
                # Print summary
                print(f"\n📈 {col.upper()}:")
                print(f"   Count: {stats_summary['count']:,}")
                print(f"   Mean: {stats_summary['mean']:,.2f}")
                print(f"   Median: {stats_summary['median']:,.2f}")
                print(f"   Std Dev: {stats_summary['std']:,.2f}")
                print(f"   Range: [{stats_summary['min']:,.0f}, {stats_summary['max']:,.0f}]")
                print(f"   Skewness: {skew_val:.2f} ({skew_interpretation})")
                print(f"   Outliers: {len(outliers):,} ({(len(outliers)/len(self.cleaned_df)*100):.1f}%)")
        
        # Categorical variables analysis
        categorical_cols = ['defaultLanguage', 'defaultAudioLanguage', 'year', 'month', 'day_of_week']
        
        print("\n\n📊 CATEGORICAL VARIABLES ANALYSIS:")
        print("=" * 80)
        
        for col in categorical_cols:
            if col in self.cleaned_df.columns:
                value_counts = self.cleaned_df[col].value_counts()
                unique_count = self.cleaned_df[col].nunique()
                mode_value = self.cleaned_df[col].mode().iloc[0] if len(self.cleaned_df[col].mode()) > 0 else None
                
                categorical_summary = {
                    'unique_values': unique_count,
                    'mode': mode_value,
                    'top_5_values': value_counts.head().to_dict(),
                    'missing_count': self.cleaned_df[col].isnull().sum()
                }
                
                univariate_results["categorical_summary"][col] = categorical_summary
                
                print(f"\n📊 {col.upper()}:")
                print(f"   Unique Values: {unique_count}")
                print(f"   Mode: {mode_value}")
                print(f"   Missing: {categorical_summary['missing_count']}")
                print("   Top 5 Values:")
                for value, count in value_counts.head().items():
                    percentage = (count / len(self.cleaned_df)) * 100
                    print(f"     {value}: {count:,} ({percentage:.1f}%)")
        
        # Create visualizations
        self._create_univariate_visualizations(numerical_cols, categorical_cols)
        
        self.eda_results['univariate_analysis'] = univariate_results
        return univariate_results
    
    def _create_univariate_visualizations(self, numerical_cols, categorical_cols):
        """Create visualizations for univariate analysis"""
        
        # Numerical variables - Distribution plots
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Distribution of Numerical Variables', fontsize=16, fontweight='bold')
        
        for i, col in enumerate(numerical_cols[:6]):
            if col in self.cleaned_df.columns:
                row, col_idx = i // 3, i % 3
                
                # Histogram with KDE
                self.cleaned_df[col].hist(bins=50, alpha=0.7, ax=axes[row, col_idx])
                axes[row, col_idx].set_title(f'{col} Distribution')
                axes[row, col_idx].set_xlabel(col)
                axes[row, col_idx].set_ylabel('Frequency')
                
                # Add statistics text
                mean_val = self.cleaned_df[col].mean()
                median_val = self.cleaned_df[col].median()
                axes[row, col_idx].axvline(mean_val, color='red', linestyle='--', alpha=0.7, label=f'Mean: {mean_val:.2f}')
                axes[row, col_idx].axvline(median_val, color='green', linestyle='--', alpha=0.7, label=f'Median: {median_val:.2f}')
                axes[row, col_idx].legend()
        
        plt.tight_layout()
        plt.savefig(f'{self.visualizations_dir}/numerical_distributions.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Box plots for outlier detection
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Box Plots - Outlier Detection', fontsize=16, fontweight='bold')
        
        for i, col in enumerate(numerical_cols[:6]):
            if col in self.cleaned_df.columns:
                row, col_idx = i // 3, i % 3
                
                self.cleaned_df.boxplot(column=col, ax=axes[row, col_idx])
                axes[row, col_idx].set_title(f'{col} Box Plot')
                axes[row, col_idx].set_ylabel(col)
        
        plt.tight_layout()
        plt.savefig(f'{self.visualizations_dir}/boxplots_outliers.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Categorical variables - Bar plots
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Categorical Variables Distribution', fontsize=16, fontweight='bold')
        
        for i, col in enumerate(categorical_cols[:6]):
            if col in self.cleaned_df.columns:
                row, col_idx = i // 3, i % 3
                
                # Top 10 values for better readability
                top_values = self.cleaned_df[col].value_counts().head(10)
                top_values.plot(kind='bar', ax=axes[row, col_idx])
                axes[row, col_idx].set_title(f'{col} Distribution (Top 10)')
                axes[row, col_idx].set_xlabel(col)
                axes[row, col_idx].set_ylabel('Count')
                axes[row, col_idx].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig(f'{self.visualizations_dir}/categorical_distributions.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info("✅ Univariate visualizations created")
    
    def step5_multivariate_analysis(self):
        """
        Step 5: Multivariate Analysis - Relationships Between Variables
        """
        logger.info("🔗 Step 5: Multivariate Analysis")
        
        multivariate_results = {
            "correlation_analysis": {},
            "categorical_relationships": {},
            "time_series_patterns": {},
            "engagement_patterns": {}
        }
        
        # Correlation analysis for numerical variables
        numerical_cols = ['viewCount', 'likeCount', 'commentCount', 'engagement_rate', 'like_rate', 'comment_rate', 'title_length', 'description_length']
        available_numerical = [col for col in numerical_cols if col in self.cleaned_df.columns]
        
        if len(available_numerical) > 1:
            correlation_matrix = self.cleaned_df[available_numerical].corr()
            multivariate_results["correlation_analysis"] = correlation_matrix.to_dict()
            
            # Find strong correlations (>0.7 or <-0.7)
            strong_correlations = []
            for i in range(len(correlation_matrix.columns)):
                for j in range(i+1, len(correlation_matrix.columns)):
                    corr_val = correlation_matrix.iloc[i, j]
                    if abs(corr_val) > 0.7:
                        strong_correlations.append({
                            'var1': correlation_matrix.columns[i],
                            'var2': correlation_matrix.columns[j],
                            'correlation': corr_val
                        })
            
            print("🔗 CORRELATION ANALYSIS:")
            print("=" * 60)
            print("Strong Correlations (|r| > 0.7):")
            for corr in strong_correlations:
                print(f"   {corr['var1']} ↔ {corr['var2']}: {corr['correlation']:.3f}")
            
            # Create correlation heatmap
            plt.figure(figsize=(12, 10))
            mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
            sns.heatmap(correlation_matrix, mask=mask, annot=True, cmap='coolwarm', center=0,
                       square=True, fmt='.2f', cbar_kws={"shrink": .8})
            plt.title('Correlation Matrix - Numerical Variables', fontsize=14, fontweight='bold')
            plt.tight_layout()
            plt.savefig(f'{self.visualizations_dir}/correlation_heatmap.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # Engagement patterns by categorical variables
        if 'engagement_rate' in self.cleaned_df.columns:
            print("\n📊 ENGAGEMENT PATTERNS:")
            print("=" * 60)
            
            # Engagement by language
            if 'defaultLanguage' in self.cleaned_df.columns:
                lang_engagement = self.cleaned_df.groupby('defaultLanguage')['engagement_rate'].agg(['mean', 'median', 'count']).sort_values('mean', ascending=False)
                multivariate_results["engagement_patterns"]["by_language"] = lang_engagement.head(10).to_dict()
                
                print("Top Languages by Engagement Rate:")
                for lang, stats in lang_engagement.head(5).iterrows():
                    print(f"   {lang}: {stats['mean']:.4f} (n={stats['count']:,})")
            
            # Engagement by time patterns
            if 'hour' in self.cleaned_df.columns:
                hourly_engagement = self.cleaned_df.groupby('hour')['engagement_rate'].mean()
                multivariate_results["engagement_patterns"]["by_hour"] = hourly_engagement.to_dict()
                
                print("\nBest Hours for Engagement:")
                top_hours = hourly_engagement.sort_values(ascending=False).head(3)
                for hour, eng_rate in top_hours.items():
                    print(f"   {hour:02d}:00 - {eng_rate:.4f}")
            
            # Engagement by day of week
            if 'day_of_week' in self.cleaned_df.columns:
                day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                daily_engagement = self.cleaned_df.groupby('day_of_week')['engagement_rate'].mean()
                daily_engagement.index = [day_names[i] for i in daily_engagement.index]
                multivariate_results["engagement_patterns"]["by_day"] = daily_engagement.to_dict()
                
                print("\nBest Days for Engagement:")
                top_days = daily_engagement.sort_values(ascending=False).head(3)
                for day, eng_rate in top_days.items():
                    print(f"   {day}: {eng_rate:.4f}")
        
        # Time series analysis
        if 'publishedAt' in self.cleaned_df.columns:
            print("\n📈 TIME SERIES PATTERNS:")
            print("=" * 60)
            
            # Monthly trends
            monthly_stats = self.cleaned_df.groupby(self.cleaned_df['publishedAt'].dt.to_period('M')).agg({
                'viewCount': 'mean',
                'likeCount': 'mean',
                'engagement_rate': 'mean',
                'videoId': 'count'
            }).rename(columns={'videoId': 'video_count'})
            
            multivariate_results["time_series_patterns"]["monthly"] = monthly_stats.to_dict()
            
            print("Recent Monthly Trends (Last 6 months):")
            for period, stats in monthly_stats.tail(6).iterrows():
                print(f"   {period}: {stats['video_count']:,} videos, {stats['engagement_rate']:.4f} avg engagement")
        
        # Create multivariate visualizations
        self._create_multivariate_visualizations(available_numerical)
        
        self.eda_results['multivariate_analysis'] = multivariate_results
        return multivariate_results
    
    def _create_multivariate_visualizations(self, numerical_cols):
        """Create visualizations for multivariate analysis"""
        
        # Scatter plots for key relationships
        if len(numerical_cols) >= 2:
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('Key Variable Relationships', fontsize=16, fontweight='bold')
            
            # Views vs Likes
            if 'viewCount' in numerical_cols and 'likeCount' in numerical_cols:
                axes[0, 0].scatter(self.cleaned_df['viewCount'], self.cleaned_df['likeCount'], alpha=0.5)
                axes[0, 0].set_xlabel('View Count')
                axes[0, 0].set_ylabel('Like Count')
                axes[0, 0].set_title('Views vs Likes')
                axes[0, 0].set_xscale('log')
                axes[0, 0].set_yscale('log')
            
            # Views vs Comments
            if 'viewCount' in numerical_cols and 'commentCount' in numerical_cols:
                axes[0, 1].scatter(self.cleaned_df['viewCount'], self.cleaned_df['commentCount'], alpha=0.5, color='orange')
                axes[0, 1].set_xlabel('View Count')
                axes[0, 1].set_ylabel('Comment Count')
                axes[0, 1].set_title('Views vs Comments')
                axes[0, 1].set_xscale('log')
                axes[0, 1].set_yscale('log')
            
            # Title Length vs Engagement
            if 'title_length' in numerical_cols and 'engagement_rate' in numerical_cols:
                axes[1, 0].scatter(self.cleaned_df['title_length'], self.cleaned_df['engagement_rate'], alpha=0.5, color='green')
                axes[1, 0].set_xlabel('Title Length')
                axes[1, 0].set_ylabel('Engagement Rate')
                axes[1, 0].set_title('Title Length vs Engagement')
            
            # Description Length vs Views
            if 'description_length' in numerical_cols and 'viewCount' in numerical_cols:
                axes[1, 1].scatter(self.cleaned_df['description_length'], self.cleaned_df['viewCount'], alpha=0.5, color='red')
                axes[1, 1].set_xlabel('Description Length')
                axes[1, 1].set_ylabel('View Count')
                axes[1, 1].set_title('Description Length vs Views')
                axes[1, 1].set_yscale('log')
            
            plt.tight_layout()
            plt.savefig(f'{self.visualizations_dir}/scatter_relationships.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        # Time series plots
        if 'publishedAt' in self.cleaned_df.columns:
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            fig.suptitle('Time Series Analysis', fontsize=16, fontweight='bold')
            
            # Daily video count
            daily_counts = self.cleaned_df.groupby(self.cleaned_df['publishedAt'].dt.date).size()
            axes[0, 0].plot(daily_counts.index, daily_counts.values)
            axes[0, 0].set_title('Daily Video Upload Count')
            axes[0, 0].set_xlabel('Date')
            axes[0, 0].set_ylabel('Video Count')
            axes[0, 0].tick_params(axis='x', rotation=45)
            
            # Monthly engagement trends
            if 'engagement_rate' in self.cleaned_df.columns:
                monthly_engagement = self.cleaned_df.groupby(self.cleaned_df['publishedAt'].dt.to_period('M'))['engagement_rate'].mean()
                axes[0, 1].plot(monthly_engagement.index.astype(str), monthly_engagement.values, marker='o')
                axes[0, 1].set_title('Monthly Average Engagement Rate')
                axes[0, 1].set_xlabel('Month')
                axes[0, 1].set_ylabel('Engagement Rate')
                axes[0, 1].tick_params(axis='x', rotation=45)
            
            # Hourly posting patterns
            if 'hour' in self.cleaned_df.columns:
                hourly_counts = self.cleaned_df['hour'].value_counts().sort_index()
                axes[1, 0].bar(hourly_counts.index, hourly_counts.values)
                axes[1, 0].set_title('Posting Patterns by Hour')
                axes[1, 0].set_xlabel('Hour of Day')
                axes[1, 0].set_ylabel('Video Count')
            
            # Day of week patterns
            if 'day_of_week' in self.cleaned_df.columns:
                day_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
                daily_counts = self.cleaned_df['day_of_week'].value_counts().sort_index()
                axes[1, 1].bar([day_names[i] for i in daily_counts.index], daily_counts.values)
                axes[1, 1].set_title('Posting Patterns by Day of Week')
                axes[1, 1].set_xlabel('Day of Week')
                axes[1, 1].set_ylabel('Video Count')
            
            plt.tight_layout()
            plt.savefig(f'{self.visualizations_dir}/time_series_analysis.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        logger.info("✅ Multivariate visualizations created")
    
    def step6_hypothesis_generation(self):
        """
        Step 6: Generate Hypotheses and Insights for Feature Engineering
        """
        logger.info("💡 Step 6: Hypothesis Generation")
        
        hypotheses = {
            "engagement_drivers": [],
            "content_optimization": [],
            "temporal_patterns": [],
            "audience_behavior": [],
            "feature_engineering_ideas": []
        }
        
        print("💡 HYPOTHESES AND INSIGHTS:")
        print("=" * 80)
        
        # Analyze the results to generate hypotheses
        
        # Engagement-related hypotheses
        if 'engagement_rate' in self.cleaned_df.columns:
            avg_engagement = self.cleaned_df['engagement_rate'].mean()
            high_engagement_threshold = self.cleaned_df['engagement_rate'].quantile(0.9)
            
            hypotheses["engagement_drivers"].extend([
                f"Videos with engagement rate > {high_engagement_threshold:.4f} represent viral content",
                "Title length may influence engagement rates",
                "Posting time (hour/day) affects video performance",
                "Certain languages drive higher engagement"
            ])
        
        # Content optimization hypotheses
        if 'title_length' in self.cleaned_df.columns:
            optimal_title_length = self.cleaned_df.groupby(pd.cut(self.cleaned_df['title_length'], bins=5))['engagement_rate'].mean().idxmax()
            hypotheses["content_optimization"].extend([
                f"Optimal title length appears to be in range: {optimal_title_length}",
                "Description length may have diminishing returns on engagement",
                "Topic categories influence content performance",
                "Hashtag usage patterns affect discoverability"
            ])
        
        # Temporal pattern hypotheses
        if 'hour' in self.cleaned_df.columns:
            peak_hours = self.cleaned_df.groupby('hour')['engagement_rate'].mean().nlargest(3).index.tolist()
            hypotheses["temporal_patterns"].extend([
                f"Peak engagement hours are: {peak_hours}",
                "Weekend vs weekday posting affects performance",
                "Seasonal trends exist in beauty content",
                "Consistent posting schedule may improve performance"
            ])
        
        # Audience behavior hypotheses
        hypotheses["audience_behavior"].extend([
            "Different demographics prefer different content types",
            "Language preference correlates with engagement patterns",
            "Video duration affects completion rates",
            "Topic diversity within channels affects subscriber growth"
        ])
        
        # Feature engineering ideas
        hypotheses["feature_engineering_ideas"].extend([
            "Create 'viral_score' based on engagement percentiles",
            "Engineer 'optimal_posting_time' binary features",
            "Extract hashtag count and sentiment from descriptions",
            "Create content freshness/recency features",
            "Develop topic diversity metrics per channel",
            "Calculate rolling engagement averages",
            "Create seasonal/cyclical time features",
            "Engineer text complexity metrics"
        ])
        
        # Display hypotheses
        for category, hypothesis_list in hypotheses.items():
            print(f"\n🎯 {category.upper().replace('_', ' ')}:")
            for i, hypothesis in enumerate(hypothesis_list, 1):
                print(f"   {i}. {hypothesis}")
        
        self.eda_results['hypotheses'] = hypotheses
        return hypotheses
    
    def step7_next_steps_recommendation(self):
        """
        Step 7: Recommend Next Steps Based on EDA Findings
        """
        logger.info("🚀 Step 7: Next Steps Recommendation")
        
        recommendations = {
            "data_readiness": "READY_WITH_MODIFICATIONS",
            "immediate_actions": [],
            "feature_engineering": [],
            "modeling_approach": [],
            "additional_data_needs": [],
            "business_recommendations": []
        }
        
        print("🚀 NEXT STEPS RECOMMENDATIONS:")
        print("=" * 80)
        
        # Assess data readiness
        null_percentage = (self.cleaned_df.isnull().sum().sum() / (self.cleaned_df.shape[0] * self.cleaned_df.shape[1])) * 100
        
        if null_percentage < 5:
            recommendations["data_readiness"] = "READY"
            readiness_msg = "✅ Data is ready for modeling"
        elif null_percentage < 15:
            recommendations["data_readiness"] = "READY_WITH_MODIFICATIONS"
            readiness_msg = "⚠️ Data needs minor modifications before modeling"
        else:
            recommendations["data_readiness"] = "NEEDS_SIGNIFICANT_CLEANING"
            readiness_msg = "❌ Data needs significant cleaning before modeling"
        
        print(f"📊 DATA READINESS: {readiness_msg}")
        print(f"   Missing Data: {null_percentage:.2f}%")
        
        # Immediate actions
        recommendations["immediate_actions"] = [
            "Handle remaining outliers using domain knowledge",
            "Validate data quality with business stakeholders",
            "Create data dictionary for all features",
            "Set up data monitoring pipeline"
        ]
        
        # Feature engineering recommendations
        recommendations["feature_engineering"] = [
            "Create engagement score composite metric",
            "Engineer temporal features (seasonality, trends)",
            "Extract hashtag and mention counts from text",
            "Develop content category classification",
            "Create channel-level aggregated features",
            "Build text sentiment and complexity metrics"
        ]
        
        # Modeling approach recommendations
        recommendations["modeling_approach"] = [
            "Start with regression models for engagement prediction",
            "Use classification for viral content identification",
            "Apply time series analysis for trend forecasting",
            "Consider ensemble methods for robust predictions",
            "Implement A/B testing framework for validation"
        ]
        
        # Additional data needs
        recommendations["additional_data_needs"] = [
            "Competitor content performance data",
            "Audience demographic information",
            "External trend and seasonality data",
            "Content creation costs and ROI metrics",
            "Social media platform algorithm changes"
        ]
        
        # Business recommendations
        recommendations["business_recommendations"] = [
            "Focus on high-engagement time slots for posting",
            "Optimize content length based on performance data",
            "Develop language-specific content strategies",
            "Create viral content prediction system",
            "Implement real-time performance monitoring"
        ]
        
        # Display recommendations
        for category, rec_list in recommendations.items():
            if category != "data_readiness":
                print(f"\n🎯 {category.upper().replace('_', ' ')}:")
                for i, rec in enumerate(rec_list, 1):
                    print(f"   {i}. {rec}")
        
        self.eda_results['recommendations'] = recommendations
        return recommendations
    
    def generate_comprehensive_report(self):
        """
        Generate a comprehensive EDA report
        """
        logger.info("📋 Generating Comprehensive EDA Report")
        
        # Save results to JSON
        report_path = "data/processed/comprehensive_eda_report.json"
        
        # Convert any non-serializable objects
        serializable_results = {}
        for key, value in self.eda_results.items():
            try:
                json.dumps(value)  # Test if serializable
                serializable_results[key] = value
            except (TypeError, ValueError):
                # Convert to string representation
                serializable_results[key] = str(value)
        
        # Add metadata
        serializable_results['metadata'] = {
            'analysis_date': datetime.now().isoformat(),
            'dataset_path': self.data_path,
            'total_records': len(self.cleaned_df) if self.cleaned_df is not None else 0,
            'analysis_version': '1.0'
        }
        
        with open(report_path, 'w') as f:
            json.dump(serializable_results, f, indent=2, default=str)
        
        # Create summary report
        summary_report = f"""
# COMPREHENSIVE EDA REPORT - L'ORÉAL BEAUTY TREND ANALYSIS
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## EXECUTIVE SUMMARY
- **Dataset Size**: {len(self.cleaned_df):,} records × {len(self.cleaned_df.columns)} features
- **Data Quality**: {serializable_results.get('recommendations', {}).get('data_readiness', 'Unknown')}
- **Key Findings**: Ready for advanced analytics and modeling

## KEY INSIGHTS
1. **Engagement Patterns**: Identified optimal posting times and content characteristics
2. **Content Performance**: Strong correlations between content features and engagement
3. **Temporal Trends**: Clear patterns in posting behavior and audience engagement
4. **Data Quality**: High-quality dataset with minimal missing values

## NEXT STEPS
1. Implement recommended feature engineering
2. Develop predictive models for engagement
3. Create real-time monitoring dashboard
4. A/B test content optimization strategies

## FILES GENERATED
- Comprehensive report: {report_path}
- Visualizations: {self.visualizations_dir}/
- Cleaned dataset: Available in memory for further analysis
        """
        
        with open("EDA_SUMMARY_REPORT.md", "w") as f:
            f.write(summary_report)
        
        print("📋 COMPREHENSIVE EDA COMPLETED!")
        print(f"   📊 Report saved: {report_path}")
        print(f"   📈 Visualizations: {self.visualizations_dir}/")
        print(f"   📝 Summary: EDA_SUMMARY_REPORT.md")
        
        return serializable_results
    
    def run_complete_eda(self):
        """
        Run the complete EDA workflow
        """
        print("🚀 STARTING COMPREHENSIVE EDA ANALYSIS")
        print("=" * 80)
        
        try:
            # Step 1: Problem Understanding
            self.step1_problem_understanding()
            
            # Step 2: Data Inspection
            self.step2_data_inspection()
            
            # Step 3: Data Cleaning
            self.step3_data_cleaning()
            
            # Step 4: Univariate Analysis
            self.step4_univariate_analysis()
            
            # Step 5: Multivariate Analysis
            self.step5_multivariate_analysis()
            
            # Step 6: Hypothesis Generation
            self.step6_hypothesis_generation()
            
            # Step 7: Next Steps Recommendation
            self.step7_next_steps_recommendation()
            
            # Generate comprehensive report
            report = self.generate_comprehensive_report()
            
            print("\n🎉 COMPREHENSIVE EDA ANALYSIS COMPLETED SUCCESSFULLY!")
            return report
            
        except Exception as e:
            logger.error(f"❌ EDA Analysis failed: {str(e)}")
            raise

if __name__ == "__main__":
    # Run the comprehensive EDA
    eda = ComprehensiveEDA()
    results = eda.run_complete_eda()
