#!/usr/bin/env python3
"""
L'Oréal Trend Analysis - Phase 1: Data Foundation
DataProcessor class for comprehensive data cleaning and feature engineering
"""

import pandas as pd
import numpy as np
import re
import os
from datetime import datetime
import pytz
from typing import Dict, List, Tuple, Optional
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataProcessor:
    """
    Comprehensive data processing pipeline for L'Oréal trend analysis.
    Handles data loading, cleaning, feature engineering, and quality reporting.
    """
    
    def __init__(self, data_path: str = "data/raw/main_dataset.csv"):
        """Initialize DataProcessor with data path"""
        self.data_path = data_path
        self.df = None
        self.original_shape = None
        self.processed_df = None
        self.quality_report = {}
        
        # Ensure processed directory exists
        os.makedirs("data/processed", exist_ok=True)
        
        logger.info("🚀 DataProcessor initialized for Phase 1: Data Foundation")
    
    def load_and_inspect(self) -> pd.DataFrame:
        """
        Story 1.1: Data Inspector
        Load dataset and generate comprehensive quality report
        """
        logger.info("📊 Starting data loading and inspection...")
        
        try:
            # Load dataset with error handling
            self.df = pd.read_csv(self.data_path)
            self.original_shape = self.df.shape
            
            logger.info(f"✅ Dataset loaded successfully: {self.original_shape[0]:,} rows × {self.original_shape[1]} columns")
            
            # Generate comprehensive quality report
            self.quality_report = {
                'dataset_info': {
                    'file_path': self.data_path,
                    'shape': self.original_shape,
                    'columns': list(self.df.columns),
                    'data_types': self.df.dtypes.to_dict(),
                    'memory_usage_mb': self.df.memory_usage(deep=True).sum() / 1024 / 1024
                },
                'data_quality': {
                    'missing_values': self.df.isnull().sum().to_dict(),
                    'missing_percentage': (self.df.isnull().sum() / len(self.df) * 100).to_dict(),
                    'duplicate_rows': self.df.duplicated().sum(),
                    'duplicate_percentage': self.df.duplicated().sum() / len(self.df) * 100
                },
                'numeric_statistics': {}
            }
            
            # Generate statistics for numeric columns
            numeric_cols = self.df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                self.quality_report['numeric_statistics'][col] = {
                    'mean': self.df[col].mean(),
                    'median': self.df[col].median(),
                    'std': self.df[col].std(),
                    'min': self.df[col].min(),
                    'max': self.df[col].max(),
                    'zeros': (self.df[col] == 0).sum(),
                    'outliers_iqr': self._detect_outliers_iqr(self.df[col])
                }
            
            # Save inspection report
            self._save_inspection_report()
            
            logger.info("✅ Data inspection completed successfully")
            return self.df
            
        except Exception as e:
            logger.error(f"❌ Error loading dataset: {str(e)}")
            raise
    
    def standardize_timestamps(self) -> pd.DataFrame:
        """
        Story 1.2: Timestamp Standardizer
        Convert all timestamps to Asia/Kuala_Lumpur timezone
        """
        logger.info("🕐 Starting timestamp standardization...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_and_inspect() first.")
        
        # Define target timezone
        target_tz = pytz.timezone('Asia/Kuala_Lumpur')
        timestamp_cols = []
        
        # Auto-detect timestamp columns
        potential_timestamp_cols = ['publishedat', 'created_at', 'timestamp', 'date', 'published_at']
        
        for col in self.df.columns:
            if any(ts_col in col.lower() for ts_col in potential_timestamp_cols):
                timestamp_cols.append(col)
        
        logger.info(f"📅 Found timestamp columns: {timestamp_cols}")
        
        processed_count = 0
        for col in timestamp_cols:
            try:
                # Convert to datetime with error handling
                self.df[col] = pd.to_datetime(self.df[col], errors='coerce')
                
                # Handle timezone conversion
                if self.df[col].dt.tz is None:
                    # Naive timestamps - assume UTC and convert
                    self.df[col] = self.df[col].dt.tz_localize('UTC').dt.tz_convert(target_tz)
                else:
                    # Already timezone-aware - convert to target
                    self.df[col] = self.df[col].dt.tz_convert(target_tz)
                
                processed_count += 1
                logger.info(f"✅ Processed timestamp column: {col}")
                
            except Exception as e:
                logger.warning(f"⚠️ Could not process timestamp column {col}: {str(e)}")
        
        logger.info(f"✅ Timestamp standardization completed: {processed_count} columns processed")
        return self.df
    
    def extract_hashtags(self) -> pd.DataFrame:
        """
        Story 1.3: Hashtag Extraction Engine
        Extract hashtags from all text fields and create unified format
        """
        logger.info("🏷️ Starting hashtag extraction...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_and_inspect() first.")
        
        # Text columns to search for hashtags
        text_columns = ['title', 'description', 'hashtags', 'caption', 'tags']
        hashtag_pattern = r'(?:#\w+)'
        
        all_hashtags = []
        hashtag_counts = []
        
        for idx, row in self.df.iterrows():
            row_hashtags = set()  # Use set to avoid duplicates within same post
            
            for col in text_columns:
                if col in self.df.columns and pd.notna(row[col]):
                    text = str(row[col])
                    # Extract hashtags using regex
                    hashtags = re.findall(hashtag_pattern, text, re.IGNORECASE)
                    row_hashtags.update([tag.lower() for tag in hashtags])
            
            # Convert to pipe-separated string
            hashtag_list = list(row_hashtags)
            all_hashtags.append('|'.join(hashtag_list) if hashtag_list else '')
            hashtag_counts.append(len(hashtag_list))
        
        # Add new columns
        self.df['combined_hashtags'] = all_hashtags
        self.df['hashtag_count'] = hashtag_counts
        
        # Report statistics
        avg_hashtags = np.mean(hashtag_counts)
        total_unique_hashtags = len(set('|'.join(all_hashtags).split('|'))) - 1  # -1 for empty string
        
        logger.info(f"✅ Hashtag extraction completed:")
        logger.info(f"   📊 Average hashtags per post: {avg_hashtags:.2f}")
        logger.info(f"   🏷️ Total unique hashtags: {total_unique_hashtags:,}")
        
        return self.df
    
    def calculate_engagement_metrics(self) -> pd.DataFrame:
        """
        Story 1.4: Engagement Feature Engineer
        Calculate engagement rates and performance metrics
        """
        logger.info("📈 Starting engagement metrics calculation...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_and_inspect() first.")
        
        # Auto-detect engagement columns
        engagement_cols = {
            'views': ['viewCount', 'views', 'view_count'],
            'likes': ['likeCount', 'likes', 'like_count'],
            'comments': ['commentCount', 'comments', 'comment_count'],
            'shares': ['shareCount', 'shares', 'share_count'],
            'subscribers': ['subscriberCount', 'subscribers', 'subscriber_count']
        }
        
        detected_cols = {}
        for metric, possible_names in engagement_cols.items():
            for col_name in possible_names:
                if col_name in self.df.columns:
                    detected_cols[metric] = col_name
                    break
        
        logger.info(f"📊 Detected engagement columns: {detected_cols}")
        
        # Calculate engagement rate (likes / views)
        if 'likes' in detected_cols and 'views' in detected_cols:
            likes_col = detected_cols['likes']
            views_col = detected_cols['views']
            
            # Handle division by zero gracefully
            self.df['engagement_rate'] = self.df[likes_col] / (self.df[views_col] + 1)
            logger.info("✅ Calculated engagement_rate = likes / (views + 1)")
        
        # Calculate views per subscriber
        if 'views' in detected_cols and 'subscribers' in detected_cols:
            views_col = detected_cols['views']
            subs_col = detected_cols['subscribers']
            
            self.df['views_per_subscriber'] = self.df[views_col] / (self.df[subs_col] + 1)
            logger.info("✅ Calculated views_per_subscriber")
        
        # Report which metrics were created
        new_metrics = [col for col in ['engagement_rate', 'views_per_subscriber'] if col in self.df.columns]
        logger.info(f"✅ Engagement metrics calculation completed: {new_metrics}")
        
        return self.df
    
    def process_duration(self) -> pd.DataFrame:
        """
        Story 1.5: Duration Processor
        Standardize video durations and create categories
        """
        logger.info("⏱️ Starting duration processing...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_and_inspect() first.")
        
        # Auto-detect duration column
        duration_cols = ['contentDuration', 'duration', 'length', 'video_duration']
        duration_col = None
        
        for col in duration_cols:
            if col in self.df.columns:
                duration_col = col
                break
        
        if duration_col is None:
            logger.warning("⚠️ No duration column found")
            return self.df
        
        logger.info(f"⏱️ Processing duration column: {duration_col}")
        
        # Convert various duration formats to seconds
        duration_seconds = []
        
        for duration in self.df[duration_col]:
            try:
                if pd.isna(duration):
                    duration_seconds.append(np.nan)
                    continue
                
                duration_str = str(duration)
                
                # Handle ISO 8601 duration format (PT1M30S)
                if duration_str.startswith('PT'):
                    seconds = self._parse_iso_duration(duration_str)
                # Handle MM:SS or HH:MM:SS format
                elif ':' in duration_str:
                    parts = duration_str.split(':')
                    if len(parts) == 2:  # MM:SS
                        seconds = int(parts[0]) * 60 + int(parts[1])
                    elif len(parts) == 3:  # HH:MM:SS
                        seconds = int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
                    else:
                        seconds = np.nan
                # Handle direct seconds
                else:
                    seconds = float(duration_str)
                
                duration_seconds.append(seconds)
                
            except Exception:
                duration_seconds.append(np.nan)
        
        # Add duration in seconds
        self.df['duration_seconds'] = duration_seconds
        
        # Create duration categories
        def categorize_duration(seconds):
            if pd.isna(seconds):
                return 'unknown'
            elif seconds < 30:
                return 'short'
            elif seconds <= 60:
                return 'medium'
            elif seconds <= 180:
                return 'long'
            else:
                return 'very_long'
        
        self.df['duration_category'] = self.df['duration_seconds'].apply(categorize_duration)
        
        # Report distribution
        category_dist = self.df['duration_category'].value_counts()
        logger.info(f"✅ Duration processing completed:")
        for category, count in category_dist.items():
            logger.info(f"   📊 {category}: {count:,} videos")
        
        return self.df
    
    def clean_and_finalize(self) -> pd.DataFrame:
        """
        Story 1.6: Data Quality Guardian
        Remove duplicates, handle outliers, and create final clean dataset
        """
        logger.info("🧹 Starting final data cleaning...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_and_inspect() first.")
        
        initial_rows = len(self.df)
        
        # Identify unique identifier column
        id_columns = ['videoId', 'video_id', 'post_id', 'id', 'url']
        unique_id_col = None
        
        for col in id_columns:
            if col in self.df.columns:
                unique_id_col = col
                break
        
        # Remove duplicates
        if unique_id_col:
            duplicates_before = self.df.duplicated(subset=[unique_id_col]).sum()
            self.df = self.df.drop_duplicates(subset=[unique_id_col], keep='first')
            duplicates_removed = duplicates_before
            logger.info(f"✅ Removed {duplicates_removed:,} duplicate rows based on {unique_id_col}")
        else:
            # Remove exact duplicates
            duplicates_before = self.df.duplicated().sum()
            self.df = self.df.drop_duplicates()
            duplicates_removed = duplicates_before
            logger.info(f"✅ Removed {duplicates_removed:,} exact duplicate rows")
        
        # Handle outliers conservatively (only for obvious data errors)
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        outliers_capped = 0
        
        for col in numeric_cols:
            # Skip engagement metrics (viral content is legitimate)
            if any(keyword in col.lower() for keyword in ['view', 'like', 'comment', 'share', 'engagement']):
                continue
            
            # Apply 5×IQR rule for conservative outlier detection
            Q1 = self.df[col].quantile(0.25)
            Q3 = self.df[col].quantile(0.75)
            IQR = Q3 - Q1
            
            lower_bound = Q1 - 5 * IQR
            upper_bound = Q3 + 5 * IQR
            
            outliers_mask = (self.df[col] < lower_bound) | (self.df[col] > upper_bound)
            outliers_count = outliers_mask.sum()
            
            if outliers_count > 0:
                self.df.loc[outliers_mask, col] = np.nan
                outliers_capped += outliers_count
                logger.info(f"   📊 Capped {outliers_count} extreme outliers in {col}")
        
        # Final statistics
        final_rows = len(self.df)
        rows_removed = initial_rows - final_rows
        
        # Create processed dataframe
        self.processed_df = self.df.copy()
        
        # Save clean dataset
        output_path = "data/processed/clean_data.csv"
        self.processed_df.to_csv(output_path, index=False)
        
        logger.info(f"✅ Data cleaning completed:")
        logger.info(f"   📊 Initial rows: {initial_rows:,}")
        logger.info(f"   📊 Final rows: {final_rows:,}")
        logger.info(f"   📊 Rows removed: {rows_removed:,}")
        logger.info(f"   📊 Outliers capped: {outliers_capped:,}")
        logger.info(f"   💾 Clean dataset saved to: {output_path}")
        
        return self.processed_df
    
    def _detect_outliers_iqr(self, series: pd.Series) -> int:
        """Detect outliers using IQR method"""
        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        return ((series < lower_bound) | (series > upper_bound)).sum()
    
    def _parse_iso_duration(self, duration_str: str) -> float:
        """Parse ISO 8601 duration format (PT1M30S) to seconds"""
        # Remove PT prefix
        duration_str = duration_str[2:]
        
        hours = 0
        minutes = 0
        seconds = 0
        
        # Extract hours
        if 'H' in duration_str:
            h_index = duration_str.index('H')
            hours = int(duration_str[:h_index])
            duration_str = duration_str[h_index + 1:]
        
        # Extract minutes
        if 'M' in duration_str:
            m_index = duration_str.index('M')
            minutes = int(duration_str[:m_index])
            duration_str = duration_str[m_index + 1:]
        
        # Extract seconds
        if 'S' in duration_str:
            s_index = duration_str.index('S')
            seconds = float(duration_str[:s_index])
        
        return hours * 3600 + minutes * 60 + seconds
    
    def _save_inspection_report(self):
        """Save comprehensive data inspection report"""
        report_path = "data/processed/data_inspection_report.txt"
        
        with open(report_path, 'w') as f:
            f.write("L'ORÉAL TREND ANALYSIS - DATA INSPECTION REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Dataset Info
            f.write("DATASET INFORMATION\n")
            f.write("-" * 20 + "\n")
            f.write(f"File Path: {self.quality_report['dataset_info']['file_path']}\n")
            f.write(f"Shape: {self.quality_report['dataset_info']['shape'][0]:,} rows × {self.quality_report['dataset_info']['shape'][1]} columns\n")
            f.write(f"Memory Usage: {self.quality_report['dataset_info']['memory_usage_mb']:.2f} MB\n\n")
            
            # Columns and Data Types
            f.write("COLUMNS AND DATA TYPES\n")
            f.write("-" * 25 + "\n")
            for col, dtype in self.quality_report['dataset_info']['data_types'].items():
                f.write(f"{col}: {dtype}\n")
            f.write("\n")
            
            # Data Quality Issues
            f.write("DATA QUALITY ANALYSIS\n")
            f.write("-" * 22 + "\n")
            f.write(f"Total Duplicate Rows: {self.quality_report['data_quality']['duplicate_rows']:,} ({self.quality_report['data_quality']['duplicate_percentage']:.2f}%)\n\n")
            
            f.write("Missing Values by Column:\n")
            for col, missing_count in self.quality_report['data_quality']['missing_values'].items():
                missing_pct = self.quality_report['data_quality']['missing_percentage'][col]
                f.write(f"  {col}: {missing_count:,} ({missing_pct:.2f}%)\n")
            f.write("\n")
            
            # Numeric Statistics
            if self.quality_report['numeric_statistics']:
                f.write("NUMERIC COLUMN STATISTICS\n")
                f.write("-" * 27 + "\n")
                for col, stats in self.quality_report['numeric_statistics'].items():
                    f.write(f"{col}:\n")
                    f.write(f"  Mean: {stats['mean']:.2f}\n")
                    f.write(f"  Median: {stats['median']:.2f}\n")
                    f.write(f"  Std Dev: {stats['std']:.2f}\n")
                    f.write(f"  Min: {stats['min']:.2f}\n")
                    f.write(f"  Max: {stats['max']:.2f}\n")
                    f.write(f"  Zero Values: {stats['zeros']:,}\n")
                    f.write(f"  Outliers (IQR): {stats['outliers_iqr']:,}\n\n")
        
        logger.info(f"📄 Data inspection report saved to: {report_path}")
    
    def run_full_pipeline(self) -> pd.DataFrame:
        """
        Execute complete Phase 1 data processing pipeline
        """
        logger.info("🚀 Starting complete Phase 1 data processing pipeline...")
        
        try:
            # Execute all processing steps
            self.load_and_inspect()
            self.standardize_timestamps()
            self.extract_hashtags()
            self.calculate_engagement_metrics()
            self.process_duration()
            final_df = self.clean_and_finalize()
            
            logger.info("🎉 Phase 1 data processing pipeline completed successfully!")
            logger.info(f"📊 Final dataset shape: {final_df.shape[0]:,} rows × {final_df.shape[1]} columns")
            
            return final_df
            
        except Exception as e:
            logger.error(f"❌ Pipeline failed: {str(e)}")
            raise

def main():
    """Main execution function for Phase 1"""
    processor = DataProcessor()
    result_df = processor.run_full_pipeline()
    return result_df

if __name__ == "__main__":
    main()
