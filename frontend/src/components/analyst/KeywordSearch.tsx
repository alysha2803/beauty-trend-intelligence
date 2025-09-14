import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, TrendingUp, TrendingDown, Target, Brain, BarChart3, Clock, AlertTriangle, ExternalLink } from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { api } from '@/lib/api';

interface ProphetKeyword {
  keyword: string;
  mape: number;
  direction_accuracy: number;
  trend_stage: string;
  data_points: number;
  peak_timing_error: number;
  visualization_files: string[];
}

interface KeywordAnalysis {
  keyword: string;
  metrics: {
    mape: number;
    direction_accuracy: number;
    peak_timing_error: number;
    data_points: number;
  };
  trend_stage: string;
  visualization_files: string[];
  ai_explanation: {
    why_trending: string;
    business_impact: string;
    timing_recommendation: string;
    risk_assessment: string;
    model_confidence: string;
    data_quality: string;
    technical_details: string;
  };
}

const KeywordSearch: React.FC = () => {
  const navigate = useNavigate();
  const [searchTerm, setSearchTerm] = useState('');
  const [availableKeywords, setAvailableKeywords] = useState<ProphetKeyword[]>([]);
  const [selectedKeyword, setSelectedKeyword] = useState<KeywordAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load available keywords on component mount
  useEffect(() => {
    const loadKeywords = async () => {
      try {
        const response = await api.getProphetKeywords();
        setAvailableKeywords(response.keywords || []);
      } catch (err) {
        console.error('Failed to load keywords:', err);
        setError('Failed to load available keywords');
      }
    };

    loadKeywords();
  }, []);

  const handleSearch = async (keyword: string) => {
    if (!keyword.trim()) return;

    setLoading(true);
    setError(null);
    
    try {
      const response = await api.searchProphetKeyword(keyword);
      setSelectedKeyword(response);
    } catch (err: any) {
      setError(err.message || 'Failed to search keyword');
      setSelectedKeyword(null);
    } finally {
      setLoading(false);
    }
  };

  const handleKeywordClick = (keyword: string) => {
    // Navigate to detailed trend analysis page
    navigate(`/trends/${encodeURIComponent(keyword)}`);
  };

  const getTrendIcon = (stage: string) => {
    if (stage.includes('EMERGING')) return <TrendingUp className="h-4 w-4 text-blue-500" />;
    if (stage.includes('PEAK')) return <Target className="h-4 w-4 text-green-500" />;
    if (stage.includes('DECLINING')) return <TrendingDown className="h-4 w-4 text-red-500" />;
    return <BarChart3 className="h-4 w-4 text-gray-500" />;
  };

  const getTrendColor = (stage: string) => {
    if (stage.includes('EMERGING')) return 'bg-blue-100 text-blue-800 border-blue-200';
    if (stage.includes('PEAK')) return 'bg-green-100 text-green-800 border-green-200';
    if (stage.includes('DECLINING')) return 'bg-red-100 text-red-800 border-red-200';
    return 'bg-gray-100 text-gray-800 border-gray-200';
  };

  const getUrgencyLevel = (stage: string) => {
    if (stage.includes('EMERGING')) return { level: 'High', color: 'text-blue-600', icon: '🚀' };
    if (stage.includes('PEAK')) return { level: 'Optimal', color: 'text-green-600', icon: '🎯' };
    if (stage.includes('DECLINING')) return { level: 'Avoid', color: 'text-red-600', icon: '📉' };
    return { level: 'Monitor', color: 'text-gray-600', icon: '📊' };
  };

  return (
    <div className="space-y-6">
      {/* Search Header */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <span className="text-2xl">🔬</span>
            Prophet Model - Keyword Trend Analysis
          </CardTitle>
          <CardDescription>
            Advanced Prophet forecasting with AI explanations for specific beauty keywords
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-3 h-4 w-4 text-gray-400" />
              <Input
                placeholder="Search beauty trends (e.g., skincare, brows, transformation)..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch(searchTerm)}
                className="pl-10"
              />
            </div>
            <Button 
              onClick={() => handleSearch(searchTerm)}
              disabled={loading || !searchTerm.trim()}
            >
              {loading ? 'Analyzing...' : 'Analyze Trend'}
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Available Keywords */}
      <Card>
        <CardHeader>
          <CardTitle>Available Trend Keywords</CardTitle>
          <CardDescription>
            Click on any keyword to see detailed Prophet analysis and AI insights
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {availableKeywords.map((keyword) => {
              const urgency = getUrgencyLevel(keyword.trend_stage);
              return (
                <Card 
                  key={keyword.keyword}
                  className="cursor-pointer hover:shadow-md transition-shadow border-l-4 border-l-blue-500"
                  onClick={() => handleKeywordClick(keyword.keyword)}
                >
                  <CardContent className="p-4">
                    <div className="flex items-start justify-between mb-2">
                      <h3 className="font-semibold capitalize">{keyword.keyword}</h3>
                      {getTrendIcon(keyword.trend_stage)}
                    </div>
                    <Badge className={`text-xs mb-2 ${getTrendColor(keyword.trend_stage)}`}>
                      {keyword.trend_stage.split(' - ')[0]}
                    </Badge>
                    <div className="text-sm text-gray-600 space-y-1">
                      <div className="flex justify-between">
                        <span>Accuracy:</span>
                        <span className="font-medium">{keyword.direction_accuracy.toFixed(1)}%</span>
                      </div>
                      <div className="flex justify-between">
                        <span>Data Points:</span>
                        <span className="font-medium">{keyword.data_points}</span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span>Priority:</span>
                        <span className={`font-medium ${urgency.color}`}>
                          {urgency.icon} {urgency.level}
                        </span>
                      </div>
                    </div>
                    <div className="mt-3 pt-2 border-t border-gray-100 flex items-center justify-between text-xs text-gray-500">
                      <span>Click for detailed analysis</span>
                      <ExternalLink className="h-3 w-3" />
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </CardContent>
      </Card>

      {/* Error Display */}
      {error && (
        <Alert className="border-red-200 bg-red-50">
          <AlertTriangle className="h-4 w-4 text-red-500" />
          <AlertDescription className="text-red-700">
            {error}
          </AlertDescription>
        </Alert>
      )}

      {/* Detailed Analysis Results */}
      {selectedKeyword && (
        <div className="space-y-6">
          {/* Analysis Header */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="flex items-center gap-2 text-2xl">
                    {getTrendIcon(selectedKeyword.trend_stage)}
                    <span className="capitalize">{selectedKeyword.keyword}</span>
                  </CardTitle>
                  <CardDescription className="text-lg mt-1">
                    Comprehensive Prophet Analysis & AI Insights
                  </CardDescription>
                </div>
                <Badge className={`text-sm px-3 py-1 ${getTrendColor(selectedKeyword.trend_stage)}`}>
                  {selectedKeyword.trend_stage}
                </Badge>
              </div>
            </CardHeader>
          </Card>

          {/* Analysis Tabs */}
          <Tabs defaultValue="ai-insights" className="space-y-4">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="ai-insights">AI Insights</TabsTrigger>
              <TabsTrigger value="metrics">Performance Metrics</TabsTrigger>
              <TabsTrigger value="visualizations">Trend Charts</TabsTrigger>
            </TabsList>

            {/* AI Insights Tab */}
            <TabsContent value="ai-insights" className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Why Trending */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-lg">
                      <TrendingUp className="h-5 w-5 text-blue-500" />
                      Why It's Trending
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-gray-700 leading-relaxed">
                      {selectedKeyword.ai_explanation.why_trending}
                    </p>
                  </CardContent>
                </Card>

                {/* Business Impact */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-lg">
                      <BarChart3 className="h-5 w-5 text-green-500" />
                      Business Impact
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-gray-700 leading-relaxed">
                      {selectedKeyword.ai_explanation.business_impact}
                    </p>
                  </CardContent>
                </Card>

                {/* Timing Recommendation */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-lg">
                      <Clock className="h-5 w-5 text-purple-500" />
                      Timing Recommendation
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-gray-700 leading-relaxed">
                      {selectedKeyword.ai_explanation.timing_recommendation}
                    </p>
                  </CardContent>
                </Card>

                {/* Risk Assessment */}
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2 text-lg">
                      <AlertTriangle className="h-5 w-5 text-orange-500" />
                      Risk Assessment
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <p className="text-gray-700 leading-relaxed">
                      {selectedKeyword.ai_explanation.risk_assessment}
                    </p>
                  </CardContent>
                </Card>
              </div>

              {/* Model Confidence & Data Quality */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Alert className="border-blue-200 bg-blue-50">
                  <Brain className="h-4 w-4 text-blue-500" />
                  <AlertDescription className="text-blue-700">
                    <strong>Model Confidence:</strong> {selectedKeyword.ai_explanation.model_confidence}
                  </AlertDescription>
                </Alert>

                <Alert className="border-green-200 bg-green-50">
                  <BarChart3 className="h-4 w-4 text-green-500" />
                  <AlertDescription className="text-green-700">
                    <strong>Data Quality:</strong> {selectedKeyword.ai_explanation.data_quality}
                  </AlertDescription>
                </Alert>
              </div>
            </TabsContent>

            {/* Metrics Tab */}
            <TabsContent value="metrics" className="space-y-4">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <Card>
                  <CardContent className="p-6 text-center">
                    <div className="text-2xl font-bold text-blue-600">
                      {selectedKeyword.metrics.mape.toFixed(1)}%
                    </div>
                    <div className="text-sm text-gray-600">MAPE</div>
                    <div className="text-xs text-gray-500 mt-1">
                      {selectedKeyword.metrics.mape < 20 ? 'Excellent' : 
                       selectedKeyword.metrics.mape < 50 ? 'Good' : 'Fair'}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6 text-center">
                    <div className="text-2xl font-bold text-green-600">
                      {selectedKeyword.metrics.direction_accuracy.toFixed(1)}%
                    </div>
                    <div className="text-sm text-gray-600">Direction Accuracy</div>
                    <div className="text-xs text-gray-500 mt-1">
                      {selectedKeyword.metrics.direction_accuracy > 70 ? 'Excellent' : 
                       selectedKeyword.metrics.direction_accuracy > 50 ? 'Good' : 'Fair'}
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6 text-center">
                    <div className="text-2xl font-bold text-purple-600">
                      {selectedKeyword.metrics.peak_timing_error.toFixed(1)}
                    </div>
                    <div className="text-sm text-gray-600">Peak Error</div>
                    <div className="text-xs text-gray-500 mt-1">
                      {selectedKeyword.metrics.peak_timing_error < 2 ? 'Excellent' : 
                       selectedKeyword.metrics.peak_timing_error < 5 ? 'Good' : 'Fair'} periods
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardContent className="p-6 text-center">
                    <div className="text-2xl font-bold text-orange-600">
                      {selectedKeyword.metrics.data_points}
                    </div>
                    <div className="text-sm text-gray-600">Data Points</div>
                    <div className="text-xs text-gray-500 mt-1">
                      {selectedKeyword.metrics.data_points > 50 ? 'Rich' : 
                       selectedKeyword.metrics.data_points > 20 ? 'Adequate' : 'Limited'} dataset
                    </div>
                  </CardContent>
                </Card>
              </div>

              <Card>
                <CardHeader>
                  <CardTitle>Technical Details</CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="font-mono text-sm bg-gray-100 p-3 rounded">
                    {selectedKeyword.ai_explanation.technical_details}
                  </p>
                </CardContent>
              </Card>
            </TabsContent>

            {/* Visualizations Tab */}
            <TabsContent value="visualizations" className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {selectedKeyword.visualization_files.map((file, index) => (
                  <Card key={index}>
                    <CardHeader>
                      <CardTitle className="text-lg">
                        {file.includes('trend_analysis') ? 'Trend Analysis' : 'Component Breakdown'}
                      </CardTitle>
                    </CardHeader>
                    <CardContent>
                      <img 
                        src={`http://localhost:5000/${file}`}
                        alt={`${selectedKeyword.keyword} visualization`}
                        className="w-full h-auto rounded-lg border"
                        onError={(e) => {
                          const target = e.target as HTMLImageElement;
                          target.style.display = 'none';
                        }}
                      />
                    </CardContent>
                  </Card>
                ))}
              </div>
            </TabsContent>
          </Tabs>
        </div>
      )}
    </div>
  );
};

export default KeywordSearch;
