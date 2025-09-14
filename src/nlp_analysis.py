#!/usr/bin/env python3
"""
L'Oréal Trend Analysis - Phase 3: NLP & Trend Detection
Advanced text analysis and AI-powered trend identification system
"""

import pandas as pd
import numpy as np
import re
import os
import json
from datetime import datetime, timedelta, date
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import warnings
warnings.filterwarnings('ignore')

# NLP Libraries
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# ML Libraries for topic modeling
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.decomposition import LatentDirichletAllocation

# Time series and change point detection
from scipy import stats

# Optional imports
try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    
try:
    import ruptures as rpt
    RUPTURES_AVAILABLE = True
except ImportError:
    RUPTURES_AVAILABLE = False

# Ensure NLTK data is available
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class NLPTrendAnalyzer:
    """
    Advanced NLP and trend detection system for L'Oréal trend analysis.
    Implements text processing, topic discovery, and trend velocity calculation.
    """
    
    def __init__(self, data_path: str = "data/processed/clean_data.csv"):
        """Initialize NLP Trend Analyzer"""
        self.data_path = data_path
        self.df = None
        self.nlp = None
        self.topic_model = None
        self.embeddings = None
        self.trends = {}
        self.velocity_metrics = {}
        
        # Ensure output directories exist
        os.makedirs("data/processed", exist_ok=True)
        os.makedirs("models", exist_ok=True)
        
        # Initialize NLP components
        self._initialize_nlp_components()
        
        logger.info("🚀 NLPTrendAnalyzer initialized for Phase 3: NLP & Trend Detection")
    
    def _initialize_nlp_components(self):
        """Initialize spaCy and other NLP components"""
        try:
            # Try to load spaCy model if available
            if SPACY_AVAILABLE:
                models_to_try = ['en_core_web_sm', 'en_core_web_md', 'en_core_web_lg']
                
                for model_name in models_to_try:
                    try:
                        self.nlp = spacy.load(model_name)
                        logger.info(f"✅ Loaded spaCy model: {model_name}")
                        break
                    except OSError:
                        continue
                
                if self.nlp is None:
                    logger.warning("⚠️ No spaCy model found, using basic tokenization")
                    self.nlp = None
            else:
                logger.info("📝 spaCy not available, using NLTK for text processing")
                self.nlp = None
            
            # Initialize lemmatizer
            self.lemmatizer = WordNetLemmatizer()
            
            # Get stopwords
            try:
                self.stop_words = set(stopwords.words('english'))
            except:
                self.stop_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'])
            
            logger.info("✅ NLP components initialized")
            
        except Exception as e:
            logger.warning(f"⚠️ NLP initialization warning: {str(e)}")
            self.nlp = None
            self.lemmatizer = WordNetLemmatizer()
            self.stop_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'])
    
    def load_data(self) -> pd.DataFrame:
        """Load the clean dataset from previous phases"""
        logger.info("📊 Loading clean dataset...")
        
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
    
    def preprocess_text_data(self) -> pd.DataFrame:
        """
        Story 3.1: Text Data Preprocessor
        Clean and standardize text data preserving social signals
        """
        logger.info("🧹 Starting text data preprocessing...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_data() first.")
        
        # Combine text fields
        logger.info("   📝 Combining text fields...")
        combined_texts = []
        
        for idx, row in self.df.iterrows():
            text_parts = []
            
            # Add title
            if pd.notna(row.get('title', '')):
                text_parts.append(str(row['title']))
            
            # Add description
            if pd.notna(row.get('description', '')):
                text_parts.append(str(row['description']))
            
            # Add hashtags
            if pd.notna(row.get('combined_hashtags', '')):
                hashtags = str(row['combined_hashtags']).replace('|', ' ')
                text_parts.append(hashtags)
            
            # Add tags if available
            if pd.notna(row.get('tags', '')):
                text_parts.append(str(row['tags']))
            
            combined_text = ' '.join(text_parts)
            combined_texts.append(combined_text)
        
        self.df['combined_text'] = combined_texts
        
        # Clean text while preserving social signals
        logger.info("   🧼 Cleaning text data...")
        cleaned_texts = []
        
        for text in combined_texts:
            if pd.isna(text) or not text:
                cleaned_texts.append('')
                continue
            
            # Convert to string and basic cleaning
            text = str(text)
            
            # Remove URLs but keep hashtags and mentions
            text = re.sub(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
            text = re.sub(r'www\.(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', '', text)
            
            # Preserve emojis and social media slang (keep Unicode characters)
            # Remove excessive whitespace
            text = re.sub(r'\s+', ' ', text)
            
            # Remove leading/trailing whitespace
            text = text.strip()
            
            cleaned_texts.append(text)
        
        self.df['cleaned_text'] = cleaned_texts
        
        # Filter out posts with insufficient content
        logger.info("   🔍 Filtering insufficient content...")
        initial_count = len(self.df)
        self.df = self.df[self.df['cleaned_text'].str.len() >= 10]
        filtered_count = len(self.df)
        
        logger.info(f"   📊 Filtered out {initial_count - filtered_count:,} posts with insufficient text")
        logger.info(f"✅ Text preprocessing completed: {filtered_count:,} posts remain")
        
        return self.df
    
    def extract_keywords(self) -> pd.DataFrame:
        """
        Story 3.2: Keyword Extraction Specialist
        Extract meaningful keywords using NLP techniques
        """
        logger.info("🔍 Starting keyword extraction...")
        
        if self.df is None or 'cleaned_text' not in self.df.columns:
            raise ValueError("Text preprocessing not completed. Call preprocess_text_data() first.")
        
        all_keywords = []
        all_entities = []
        keyword_frequencies = {}
        
        logger.info("   🏷️ Extracting keywords and entities...")
        
        # Process in batches for efficiency
        batch_size = 1000
        total_docs = len(self.df)
        
        for batch_start in range(0, total_docs, batch_size):
            batch_end = min(batch_start + batch_size, total_docs)
            batch_texts = self.df['cleaned_text'].iloc[batch_start:batch_end]
            
            batch_keywords = []
            batch_entities = []
            
            for idx, text in enumerate(batch_texts):
                if pd.isna(text) or not text:
                    batch_keywords.append([])
                    batch_entities.append([])
                    continue
                
                # Use basic keyword extraction for speed (spaCy is too slow for large datasets)
                doc_keywords, doc_entities = self._basic_keyword_extraction(text)
                
                # Update frequency count
                for keyword in doc_keywords:
                    keyword_frequencies[keyword] = keyword_frequencies.get(keyword, 0) + 1
                
                batch_keywords.append(doc_keywords)
                batch_entities.append(doc_entities)
            
            all_keywords.extend(batch_keywords)
            all_entities.extend(batch_entities)
            
            # Progress logging
            logger.info(f"   📊 Processed {batch_end:,}/{total_docs:,} documents...")
        
        # Add to dataframe
        self.df['extracted_keywords'] = [','.join(keywords) for keywords in all_keywords]
        self.df['extracted_entities'] = [json.dumps(entities) for entities in all_entities]
        self.df['keyword_count'] = [len(keywords) for keywords in all_keywords]
        
        # Save keyword frequencies
        self.keyword_frequencies = keyword_frequencies
        
        # Get top keywords
        top_keywords = sorted(keyword_frequencies.items(), key=lambda x: x[1], reverse=True)[:100]
        
        logger.info(f"✅ Keyword extraction completed:")
        logger.info(f"   📊 Total unique keywords: {len(keyword_frequencies):,}")
        logger.info(f"   🏆 Top keyword: '{top_keywords[0][0]}' ({top_keywords[0][1]:,} occurrences)")
        
        return self.df
    
    def _basic_keyword_extraction(self, text: str) -> Tuple[List[str], List[dict]]:
        """Basic keyword extraction without spaCy - optimized for speed"""
        keywords = []
        entities = []
        
        # Simple tokenization using regex (faster than NLTK)
        tokens = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        
        # Filter and lemmatize
        for token in tokens:
            if token not in self.stop_words:
                # Simple lemmatization (just remove common suffixes)
                lemma = self._simple_lemmatize(token)
                keywords.append(lemma)
        
        # Basic entity extraction (hashtags, mentions)
        hashtags = re.findall(r'#\w+', text)
        mentions = re.findall(r'@\w+', text)
        
        for hashtag in hashtags:
            entities.append({'text': hashtag.lower(), 'label': 'HASHTAG'})
        
        for mention in mentions:
            entities.append({'text': mention.lower(), 'label': 'MENTION'})
        
        return list(set(keywords)), entities
    
    def _simple_lemmatize(self, word: str) -> str:
        """Simple lemmatization by removing common suffixes"""
        # Common suffix removal rules
        if word.endswith('ing') and len(word) > 6:
            return word[:-3]
        elif word.endswith('ed') and len(word) > 5:
            return word[:-2]
        elif word.endswith('s') and len(word) > 4:
            return word[:-1]
        return word
    
    def discover_topics(self) -> Dict:
        """
        Story 3.3: Topic Discovery Engine
        Implement topic modeling for emerging topic identification
        """
        logger.info("🔍 Starting topic discovery with sklearn...")
        
        if self.df is None or 'cleaned_text' not in self.df.columns:
            raise ValueError("Text preprocessing not completed. Call preprocess_text_data() first.")
        
        # Prepare texts for topic modeling
        texts = self.df['cleaned_text'].tolist()
        texts = [text for text in texts if text and len(text) > 10]
        
        if len(texts) < 10:
            logger.warning("⚠️ Insufficient text data for topic modeling")
            return {}
        
        logger.info(f"   📊 Processing {len(texts):,} documents for topic discovery...")
        
        # Use sklearn-based topic discovery
        return self._sklearn_topic_discovery(texts)
    
    def _sklearn_topic_discovery(self, texts: List[str]) -> Dict:
        """sklearn-based topic discovery using LDA and K-means"""
        logger.info("   🤖 Using sklearn for topic discovery...")
        
        try:
            # Vectorize texts
            logger.info("   📝 Vectorizing texts...")
            vectorizer = TfidfVectorizer(
                max_features=1000, 
                stop_words='english', 
                ngram_range=(1, 2),
                min_df=2,
                max_df=0.95
            )
            X = vectorizer.fit_transform(texts)
            
            # Determine number of topics
            n_topics = min(15, max(3, len(texts) // 50))
            
            logger.info(f"   🎯 Discovering {n_topics} topics...")
            
            # Try LDA first
            try:
                lda = LatentDirichletAllocation(
                    n_components=n_topics,
                    random_state=42,
                    max_iter=10,
                    learning_method='batch'
                )
                lda_topics = lda.fit_transform(X)
                
                # Get topic assignments (highest probability topic for each document)
                topic_assignments = lda_topics.argmax(axis=1)
                
                # Get feature names
                feature_names = vectorizer.get_feature_names_out()
                
                # Extract top words for each topic
                topic_info = []
                for topic_idx, topic in enumerate(lda.components_):
                    top_indices = topic.argsort()[-10:][::-1]
                    top_words = [feature_names[i] for i in top_indices]
                    topic_count = sum(topic_assignments == topic_idx)
                    
                    topic_info.append({
                        'Topic': topic_idx,
                        'Count': int(topic_count),
                        'Name': f"Topic_{topic_idx}_{top_words[0]}",
                        'Representation': top_words,
                        'Method': 'LDA'
                    })
                
                method_used = 'LDA'
                
            except Exception as lda_error:
                logger.warning(f"   ⚠️ LDA failed: {str(lda_error)}, trying K-means...")
                
                # Fallback to K-means clustering
                kmeans = KMeans(n_clusters=n_topics, random_state=42, n_init=10)
                topic_assignments = kmeans.fit_predict(X)
                
                # Get top terms per cluster
                feature_names = vectorizer.get_feature_names_out()
                
                topic_info = []
                for i in range(n_topics):
                    cluster_center = kmeans.cluster_centers_[i]
                    top_indices = cluster_center.argsort()[-10:][::-1]
                    top_words = [feature_names[idx] for idx in top_indices]
                    topic_count = sum(topic_assignments == i)
                    
                    topic_info.append({
                        'Topic': i,
                        'Count': int(topic_count),
                        'Name': f"Topic_{i}_{top_words[0]}",
                        'Representation': top_words,
                        'Method': 'KMeans'
                    })
                
                method_used = 'KMeans'
            
            # Add topic assignments to dataframe
            full_topic_assignments = [-1] * len(self.df)
            text_idx = 0
            
            for i, text in enumerate(self.df['cleaned_text']):
                if text and len(text) > 10:
                    if text_idx < len(topic_assignments):
                        full_topic_assignments[i] = int(topic_assignments[text_idx])
                        text_idx += 1
            
            self.df['topic_id'] = full_topic_assignments
            
            # Save topic information
            topic_df = pd.DataFrame(topic_info)
            topic_df.to_csv("data/processed/topic_information.csv", index=False)
            logger.info("   💾 Topic information saved to: data/processed/topic_information.csv")
            
            logger.info(f"✅ Topic discovery completed using {method_used}: {n_topics} topics")
            
            return {
                'topic_info': topic_info,
                'topics_per_document': topic_assignments.tolist(),
                'num_topics': n_topics,
                'num_documents': len(texts),
                'method': method_used
            }
            
        except Exception as e:
            logger.error(f"❌ sklearn topic discovery failed: {str(e)}")
            return {}
    
    def calculate_trend_velocity(self) -> Dict:
        """
        Story 3.4: Trend Velocity Calculator
        Calculate quantitative measures of trend momentum
        """
        logger.info("🚀 Starting trend velocity calculation...")
        
        if self.df is None or 'publishedAt' not in self.df.columns:
            raise ValueError("Dataset with timestamps required. Ensure data is loaded and has publishedAt column.")
        
        velocity_results = {}
        
        # 1. Daily aggregation
        logger.info("   📅 Calculating daily aggregations...")
        daily_metrics = self._calculate_daily_aggregations()
        velocity_results['daily_metrics'] = daily_metrics
        
        # 2. Rolling sums and trends
        logger.info("   📊 Computing rolling sums and trends...")
        rolling_metrics = self._calculate_rolling_metrics()
        velocity_results['rolling_metrics'] = rolling_metrics
        
        # 3. Hashtag velocity analysis
        logger.info("   🏷️ Analyzing hashtag velocity...")
        hashtag_velocity = self._calculate_hashtag_velocity()
        velocity_results['hashtag_velocity'] = hashtag_velocity
        
        # 4. Topic velocity (if topics available)
        if 'topic_id' in self.df.columns:
            logger.info("   🔍 Computing topic velocity...")
            topic_velocity = self._calculate_topic_velocity()
            velocity_results['topic_velocity'] = topic_velocity
        
        # 5. Change-point detection
        logger.info("   📈 Detecting change points...")
        change_points = self._detect_change_points()
        velocity_results['change_points'] = change_points
        
        # Save velocity metrics
        self.velocity_metrics = velocity_results
        
        logger.info("✅ Trend velocity calculation completed")
        return velocity_results
    
    def _calculate_daily_aggregations(self) -> Dict:
        """Calculate daily aggregation metrics"""
        # Create date column
        self.df['date'] = self.df['publishedAt'].dt.date
        
        # Daily aggregations
        daily_agg = self.df.groupby('date').agg({
            'videoId': 'count',
            'viewCount': ['sum', 'mean'],
            'likeCount': ['sum', 'mean'],
            'commentCount': ['sum', 'mean'],
            'hashtag_count': ['sum', 'mean'],
            'engagement_rate': 'mean'
        }).round(4)
        
        # Flatten column names
        daily_agg.columns = ['_'.join(col).strip() for col in daily_agg.columns.values]
        
        # Convert to dict with string keys
        daily_dict = {}
        for col in daily_agg.columns:
            daily_dict[col] = {str(k): v for k, v in daily_agg[col].to_dict().items()}
        
        return daily_dict
    
    def _calculate_rolling_metrics(self) -> Dict:
        """Calculate rolling sums and percentage changes"""
        # Get daily data
        daily_data = self.df.groupby('date').agg({
            'videoId': 'count',
            'viewCount': 'sum',
            'likeCount': 'sum',
            'hashtag_count': 'sum'
        }).sort_index()
        
        rolling_metrics = {}
        
        # Calculate rolling sums for different windows
        for window in [3, 7, 14]:
            rolling_data = daily_data.rolling(window=window).sum()
            
            # Calculate percentage changes
            pct_change = rolling_data.pct_change().fillna(0)
            
            # Store results
            rolling_metrics[f'{window}day_rolling'] = {
                'sums': {col: {str(k): v for k, v in rolling_data[col].to_dict().items()} 
                        for col in rolling_data.columns},
                'pct_change': {col: {str(k): v for k, v in pct_change[col].to_dict().items()} 
                              for col in pct_change.columns}
            }
        
        return rolling_metrics
    
    def _calculate_hashtag_velocity(self) -> Dict:
        """Calculate hashtag-specific velocity metrics"""
        hashtag_velocity = {}
        
        if 'combined_hashtags' not in self.df.columns:
            return hashtag_velocity
        
        # Extract hashtag time series
        hashtag_daily = {}
        
        for idx, row in self.df.iterrows():
            date = row['date']
            hashtags = str(row.get('combined_hashtags', ''))
            
            if hashtags and hashtags != 'nan':
                for hashtag in hashtags.split('|'):
                    hashtag = hashtag.strip()
                    if hashtag:
                        if hashtag not in hashtag_daily:
                            hashtag_daily[hashtag] = {}
                        
                        hashtag_daily[hashtag][date] = hashtag_daily[hashtag].get(date, 0) + 1
        
        # Calculate velocity for top hashtags
        hashtag_counts = {tag: sum(counts.values()) for tag, counts in hashtag_daily.items()}
        top_hashtags = sorted(hashtag_counts.items(), key=lambda x: x[1], reverse=True)[:50]
        
        for hashtag, total_count in top_hashtags:
            if total_count >= 10:  # Minimum threshold
                daily_counts = hashtag_daily[hashtag]
                
                # Convert to time series
                dates = sorted(daily_counts.keys())
                counts = [daily_counts[date] for date in dates]
                
                # Calculate velocity metrics
                if len(counts) > 1:
                    # Growth rate
                    growth_rates = []
                    for i in range(1, len(counts)):
                        if counts[i-1] > 0:
                            growth_rate = (counts[i] - counts[i-1]) / counts[i-1]
                            growth_rates.append(growth_rate)
                    
                    avg_growth_rate = np.mean(growth_rates) if growth_rates else 0
                    
                    # Momentum (recent vs overall average)
                    recent_avg = np.mean(counts[-7:]) if len(counts) >= 7 else np.mean(counts)
                    overall_avg = np.mean(counts)
                    momentum = recent_avg / overall_avg if overall_avg > 0 else 0
                    
                    hashtag_velocity[hashtag] = {
                        'total_mentions': total_count,
                        'avg_growth_rate': float(avg_growth_rate),
                        'momentum_score': float(momentum),
                        'days_active': len(dates),
                        'peak_day_count': max(counts)
                    }
        
        return hashtag_velocity
    
    def _calculate_topic_velocity(self) -> Dict:
        """Calculate topic-specific velocity metrics"""
        topic_velocity = {}
        
        # Group by topic and date
        topic_daily = self.df.groupby(['topic_id', 'date']).agg({
            'videoId': 'count',
            'viewCount': 'sum',
            'engagement_rate': 'mean'
        }).reset_index()
        
        # Calculate velocity for each topic
        for topic_id in self.df['topic_id'].unique():
            if topic_id == -1:  # Skip outlier topic
                continue
            
            topic_data = topic_daily[topic_daily['topic_id'] == topic_id].sort_values('date')
            
            if len(topic_data) > 1:
                # Calculate growth metrics
                counts = topic_data['videoId'].values
                views = topic_data['viewCount'].values
                
                # Growth rate
                count_growth = np.diff(counts) / (counts[:-1] + 1)
                view_growth = np.diff(views) / (views[:-1] + 1)
                
                topic_velocity[f'topic_{topic_id}'] = {
                    'avg_count_growth': float(np.mean(count_growth)),
                    'avg_view_growth': float(np.mean(view_growth)),
                    'total_posts': int(counts.sum()),
                    'total_views': int(views.sum()),
                    'days_active': len(topic_data)
                }
        
        return topic_velocity
    
    def _detect_change_points(self) -> Dict:
        """Detect change points in trend data"""
        change_points = {}
        
        try:
            # Get daily post counts
            daily_counts = self.df.groupby('date')['videoId'].count().sort_index()
            
            if len(daily_counts) > 10:  # Need sufficient data
                # Convert to numpy array
                signal = daily_counts.values.astype(float)
                
                if RUPTURES_AVAILABLE:
                    # Use ruptures library for change point detection
                    algo = rpt.Pelt(model="rbf").fit(signal)
                    change_point_indices = algo.predict(pen=10)
                    
                    # Convert indices back to dates
                    dates = daily_counts.index.tolist()
                    change_point_dates = [str(dates[i-1]) for i in change_point_indices[:-1]]  # Exclude last point
                    
                    change_points['posting_volume'] = {
                        'change_point_dates': change_point_dates,
                        'num_change_points': len(change_point_dates),
                        'signal_length': len(signal),
                        'method': 'ruptures'
                    }
                    
                    logger.info(f"   📊 Detected {len(change_point_dates)} change points in posting volume")
                else:
                    # Simple change point detection using statistical methods
                    change_point_dates = self._simple_change_point_detection(signal, daily_counts.index.tolist())
                    
                    change_points['posting_volume'] = {
                        'change_point_dates': change_point_dates,
                        'num_change_points': len(change_point_dates),
                        'signal_length': len(signal),
                        'method': 'statistical'
                    }
                    
                    logger.info(f"   📊 Detected {len(change_point_dates)} change points using statistical method")
            
        except Exception as e:
            logger.warning(f"   ⚠️ Change point detection failed: {str(e)}")
        
        return change_points
    
    def _simple_change_point_detection(self, signal: np.ndarray, dates: List) -> List[str]:
        """Simple change point detection using moving averages and z-scores"""
        change_points = []
        
        if len(signal) < 20:
            return change_points
        
        # Calculate moving averages
        window = min(7, len(signal) // 4)
        moving_avg = np.convolve(signal, np.ones(window)/window, mode='valid')
        
        # Calculate z-scores of differences
        diffs = np.diff(moving_avg)
        if len(diffs) > 0:
            z_scores = np.abs(stats.zscore(diffs))
            
            # Find points where z-score > 2 (significant changes)
            significant_changes = np.where(z_scores > 2)[0]
            
            # Convert to dates (adjust for moving average offset)
            for idx in significant_changes:
                date_idx = idx + window
                if date_idx < len(dates):
                    change_points.append(str(dates[date_idx]))
        
        return change_points
    
    def analyze_hashtag_trends(self) -> Dict:
        """
        Story 3.5: Hashtag Trend Detector
        Analyze hashtag trends and momentum scoring
        """
        logger.info("🏷️ Starting hashtag trend analysis...")
        
        if self.df is None or 'combined_hashtags' not in self.df.columns:
            raise ValueError("Dataset with hashtags required.")
        
        hashtag_trends = {}
        
        # 1. Extract all hashtags with metadata
        logger.info("   📊 Extracting hashtag metadata...")
        hashtag_data = self._extract_hashtag_metadata()
        
        # 2. Calculate trend scores
        logger.info("   🎯 Calculating trend scores...")
        trend_scores = self._calculate_hashtag_trend_scores(hashtag_data)
        
        # 3. Identify emerging hashtags
        logger.info("   🌟 Identifying emerging hashtags...")
        emerging_hashtags = self._identify_emerging_hashtags(hashtag_data)
        
        # 4. Create hashtag rankings
        logger.info("   🏆 Creating hashtag rankings...")
        rankings = self._create_hashtag_rankings(trend_scores)
        
        hashtag_trends = {
            'hashtag_metadata': hashtag_data,
            'trend_scores': trend_scores,
            'emerging_hashtags': emerging_hashtags,
            'rankings': rankings
        }
        
        logger.info("✅ Hashtag trend analysis completed")
        return hashtag_trends
    
    def _extract_hashtag_metadata(self) -> Dict:
        """Extract comprehensive hashtag metadata"""
        hashtag_metadata = {}
        
        for idx, row in self.df.iterrows():
            hashtags = str(row.get('combined_hashtags', ''))
            date = row.get('date')
            
            if hashtags and hashtags != 'nan' and date:
                for hashtag in hashtags.split('|'):
                    hashtag = hashtag.strip()
                    if hashtag:
                        if hashtag not in hashtag_metadata:
                            hashtag_metadata[hashtag] = {
                                'total_posts': 0,
                                'total_views': 0,
                                'total_likes': 0,
                                'total_engagement': 0,
                                'daily_counts': {},
                                'first_seen': date,
                                'last_seen': date
                            }
                        
                        # Update metadata
                        hashtag_metadata[hashtag]['total_posts'] += 1
                        hashtag_metadata[hashtag]['total_views'] += row.get('viewCount', 0)
                        hashtag_metadata[hashtag]['total_likes'] += row.get('likeCount', 0)
                        hashtag_metadata[hashtag]['total_engagement'] += row.get('engagement_rate', 0)
                        
                        # Update daily counts
                        if date not in hashtag_metadata[hashtag]['daily_counts']:
                            hashtag_metadata[hashtag]['daily_counts'][date] = 0
                        hashtag_metadata[hashtag]['daily_counts'][date] += 1
                        
                        # Update date range
                        if date < hashtag_metadata[hashtag]['first_seen']:
                            hashtag_metadata[hashtag]['first_seen'] = date
                        if date > hashtag_metadata[hashtag]['last_seen']:
                            hashtag_metadata[hashtag]['last_seen'] = date
        
        return hashtag_metadata
    
    def _calculate_hashtag_trend_scores(self, hashtag_data: Dict) -> Dict:
        """Calculate comprehensive trend scores for hashtags"""
        trend_scores = {}
        
        for hashtag, data in hashtag_data.items():
            if data['total_posts'] >= 5:  # Minimum threshold
                # Calculate various metrics
                avg_engagement = data['total_engagement'] / data['total_posts']
                avg_views = data['total_views'] / data['total_posts']
                
                # Calculate growth rate
                daily_counts = data['daily_counts']
                dates = sorted(daily_counts.keys())
                
                if len(dates) > 1:
                    # Recent vs early performance
                    recent_days = dates[-7:] if len(dates) >= 7 else dates[-len(dates)//2:]
                    early_days = dates[:len(dates)//2]
                    
                    recent_avg = np.mean([daily_counts[d] for d in recent_days])
                    early_avg = np.mean([daily_counts[d] for d in early_days])
                    
                    growth_rate = (recent_avg - early_avg) / (early_avg + 1)
                else:
                    growth_rate = 0
                
                # Calculate momentum (consistency of posting)
                daily_values = list(daily_counts.values())
                momentum = np.std(daily_values) / (np.mean(daily_values) + 1)  # Lower is more consistent
                
                # Composite trend score
                trend_score = (
                    avg_engagement * 0.3 +
                    (growth_rate + 1) * 0.4 +  # Normalize growth rate
                    (1 / (momentum + 1)) * 0.3  # Invert momentum (consistency is good)
                )
                
                trend_scores[hashtag] = {
                    'trend_score': float(trend_score),
                    'avg_engagement': float(avg_engagement),
                    'avg_views': float(avg_views),
                    'growth_rate': float(growth_rate),
                    'momentum': float(momentum),
                    'total_posts': data['total_posts'],
                    'days_active': len(dates)
                }
        
        return trend_scores
    
    def _identify_emerging_hashtags(self, hashtag_data: Dict) -> List[Dict]:
        """Identify emerging hashtags with high growth potential"""
        emerging = []
        
        # Get recent date range (last 30 days)
        all_dates = []
        for data in hashtag_data.values():
            all_dates.extend(data['daily_counts'].keys())
        
        if not all_dates:
            return emerging
        
        max_date = max(all_dates)
        cutoff_date = max_date - timedelta(days=30)
        
        for hashtag, data in hashtag_data.items():
            # Check if hashtag appeared recently
            first_seen = data['first_seen']
            
            if first_seen >= cutoff_date and data['total_posts'] >= 3:
                # Calculate recent performance
                recent_posts = sum(1 for date in data['daily_counts'].keys() if date >= cutoff_date)
                recent_engagement = data['total_engagement'] / data['total_posts']
                
                emerging.append({
                    'hashtag': hashtag,
                    'first_seen': str(first_seen),
                    'recent_posts': recent_posts,
                    'avg_engagement': float(recent_engagement),
                    'total_posts': data['total_posts']
                })
        
        # Sort by engagement and recency
        emerging.sort(key=lambda x: (x['avg_engagement'], x['recent_posts']), reverse=True)
        
        return emerging[:20]  # Top 20 emerging hashtags
    
    def _create_hashtag_rankings(self, trend_scores: Dict) -> Dict:
        """Create various hashtag rankings"""
        rankings = {}
        
        # Sort by trend score
        by_trend_score = sorted(trend_scores.items(), key=lambda x: x[1]['trend_score'], reverse=True)
        rankings['by_trend_score'] = [(hashtag, data['trend_score']) for hashtag, data in by_trend_score[:20]]
        
        # Sort by growth rate
        by_growth = sorted(trend_scores.items(), key=lambda x: x[1]['growth_rate'], reverse=True)
        rankings['by_growth_rate'] = [(hashtag, data['growth_rate']) for hashtag, data in by_growth[:20]]
        
        # Sort by engagement
        by_engagement = sorted(trend_scores.items(), key=lambda x: x[1]['avg_engagement'], reverse=True)
        rankings['by_engagement'] = [(hashtag, data['avg_engagement']) for hashtag, data in by_engagement[:20]]
        
        # Sort by total posts (popularity)
        by_popularity = sorted(trend_scores.items(), key=lambda x: x[1]['total_posts'], reverse=True)
        rankings['by_popularity'] = [(hashtag, data['total_posts']) for hashtag, data in by_popularity[:20]]
        
        return rankings
    
    def run_full_nlp_analysis(self) -> Dict:
        """
        Execute complete Phase 3 NLP and trend detection analysis
        """
        logger.info("🚀 Starting complete Phase 3 NLP and trend detection analysis...")
        
        try:
            # Load data
            self.load_data()
            
            # Execute all NLP analysis steps
            self.preprocess_text_data()
            self.extract_keywords()
            topic_results = self.discover_topics()
            velocity_results = self.calculate_trend_velocity()
            hashtag_trends = self.analyze_hashtag_trends()
            
            # Compile final results
            final_results = {
                'text_preprocessing': {
                    'total_documents': len(self.df),
                    'documents_with_sufficient_text': len(self.df[self.df['cleaned_text'].str.len() >= 10]),
                    'avg_text_length': float(self.df['cleaned_text'].str.len().mean()),
                    'total_keywords_extracted': len(self.keyword_frequencies) if hasattr(self, 'keyword_frequencies') else 0
                },
                'topic_discovery': topic_results,
                'trend_velocity': velocity_results,
                'hashtag_trends': hashtag_trends,
                'summary': {
                    'processing_date': datetime.now().isoformat(),
                    'dataset_size': len(self.df),
                    'date_range': {
                        'start': str(self.df['publishedAt'].min()) if 'publishedAt' in self.df.columns else None,
                        'end': str(self.df['publishedAt'].max()) if 'publishedAt' in self.df.columns else None
                    }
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
                elif isinstance(obj, (date, pd.Timestamp)):
                    return str(obj)
                elif hasattr(obj, 'item'):  # numpy types
                    return obj.item()
                elif hasattr(obj, 'tolist'):  # numpy arrays
                    return obj.tolist()
                elif pd.isna(obj):
                    return None
                elif hasattr(obj, 'isoformat'):  # Any date-like object
                    return obj.isoformat()
                else:
                    return obj
            
            cleaned_results = clean_for_json(final_results)
            
            # Save complete analysis
            with open("data/processed/phase3_nlp_analysis.json", 'w') as f:
                json.dump(cleaned_results, f, indent=2)
            
            # Save processed dataset
            self.df.to_csv("data/processed/nlp_processed_data.csv", index=False)
            
            logger.info("🎉 Phase 3 NLP and trend detection analysis completed successfully!")
            logger.info(f"📊 Processed {len(self.df):,} documents")
            logger.info(f"🔍 Discovered {topic_results.get('num_topics', 0)} topics")
            logger.info(f"🏷️ Analyzed {len(hashtag_trends.get('trend_scores', {})):,} hashtags")
            
            return final_results
            
        except Exception as e:
            logger.error(f"❌ NLP analysis failed: {str(e)}")
            raise

def main():
    """Main execution function for Phase 3"""
    analyzer = NLPTrendAnalyzer()
    results = analyzer.run_full_nlp_analysis()
    return results

if __name__ == "__main__":
    main()
