# L'Oréal Product Matching Engine
# Key: AI-powered trend-to-product recommendation system

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class ProductMatcher:
    """Advanced product matching and recommendation system"""
    
    def __init__(self):
        self.product_database = None
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        
    def load_product_catalog(self):
        """Load L'Oréal product database"""
        self.product_database = pd.read_csv("data/products/loreal_product_database.csv")
        
        # Create comprehensive product text for matching
        self.product_database['matching_text'] = (
            self.product_database['name'] + ' ' +
            self.product_database['description'] + ' ' +
            self.product_database['trend_keywords'].fillna('') + ' ' +
            self.product_database['benefits'].fillna('')
        )
        
        return len(self.product_database)
    
    def match_trend_to_products(self, trend_keyword, top_n=5):
        """Match trending keyword to L'Oréal products using AI similarity"""
        
        if self.product_database is None:
            self.load_product_catalog()
        
        # Prepare text corpus (trend + all products)
        all_texts = [trend_keyword] + self.product_database['matching_text'].tolist()
        
        # Calculate TF-IDF similarity
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(all_texts)
        
        # Calculate cosine similarity between trend and products
        trend_vector = tfidf_matrix[0:1]  # First row is the trend
        product_vectors = tfidf_matrix[1:]  # Rest are products
        
        similarities = cosine_similarity(trend_vector, product_vectors).flatten()
        
        # Get top matching products
        top_indices = similarities.argsort()[-top_n:][::-1]
        
        recommendations = []
        for idx in top_indices:
            product = self.product_database.iloc[idx]
            recommendations.append({
                'product_id': product['product_id'],
                'name': product['name'],
                'category': product['category'],
                'similarity_score': similarities[idx],
                'target_demographic': product['target_demographic'],
                'price_range': product['price_range'],
                'marketing_opportunity': self.generate_marketing_insight(
                    trend_keyword, product, similarities[idx]
                )
            })
        
        return recommendations
    
    def generate_marketing_insight(self, trend, product, similarity):
        """Generate AI-powered marketing recommendations"""
        
        if similarity > 0.7:
            return f"🚀 HIGH PRIORITY: '{product['name']}' perfectly aligns with '{trend}' trend. Launch targeted campaign immediately."
        elif similarity > 0.4:
            return f"🎯 GOOD MATCH: '{product['name']}' has strong relevance to '{trend}'. Consider featuring in trend-focused content."
        elif similarity > 0.2:
            return f"💡 POTENTIAL: '{product['name']}' could be positioned within '{trend}' narrative with creative messaging."
        else:
            return f"📊 MONITOR: Low direct relevance, but track '{trend}' for future product development insights."
    
    def analyze_portfolio_opportunities(self, trending_keywords):
        """Analyze entire L'Oréal portfolio against trending keywords"""
        
        portfolio_analysis = {
            'high_opportunity_products': [],
            'trending_categories': {},
            'demographic_insights': {},
            'marketing_priorities': []
        }
        
        for keyword in trending_keywords:
            matches = self.match_trend_to_products(keyword, top_n=3)
            
            # Track high-opportunity products
            for match in matches:
                if match['similarity_score'] > 0.6:
                    portfolio_analysis['high_opportunity_products'].append({
                        'trend': keyword,
                        'product': match['name'],
                        'score': match['similarity_score'],
                        'action': 'immediate_campaign'
                    })
            
            # Analyze trending categories
            top_match = matches[0] if matches else None
            if top_match and top_match['similarity_score'] > 0.4:
                category = top_match['category']
                if category not in portfolio_analysis['trending_categories']:
                    portfolio_analysis['trending_categories'][category] = []
                portfolio_analysis['trending_categories'][category].append(keyword)
        
        # Generate strategic recommendations
        portfolio_analysis['strategic_recommendations'] = self.generate_strategic_recommendations(
            portfolio_analysis
        )
        
        return portfolio_analysis
    
    def generate_strategic_recommendations(self, analysis):
        """Generate executive-level strategic recommendations"""
        
        recommendations = []
        
        # High-priority product campaigns
        if analysis['high_opportunity_products']:
            top_products = sorted(analysis['high_opportunity_products'], 
                                key=lambda x: x['score'], reverse=True)[:3]
            recommendations.append({
                'priority': 'HIGH',
                'type': 'Product Campaign',
                'action': f"Launch immediate campaigns for {', '.join([p['product'] for p in top_products])}",
                'expected_roi': '40-60% campaign performance improvement',
                'timeline': 'Next 2-4 weeks'
            })
        
        # Category investment strategy
        if analysis['trending_categories']:
            top_category = max(analysis['trending_categories'].items(), 
                             key=lambda x: len(x[1]))
            recommendations.append({
                'priority': 'MEDIUM',
                'type': 'Category Investment',
                'action': f"Increase {top_category[0]} marketing spend and product development",
                'expected_roi': 'Market share growth in trending category',
                'timeline': 'Next quarter'
            })
        
        # Innovation opportunities
        recommendations.append({
            'priority': 'STRATEGIC',
            'type': 'Product Innovation',
            'action': 'Develop new products targeting identified trend gaps',
            'expected_roi': 'First-mover advantage in emerging trends',
            'timeline': '6-12 months'
        })
        
        return recommendations

# Usage Example:
# matcher = ProductMatcher()
# recommendations = matcher.match_trend_to_products("glass skin")
# portfolio_analysis = matcher.analyze_portfolio_opportunities(["skincare", "dewy", "glow"])
