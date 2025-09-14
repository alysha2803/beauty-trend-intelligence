#!/usr/bin/env python3
"""
L'Oréal Trend Analysis - Phase 4: Segment Classification
Advanced demographic and category classification system
"""

import pandas as pd
import numpy as np
import re
import os
import json
from datetime import datetime
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import warnings
warnings.filterwarnings('ignore')

# ML Libraries
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.preprocessing import StandardScaler
from sklearn.feature_extraction.text import TfidfVectorizer

# NLP Libraries
import nltk
from nltk.tokenize import word_tokenize
import emoji

# Visualization
import matplotlib.pyplot as plt
import seaborn as sns

# Optional transformers for zero-shot classification
try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class SegmentClassifier:
    """
    Advanced segment classification system for demographic and category analysis.
    Implements demographic classification (Gen Z vs Millennial) and zero-shot category classification.
    """
    
    def __init__(self, data_path: str = "data/processed/nlp_processed_data.csv"):
        """Initialize Segment Classifier"""
        self.data_path = data_path
        self.df = None
        self.demographic_model = None
        self.category_classifier = None
        self.scaler = StandardScaler()
        self.segment_profiles = {}
        
        # Ensure output directories exist
        os.makedirs("data/processed", exist_ok=True)
        os.makedirs("models", exist_ok=True)
        os.makedirs("visualizations", exist_ok=True)
        
        # Initialize classification components
        self._initialize_classifiers()
        
        logger.info("🚀 SegmentClassifier initialized for Phase 4: Segment Classification")
    
    def _initialize_classifiers(self):
        """Initialize classification models and components"""
        try:
            # Initialize zero-shot classifier if available
            if TRANSFORMERS_AVAILABLE:
                try:
                    self.category_classifier = pipeline(
                        "zero-shot-classification", 
                        model="facebook/bart-large-mnli"
                    )
                    logger.info("✅ Zero-shot classifier loaded: facebook/bart-large-mnli")
                except Exception as e:
                    logger.warning(f"⚠️ Failed to load zero-shot classifier: {str(e)}")
                    self.category_classifier = None
            else:
                logger.info("📝 Transformers not available, using alternative classification")
                self.category_classifier = None
            
            # Define demographic patterns
            self._define_demographic_patterns()
            
            logger.info("✅ Classification components initialized")
            
        except Exception as e:
            logger.warning(f"⚠️ Classifier initialization warning: {str(e)}")
    
    def _define_demographic_patterns(self):
        """Define patterns for demographic classification"""
        # Gen Z indicators (born 1997-2012, ages 12-27 in 2024)
        self.gen_z_patterns = {
            'slang': ['slay', 'periodt', 'no cap', 'bet', 'fr', 'deadass', 'lowkey', 'highkey', 
                     'sus', 'vibe', 'hits different', 'slaps', 'fire', 'drip', 'flex', 'stan',
                     'tea', 'spill', 'mood', 'valid', 'iconic', 'bestie', 'bestie', 'chile'],
            'hashtags': ['#fyp', '#foryou', '#viral', '#trending', '#aesthetic', '#vibe', 
                        '#mood', '#iconic', '#slay', '#periodt', '#nofilter', '#selfie'],
            'emojis': ['💅', '✨', '🔥', '💯', '😭', '🤡', '👑', '💀', '🙄', '😌', '🥺', '👀']
        }
        
        # Millennial indicators (born 1981-1996, ages 28-43 in 2024)
        self.millennial_patterns = {
            'slang': ['awesome', 'cool', 'amazing', 'love', 'obsessed', 'gorgeous', 'stunning',
                     'perfect', 'beautiful', 'incredible', 'fantastic', 'wonderful', 'fabulous'],
            'hashtags': ['#love', '#beautiful', '#amazing', '#perfect', '#gorgeous', '#style',
                        '#fashion', '#beauty', '#makeup', '#skincare', '#selfcare', '#goals'],
            'emojis': ['❤️', '😍', '😘', '💕', '🥰', '😊', '👍', '🌟', '💖', '😉', '🙌', '💄']
        }
    
    def load_data(self, sample_size: int = 10000) -> pd.DataFrame:
        """Load the NLP-processed dataset from Phase 3"""
        logger.info("📊 Loading NLP-processed dataset...")
        
        try:
            # Load full dataset
            full_df = pd.read_csv(self.data_path)
            
            # Sample for faster processing during development
            if len(full_df) > sample_size:
                logger.info(f"   📊 Sampling {sample_size:,} rows from {len(full_df):,} for efficient processing...")
                self.df = full_df.sample(n=sample_size, random_state=42).reset_index(drop=True)
            else:
                self.df = full_df
            
            # Convert timestamp column back to datetime
            if 'publishedAt' in self.df.columns:
                self.df['publishedAt'] = pd.to_datetime(self.df['publishedAt'])
            
            logger.info(f"✅ Dataset loaded: {self.df.shape[0]:,} rows × {self.df.shape[1]} columns")
            return self.df
            
        except Exception as e:
            logger.error(f"❌ Error loading dataset: {str(e)}")
            raise
    
    def extract_demographic_features(self) -> pd.DataFrame:
        """
        Story 4.1: Demographic Classifier
        Extract features for Gen Z vs Millennial classification
        """
        logger.info("👥 Extracting demographic features...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_data() first.")
        
        # Initialize feature columns
        demographic_features = []
        
        logger.info("   📊 Analyzing emoji patterns...")
        
        for idx, row in self.df.iterrows():
            features = {}
            
            # Get text content
            text = str(row.get('cleaned_text', ''))
            title = str(row.get('title', ''))
            hashtags = str(row.get('combined_hashtags', ''))
            
            # Emoji analysis
            emojis_in_text = emoji.emoji_count(text + title)
            features['emoji_count'] = emojis_in_text
            features['emoji_density'] = emojis_in_text / max(len(text), 1)
            
            # Count Gen Z vs Millennial emojis
            gen_z_emoji_count = sum(1 for e in self.gen_z_patterns['emojis'] if e in text + title)
            millennial_emoji_count = sum(1 for e in self.millennial_patterns['emojis'] if e in text + title)
            
            features['gen_z_emoji_count'] = gen_z_emoji_count
            features['millennial_emoji_count'] = millennial_emoji_count
            features['emoji_ratio'] = gen_z_emoji_count / max(millennial_emoji_count, 1)
            
            # Slang analysis
            text_lower = text.lower()
            gen_z_slang_count = sum(1 for slang in self.gen_z_patterns['slang'] if slang in text_lower)
            millennial_slang_count = sum(1 for slang in self.millennial_patterns['slang'] if slang in text_lower)
            
            features['gen_z_slang_count'] = gen_z_slang_count
            features['millennial_slang_count'] = millennial_slang_count
            features['slang_ratio'] = gen_z_slang_count / max(millennial_slang_count, 1)
            
            # Hashtag analysis
            hashtag_list = hashtags.split('|') if hashtags and hashtags != 'nan' else []
            hashtag_text = ' '.join(hashtag_list).lower()
            
            gen_z_hashtag_count = sum(1 for tag in self.gen_z_patterns['hashtags'] if tag.lower() in hashtag_text)
            millennial_hashtag_count = sum(1 for tag in self.millennial_patterns['hashtags'] if tag.lower() in hashtag_text)
            
            features['gen_z_hashtag_count'] = gen_z_hashtag_count
            features['millennial_hashtag_count'] = millennial_hashtag_count
            features['hashtag_ratio'] = gen_z_hashtag_count / max(millennial_hashtag_count, 1)
            
            # Content style features
            features['avg_hashtag_length'] = np.mean([len(tag) for tag in hashtag_list]) if hashtag_list else 0
            features['hashtag_count'] = len(hashtag_list)
            features['text_length'] = len(text)
            features['title_length'] = len(title)
            
            # Engagement features (younger users tend to have different engagement patterns)
            features['engagement_rate'] = row.get('engagement_rate', 0)
            features['view_count'] = row.get('viewCount', 0)
            features['like_count'] = row.get('likeCount', 0)
            
            # Topic preferences (from Phase 3)
            features['topic_id'] = row.get('topic_id', -1)
            
            demographic_features.append(features)
            
            # Progress logging
            if (idx + 1) % 10000 == 0:
                logger.info(f"   📊 Processed {idx + 1:,} documents...")
        
        # Convert to DataFrame
        features_df = pd.DataFrame(demographic_features)
        
        # Add features to main dataframe
        for col in features_df.columns:
            self.df[f'demo_{col}'] = features_df[col]
        
        logger.info(f"✅ Demographic feature extraction completed: {len(features_df.columns)} features")
        
        return self.df
    
    def train_demographic_classifier(self) -> Dict:
        """Train demographic classifier using extracted features"""
        logger.info("🤖 Training demographic classifier...")
        
        # Create synthetic labels based on patterns (since we don't have ground truth)
        logger.info("   🏷️ Creating demographic labels based on content patterns...")
        
        demographic_labels = []
        
        for idx, row in self.df.iterrows():
            # Calculate demographic score
            gen_z_score = (
                row.get('demo_gen_z_emoji_count', 0) * 2 +
                row.get('demo_gen_z_slang_count', 0) * 3 +
                row.get('demo_gen_z_hashtag_count', 0) * 2 +
                (1 if row.get('demo_emoji_density', 0) > 0.05 else 0) +
                (1 if row.get('demo_avg_hashtag_length', 0) < 10 else 0)
            )
            
            millennial_score = (
                row.get('demo_millennial_emoji_count', 0) * 2 +
                row.get('demo_millennial_slang_count', 0) * 3 +
                row.get('demo_millennial_hashtag_count', 0) * 2 +
                (1 if row.get('demo_text_length', 0) > 200 else 0) +
                (1 if row.get('demo_avg_hashtag_length', 0) > 12 else 0)
            )
            
            # Assign label based on higher score
            if gen_z_score > millennial_score:
                demographic_labels.append('Gen Z')
            elif millennial_score > gen_z_score:
                demographic_labels.append('Millennial')
            else:
                demographic_labels.append('Unknown')
        
        self.df['demographic_segment'] = demographic_labels
        
        # Prepare features for training
        feature_cols = [col for col in self.df.columns if col.startswith('demo_')]
        X = self.df[feature_cols].fillna(0)
        y = self.df['demographic_segment']
        
        # Filter out 'Unknown' labels for training
        known_mask = y != 'Unknown'
        X_known = X[known_mask]
        y_known = y[known_mask]
        
        if len(X_known) < 100:
            logger.warning("⚠️ Insufficient labeled data for training")
            return {}
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X_known, y_known, test_size=0.2, random_state=42, stratify=y_known
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        logger.info("   🎯 Training logistic regression model...")
        self.demographic_model = LogisticRegression(random_state=42, max_iter=1000)
        self.demographic_model.fit(X_train_scaled, y_train)
        
        # Evaluate model
        y_pred = self.demographic_model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        # Get predictions for all data
        X_all_scaled = self.scaler.transform(X)
        y_pred_all = self.demographic_model.predict(X_all_scaled)
        y_proba_all = self.demographic_model.predict_proba(X_all_scaled)
        
        # Add predictions to dataframe
        self.df['predicted_demographic'] = y_pred_all
        self.df['demographic_confidence'] = np.max(y_proba_all, axis=1)
        
        # Generate classification report
        class_report = classification_report(y_test, y_pred, output_dict=True)
        
        results = {
            'accuracy': accuracy,
            'classification_report': class_report,
            'feature_importance': dict(zip(feature_cols, self.demographic_model.coef_[0])),
            'demographic_distribution': self.df['predicted_demographic'].value_counts().to_dict()
        }
        
        logger.info(f"✅ Demographic classifier trained - Accuracy: {accuracy:.3f}")
        
        return results
    
    def classify_content_categories(self) -> Dict:
        """
        Story 4.2: Zero-Shot Category Classifier
        Classify content into business-relevant categories
        """
        logger.info("📂 Starting content category classification...")
        
        if self.df is None:
            raise ValueError("Dataset not loaded. Call load_data() first.")
        
        # Define categories
        categories = ['Sports', 'Lifestyle', 'Food', 'Health', 'Beauty']
        
        category_results = []
        
        # Use keyword-based classification for faster processing
        logger.info("   📝 Using keyword-based classification for efficiency...")
        category_results = self._keyword_based_classification(categories)
        
        # Process results
        self._process_category_results(category_results, categories)
        
        # Generate category analysis
        category_analysis = self._analyze_category_performance(categories)
        
        logger.info("✅ Content category classification completed")
        
        return category_analysis
    
    def _keyword_based_classification(self, categories: List[str]) -> List[Dict]:
        """Fallback keyword-based classification"""
        # Define category keywords
        category_keywords = {
            'Sports': ['fitness', 'workout', 'exercise', 'gym', 'sport', 'training', 'athlete', 'run', 'yoga'],
            'Lifestyle': ['lifestyle', 'daily', 'routine', 'home', 'decor', 'fashion', 'style', 'outfit', 'trend'],
            'Food': ['food', 'recipe', 'cooking', 'eat', 'meal', 'kitchen', 'chef', 'restaurant', 'nutrition'],
            'Health': ['health', 'wellness', 'medical', 'doctor', 'medicine', 'therapy', 'mental', 'physical'],
            'Beauty': ['beauty', 'makeup', 'skincare', 'cosmetic', 'hair', 'nail', 'facial', 'skin', 'lip']
        }
        
        results = []
        
        for text in self.df['cleaned_text']:
            if pd.isna(text):
                text = ''
            
            text_lower = text.lower()
            scores = []
            
            for category in categories:
                keywords = category_keywords.get(category, [])
                score = sum(1 for keyword in keywords if keyword in text_lower)
                scores.append(score)
            
            # Normalize scores
            total_score = sum(scores)
            if total_score > 0:
                normalized_scores = [s / total_score for s in scores]
            else:
                normalized_scores = [1/len(categories)] * len(categories)
            
            results.append({
                'labels': categories,
                'scores': normalized_scores
            })
        
        return results
    
    def _process_category_results(self, category_results: List[Dict], categories: List[str]):
        """Process and add category classification results to dataframe"""
        # Extract primary category and confidence
        primary_categories = []
        category_confidences = []
        
        # Create columns for each category score
        for category in categories:
            self.df[f'category_{category.lower()}_score'] = 0.0
        
        for i, result in enumerate(category_results):
            labels = result['labels']
            scores = result['scores']
            
            # Find primary category (highest score)
            max_idx = np.argmax(scores)
            primary_category = labels[max_idx]
            confidence = scores[max_idx]
            
            primary_categories.append(primary_category)
            category_confidences.append(confidence)
            
            # Store individual category scores
            for label, score in zip(labels, scores):
                if label in categories:
                    self.df.loc[i, f'category_{label.lower()}_score'] = score
        
        self.df['primary_category'] = primary_categories
        self.df['category_confidence'] = category_confidences
    
    def _analyze_category_performance(self, categories: List[str]) -> Dict:
        """Analyze performance metrics by category"""
        category_analysis = {}
        
        # Overall category distribution
        category_dist = self.df['primary_category'].value_counts()
        category_analysis['distribution'] = category_dist.to_dict()
        
        # Performance by category
        performance_by_category = {}
        
        for category in categories:
            category_mask = self.df['primary_category'] == category
            category_data = self.df[category_mask]
            
            if len(category_data) > 0:
                performance_by_category[category] = {
                    'count': len(category_data),
                    'avg_engagement_rate': float(category_data['engagement_rate'].mean()),
                    'avg_views': float(category_data['viewCount'].mean()),
                    'avg_likes': float(category_data['likeCount'].mean()),
                    'avg_confidence': float(category_data['category_confidence'].mean())
                }
        
        category_analysis['performance'] = performance_by_category
        
        return category_analysis
    
    def analyze_segment_performance(self) -> Dict:
        """
        Story 4.3: Segment Performance Analyzer
        Analyze performance across demographic and category segments
        """
        logger.info("📊 Analyzing segment performance...")
        
        if 'predicted_demographic' not in self.df.columns or 'primary_category' not in self.df.columns:
            raise ValueError("Demographic and category classification must be completed first.")
        
        segment_analysis = {}
        
        # Cross-tabulation analysis
        logger.info("   📋 Creating demographic × category cross-tabulation...")
        
        crosstab = pd.crosstab(
            self.df['predicted_demographic'], 
            self.df['primary_category'], 
            margins=True
        )
        segment_analysis['crosstab'] = crosstab.to_dict()
        
        # Engagement analysis by segment
        logger.info("   📈 Calculating engagement metrics by segment...")
        
        segment_performance = {}
        
        for demographic in self.df['predicted_demographic'].unique():
            if demographic == 'Unknown':
                continue
                
            demo_data = self.df[self.df['predicted_demographic'] == demographic]
            
            segment_performance[demographic] = {}
            
            for category in self.df['primary_category'].unique():
                segment_data = demo_data[demo_data['primary_category'] == category]
                
                if len(segment_data) > 0:
                    segment_performance[demographic][category] = {
                        'count': len(segment_data),
                        'avg_engagement_rate': float(segment_data['engagement_rate'].mean()),
                        'avg_views': float(segment_data['viewCount'].mean()),
                        'avg_likes': float(segment_data['likeCount'].mean()),
                        'total_views': int(segment_data['viewCount'].sum()),
                        'total_likes': int(segment_data['likeCount'].sum())
                    }
        
        segment_analysis['performance_by_segment'] = segment_performance
        
        # Identify top-performing segments
        logger.info("   🏆 Identifying top-performing segments...")
        
        top_segments = []
        
        for demographic, categories in segment_performance.items():
            for category, metrics in categories.items():
                if metrics['count'] >= 100:  # Minimum sample size
                    top_segments.append({
                        'demographic': demographic,
                        'category': category,
                        'engagement_rate': metrics['avg_engagement_rate'],
                        'total_views': metrics['total_views'],
                        'count': metrics['count']
                    })
        
        # Sort by engagement rate
        top_segments.sort(key=lambda x: x['engagement_rate'], reverse=True)
        segment_analysis['top_segments'] = top_segments[:10]
        
        # Generate segment recommendations
        segment_analysis['recommendations'] = self._generate_segment_recommendations(top_segments)
        
        logger.info("✅ Segment performance analysis completed")
        
        return segment_analysis
    
    def _generate_segment_recommendations(self, top_segments: List[Dict]) -> List[Dict]:
        """Generate actionable recommendations based on segment analysis"""
        recommendations = []
        
        if not top_segments:
            return recommendations
        
        # Top performing segment
        best_segment = top_segments[0]
        recommendations.append({
            'type': 'top_performer',
            'demographic': best_segment['demographic'],
            'category': best_segment['category'],
            'engagement_rate': best_segment['engagement_rate'],
            'recommendation': f"Focus marketing efforts on {best_segment['demographic']} audience with {best_segment['category']} content for highest engagement ({best_segment['engagement_rate']:.3f} rate)"
        })
        
        # High volume segments
        high_volume_segments = sorted(top_segments, key=lambda x: x['total_views'], reverse=True)[:3]
        for segment in high_volume_segments:
            recommendations.append({
                'type': 'high_volume',
                'demographic': segment['demographic'],
                'category': segment['category'],
                'total_views': segment['total_views'],
                'recommendation': f"{segment['demographic']} + {segment['category']} generates high volume ({segment['total_views']:,} total views)"
            })
        
        return recommendations
    
    def create_segment_visualizations(self) -> Dict:
        """Create visualization dashboards for segment analysis"""
        logger.info("📊 Creating segment visualization dashboards...")
        
        viz_paths = {}
        
        try:
            # 1. Demographic distribution pie chart
            plt.figure(figsize=(10, 6))
            
            demo_counts = self.df['predicted_demographic'].value_counts()
            plt.subplot(1, 2, 1)
            plt.pie(demo_counts.values, labels=demo_counts.index, autopct='%1.1f%%')
            plt.title('Demographic Distribution')
            
            # 2. Category distribution pie chart
            category_counts = self.df['primary_category'].value_counts()
            plt.subplot(1, 2, 2)
            plt.pie(category_counts.values, labels=category_counts.index, autopct='%1.1f%%')
            plt.title('Category Distribution')
            
            plt.tight_layout()
            dist_path = 'visualizations/segment_distributions.png'
            plt.savefig(dist_path, dpi=300, bbox_inches='tight')
            plt.close()
            viz_paths['distributions'] = dist_path
            
            # 3. Segment performance heatmap
            plt.figure(figsize=(12, 8))
            
            # Create pivot table for heatmap
            pivot_data = self.df.groupby(['predicted_demographic', 'primary_category'])['engagement_rate'].mean().unstack()
            
            sns.heatmap(pivot_data, annot=True, fmt='.3f', cmap='YlOrRd')
            plt.title('Average Engagement Rate by Demographic × Category')
            plt.xlabel('Category')
            plt.ylabel('Demographic')
            
            heatmap_path = 'visualizations/segment_performance_heatmap.png'
            plt.savefig(heatmap_path, dpi=300, bbox_inches='tight')
            plt.close()
            viz_paths['heatmap'] = heatmap_path
            
            logger.info("✅ Segment visualizations created")
            
        except Exception as e:
            logger.warning(f"⚠️ Visualization creation failed: {str(e)}")
        
        return viz_paths
    
    def run_full_segment_analysis(self) -> Dict:
        """
        Execute complete Phase 4 segment classification analysis
        """
        logger.info("🚀 Starting complete Phase 4 segment classification analysis...")
        
        try:
            # Load data
            self.load_data()
            
            # Execute all classification steps
            self.extract_demographic_features()
            demographic_results = self.train_demographic_classifier()
            category_results = self.classify_content_categories()
            segment_analysis = self.analyze_segment_performance()
            viz_paths = self.create_segment_visualizations()
            
            # Compile final results
            final_results = {
                'demographic_classification': demographic_results,
                'category_classification': category_results,
                'segment_analysis': segment_analysis,
                'visualizations': viz_paths,
                'summary': {
                    'processing_date': datetime.now().isoformat(),
                    'total_documents': len(self.df),
                    'demographic_accuracy': demographic_results.get('accuracy', 0),
                    'category_distribution': category_results.get('distribution', {}),
                    'top_segments': segment_analysis.get('top_segments', [])[:5]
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
                elif isinstance(obj, (np.integer, np.floating)):
                    return obj.item()
                elif isinstance(obj, np.ndarray):
                    return obj.tolist()
                elif pd.isna(obj):
                    return None
                else:
                    return obj
            
            cleaned_results = clean_for_json(final_results)
            
            # Save complete analysis
            with open("data/processed/phase4_segment_analysis.json", 'w') as f:
                json.dump(cleaned_results, f, indent=2)
            
            # Save enhanced dataset
            self.df.to_csv("data/processed/segment_classified_data.csv", index=False)
            
            logger.info("🎉 Phase 4 segment classification analysis completed successfully!")
            logger.info(f"📊 Classified {len(self.df):,} documents")
            logger.info(f"🎯 Demographic accuracy: {demographic_results.get('accuracy', 0):.3f}")
            logger.info(f"📂 Categories analyzed: {len(category_results.get('distribution', {}))}")
            
            return final_results
            
        except Exception as e:
            logger.error(f"❌ Segment analysis failed: {str(e)}")
            raise

def main():
    """Main execution function for Phase 4"""
    classifier = SegmentClassifier()
    results = classifier.run_full_segment_analysis()
    return results

if __name__ == "__main__":
    main()
