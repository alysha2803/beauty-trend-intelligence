# L'Oréal Trend Analysis - NLP & Trend Detection Engine
# Key: AI-powered text analysis for emerging beauty trend identification

import pandas as pd
import numpy as np
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
import nltk

class TrendDetectionEngine:
    """Advanced NLP system for beauty trend identification"""
    
    def __init__(self):
        self.beauty_keywords = {
            'skincare': ['skincare', 'skin care', 'facial', 'serum', 'moisturizer', 'cleanser', 'toner'],
            'makeup': ['makeup', 'cosmetics', 'foundation', 'lipstick', 'eyeshadow', 'mascara'],
            'techniques': ['contour', 'highlight', 'blend', 'tutorial', 'hack', 'tip'],
            'trends': ['glass skin', 'no makeup', 'clean girl', 'dewy', 'matte', 'bold'],
            'demographics': ['gen z', 'millennial', 'teen', 'mature', 'beginner', 'pro']
        }
        
        # Initialize NLP components
        self.stop_words = set(stopwords.words('english'))
        self.tfidf = TfidfVectorizer(max_features=1000, stop_words='english', ngram_range=(1, 2))
        
    def extract_beauty_hashtags(self, text):
        """Extract beauty-related hashtags from text"""
        if pd.isna(text):
            return []
            
        # Find all hashtags
        hashtags = re.findall(r'#\w+', text.lower())
        
        # Filter for beauty-related content
        beauty_hashtags = []
        for hashtag in hashtags:
            hashtag_clean = hashtag[1:]  # Remove #
            
            # Check against beauty keyword categories
            for category, keywords in self.beauty_keywords.items():
                if any(keyword in hashtag_clean for keyword in keywords):
                    beauty_hashtags.append(hashtag_clean)
                    break
        
        return beauty_hashtags
    
    def calculate_trend_velocity(self, df, keyword, window_days=7):
        """Calculate trend velocity and acceleration"""
        
        # Filter data for keyword
        keyword_data = df[df['combined_hashtags'].str.contains(keyword, case=False, na=False)]
        
        if len(keyword_data) < window_days:
            return None
            
        # Group by date and calculate daily metrics
        daily_metrics = keyword_data.groupby('date').agg({
            'views': 'sum',
            'likes': 'sum',
            'video_id': 'count'  # mention count
        }).reset_index()
        
        # Calculate rolling metrics
        daily_metrics['views_7d'] = daily_metrics['views'].rolling(window=window_days).sum()
        daily_metrics['mentions_7d'] = daily_metrics['video_id'].rolling(window=window_days).sum()
        
        # Calculate velocity (rate of change)
        daily_metrics['velocity'] = daily_metrics['views_7d'].pct_change()
        daily_metrics['acceleration'] = daily_metrics['velocity'].diff()
        
        # Get latest metrics
        latest = daily_metrics.iloc[-1]
        
        return {
            'keyword': keyword,
            'current_velocity': latest['velocity'] if not pd.isna(latest['velocity']) else 0,
            'acceleration': latest['acceleration'] if not pd.isna(latest['acceleration']) else 0,
            'total_views_7d': latest['views_7d'] if not pd.isna(latest['views_7d']) else 0,
            'total_mentions_7d': latest['mentions_7d'] if not pd.isna(latest['mentions_7d']) else 0,
            'trend_strength': 'high' if latest['velocity'] > 0.2 else 'medium' if latest['velocity'] > 0.1 else 'low'
        }
    
    def detect_emerging_topics(self, df, n_topics=10):
        """Use topic modeling to detect emerging beauty topics"""
        
        # Combine all text content
        text_data = df['title'].fillna('') + ' ' + df['description'].fillna('')
        text_data = text_data.str.lower()
        
        # Clean and tokenize
        cleaned_texts = []
        for text in text_data:
            # Remove special characters, keep beauty terms
            text = re.sub(r'[^a-zA-Z\s#]', '', text)
            tokens = word_tokenize(text)
            tokens = [token for token in tokens if token not in self.stop_words and len(token) > 2]
            cleaned_texts.append(' '.join(tokens))
        
        # TF-IDF vectorization
        tfidf_matrix = self.tfidf.fit_transform(cleaned_texts)
        
        # K-means clustering for topic discovery
        kmeans = KMeans(n_clusters=n_topics, random_state=42)
        clusters = kmeans.fit_predict(tfidf_matrix)
        
        # Extract top terms for each cluster
        feature_names = self.tfidf.get_feature_names_out()
        topics = []
        
        for i in range(n_topics):
            # Get cluster center
            center = kmeans.cluster_centers_[i]
            # Get top terms
            top_indices = center.argsort()[-10:][::-1]
            top_terms = [feature_names[idx] for idx in top_indices]
            
            # Filter for beauty-relevant terms
            beauty_terms = []
            for term in top_terms:
                if any(keyword in term for category in self.beauty_keywords.values() for keyword in category):
                    beauty_terms.append(term)
            
            if beauty_terms:  # Only include beauty-relevant topics
                topics.append({
                    'topic_id': i,
                    'keywords': beauty_terms[:5],
                    'cluster_size': np.sum(clusters == i),
                    'relevance_score': len(beauty_terms) / len(top_terms)
                })
        
        return topics
    
    def analyze_trend_patterns(self, df):
        """Comprehensive trend pattern analysis"""
        
        # Extract all beauty hashtags
        df['beauty_hashtags'] = df['combined_hashtags'].apply(self.extract_beauty_hashtags)
        
        # Get unique beauty keywords
        all_keywords = set()
        for hashtags in df['beauty_hashtags']:
            all_keywords.update(hashtags)
        
        # Analyze velocity for top keywords
        velocity_results = []
        for keyword in list(all_keywords)[:20]:  # Top 20 most common
            velocity = self.calculate_trend_velocity(df, keyword)
            if velocity:
                velocity_results.append(velocity)
        
        # Detect emerging topics
        emerging_topics = self.detect_emerging_topics(df)
        
        # Identify viral content patterns
        viral_threshold = df['views'].quantile(0.95)  # Top 5% by views
        viral_content = df[df['views'] >= viral_threshold]
        
        viral_patterns = {
            'avg_hashtag_count': viral_content['hashtag_count'].mean(),
            'common_hashtags': viral_content['beauty_hashtags'].explode().value_counts().head(10).to_dict(),
            'optimal_duration': viral_content['duration'].median(),
            'peak_posting_hours': viral_content['upload_date'].dt.hour.value_counts().head(3).to_dict()
        }
        
        return {
            'velocity_analysis': velocity_results,
            'emerging_topics': emerging_topics,
            'viral_patterns': viral_patterns,
            'total_beauty_keywords': len(all_keywords),
            'analysis_timestamp': pd.Timestamp.now().isoformat()
        }

# Usage example:
# engine = TrendDetectionEngine()
# results = engine.analyze_trend_patterns(df)
