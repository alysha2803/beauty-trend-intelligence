import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { TrendingUp, TrendingDown, Target, Clock, Eye, BarChart3, ArrowRight } from "lucide-react";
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
  const [selectedTimeFrame, setSelectedTimeFrame] = useState<string>("all");
  const navigate = useNavigate();

  // Hardcoded trending data based on your API response
  const trendingData: TrendItem[] = [
    {
      keyword: "skincare",
      stage: "emerging",
      accuracy: 33.3,
      growth_rate: 45.2,
      data_points: 58,
      confidence: 85,
      timing: "Hop on now!",
      description: "Natural skincare routines gaining momentum"
    },
    {
      keyword: "eyebrow",
      stage: "emerging", 
      accuracy: 36.4,
      growth_rate: 38.7,
      data_points: 56,
      confidence: 78,
      timing: "Perfect entry point",
      description: "Eyebrow styling and shaping techniques"
    },
    {
      keyword: "bridal",
      stage: "emerging",
      accuracy: 44.6,
      growth_rate: 42.1,
      data_points: 57,
      confidence: 82,
      timing: "Rising trend",
      description: "Bridal makeup and beauty preparations"
    },
    {
      keyword: "brows",
      stage: "peak",
      accuracy: 54.4,
      growth_rate: 12.3,
      data_points: 58,
      confidence: 92,
      timing: "Optimal timing!",
      description: "Brow maintenance and styling at peak popularity"
    },
    {
      keyword: "transformation",
      stage: "declining",
      accuracy: 47.4,
      growth_rate: -15.2,
      data_points: 58,
      confidence: 71,
      timing: "Too late",
      description: "Dramatic makeup transformation content"
    },
    {
      keyword: "makeup tutorial",
      stage: "declining",
      accuracy: 45.5,
      growth_rate: -22.1,
      data_points: 56,
      confidence: 68,
      timing: "Declining fast",
      description: "Basic makeup tutorial content"
    },
    {
      keyword: "wedding makeup",
      stage: "declining",
      accuracy: 10.0,
      growth_rate: -8.7,
      data_points: 11,
      confidence: 45,
      timing: "Past peak",
      description: "Wedding-specific makeup looks"
    }
  ];

  const getFilteredData = () => {
    if (selectedTimeFrame === "all") return trendingData;
    return trendingData.filter(item => item.stage === selectedTimeFrame);
  };

  const getStageIcon = (stage: string) => {
    switch (stage) {
      case 'emerging':
        return <TrendingUp className="h-5 w-5 text-green-500" />;
      case 'peak':
        return <Target className="h-5 w-5 text-blue-500" />;
      case 'declining':
        return <TrendingDown className="h-5 w-5 text-red-500" />;
      default:
        return <BarChart3 className="h-5 w-5 text-gray-500" />;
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

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 80) return 'text-green-600';
    if (confidence >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const groupedData = {
    emerging: trendingData.filter(item => item.stage === 'emerging'),
    peak: trendingData.filter(item => item.stage === 'peak'),
    declining: trendingData.filter(item => item.stage === 'declining')
  };

  const renderTrendCard = (item: TrendItem) => (
    <Card key={item.keyword} className="hover:shadow-lg transition-all duration-200 cursor-pointer border-l-4 border-l-transparent hover:border-l-blue-500">
      <CardContent className="p-5">
        <div className="flex justify-between items-start mb-3">
          <div className="flex items-center gap-2">
            {getStageIcon(item.stage)}
            <h3 className="font-semibold text-lg capitalize">{item.keyword}</h3>
          </div>
          <Badge className={`${getStageColor(item.stage)} border`}>
            {item.stage}
          </Badge>
        </div>
        
        <p className="text-sm text-gray-600 mb-4">{item.description}</p>
        
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">Accuracy:</span>
              <span className="font-medium">{item.accuracy.toFixed(1)}%</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">Growth:</span>
              <span className={`font-medium ${item.growth_rate > 0 ? 'text-green-600' : 'text-red-600'}`}>
                {item.growth_rate > 0 ? '+' : ''}{item.growth_rate.toFixed(1)}%
              </span>
            </div>
          </div>
          <div className="space-y-2">
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">Data Points:</span>
              <span className="font-medium">{item.data_points}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">Confidence:</span>
              <span className={`font-medium ${getConfidenceColor(item.confidence)}`}>
                {item.confidence}%
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center text-sm text-gray-500">
            <Clock className="h-4 w-4 mr-1" />
            {item.timing}
          </div>
          <Button 
            variant="outline" 
            size="sm"
            onClick={() => navigate(`/trends/${item.keyword}`)}
            className="text-blue-600 border-blue-200 hover:bg-blue-50"
          >
            <Eye className="h-4 w-4 mr-1" />
            Analyze
            <ArrowRight className="h-4 w-4 ml-1" />
          </Button>
        </div>
      </CardContent>
    </Card>
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-3xl font-bold text-gray-900">Trending Analysis</h2>
          <p className="text-gray-600 mt-1">AI-powered trend insights with Prophet forecasting</p>
        </div>
        
        <div className="flex items-center gap-3">
          <Clock className="h-5 w-5 text-gray-500" />
          <Select value={selectedTimeFrame} onValueChange={setSelectedTimeFrame}>
            <SelectTrigger className="w-48">
              <SelectValue placeholder="Select time frame" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Trends</SelectItem>
              <SelectItem value="emerging">🚀 Emerging Trends</SelectItem>
              <SelectItem value="peak">🎯 Peak Trends</SelectItem>
              <SelectItem value="declining">📉 Declining Trends</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="border-l-4 border-l-green-500">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Emerging Trends</p>
                <p className="text-3xl font-bold text-green-600">{groupedData.emerging.length}</p>
                <p className="text-sm text-green-600 mt-1">Perfect timing to enter</p>
              </div>
              <TrendingUp className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="border-l-4 border-l-blue-500">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Peak Trends</p>
                <p className="text-3xl font-bold text-blue-600">{groupedData.peak.length}</p>
                <p className="text-sm text-blue-600 mt-1">Optimal engagement time</p>
              </div>
              <Target className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>
        
        <Card className="border-l-4 border-l-red-500">
          <CardContent className="p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Declining Trends</p>
                <p className="text-3xl font-bold text-red-600">{groupedData.declining.length}</p>
                <p className="text-sm text-red-600 mt-1">Consider alternatives</p>
              </div>
              <TrendingDown className="h-8 w-8 text-red-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Interactive Trend Lifecycle Chart */}
      <TrendLifecycleChart />

      {/* Trends Grid */}
      {selectedTimeFrame === "all" ? (
        // Grouped view for all trends
        <div className="space-y-8">
          {/* Emerging Trends */}
          {groupedData.emerging.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-4">
                <TrendingUp className="h-6 w-6 text-green-500" />
                <h3 className="text-xl font-semibold text-gray-900">🚀 Emerging Trends</h3>
                <Badge className="bg-green-100 text-green-800">{groupedData.emerging.length}</Badge>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {groupedData.emerging.map(renderTrendCard)}
              </div>
            </div>
          )}

          {/* Peak Trends */}
          {groupedData.peak.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-4">
                <Target className="h-6 w-6 text-blue-500" />
                <h3 className="text-xl font-semibold text-gray-900">🎯 Peak Trends</h3>
                <Badge className="bg-blue-100 text-blue-800">{groupedData.peak.length}</Badge>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {groupedData.peak.map(renderTrendCard)}
              </div>
            </div>
          )}

          {/* Declining Trends */}
          {groupedData.declining.length > 0 && (
            <div>
              <div className="flex items-center gap-2 mb-4">
                <TrendingDown className="h-6 w-6 text-red-500" />
                <h3 className="text-xl font-semibold text-gray-900">📉 Declining Trends</h3>
                <Badge className="bg-red-100 text-red-800">{groupedData.declining.length}</Badge>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {groupedData.declining.map(renderTrendCard)}
              </div>
            </div>
          )}
        </div>
      ) : (
        // Filtered view
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {getFilteredData().map(renderTrendCard)}
        </div>
      )}

      {getFilteredData().length === 0 && (
        <Card>
          <CardContent className="p-12 text-center">
            <BarChart3 className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No trends found</h3>
            <p className="text-gray-500">Try selecting a different time frame or check back later.</p>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default ImprovedTrendingDashboard;
