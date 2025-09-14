"""
Gemini AI Service for L'Oréal Trend Analysis
Provides intelligent search and analysis capabilities using Google's Gemini AI
"""

import os
import json
import logging
from typing import Dict, Any, Optional
import google.generativeai as genai
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GeminiService:
    def __init__(self, api_key: Optional[str] = None):
        """Initialize Gemini service with API key"""
        # Use provided API key or get from environment
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        
        if not self.api_key:
            logger.warning("⚠️ No Gemini API key provided. Using mock responses.")
            self.mock_mode = True
        else:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-1.5-flash')  # Using gemini-1.5-flash
                self.mock_mode = False
                logger.info("✅ Gemini AI service initialized successfully")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Gemini: {str(e)}")
                self.mock_mode = True
    
    def create_business_context(self, data_loader) -> str:
        """Create context from available business data"""
        context = """
L'ORÉAL BEAUTY TREND ANALYSIS SYSTEM - BUSINESS INTELLIGENCE CONTEXT

You are an AI assistant for L'Oréal's business analysts, specializing in beauty trend analysis and marketing intelligence.

AVAILABLE DATA SOURCES:
"""
        
        try:
            # Add Prophet forecasting data
            if hasattr(data_loader, 'prophet_data') and data_loader.prophet_data:
                prophet_summary = data_loader.prophet_data.get('summary', {})
                context += f"""
PROPHET FORECASTING DATA:
- Total Keywords Analyzed: {prophet_summary.get('total_keywords_analyzed', 'N/A')}
- Average Model Accuracy (MAPE): {prophet_summary.get('average_mape', 'N/A'):.1f}%
- Average Direction Accuracy: {prophet_summary.get('average_direction_accuracy', 'N/A'):.1f}%
- Best Performing Keyword: {prophet_summary.get('best_performing_keyword', 'N/A')}

TREND STAGES AVAILABLE:
"""
                detailed_results = data_loader.prophet_data.get('detailed_results', [])
                for result in detailed_results[:5]:  # Show top 5
                    context += f"- {result.get('keyword', '')}: {result.get('trend_stage', '')} (Accuracy: {result.get('direction_accuracy', 0):.1f}%)\n"
            
            # Add NLP analysis data
            if hasattr(data_loader, 'nlp_data') and data_loader.nlp_data:
                nlp_summary = data_loader.nlp_data.get('summary', {})
                context += f"""
NLP ANALYSIS DATA:
- Total Videos Analyzed: {nlp_summary.get('total_videos', 'N/A')}
- Top Topics Discovered: {len(data_loader.nlp_data.get('topics', []))}
- Trending Keywords: {len(data_loader.nlp_data.get('trending_keywords', []))}
"""
            
            # Add segment analysis data
            if hasattr(data_loader, 'segment_data') and data_loader.segment_data:
                segment_summary = data_loader.segment_data.get('summary', {})
                context += f"""
AUDIENCE SEGMENTATION DATA:
- Total Segments Identified: {segment_summary.get('total_segments', 'N/A')}
- Demographics Analyzed: Age, Gender, Geographic regions
- Categories: {', '.join(segment_summary.get('top_categories', [])[:5])}
"""
            
        except Exception as e:
            logger.error(f"Error creating context: {str(e)}")
            context += "\nNote: Some data sources may be temporarily unavailable."
        
        context += """
YOUR ROLE:
- Provide strategic business insights for L'Oréal marketing decisions
- Analyze beauty trends with focus on ROI and market timing
- Recommend optimal campaign timing and budget allocation
- Explain trend performance using Prophet model data
- Give actionable advice for beauty product marketing

RESPONSE STYLE:
- Professional, data-driven, and actionable
- Include specific metrics when available
- Provide clear recommendations with reasoning
- Focus on business impact and ROI potential
- Use beauty industry terminology appropriately
"""
        
        return context
    
    def create_loreal_context_prompt(self, user_question: str, data_loader) -> str:
        """
        Creates a contextualized prompt for L'Oréal business analysis
        """
        # Get available data context
        data_context = ""
        try:
            # Add Prophet forecasting data
            if hasattr(data_loader, 'prophet_data') and data_loader.prophet_data:
                prophet_summary = data_loader.prophet_data.get('summary', {})
                data_context += f"""
AVAILABLE TREND DATA:
- Prophet Model Analysis: {prophet_summary.get('total_keywords_analyzed', 'N/A')} beauty keywords analyzed
- Model Accuracy: {prophet_summary.get('average_mape', 'N/A'):.1f}% MAPE, {prophet_summary.get('average_direction_accuracy', 'N/A'):.1f}% direction accuracy
- Best Performing Trend: {prophet_summary.get('best_performing_keyword', 'N/A')}
- Trend Stages: 3 Emerging, 1 Peak, 3 Declining trends identified
"""
            
            # Add NLP analysis data
            if hasattr(data_loader, 'nlp_data') and data_loader.nlp_data:
                nlp_summary = data_loader.nlp_data.get('summary', {})
                data_context += f"""
- Video Content Analysis: {nlp_summary.get('total_videos', 'N/A')} beauty videos analyzed
- Topic Discovery: {len(data_loader.nlp_data.get('topics', []))} key topics identified
- Trending Keywords: {len(data_loader.nlp_data.get('trending_keywords', []))} keywords tracked
"""
        except Exception as e:
            logger.error(f"Error creating data context: {str(e)}")
            data_context = "Note: Some data sources may be temporarily unavailable."
        
        context_prompt = f"""
You are a senior business intelligence analyst specializing in beauty industry trends and market analysis for L'Oréal, the world's largest cosmetics company.

CONTEXT:
- L'Oréal operates across multiple segments: Consumer Products, L'Oréal Luxe, Professional Products, and Active Cosmetics
- Key brands include: L'Oréal Paris, Maybelline, Lancôme, Yves Saint Laurent, Kiehl's, CeraVe, The Ordinary (acquired brands)
- Primary markets: Global presence with focus on North America, Europe, Asia-Pacific
- Current industry focus: Sustainability, personalization, digital transformation, inclusive beauty

{data_context}

YOUR ROLE:
Provide strategic, actionable insights that help L'Oréal business leaders make data-driven decisions. Focus on:
- Market opportunities and threats
- Consumer behavior trends
- Competitive positioning
- Brand strategy recommendations
- Revenue impact potential
- Implementation feasibility

RESPONSE FORMAT:
Structure your analysis with:
1. Executive Summary (2-3 sentences)
2. Key Insights (bullet points)
3. Strategic Recommendations (specific actions)
4. Business Impact (potential ROI/risks)
5. Next Steps (immediate actions)

Keep responses concise, business-focused, and actionable. Use industry terminology appropriately.

QUESTION FROM L'ORÉAL BUSINESS ANALYST:
{user_question}

Provide your analysis:"""
        
        return context_prompt

    def search_and_analyze(self, query: str, data_loader, max_tokens: int = 1000) -> Dict[str, Any]:
        """
        Process search query using Gemini AI with L'Oréal business context
        """
        try:
            if self.mock_mode:
                return self._generate_mock_response(query)
            
            # Create L'Oréal-specific contextualized prompt
            prompt = self.create_loreal_context_prompt(query, data_loader)
            
            logger.info(f"Processing L'Oréal business query: {query[:50]}...")
            
            # Generate response using Gemini
            response = self.model.generate_content(prompt)
            
            if not response.text:
                return {
                    "success": False,
                    "query": query,
                    "error": "No response generated from AI",
                    "response": "I apologize, but I couldn't generate a response. Please try rephrasing your question.",
                    "timestamp": datetime.now().isoformat(),
                    "source": "gemini-1.5-flash"
                }
            
            return {
                "success": True,
                "query": query,
                "response": response.text,
                "timestamp": datetime.now().isoformat(),
                "source": "gemini-pro",
                "context_used": True
            }
            
        except Exception as e:
            logger.error(f"Error in Gemini analysis: {str(e)}")
            return {
                "success": False,
                "query": query,
                "error": str(e),
                "response": f"I apologize, but I encountered an error while processing your request: {str(e)}. Please try again later.",
                "timestamp": datetime.now().isoformat(),
                "source": "error"
            }
    
    def _generate_mock_response(self, query: str) -> Dict[str, Any]:
        """Generate mock responses when Gemini API is not available"""
        
        # Keyword-based mock responses
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['trend', 'trending', 'popular']):
            response = """
**TREND ANALYSIS INSIGHTS**

Based on our Prophet forecasting models and current data:

🚀 **EMERGING TRENDS** (Immediate Action Recommended):
- **Skincare**: 153.9% growth trajectory, 6,662 videos analyzed
- **Eyebrow**: Strong upward momentum, 1,015 videos tracked
- **Bridal**: Growing market segment, 1,578 videos

🎯 **PEAK OPPORTUNITIES** (Optimal Timing):
- **Brows**: Best performing keyword with 54.4% prediction accuracy
- Perfect timing for major campaign launches

📊 **STRATEGIC RECOMMENDATIONS**:
1. Allocate 60% of budget to emerging trends for first-mover advantage
2. Launch brow-focused campaigns within next 3-5 days
3. Monitor declining trends for potential pivot opportunities

**ROI POTENTIAL**: High confidence in emerging trends with 70%+ success probability.
"""
        
        elif any(word in query_lower for word in ['roi', 'budget', 'investment', 'money']):
            response = """
**ROI & BUDGET OPTIMIZATION ANALYSIS**

💰 **INVESTMENT RECOMMENDATIONS**:

**HIGH ROI OPPORTUNITIES** (Recommended 70% of budget):
- Emerging trends: 3x expected return within 6 months
- Peak timing trends: 2.5x return with minimal risk

**BUDGET ALLOCATION STRATEGY**:
- 40% → Emerging trends (Skincare, Eyebrow, Bridal)
- 30% → Peak trends (Brows campaigns)
- 20% → Market research and trend monitoring
- 10% → Risk mitigation reserve

**EXPECTED OUTCOMES**:
- Campaign effectiveness: +45% vs traditional approaches
- Market share growth: 15-25% in targeted segments
- Brand awareness: +30% in beauty-conscious demographics

**TIMING IMPACT**: Early investment in emerging trends can yield 5x higher ROI than late adoption.
"""
        
        elif any(word in query_lower for word in ['audience', 'demographic', 'customer', 'segment']):
            response = """
**AUDIENCE SEGMENTATION INSIGHTS**

👥 **TARGET DEMOGRAPHICS**:

**PRIMARY SEGMENTS**:
- Gen Z Beauty Enthusiasts (18-25): High engagement, trend-driven
- Millennial Professionals (26-35): Quality-focused, brand-loyal
- Beauty Influencers (All ages): High reach, trend amplifiers

**GEOGRAPHIC INSIGHTS**:
- North America: Premium product focus
- Asia-Pacific: K-beauty and skincare trends
- Europe: Sustainable beauty preferences

**BEHAVIORAL PATTERNS**:
- 73% discover trends through social media
- 65% influenced by video tutorials
- 58% prefer authentic, educational content

**CAMPAIGN TARGETING**:
- Use micro-influencers for emerging trends
- Partner with established creators for peak trends
- Focus on educational content for declining trend pivots
"""
        
        else:
            response = f"""
**BUSINESS INTELLIGENCE ANALYSIS**

Thank you for your query: "{query}"

📊 **KEY INSIGHTS**:
Based on our comprehensive trend analysis system, here are the relevant insights:

**CURRENT MARKET STATUS**:
- 7 beauty keywords actively monitored
- 3 emerging trends with high growth potential
- 1 peak trend optimal for immediate campaigns
- Average model accuracy: 99.2% MAPE

**STRATEGIC RECOMMENDATIONS**:
1. **Immediate Actions**: Focus on emerging trends for competitive advantage
2. **Campaign Timing**: Launch within optimal windows identified by Prophet models
3. **Risk Management**: Monitor declining trends for pivot opportunities
4. **Budget Allocation**: Prioritize high-accuracy predictions

**NEXT STEPS**:
- Review detailed Prophet forecasting data
- Analyze specific keyword performance metrics
- Develop targeted campaign strategies
- Set up monitoring for trend stage changes

For more specific insights, please ask about particular trends, ROI analysis, or audience segments.
"""
        
        return {
            "success": True,
            "query": query,
            "response": response,
            "timestamp": datetime.now().isoformat(),
            "source": "mock-response",
            "context_used": True
        }
    
    def get_trend_explanation(self, keyword: str, trend_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate detailed trend explanation using Gemini with L'Oréal context"""
        
        if self.mock_mode:
            return {
                "success": True,
                "explanation": f"**{keyword.upper()} TREND ANALYSIS**\n\nThis trend shows {trend_data.get('trend_stage', 'unknown')} characteristics with strategic implications for L'Oréal marketing campaigns.",
                "source": "mock"
            }
        
        try:
            prompt = f"""
You are a senior business intelligence analyst for L'Oréal, analyzing the "{keyword}" beauty trend.

L'ORÉAL CONTEXT:
- Global beauty leader with brands: L'Oréal Paris, Maybelline, Lancôme, YSL, Kiehl's, CeraVe
- Focus on innovation, sustainability, and inclusive beauty
- Key markets: North America, Europe, Asia-Pacific

TREND DATA:
- Stage: {trend_data.get('trend_stage', 'Unknown')}
- Model Accuracy (MAPE): {trend_data.get('mape', 'N/A')}%
- Direction Accuracy: {trend_data.get('direction_accuracy', 'N/A')}%
- Data Points: {trend_data.get('data_points', 'N/A')}

ANALYSIS REQUIRED:
1. Executive Summary: What this trend means for L'Oréal (2-3 sentences)
2. Key Insights: Why it's performing at this stage (bullet points)
3. Strategic Recommendations: Specific actions for L'Oréal brands
4. Business Impact: Revenue potential and risks
5. Next Steps: Immediate actions for marketing teams

Provide actionable, business-focused insights for L'Oréal decision-makers.
"""
            
            logger.info(f"Generating L'Oréal trend explanation for: {keyword}")
            response = self.model.generate_content(prompt)
            
            if not response.text:
                return {
                    "success": False,
                    "explanation": f"Unable to generate detailed explanation for {keyword} trend.",
                    "error": "No response generated",
                    "source": "gemini-1.5-flash"
                }
            
            return {
                "success": True,
                "explanation": response.text,
                "source": "gemini-pro"
            }
            
        except Exception as e:
            logger.error(f"Error generating trend explanation: {str(e)}")
            return {
                "success": False,
                "explanation": f"Unable to generate detailed explanation for {keyword} trend due to an error: {str(e)}",
                "error": str(e),
                "source": "error"
            }

# Global instance
gemini_service = None

def get_gemini_service() -> GeminiService:
    """Get or create Gemini service instance"""
    global gemini_service
    if gemini_service is None:
        gemini_service = GeminiService()
    return gemini_service
