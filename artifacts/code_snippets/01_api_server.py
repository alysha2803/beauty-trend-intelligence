# L'Oréal Trend Analysis - Core API Server
# Key: Flask-based backend serving ML predictions to React frontend

from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
from gemini_service import get_gemini_service
from trend_detail_analyzer import TrendDetailAnalyzer

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

class DataLoader:
    """Load and serve real backend data"""
    
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.processed_dir = os.path.join(data_dir, "processed")
        
        # Load all ML analysis results
        self.nlp_data = self.load_json("phase3_nlp_analysis.json")
        self.forecasting_data = self.load_json("phase5_forecasting_analysis.json")
        self.segment_data = self.load_json("phase4_segment_analysis.json")
        self.product_data = self.load_json("phase7_product_matching_analysis.json")
        self.prophet_data = self.load_json("advanced_prophet_results.json")
        
        # Initialize AI trend analyzer
        self.trend_analyzer = TrendDetailAnalyzer(self)

@app.route('/api/trends/trending', methods=['GET'])
def get_trending_keywords():
    """Get top trending keywords with Prophet forecasting"""
    try:
        # Get Prophet forecasting results
        prophet_results = data_loader.prophet_data.get('forecasting_results', [])
        
        # Filter for emerging trends (>15% growth)
        trending = []
        for result in prophet_results:
            if result.get('trend_stage') == 'emerging':
                trending.append({
                    'keyword': result['keyword'],
                    'stage': result['trend_stage'],
                    'accuracy': result.get('accuracy_metrics', {}).get('mape', 0),
                    'growth_rate': result.get('growth_rate', 0),
                    'confidence': result.get('confidence', 0),
                    'timing': result.get('business_recommendation', 'Analyze further')
                })
        
        return jsonify({
            'success': True,
            'trending_keywords': trending[:10],  # Top 10
            'total_analyzed': len(prophet_results)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# AI-powered trend analysis endpoint
@app.route('/api/trends/analyze', methods=['POST'])
def analyze_trend_with_ai():
    """Analyze trend using Gemini AI"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '')
        
        # Use Gemini service for deep analysis
        gemini = get_gemini_service()
        analysis = data_loader.trend_analyzer.analyze_trend_detail(keyword, gemini)
        
        return jsonify({
            'success': True,
            'analysis': analysis
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    data_loader = DataLoader()
    app.run(debug=True, host='0.0.0.0', port=5000)
