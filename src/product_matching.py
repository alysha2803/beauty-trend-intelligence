#!/usr/bin/env python3
"""
L'Oréal Trend Analysis - Phase 7: Product Matching & Recommendations
AI-powered trend-to-product matching and marketing opportunity generation
"""

import pandas as pd
import numpy as np
import os
import json
import re
from datetime import datetime, timedelta
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Union
import warnings
warnings.filterwarnings('ignore')

# Text similarity and matching
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import difflib

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ProductMatcher:
    """
    Advanced product matching and recommendation system.
    Connects trends to L'Oréal products using AI-powered analysis.
    """
    
    def __init__(self):
        """Initialize Product Matcher"""
        self.product_database = None
        self.trend_data = None
        self.product_keywords = {}
        self.matching_results = {}
        self.opportunities = []
        
        # Ensure output directories exist
        os.makedirs("data/processed", exist_ok=True)
        os.makedirs("data/products", exist_ok=True)
        
        # Initialize text analysis components
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
        logger.info("🚀 ProductMatcher initialized for Phase 7: Product Matching & Recommendations")
    
    def create_loreal_product_database(self) -> pd.DataFrame:
        """
        Story 7.1: L'Oréal Product Database Creator
        Create comprehensive L'Oréal product catalog with trend-relevant tags
        """
        logger.info("🛍️ Creating L'Oréal product database...")
        
        # Create comprehensive L'Oréal product catalog
        products_data = [
            # SKINCARE PRODUCTS
            {
                'product_id': 'LOR001',
                'name': 'Revitalift Anti-Aging Day Cream',
                'category': 'skincare',
                'subcategory': 'anti-aging',
                'description': 'Advanced anti-aging day cream with Pro-Retinol and Centella Asiatica for firmer, smoother skin',
                'target_demographic': ['Millennial', 'Gen X'],
                'key_ingredients': ['Pro-Retinol', 'Centella Asiatica', 'Hyaluronic Acid'],
                'benefits': ['anti-aging', 'firming', 'smoothing', 'hydrating'],
                'trend_keywords': ['skincare', 'anti-aging', 'retinol', 'routine', 'mature skin', 'wrinkles'],
                'price_range': 'mid-range',
                'skin_type': ['normal', 'dry', 'combination']
            },
            {
                'product_id': 'LOR002',
                'name': 'Hydra Genius Daily Liquid Care',
                'category': 'skincare',
                'subcategory': 'moisturizer',
                'description': 'Lightweight liquid moisturizer with Hyaluronic Acid and Aloe Water for 72-hour hydration',
                'target_demographic': ['Gen Z', 'Millennial'],
                'key_ingredients': ['Hyaluronic Acid', 'Aloe Water'],
                'benefits': ['hydrating', 'lightweight', 'long-lasting', 'non-greasy'],
                'trend_keywords': ['hydration', 'glowing skin', 'dewy', 'skincare routine', 'glass skin'],
                'price_range': 'affordable',
                'skin_type': ['all skin types']
            },
            {
                'product_id': 'LOR003',
                'name': 'Pure-Clay Detox Mask',
                'category': 'skincare',
                'subcategory': 'mask',
                'description': 'Purifying clay mask with Charcoal to detoxify and minimize pores',
                'target_demographic': ['Gen Z', 'Millennial'],
                'key_ingredients': ['Charcoal', 'Kaolin Clay', 'Red Algae'],
                'benefits': ['detoxifying', 'pore-minimizing', 'purifying', 'oil-control'],
                'trend_keywords': ['face mask', 'detox', 'pores', 'skincare', 'self-care', 'spa'],
                'price_range': 'affordable',
                'skin_type': ['oily', 'combination', 'acne-prone']
            },
            {
                'product_id': 'LOR004',
                'name': 'Vitamin C Brightening Serum',
                'category': 'skincare',
                'subcategory': 'serum',
                'description': 'Potent Vitamin C serum for brightening and evening skin tone',
                'target_demographic': ['Gen Z', 'Millennial'],
                'key_ingredients': ['Vitamin C', 'Niacinamide', 'Salicylic Acid'],
                'benefits': ['brightening', 'even tone', 'antioxidant', 'glow'],
                'trend_keywords': ['vitamin c', 'serum', 'brightening', 'glow', 'skincare', 'morning routine'],
                'price_range': 'mid-range',
                'skin_type': ['all skin types']
            },
            
            # MAKEUP PRODUCTS
            {
                'product_id': 'LOR005',
                'name': 'True Match Foundation',
                'category': 'makeup',
                'subcategory': 'foundation',
                'description': 'Perfect match foundation with 45 shades for all skin tones',
                'target_demographic': ['Gen Z', 'Millennial', 'Gen X'],
                'key_ingredients': ['SPF 17', 'Vitamin E'],
                'benefits': ['perfect match', 'natural finish', 'buildable coverage', 'inclusive'],
                'trend_keywords': ['foundation', 'makeup', 'coverage', 'natural', 'inclusive beauty', 'shade match'],
                'price_range': 'affordable',
                'skin_type': ['all skin types']
            },
            {
                'product_id': 'LOR006',
                'name': 'Voluminous Lash Paradise Mascara',
                'category': 'makeup',
                'subcategory': 'mascara',
                'description': 'Volumizing mascara for fuller, longer lashes with intense black formula',
                'target_demographic': ['Gen Z', 'Millennial'],
                'key_ingredients': ['Rose Hip Oil', 'Castor Oil'],
                'benefits': ['volumizing', 'lengthening', 'intense black', 'no clumping'],
                'trend_keywords': ['mascara', 'lashes', 'volume', 'makeup', 'eyes', 'dramatic'],
                'price_range': 'affordable',
                'skin_type': ['all skin types']
            },
            {
                'product_id': 'LOR007',
                'name': 'Colour Riche Lipstick',
                'category': 'makeup',
                'subcategory': 'lipstick',
                'description': 'Luxurious lipstick with rich color and moisturizing formula',
                'target_demographic': ['Millennial', 'Gen X'],
                'key_ingredients': ['Vitamin E', 'Omega 3'],
                'benefits': ['rich color', 'moisturizing', 'long-wearing', 'comfortable'],
                'trend_keywords': ['lipstick', 'lips', 'color', 'makeup', 'luxury', 'bold'],
                'price_range': 'mid-range',
                'skin_type': ['all skin types']
            },
            {
                'product_id': 'LOR008',
                'name': 'Infallible Pro-Glow Foundation',
                'category': 'makeup',
                'subcategory': 'foundation',
                'description': 'Luminous foundation for a natural glow that lasts up to 24 hours',
                'target_demographic': ['Gen Z', 'Millennial'],
                'key_ingredients': ['Pro-Glow Complex'],
                'benefits': ['luminous finish', '24-hour wear', 'natural glow', 'buildable'],
                'trend_keywords': ['glow', 'dewy', 'luminous', 'foundation', 'natural', 'glowing skin'],
                'price_range': 'mid-range',
                'skin_type': ['normal', 'dry']
            },
            
            # HAIR CARE PRODUCTS
            {
                'product_id': 'LOR009',
                'name': 'Elvive Total Repair 5 Shampoo',
                'category': 'hair care',
                'subcategory': 'shampoo',
                'description': 'Repairing shampoo for damaged hair with Pro-Keratin and Ceramide',
                'target_demographic': ['Millennial', 'Gen X'],
                'key_ingredients': ['Pro-Keratin', 'Ceramide'],
                'benefits': ['repairing', 'strengthening', 'smoothing', 'damage protection'],
                'trend_keywords': ['hair care', 'repair', 'damaged hair', 'keratin', 'healthy hair'],
                'price_range': 'affordable',
                'hair_type': ['damaged', 'dry', 'chemically treated']
            },
            {
                'product_id': 'LOR010',
                'name': 'Colorista Hair Makeup',
                'category': 'hair care',
                'subcategory': 'color',
                'description': 'Temporary hair color for bold, creative looks that wash out',
                'target_demographic': ['Gen Z'],
                'key_ingredients': ['Temporary Color Pigments'],
                'benefits': ['temporary', 'bold color', 'creative', 'washable'],
                'trend_keywords': ['hair color', 'temporary', 'bold', 'creative', 'fun', 'experiment'],
                'price_range': 'affordable',
                'hair_type': ['all hair types']
            },
            {
                'product_id': 'LOR011',
                'name': 'Dream Lengths Shampoo',
                'category': 'hair care',
                'subcategory': 'shampoo',
                'description': 'Lengthening shampoo with Castor Oil and Vitamins for long, strong hair',
                'target_demographic': ['Gen Z', 'Millennial'],
                'key_ingredients': ['Castor Oil', 'Vitamin B3', 'Vitamin B5'],
                'benefits': ['lengthening', 'strengthening', 'growth support', 'nourishing'],
                'trend_keywords': ['long hair', 'hair growth', 'strong hair', 'length', 'healthy hair'],
                'price_range': 'affordable',
                'hair_type': ['long hair', 'fine hair']
            },
            {
                'product_id': 'LOR012',
                'name': 'Stylista Hair Styling Cream',
                'category': 'hair care',
                'subcategory': 'styling',
                'description': 'Versatile styling cream for flexible hold and natural movement',
                'target_demographic': ['Gen Z', 'Millennial'],
                'key_ingredients': ['Flexible Polymers'],
                'benefits': ['flexible hold', 'natural movement', 'versatile', 'non-sticky'],
                'trend_keywords': ['hair styling', 'natural', 'flexible', 'movement', 'effortless'],
                'price_range': 'mid-range',
                'hair_type': ['all hair types']
            },
            
            # SPECIALTY PRODUCTS
            {
                'product_id': 'LOR013',
                'name': 'Men Expert Hydra Energetic Moisturizer',
                'category': 'men',
                'subcategory': 'moisturizer',
                'description': 'Energizing moisturizer for men with Vitamin C and Guarana',
                'target_demographic': ['Millennial Men', 'Gen X Men'],
                'key_ingredients': ['Vitamin C', 'Guarana', 'Menthol'],
                'benefits': ['energizing', 'hydrating', 'refreshing', 'anti-fatigue'],
                'trend_keywords': ['men skincare', 'energizing', 'masculine', 'grooming', 'fresh'],
                'price_range': 'affordable',
                'skin_type': ['all skin types']
            },
            {
                'product_id': 'LOR014',
                'name': 'Age Perfect Golden Age Serum',
                'category': 'skincare',
                'subcategory': 'serum',
                'description': 'Anti-aging serum specifically formulated for mature skin 60+',
                'target_demographic': ['Baby Boomer', 'Gen X'],
                'key_ingredients': ['Peony Extract', 'Calcium B5'],
                'benefits': ['mature skin care', 'firming', 'radiance', 'comfort'],
                'trend_keywords': ['mature skin', 'aging gracefully', 'senior beauty', 'wisdom', 'confidence'],
                'price_range': 'premium',
                'skin_type': ['mature', 'dry']
            },
            {
                'product_id': 'LOR015',
                'name': 'Paradise Enchanted Eyeshadow Palette',
                'category': 'makeup',
                'subcategory': 'eyeshadow',
                'description': 'Vibrant eyeshadow palette with tropical-inspired shades',
                'target_demographic': ['Gen Z', 'Millennial'],
                'key_ingredients': ['Coconut Oil', 'Vitamin E'],
                'benefits': ['vibrant colors', 'blendable', 'long-wearing', 'tropical vibes'],
                'trend_keywords': ['eyeshadow', 'colorful', 'tropical', 'vibrant', 'creative makeup', 'summer'],
                'price_range': 'mid-range',
                'skin_type': ['all skin types']
            }
        ]
        
        # Create DataFrame
        self.product_database = pd.DataFrame(products_data)
        
        # Create product-keyword mapping
        self._create_product_keyword_mapping()
        
        # Save product database
        self.product_database.to_csv('data/products/loreal_product_database.csv', index=False)
        
        logger.info(f"✅ Product database created: {len(self.product_database)} products")
        logger.info(f"   📊 Categories: {self.product_database['category'].nunique()}")
        logger.info(f"   🎯 Target demographics: {len(set([demo for demos in self.product_database['target_demographic'] for demo in demos]))}")
        
        return self.product_database
    
    def _create_product_keyword_mapping(self):
        """Create searchable product-keyword mapping dictionary"""
        self.product_keywords = {}
        
        for idx, product in self.product_database.iterrows():
            product_id = product['product_id']
            
            # Combine all text fields for keyword mapping
            all_keywords = []
            all_keywords.extend(product['trend_keywords'])
            all_keywords.extend(product['benefits'])
            all_keywords.extend(product['key_ingredients'])
            all_keywords.append(product['category'])
            all_keywords.append(product['subcategory'])
            all_keywords.extend(product['target_demographic'])
            
            # Clean and normalize keywords
            normalized_keywords = []
            for keyword in all_keywords:
                if isinstance(keyword, str):
                    normalized_keywords.append(keyword.lower().strip())
            
            self.product_keywords[product_id] = {
                'name': product['name'],
                'keywords': list(set(normalized_keywords)),
                'category': product['category'],
                'description': product['description']
            }
        
        # Save keyword mapping
        with open('data/products/product_keyword_mapping.json', 'w') as f:
            json.dump(self.product_keywords, f, indent=2)
    
    def load_trend_data(self) -> Dict:
        """Load trend data from previous phases"""
        logger.info("📊 Loading trend data from previous phases...")
        
        trend_sources = {
            'nlp_analysis': 'data/processed/phase3_nlp_analysis.json',
            'segment_classification': 'data/processed/phase4_segment_analysis.json',
            'forecasting': 'data/processed/phase5_forecasting_analysis.json',
            'audio_analysis': 'data/processed/phase6_audio_analysis.json'
        }
        
        self.trend_data = {}
        
        for source_name, file_path in trend_sources.items():
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r') as f:
                        data = json.load(f)
                    self.trend_data[source_name] = data
                    logger.info(f"   ✅ Loaded {source_name}")
                except Exception as e:
                    logger.warning(f"   ⚠️ Failed to load {source_name}: {str(e)}")
            else:
                logger.warning(f"   ⚠️ File not found: {file_path}")
        
        logger.info(f"✅ Trend data loaded from {len(self.trend_data)} sources")
        return self.trend_data
    
    def match_trends_to_products(self) -> Dict:
        """
        Story 7.2: AI-Powered Product Matcher
        Match trends to relevant L'Oréal products using AI analysis
        """
        logger.info("🤖 Starting AI-powered trend-to-product matching...")
        
        if self.product_database is None:
            raise ValueError("Product database not created. Call create_loreal_product_database() first.")
        
        if not self.trend_data:
            raise ValueError("Trend data not loaded. Call load_trend_data() first.")
        
        matching_results = {
            'hashtag_matches': {},
            'topic_matches': {},
            'keyword_matches': {},
            'audio_transcript_matches': {},
            'summary': {}
        }
        
        # 1. Match trending hashtags to products
        logger.info("   🏷️ Matching trending hashtags...")
        hashtag_matches = self._match_hashtags_to_products()
        matching_results['hashtag_matches'] = hashtag_matches
        
        # 2. Match topic clusters to products
        logger.info("   🔍 Matching topic clusters...")
        topic_matches = self._match_topics_to_products()
        matching_results['topic_matches'] = topic_matches
        
        # 3. Match extracted keywords to products
        logger.info("   🔤 Matching keywords...")
        keyword_matches = self._match_keywords_to_products()
        matching_results['keyword_matches'] = keyword_matches
        
        # 4. Match audio transcript keywords to products
        logger.info("   🎙️ Matching audio transcripts...")
        audio_matches = self._match_audio_transcripts_to_products()
        matching_results['audio_transcript_matches'] = audio_matches
        
        # 5. Generate summary and confidence scores
        matching_results['summary'] = self._generate_matching_summary(matching_results)
        
        self.matching_results = matching_results
        
        logger.info("✅ AI-powered matching completed")
        logger.info(f"   📊 Hashtag matches: {len(hashtag_matches)}")
        logger.info(f"   🔍 Topic matches: {len(topic_matches)}")
        logger.info(f"   🔤 Keyword matches: {len(keyword_matches)}")
        logger.info(f"   🎙️ Audio matches: {len(audio_matches)}")
        
        return matching_results
    
    def _match_hashtags_to_products(self) -> Dict:
        """Match trending hashtags to products"""
        hashtag_matches = {}
        
        # Get hashtag trends from NLP analysis
        if 'nlp_analysis' in self.trend_data:
            hashtag_trends = self.trend_data['nlp_analysis'].get('hashtag_trends', {})
            
            for hashtag, trend_data in hashtag_trends.items():
                # Clean hashtag
                clean_hashtag = hashtag.replace('#', '').lower()
                
                # Find matching products
                matches = self._find_product_matches(clean_hashtag)
                
                if matches:
                    hashtag_matches[hashtag] = {
                        'trend_data': trend_data,
                        'product_matches': matches,
                        'match_type': 'hashtag'
                    }
        
        return hashtag_matches
    
    def _match_topics_to_products(self) -> Dict:
        """Match topic clusters to products"""
        topic_matches = {}
        
        # Get topic information from NLP analysis
        if 'nlp_analysis' in self.trend_data:
            topics = self.trend_data['nlp_analysis'].get('topics', {})
            
            for topic_id, topic_info in topics.items():
                if isinstance(topic_info, dict) and 'top_words' in topic_info:
                    # Combine top words for matching
                    topic_text = ' '.join(topic_info['top_words'])
                    
                    # Find matching products
                    matches = self._find_product_matches(topic_text)
                    
                    if matches:
                        topic_matches[f'topic_{topic_id}'] = {
                            'topic_info': topic_info,
                            'product_matches': matches,
                            'match_type': 'topic'
                        }
        
        return topic_matches
    
    def _match_keywords_to_products(self) -> Dict:
        """Match extracted keywords to products"""
        keyword_matches = {}
        
        # Get keywords from NLP analysis
        if 'nlp_analysis' in self.trend_data:
            keywords = self.trend_data['nlp_analysis'].get('extracted_keywords', [])
            
            # Group similar keywords and find matches
            for keyword in keywords[:50]:  # Limit to top 50 keywords
                matches = self._find_product_matches(keyword)
                
                if matches:
                    keyword_matches[keyword] = {
                        'product_matches': matches,
                        'match_type': 'keyword'
                    }
        
        return keyword_matches
    
    def _match_audio_transcripts_to_products(self) -> Dict:
        """Match audio transcript keywords to products"""
        audio_matches = {}
        
        # Get audio transcript keywords
        if 'audio_analysis' in self.trend_data:
            transcript_data = self.trend_data['audio_analysis'].get('transcript_generation', {})
            keywords = transcript_data.get('keywords', [])
            
            for keyword in keywords:
                matches = self._find_product_matches(keyword)
                
                if matches:
                    audio_matches[keyword] = {
                        'product_matches': matches,
                        'match_type': 'audio_transcript'
                    }
        
        return audio_matches
    
    def _find_product_matches(self, query_text: str) -> List[Dict]:
        """Find products matching the query text"""
        matches = []
        query_lower = query_text.lower()
        
        for product_id, product_info in self.product_keywords.items():
            # Calculate match score
            match_score = 0
            matched_keywords = []
            
            # Direct keyword matching
            for keyword in product_info['keywords']:
                if keyword in query_lower or query_lower in keyword:
                    match_score += 1
                    matched_keywords.append(keyword)
            
            # Fuzzy matching for similar words
            for keyword in product_info['keywords']:
                similarity = difflib.SequenceMatcher(None, query_lower, keyword).ratio()
                if similarity > 0.8:  # High similarity threshold
                    match_score += similarity
                    matched_keywords.append(keyword)
            
            # Category matching
            if product_info['category'] in query_lower:
                match_score += 2
                matched_keywords.append(product_info['category'])
            
            # Name matching
            if any(word in product_info['name'].lower() for word in query_lower.split()):
                match_score += 1.5
            
            if match_score > 0:
                # Get full product details
                product_details = self.product_database[
                    self.product_database['product_id'] == product_id
                ].iloc[0].to_dict()
                
                matches.append({
                    'product_id': product_id,
                    'product_name': product_info['name'],
                    'match_score': float(match_score),
                    'matched_keywords': matched_keywords,
                    'confidence': min(match_score / 5.0, 1.0),  # Normalize to 0-1
                    'product_details': product_details
                })
        
        # Sort by match score and return top matches
        matches.sort(key=lambda x: x['match_score'], reverse=True)
        return matches[:5]  # Return top 5 matches
    
    def _generate_matching_summary(self, matching_results: Dict) -> Dict:
        """Generate summary of matching results"""
        summary = {
            'total_matches': 0,
            'high_confidence_matches': 0,
            'product_coverage': {},
            'category_distribution': {},
            'top_matched_products': []
        }
        
        all_matches = []
        
        # Collect all matches
        for match_type, matches in matching_results.items():
            if match_type != 'summary' and isinstance(matches, dict):
                for trend_item, match_data in matches.items():
                    if 'product_matches' in match_data:
                        for match in match_data['product_matches']:
                            match['trend_item'] = trend_item
                            match['match_type'] = match_type
                            all_matches.append(match)
        
        summary['total_matches'] = len(all_matches)
        
        # Count high confidence matches
        summary['high_confidence_matches'] = len([m for m in all_matches if m['confidence'] > 0.7])
        
        # Product coverage
        unique_products = set(m['product_id'] for m in all_matches)
        summary['product_coverage'] = {
            'unique_products_matched': len(unique_products),
            'total_products_in_database': len(self.product_database),
            'coverage_percentage': len(unique_products) / len(self.product_database) * 100
        }
        
        # Category distribution
        category_counts = {}
        for match in all_matches:
            category = match['product_details']['category']
            category_counts[category] = category_counts.get(category, 0) + 1
        summary['category_distribution'] = category_counts
        
        # Top matched products
        product_scores = {}
        for match in all_matches:
            product_id = match['product_id']
            if product_id not in product_scores:
                product_scores[product_id] = {
                    'product_name': match['product_name'],
                    'total_score': 0,
                    'match_count': 0,
                    'avg_confidence': 0
                }
            
            product_scores[product_id]['total_score'] += match['match_score']
            product_scores[product_id]['match_count'] += 1
            product_scores[product_id]['avg_confidence'] += match['confidence']
        
        # Calculate averages and sort
        for product_id, scores in product_scores.items():
            scores['avg_confidence'] = scores['avg_confidence'] / scores['match_count']
        
        top_products = sorted(
            product_scores.items(),
            key=lambda x: (x[1]['total_score'], x[1]['avg_confidence']),
            reverse=True
        )[:10]
        
        summary['top_matched_products'] = [
            {
                'product_id': product_id,
                'product_name': scores['product_name'],
                'total_score': scores['total_score'],
                'match_count': scores['match_count'],
                'avg_confidence': scores['avg_confidence']
            }
            for product_id, scores in top_products
        ]
        
        return summary
    
    def generate_marketing_opportunities(self) -> List[Dict]:
        """
        Story 7.3: Marketing Opportunity Generator
        Generate automatic alerts for high-potential product-trend matches
        """
        logger.info("🚨 Generating marketing opportunities...")
        
        if not self.matching_results:
            raise ValueError("Matching results not available. Call match_trends_to_products() first.")
        
        opportunities = []
        
        # Get forecasting data for trend velocity
        forecasting_data = self.trend_data.get('forecasting', {})
        roi_scores = forecasting_data.get('roi_scores', {})
        
        # Analyze each match type for opportunities
        for match_type, matches in self.matching_results.items():
            if match_type == 'summary':
                continue
            
            for trend_item, match_data in matches.items():
                if 'product_matches' in match_data:
                    for product_match in match_data['product_matches']:
                        # Calculate opportunity score
                        opportunity_score = self._calculate_opportunity_score(
                            trend_item, match_data, product_match, roi_scores
                        )
                        
                        if opportunity_score['total_score'] > 60:  # High potential threshold
                            opportunity = self._create_opportunity_alert(
                                trend_item, match_data, product_match, opportunity_score
                            )
                            opportunities.append(opportunity)
        
        # Sort by opportunity score
        opportunities.sort(key=lambda x: x['opportunity_score']['total_score'], reverse=True)
        
        # Generate campaign briefs for top opportunities
        for i, opportunity in enumerate(opportunities[:5]):  # Top 5 opportunities
            opportunity['campaign_brief'] = self._generate_campaign_brief(opportunity)
            opportunity['recommended_hashtags'] = self._generate_recommended_hashtags(opportunity)
        
        self.opportunities = opportunities
        
        logger.info(f"✅ Marketing opportunities generated: {len(opportunities)}")
        logger.info(f"   🎯 High-potential opportunities: {len([o for o in opportunities if o['opportunity_score']['total_score'] > 80])}")
        
        return opportunities
    
    def _calculate_opportunity_score(self, trend_item: str, match_data: Dict, 
                                   product_match: Dict, roi_scores: Dict) -> Dict:
        """Calculate opportunity score combining multiple factors"""
        
        # Base scores
        scores = {
            'trend_velocity': 0,
            'product_match_confidence': product_match['confidence'] * 100,
            'timing_window': 50,  # Default neutral timing
            'market_potential': 50  # Default neutral potential
        }
        
        # Get trend velocity from ROI scores
        trend_velocity_score = 0
        for trend_type, trend_roi_data in roi_scores.items():
            if trend_item in trend_roi_data:
                roi_data = trend_roi_data[trend_item]
                trend_velocity_score = roi_data.get('velocity_score', 0)
                break
        
        scores['trend_velocity'] = trend_velocity_score
        
        # Adjust timing window based on product category
        product_category = product_match['product_details']['category']
        if product_category == 'skincare':
            scores['timing_window'] = 70  # Skincare trends tend to be longer-lasting
        elif product_category == 'makeup':
            scores['timing_window'] = 60  # Makeup trends can be seasonal
        elif product_category == 'hair care':
            scores['timing_window'] = 65  # Hair trends moderate duration
        
        # Adjust market potential based on target demographic
        target_demo = product_match['product_details']['target_demographic']
        if 'Gen Z' in target_demo:
            scores['market_potential'] += 20  # Gen Z highly active on social media
        if 'Millennial' in target_demo:
            scores['market_potential'] += 15  # Millennials strong purchasing power
        
        # Calculate weighted total score
        weights = {
            'trend_velocity': 0.3,
            'product_match_confidence': 0.3,
            'timing_window': 0.2,
            'market_potential': 0.2
        }
        
        total_score = sum(scores[key] * weights[key] for key in scores.keys())
        
        return {
            'individual_scores': scores,
            'weights': weights,
            'total_score': total_score
        }
    
    def _create_opportunity_alert(self, trend_item: str, match_data: Dict, 
                                product_match: Dict, opportunity_score: Dict) -> Dict:
        """Create structured opportunity alert"""
        
        return {
            'alert_id': f"OPP_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{trend_item[:10]}",
            'trend_item': trend_item,
            'match_type': match_data['match_type'],
            'product': {
                'id': product_match['product_id'],
                'name': product_match['product_name'],
                'category': product_match['product_details']['category'],
                'target_demographic': product_match['product_details']['target_demographic']
            },
            'opportunity_score': opportunity_score,
            'match_confidence': product_match['confidence'],
            'matched_keywords': product_match['matched_keywords'],
            'priority': self._determine_priority(opportunity_score['total_score']),
            'created_at': datetime.now().isoformat(),
            'status': 'new'
        }
    
    def _determine_priority(self, total_score: float) -> str:
        """Determine priority level based on total score"""
        if total_score >= 80:
            return 'critical'
        elif total_score >= 70:
            return 'high'
        elif total_score >= 60:
            return 'medium'
        else:
            return 'low'
    
    def _generate_campaign_brief(self, opportunity: Dict) -> Dict:
        """Generate campaign brief template"""
        product = opportunity['product']
        trend_item = opportunity['trend_item']
        
        return {
            'campaign_name': f"{product['name']} x {trend_item} Campaign",
            'objective': f"Leverage trending {opportunity['match_type']} '{trend_item}' to promote {product['name']}",
            'target_audience': product['target_demographic'],
            'key_message': f"Discover how {product['name']} fits perfectly with the trending {trend_item} movement",
            'content_pillars': [
                f"Product benefits aligned with {trend_item}",
                "User-generated content featuring the product",
                "Educational content about the trend",
                "Behind-the-scenes product development"
            ],
            'success_metrics': [
                'Engagement rate increase',
                'Brand mention growth',
                'Product page visits',
                'Sales conversion'
            ],
            'budget_recommendation': self._suggest_budget(opportunity['opportunity_score']['total_score']),
            'timeline': '2-4 weeks'
        }
    
    def _suggest_budget(self, opportunity_score: float) -> str:
        """Suggest budget based on opportunity score"""
        if opportunity_score >= 80:
            return 'High ($10K-20K)'
        elif opportunity_score >= 70:
            return 'Medium ($5K-10K)'
        else:
            return 'Low ($2K-5K)'
    
    def _generate_recommended_hashtags(self, opportunity: Dict) -> List[str]:
        """Generate recommended hashtags for the campaign"""
        base_hashtags = ['#loreal', '#beauty']
        
        # Add product-specific hashtags
        product_name = opportunity['product']['name'].replace(' ', '').replace('-', '')
        base_hashtags.append(f"#{product_name.lower()}")
        
        # Add category hashtags
        category = opportunity['product']['category']
        if category == 'skincare':
            base_hashtags.extend(['#skincare', '#glowingskin', '#skincareroutine'])
        elif category == 'makeup':
            base_hashtags.extend(['#makeup', '#makeuptutorial', '#beautymakeup'])
        elif category == 'hair care':
            base_hashtags.extend(['#haircare', '#healthyhair', '#hairstyle'])
        
        # Add trend-specific hashtags
        trend_item = opportunity['trend_item']
        if trend_item.startswith('#'):
            base_hashtags.append(trend_item)
        else:
            base_hashtags.append(f"#{trend_item.replace(' ', '').lower()}")
        
        # Add demographic hashtags
        target_demo = opportunity['product']['target_demographic']
        if 'Gen Z' in target_demo:
            base_hashtags.extend(['#genz', '#youthful'])
        if 'Millennial' in target_demo:
            base_hashtags.extend(['#millennial', '#selfcare'])
        
        return list(set(base_hashtags))[:10]  # Return unique hashtags, max 10
    
    def run_full_product_matching_analysis(self) -> Dict:
        """
        Execute complete Phase 7 product matching and recommendation analysis
        """
        logger.info("🚀 Starting complete Phase 7 product matching analysis...")
        
        try:
            # Create L'Oréal product database
            self.create_loreal_product_database()
            
            # Load trend data from previous phases
            self.load_trend_data()
            
            # Match trends to products using AI
            matching_results = self.match_trends_to_products()
            
            # Generate marketing opportunities
            opportunities = self.generate_marketing_opportunities()
            
            # Compile final results
            final_results = {
                'product_database': {
                    'total_products': len(self.product_database),
                    'categories': self.product_database['category'].value_counts().to_dict(),
                    'demographics': {}
                },
                'matching_results': matching_results,
                'marketing_opportunities': opportunities,
                'summary': {
                    'processing_date': datetime.now().isoformat(),
                    'total_products': len(self.product_database),
                    'total_matches': matching_results['summary']['total_matches'],
                    'high_confidence_matches': matching_results['summary']['high_confidence_matches'],
                    'marketing_opportunities': len(opportunities),
                    'high_priority_opportunities': len([o for o in opportunities if o['priority'] in ['critical', 'high']]),
                    'product_coverage_percentage': matching_results['summary']['product_coverage']['coverage_percentage']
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
            with open("data/processed/phase7_product_matching_analysis.json", 'w') as f:
                json.dump(cleaned_results, f, indent=2)
            
            logger.info("🎉 Phase 7 product matching analysis completed successfully!")
            logger.info(f"📊 Analyzed {len(self.product_database)} L'Oréal products")
            logger.info(f"🤖 Generated {matching_results['summary']['total_matches']} trend-product matches")
            logger.info(f"🚨 Identified {len(opportunities)} marketing opportunities")
            logger.info(f"🎯 High-priority opportunities: {len([o for o in opportunities if o['priority'] in ['critical', 'high']])}")
            
            return final_results
            
        except Exception as e:
            logger.error(f"❌ Product matching analysis failed: {str(e)}")
            raise

def main():
    """Main execution function for Phase 7"""
    matcher = ProductMatcher()
    results = matcher.run_full_product_matching_analysis()
    return results

if __name__ == "__main__":
    main()
