import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Progress } from "@/components/ui/progress";
import { Separator } from "@/components/ui/separator";
import { 
  ArrowLeft, 
  TrendingUp, 
  Users, 
  Target, 
  Lightbulb, 
  Share2, 
  Download,
  AlertTriangle,
  CheckCircle,
  Clock,
  DollarSign,
  Eye,
  Heart,
  MessageCircle,
  ExternalLink,
  Info
} from 'lucide-react';
import { api } from '@/lib/api';

interface TrendDetailData {
  keyword: string;
  base_metrics: any;
  lifecycle_analysis: any;
  ai_explanation: any;
  hashtags_analysis: any;
  demographics_analysis: any;
  product_matches: any;
  influencer_targets: any;
  copy_suggestions: any;
  decision_metrics: any;
  data_quality: any;
  timestamp: string;
}

const TrendDetail: React.FC = () => {
  const { keyword } = useParams<{ keyword: string }>();
  const navigate = useNavigate();
  const [trendData, setTrendData] = useState<TrendDetailData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [pushing, setPushing] = useState(false);

  useEffect(() => {
    if (keyword) {
      fetchTrendDetail(keyword);
    }
  }, [keyword]);

  const fetchTrendDetail = async (trendKeyword: string) => {
    try {
      setLoading(true);
      setError(null);
      console.log(`Fetching trend detail for: ${trendKeyword}`);
      
      const data = await api.getTrendDetail(trendKeyword);
      console.log('Trend detail response:', data);
      
      if (data.success) {
        setTrendData(data.analysis);
      } else {
        const errorMsg = data.error || data.message || 'Failed to load trend details';
        setError(errorMsg);
        console.error('API returned error:', errorMsg);
      }
    } catch (err: any) {
      const errorMsg = err.message || 'Failed to fetch trend details';
      setError(errorMsg);
      console.error('Error fetching trend detail:', err);
    } finally {
      setLoading(false);
    }
  };

  const handlePushToCreators = async () => {
    if (!keyword) return;
    
    try {
      setPushing(true);
      const data = await api.pushTrendToCreators(keyword);
      
      if (data.success) {
        alert(`Successfully pushed "${keyword}" trend to Creator Hub!`);
      } else {
        alert(`Failed to push trend: ${data.error}`);
      }
    } catch (err) {
      alert('Failed to push trend to creators');
      console.error('Error pushing trend:', err);
    } finally {
      setPushing(false);
    }
  };

  const exportReport = () => {
    // Mock export functionality
    const reportData = {
      trend: keyword,
      analysis: trendData,
      exported_at: new Date().toISOString()
    };
    
    const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `trend-report-${keyword}-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Analyzing trend details...</p>
        </div>
      </div>
    );
  }

  if (error || !trendData) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Card className="w-96">
          <CardContent className="pt-6">
            <div className="text-center">
              <AlertTriangle className="h-12 w-12 text-red-500 mx-auto mb-4" />
              <h3 className="text-lg font-semibold mb-2">Error Loading Trend</h3>
              <p className="text-gray-600 mb-4">{error}</p>
              <Button onClick={() => navigate(-1)}>
                <ArrowLeft className="h-4 w-4 mr-2" />
                Go Back
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  const lifecycle = trendData.lifecycle_analysis || {};
  const aiExplanation = trendData.ai_explanation || {};
  const demographics = trendData.demographics_analysis || {};
  const products = trendData.product_matches || {};
  const influencers = trendData.influencer_targets || [];
  const copyData = trendData.copy_suggestions || {};
  const decision = trendData.decision_metrics || {};
  const quality = trendData.data_quality || {};

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Button variant="ghost" onClick={() => navigate(-1)}>
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Dashboard
            </Button>
            <Separator orientation="vertical" className="h-6" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">#{keyword}</h1>
              <p className="text-sm text-gray-500">Trend Detail Analysis</p>
            </div>
          </div>
          <div className="flex items-center space-x-3">
            <Button variant="outline" onClick={exportReport}>
              <Download className="h-4 w-4 mr-2" />
              Export Report
            </Button>
            <Button 
              onClick={handlePushToCreators}
              disabled={pushing}
              className="bg-blue-600 hover:bg-blue-700"
            >
              {pushing ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Pushing...
                </>
              ) : (
                <>
                  <Share2 className="h-4 w-4 mr-2" />
                  Push to Creator Hub
                </>
              )}
            </Button>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-6 py-8">
        <div className="grid grid-cols-12 gap-6">
          {/* Left Column - Visual Summary */}
          <div className="col-span-4 space-y-6">
            {/* Lifecycle Overview */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-lg">Trend Lifecycle</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {/* Phase Badge */}
                  <div className="flex items-center justify-between">
                    <Badge 
                      variant={lifecycle.phase_badge === 'Growth' ? 'default' : 
                              lifecycle.phase_badge === 'Peak' ? 'secondary' : 'outline'}
                      className="text-sm"
                    >
                      {lifecycle.phase_badge || 'Unknown'}
                    </Badge>
                    <span className="text-2xl font-bold text-green-600">
                      {lifecycle.current_velocity > 0 ? '+' : ''}{lifecycle.current_velocity}%
                    </span>
                  </div>
                  
                  {/* Prophet Trend Analysis */}
                  <div className="space-y-2">
                    <img 
                      src={`http://localhost:5000/visualizations/advanced_forecasting/trend_analysis_${keyword}.png`}
                      alt={`${keyword} trend analysis`}
                      className="w-full h-32 object-cover rounded border"
                      onError={(e) => {
                        // Fallback to placeholder if image not found
                        e.currentTarget.style.display = 'none';
                        const placeholder = document.createElement('div');
                        placeholder.className = 'h-16 bg-gray-100 rounded flex items-center justify-center';
                        placeholder.innerHTML = '<svg class="h-6 w-6 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6"></path></svg><span class="ml-2 text-sm text-gray-500">Lifecycle Chart</span>';
                        e.currentTarget.parentNode?.appendChild(placeholder);
                      }}
                    />
                  </div>
                  
                  {/* Key Metrics */}
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-gray-500">Mentions/Day</p>
                      <p className="font-semibold">{lifecycle.mentions_per_day || 'N/A'}</p>
                    </div>
                    <div>
                      <p className="text-gray-500">Engagement</p>
                      <p className="font-semibold">{lifecycle.avg_engagement_rate}%</p>
                    </div>
                    <div>
                      <p className="text-gray-500">Detected</p>
                      <p className="font-semibold">
                        {lifecycle.detection_date ? 
                          new Date(lifecycle.detection_date).toLocaleDateString() : 'N/A'}
                      </p>
                    </div>
                    <div>
                      <p className="text-gray-500">Predicted Reach</p>
                      <p className="font-semibold">
                        {lifecycle.predicted_reach ? 
                          (lifecycle.predicted_reach / 1000000).toFixed(1) + 'M' : 'N/A'}
                      </p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* ROI & Decision */}
            <Card>
              <CardHeader className="pb-3">
                <CardTitle className="text-lg flex items-center">
                  <DollarSign className="h-5 w-5 mr-2" />
                  ROI Analysis
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="text-center">
                    <div className="text-3xl font-bold text-blue-600 mb-1">
                      {decision.roi_score || 0}
                    </div>
                    <p className="text-sm text-gray-500">ROI Score</p>
                    <Progress value={decision.roi_score || 0} className="mt-2" />
                  </div>
                  
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <p className="text-gray-500">Risk Level</p>
                      <Badge variant={decision.risk_level === 'Low' ? 'default' : 
                                    decision.risk_level === 'Medium' ? 'secondary' : 'destructive'}>
                        {decision.risk_level || 'Unknown'}
                      </Badge>
                    </div>
                    <div>
                      <p className="text-gray-500">Recommendation</p>
                      <Badge variant={decision.recommendation === 'PUSH' ? 'default' : 
                                    decision.recommendation === 'MONITOR' ? 'secondary' : 'outline'}>
                        {decision.recommendation || 'ANALYZE'}
                      </Badge>
                    </div>
                  </div>
                  
                  <div className="text-xs text-gray-500">
                    <p>Est. Reach: {decision.estimated_reach ? 
                      (decision.estimated_reach / 1000000).toFixed(1) + 'M' : 'N/A'}</p>
                    <p>Est. Engagement: {decision.estimated_engagement || 'N/A'}</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Data Quality */}
            {quality.needs_reanalysis && (
              <Card className="border-orange-200 bg-orange-50">
                <CardHeader className="pb-3">
                  <CardTitle className="text-lg flex items-center text-orange-800">
                    <AlertTriangle className="h-5 w-5 mr-2" />
                    Data Quality Warning
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    <p className="text-sm text-orange-700">
                      Quality Score: {quality.quality_score || 0}%
                    </p>
                    {quality.recommendations && quality.recommendations.length > 0 && (
                      <div className="text-xs text-orange-600">
                        <p className="font-medium mb-1">Recommendations:</p>
                        <ul className="list-disc list-inside space-y-1">
                          {quality.recommendations.slice(0, 2).map((rec: string, idx: number) => (
                            <li key={idx}>{rec}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Right Column - Detailed Analysis */}
          <div className="col-span-8">
            <Tabs defaultValue="explanation" className="space-y-6">
              <TabsList className="grid w-full grid-cols-6">
                <TabsTrigger value="explanation">AI Explain</TabsTrigger>
                <TabsTrigger value="hashtags">Hashtags</TabsTrigger>
                <TabsTrigger value="demographics">Demographics</TabsTrigger>
                <TabsTrigger value="products">Products</TabsTrigger>
                <TabsTrigger value="influencers">Influencers</TabsTrigger>
                <TabsTrigger value="copy">Copy Ideas</TabsTrigger>
              </TabsList>

              {/* AI Explanation Tab */}
              <TabsContent value="explanation">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Lightbulb className="h-5 w-5 mr-2" />
                      Why This is Trending
                    </CardTitle>
                    <CardDescription>
                      AI-powered analysis of trend drivers and business implications
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    <div>
                      <h4 className="font-semibold mb-2">Explanation</h4>
                      <p className="text-gray-700 leading-relaxed">
                        {aiExplanation.explanation || 'Analysis not available'}
                      </p>
                    </div>

                    {aiExplanation.evidence_bullets && (
                      <div>
                        <h4 className="font-semibold mb-2">Evidence</h4>
                        <ul className="space-y-2">
                          {aiExplanation.evidence_bullets.map((bullet: string, idx: number) => (
                            <li key={idx} className="flex items-start">
                              <CheckCircle className="h-4 w-4 text-green-500 mr-2 mt-0.5 flex-shrink-0" />
                              <span className="text-sm text-gray-700">{bullet}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}

                    {/* Prophet Components Analysis */}
                    <div>
                      <h4 className="font-semibold mb-2">Prophet Model Components</h4>
                      <img 
                        src={`http://localhost:5000/visualizations/advanced_forecasting/components_${keyword}.png`}
                        alt={`${keyword} Prophet components`}
                        className="w-full h-64 object-cover rounded border"
                        onError={(e) => {
                          e.currentTarget.style.display = 'none';
                        }}
                      />
                      <p className="text-xs text-gray-500 mt-2">
                        Prophet model decomposition showing trend, seasonal, and residual components
                      </p>
                    </div>

                    <div className="grid grid-cols-2 gap-6">
                      <div>
                        <h4 className="font-semibold mb-2">Business Recommendation</h4>
                        <p className="text-sm text-gray-700">
                          {aiExplanation.recommendation || 'No recommendation available'}
                        </p>
                      </div>
                      
                      {aiExplanation.tactical_steps && (
                        <div>
                          <h4 className="font-semibold mb-2">Tactical Steps</h4>
                          <ul className="text-sm text-gray-700 space-y-1">
                            {aiExplanation.tactical_steps.map((step: string, idx: number) => (
                              <li key={idx} className="flex items-start">
                                <span className="text-blue-500 mr-2">•</span>
                                {step}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Hashtags Tab */}
              <TabsContent value="hashtags">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <span className="text-blue-500 mr-2">#</span>
                      Related Hashtags & Phrases
                    </CardTitle>
                    <CardDescription>
                      Trending hashtags and co-occurrence analysis
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {trendData.hashtags_analysis?.related_hashtags?.length > 0 ? (
                        <div className="overflow-x-auto">
                          <table className="w-full text-sm">
                            <thead>
                              <tr className="border-b">
                                <th className="text-left py-2">Hashtag</th>
                                <th className="text-left py-2">Mentions/Day</th>
                                <th className="text-left py-2">Growth (7d)</th>
                                <th className="text-left py-2">Creators</th>
                                <th className="text-left py-2">Status</th>
                              </tr>
                            </thead>
                            <tbody>
                              {trendData.hashtags_analysis.related_hashtags.slice(0, 8).map((hashtag: any, idx: number) => (
                                <tr key={idx} className="border-b">
                                  <td className="py-2 font-medium">{hashtag.hashtag}</td>
                                  <td className="py-2">{hashtag.mentions_per_day}</td>
                                  <td className="py-2">
                                    <span className={hashtag.growth_7d > 0 ? 'text-green-600' : 'text-red-600'}>
                                      {hashtag.growth_7d > 0 ? '+' : ''}{hashtag.growth_7d}%
                                    </span>
                                  </td>
                                  <td className="py-2">{hashtag.distinct_creators}</td>
                                  <td className="py-2">
                                    {hashtag.is_emerging && (
                                      <Badge variant="default" className="text-xs">Emerging</Badge>
                                    )}
                                  </td>
                                </tr>
                              ))}
                            </tbody>
                          </table>
                        </div>
                      ) : (
                        <p className="text-gray-500 text-center py-8">No hashtag data available</p>
                      )}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Demographics Tab */}
              <TabsContent value="demographics">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Users className="h-5 w-5 mr-2" />
                      Demographics & Segments
                    </CardTitle>
                    <CardDescription>
                      Audience analysis with confidence scoring
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    <div className="grid grid-cols-2 gap-6">
                      <div>
                        <h4 className="font-semibold mb-3">Age Distribution</h4>
                        {demographics.age_distribution ? (
                          <div className="space-y-2">
                            {Object.entries(demographics.age_distribution).map(([age, percentage]: [string, any]) => (
                              <div key={age} className="flex items-center justify-between">
                                <span className="text-sm">{age}</span>
                                <div className="flex items-center space-x-2">
                                  <div className="w-20 bg-gray-200 rounded-full h-2">
                                    <div 
                                      className="bg-blue-500 h-2 rounded-full" 
                                      style={{ width: `${percentage}%` }}
                                    ></div>
                                  </div>
                                  <span className="text-sm font-medium w-8">{percentage}%</span>
                                </div>
                              </div>
                            ))}
                          </div>
                        ) : (
                          <p className="text-gray-500">No age data available</p>
                        )}
                      </div>

                      <div>
                        <h4 className="font-semibold mb-3">Top Countries</h4>
                        {demographics.top_countries ? (
                          <ul className="space-y-1 text-sm">
                            {demographics.top_countries.slice(0, 5).map((country: string, idx: number) => (
                              <li key={idx} className="flex items-center">
                                <span className="w-4 text-blue-500 mr-2">{idx + 1}.</span>
                                {country}
                              </li>
                            ))}
                          </ul>
                        ) : (
                          <p className="text-gray-500">No country data available</p>
                        )}
                      </div>
                    </div>

                    <div>
                      <h4 className="font-semibold mb-2">Analysis Confidence</h4>
                      <div className="flex items-center space-x-4">
                        <Progress value={(demographics.confidence_score || 0) * 100} className="flex-1" />
                        <span className="text-sm font-medium">
                          {((demographics.confidence_score || 0) * 100).toFixed(0)}%
                        </span>
                      </div>
                      <p className="text-xs text-gray-500 mt-1">
                        {demographics.inference_method || 'Method not specified'}
                      </p>
                    </div>

                    {demographics.data_quality_flags && demographics.data_quality_flags.length > 0 && (
                      <div className="bg-yellow-50 border border-yellow-200 rounded p-3">
                        <h5 className="font-medium text-yellow-800 mb-1">Data Quality Notes</h5>
                        <ul className="text-xs text-yellow-700 space-y-1">
                          {demographics.data_quality_flags.map((flag: string, idx: number) => (
                            <li key={idx}>• {flag}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Products Tab */}
              <TabsContent value="products">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Target className="h-5 w-5 mr-2" />
                      Product Matches
                    </CardTitle>
                    <CardDescription>
                      L'Oréal products aligned with this trend
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {products.matched_products && products.matched_products.length > 0 ? (
                        products.matched_products.slice(0, 6).map((product: any, idx: number) => (
                          <div key={idx} className="border rounded-lg p-4 hover:bg-gray-50">
                            <div className="flex items-start justify-between mb-2">
                              <div className="flex-1">
                                <h4 className="font-semibold">{product.name}</h4>
                                <p className="text-sm text-gray-600">{product.brand}</p>
                                <p className="text-xs text-gray-500 mt-1">{product.description}</p>
                              </div>
                              <Badge variant="outline" className="ml-4">
                                {product.match_confidence}% match
                              </Badge>
                            </div>
                            
                            <div className="text-xs text-gray-600 mb-2">
                              <strong>Why this matches:</strong> {product.business_rationale}
                            </div>
                            
                            {product.campaign_suggestion && (
                              <div className="text-xs text-blue-600 bg-blue-50 rounded p-2">
                                <strong>Campaign idea:</strong> {product.campaign_suggestion}
                              </div>
                            )}
                          </div>
                        ))
                      ) : (
                        <p className="text-gray-500 text-center py-8">No product matches found</p>
                      )}
                      
                      {products.audience_fit_score && (
                        <div className="bg-green-50 border border-green-200 rounded p-3 mt-4">
                          <div className="flex items-center justify-between">
                            <span className="text-sm font-medium text-green-800">Audience Fit Score</span>
                            <span className="text-lg font-bold text-green-600">
                              {products.audience_fit_score}%
                            </span>
                          </div>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Influencers Tab */}
              <TabsContent value="influencers">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <Users className="h-5 w-5 mr-2" />
                      Influencer Targets
                    </CardTitle>
                    <CardDescription>
                      Recommended creators for this trend
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {influencers && influencers.length > 0 ? (
                        influencers.map((influencer: any, idx: number) => (
                          <div key={idx} className="border rounded-lg p-4 hover:bg-gray-50">
                            <div className="flex items-center justify-between mb-2">
                              <div className="flex items-center space-x-3">
                                <div className="w-10 h-10 bg-gradient-to-br from-purple-400 to-pink-400 rounded-full flex items-center justify-center text-white font-semibold">
                                  {influencer.handle?.charAt(1)?.toUpperCase() || 'U'}
                                </div>
                                <div>
                                  <h4 className="font-semibold">{influencer.handle}</h4>
                                  <p className="text-sm text-gray-600">
                                    {(influencer.followers / 1000).toFixed(0)}K followers • {influencer.tier}
                                  </p>
                                </div>
                              </div>
                              <div className="text-right">
                                <Badge variant="outline">{influencer.match_score}% match</Badge>
                                <p className="text-xs text-gray-500 mt-1">{influencer.predicted_spend}</p>
                              </div>
                            </div>
                            
                            <div className="grid grid-cols-3 gap-4 text-xs text-gray-600 mb-2">
                              <div>
                                <span className="font-medium">Engagement:</span> {influencer.avg_engagement_rate}%
                              </div>
                              <div>
                                <span className="font-medium">Specialty:</span> {influencer.specialty}
                              </div>
                              <div>
                                <span className="font-medium">Location:</span> {influencer.country}
                              </div>
                            </div>
                            
                            <p className="text-xs text-gray-600 mb-3">
                              <strong>Why target:</strong> {influencer.selection_reason}
                            </p>
                            
                            <div className="flex space-x-2">
                              <Button size="sm" variant="outline" className="text-xs">
                                Add to Outreach
                              </Button>
                              <Button size="sm" variant="ghost" className="text-xs">
                                <ExternalLink className="h-3 w-3 mr-1" />
                                View Profile
                              </Button>
                            </div>
                          </div>
                        ))
                      ) : (
                        <p className="text-gray-500 text-center py-8">No influencer recommendations available</p>
                      )}
                    </div>
                  </CardContent>
                </Card>
              </TabsContent>

              {/* Copy Ideas Tab */}
              <TabsContent value="copy">
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center">
                      <MessageCircle className="h-5 w-5 mr-2" />
                      Copy & Content Suggestions
                    </CardTitle>
                    <CardDescription>
                      Ready-to-use content templates and hashtags
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-6">
                    {copyData.title && (
                      <div>
                        <h4 className="font-semibold mb-2">Suggested Title</h4>
                        <div className="bg-gray-50 rounded p-3 font-medium">
                          {copyData.title}
                        </div>
                      </div>
                    )}

                    {copyData.captions && copyData.captions.length > 0 && (
                      <div>
                        <h4 className="font-semibold mb-2">Caption Options</h4>
                        <div className="space-y-3">
                          {copyData.captions.map((caption: string, idx: number) => (
                            <div key={idx} className="bg-gray-50 rounded p-3">
                              <div className="flex items-start justify-between">
                                <p className="text-sm flex-1">{caption}</p>
                                <Button size="sm" variant="ghost" className="ml-2">
                                  Copy
                                </Button>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {copyData.hashtags && (
                      <div className="grid grid-cols-2 gap-6">
                        <div>
                          <h4 className="font-semibold mb-2">Primary Hashtags</h4>
                          <div className="flex flex-wrap gap-2">
                            {copyData.hashtags.primary?.map((tag: string, idx: number) => (
                              <Badge key={idx} variant="default" className="text-xs">
                                {tag}
                              </Badge>
                            ))}
                          </div>
                        </div>
                        
                        <div>
                          <h4 className="font-semibold mb-2">Secondary Hashtags</h4>
                          <div className="flex flex-wrap gap-2">
                            {copyData.hashtags.secondary?.map((tag: string, idx: number) => (
                              <Badge key={idx} variant="outline" className="text-xs">
                                {tag}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      </div>
                    )}

                    {copyData.spoken_keywords && (
                      <div>
                        <h4 className="font-semibold mb-2">Spoken Keywords for Voiceover</h4>
                        <div className="bg-blue-50 rounded p-3">
                          <p className="text-sm text-blue-800">
                            Include these keywords in your script: {copyData.spoken_keywords.join(', ')}
                          </p>
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>
              </TabsContent>
            </Tabs>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TrendDetail;
