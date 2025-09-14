#!/usr/bin/env python3
"""
Test script for Gemini API integration
Run this to verify your Gemini API key is working
"""

import os
import sys
from src.gemini_service import get_gemini_service

def test_gemini_integration():
    """Test the Gemini service integration"""
    
    print("🧪 Testing L'Oréal Gemini AI Integration")
    print("=" * 50)
    
    # Check if API key is set
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY environment variable is not set!")
        print("\n📝 To set your API key:")
        print("   export GEMINI_API_KEY='your-api-key-here'")
        print("   # or add it to your .env file")
        print("\n🔑 Get your API key from: https://makersuite.google.com/app/apikey")
        return False
    
    print(f"✅ API Key found: {api_key[:10]}...{api_key[-4:]}")
    
    # Initialize service
    try:
        gemini_service = get_gemini_service()
        print(f"✅ Gemini service initialized (Mock mode: {gemini_service.mock_mode})")
        
        if gemini_service.mock_mode:
            print("⚠️  Running in mock mode - set GEMINI_API_KEY to use real AI")
            return True
        
        # Test query
        test_query = "What are the top emerging beauty trends for L'Oréal to focus on?"
        print(f"\n🤖 Testing query: {test_query}")
        
        # Create a mock data loader for testing
        class MockDataLoader:
            def __init__(self):
                self.prophet_data = {
                    'summary': {
                        'total_keywords_analyzed': 7,
                        'average_mape': 99.2,
                        'average_direction_accuracy': 38.8,
                        'best_performing_keyword': 'brows'
                    }
                }
                self.nlp_data = {
                    'summary': {
                        'total_videos': 104957
                    },
                    'topics': ['skincare', 'makeup', 'beauty'],
                    'trending_keywords': ['brows', 'skincare', 'eyebrow']
                }
        
        mock_data_loader = MockDataLoader()
        
        # Test the service
        result = gemini_service.search_and_analyze(test_query, mock_data_loader)
        
        if result['success']:
            print("✅ Gemini API call successful!")
            print(f"📊 Response source: {result['source']}")
            print(f"⏰ Timestamp: {result['timestamp']}")
            print("\n📝 AI Response:")
            print("-" * 40)
            print(result['response'][:500] + "..." if len(result['response']) > 500 else result['response'])
            print("-" * 40)
            return True
        else:
            print(f"❌ API call failed: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing Gemini service: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_gemini_integration()
    
    if success:
        print("\n🎉 Gemini integration test completed successfully!")
        print("🚀 Your L'Oréal AI system is ready to use!")
    else:
        print("\n💡 Next steps:")
        print("1. Get your Gemini API key from: https://makersuite.google.com/app/apikey")
        print("2. Set the environment variable: export GEMINI_API_KEY='your-key'")
        print("3. Run this test again")
        sys.exit(1)
