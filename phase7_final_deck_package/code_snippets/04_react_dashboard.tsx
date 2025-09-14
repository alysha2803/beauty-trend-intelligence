// L'Oréal Trend Analysis - React Dashboard Component
// Key: Real-time trend visualization with AI-powered insights

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { TrendingUp, TrendingDown, Target, Clock, Eye, BarChart3 } from "lucide-react";
import TrendLifecycleChart from "@/components/charts/TrendLifecycleChart";

interface TrendItem {
  keyword: string;
  stage: 'emerging' | 'peak' | 'declining';
  accuracy: number;
  growth_rate: number;
  data_points: number;
  confidence: number;
  timing: string;
  description: string;
}

const ImprovedTrendingDashboard: React.FC = () => {
  const [trendingData, setTrendingData] = useState<TrendItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedTimeFrame, setSelectedTimeFrame] = useState<string>("all");

  // Fetch real-time trending data from backend API
  useEffect(() => {
    const fetchTrendingData = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/trends/trending');
        const data = await response.json();
        
        if (data.success) {
          setTrendingData(data.trending_keywords);
        }
      } catch (error) {
        console.error('Error fetching trending data:', error);
        // Fallback to hardcoded data for demo
        setTrendingData(fallbackTrendingData);
      } finally {
        setLoading(false);
      }
    };

    fetchTrendingData();
    // Refresh every 30 seconds
    const interval = setInterval(fetchTrendingData, 30000);
    return () => clearInterval(interval);
  }, []);

  // AI-powered trend stage visualization
  const getStageIcon = (stage: string) => {
    switch (stage) {
      case 'emerging':
        return <TrendingUp className="h-4 w-4 text-green-500" />;
      case 'peak':
        return <Target className="h-4 w-4 text-blue-500" />;
      case 'declining':
        return <TrendingDown className="h-4 w-4 text-red-500" />;
      default:
        return <Clock className="h-4 w-4 text-gray-500" />;
    }
  };

  const getStageColor = (stage: string) => {
    switch (stage) {
      case 'emerging':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'peak':
        return 'bg-blue-100 text-blue-800 border-blue-200';
      case 'declining':
        return 'bg-red-100 text-red-800 border-red-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  // Business intelligence recommendations
  const getBusinessRecommendation = (trend: TrendItem) => {
    if (trend.stage === 'emerging' && trend.confidence > 80) {
      return "🚀 High Priority: Immediate content creation recommended";
    } else if (trend.stage === 'peak' && trend.accuracy < 40) {
      return "🎯 Optimal Timing: Perfect for campaign launch";
    } else if (trend.stage === 'declining') {
      return "📉 Caution: Consider exit strategy or pivot";
    }
    return "📊 Monitor: Gather more data before action";
  };

  return (
    <div className="space-y-6 p-6">
      {/* Header with real-time status */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">L'Oréal Trend Intelligence</h1>
          <p className="text-gray-600 mt-1">
            AI-powered beauty trend analysis • Last updated: {new Date().toLocaleTimeString()}
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-sm text-gray-600">Live Data</span>
        </div>
      </div>

      {/* Key Metrics Dashboard */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Emerging Trends</p>
                <p className="text-2xl font-bold text-green-600">
                  {trendingData.filter(t => t.stage === 'emerging').length}
                </p>
              </div>
              <TrendingUp className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Peak Opportunities</p>
                <p className="text-2xl font-bold text-blue-600">
                  {trendingData.filter(t => t.stage === 'peak').length}
                </p>
              </div>
              <Target className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Avg Confidence</p>
                <p className="text-2xl font-bold text-purple-600">
                  {Math.round(trendingData.reduce((acc, t) => acc + t.confidence, 0) / trendingData.length || 0)}%
                </p>
              </div>
              <BarChart3 className="h-8 w-8 text-purple-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Total Analyzed</p>
                <p className="text-2xl font-bold text-orange-600">{trendingData.length}</p>
              </div>
              <Eye className="h-8 w-8 text-orange-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Trending Keywords with AI Insights */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5" />
            AI-Powered Trend Analysis
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4">
            {trendingData.map((trend, index) => (
              <div key={trend.keyword} className="border rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-3">
                    <span className="text-lg font-semibold">#{trend.keyword}</span>
                    <Badge className={getStageColor(trend.stage)}>
                      {getStageIcon(trend.stage)}
                      <span className="ml-1 capitalize">{trend.stage}</span>
                    </Badge>
                  </div>
                  <div className="text-right">
                    <div className="text-sm text-gray-600">Growth Rate</div>
                    <div className={`font-bold ${trend.growth_rate > 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {trend.growth_rate > 0 ? '+' : ''}{trend.growth_rate.toFixed(1)}%
                    </div>
                  </div>
                </div>

                <p className="text-gray-700 mb-3">{trend.description}</p>

                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                  <div>
                    <span className="text-gray-600">Confidence:</span>
                    <span className="ml-1 font-medium">{trend.confidence}%</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Accuracy:</span>
                    <span className="ml-1 font-medium">{trend.accuracy.toFixed(1)}%</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Data Points:</span>
                    <span className="ml-1 font-medium">{trend.data_points}</span>
                  </div>
                  <div>
                    <span className="text-gray-600">Timing:</span>
                    <span className="ml-1 font-medium text-blue-600">{trend.timing}</span>
                  </div>
                </div>

                {/* Business Intelligence Recommendation */}
                <div className="mt-3 p-3 bg-gray-50 rounded-md">
                  <div className="text-sm font-medium text-gray-800">
                    💡 Business Recommendation:
                  </div>
                  <div className="text-sm text-gray-700 mt-1">
                    {getBusinessRecommendation(trend)}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Trend Lifecycle Visualization */}
      <Card>
        <CardHeader>
          <CardTitle>Trend Lifecycle Analysis</CardTitle>
        </CardHeader>
        <CardContent>
          <TrendLifecycleChart data={trendingData} />
        </CardContent>
      </Card>
    </div>
  );
};

export default ImprovedTrendingDashboard;
