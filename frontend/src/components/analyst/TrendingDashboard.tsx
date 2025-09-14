import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Badge } from "@/components/ui/badge";
import { TrendingUp, TrendingDown, Minus, Clock, Users, Target, XCircle } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

interface TrendingItem {
  keyword: string;
  trend_stage: string;
  mae: number;
  direction_accuracy: number;
  data_points: number;
  visualization_files: string[];
  current_velocity?: number;
  predicted_growth?: number;
}

interface TimeFrameData {
  current_trending: TrendingItem[];
  predicted_trending: TrendingItem[];
  declining_trends: TrendingItem[];
}

const TrendingDashboard: React.FC = () => {
  const [selectedTimeFrame, setSelectedTimeFrame] = useState<string>("predicted");
  const [trendingData, setTrendingData] = useState<TimeFrameData | null>(null);

  // Fetch Prophet data for trending analysis
  const { data: prophetData, isLoading, error } = useQuery({
    queryKey: ['prophet-keywords'],
    queryFn: () => api.getProphetKeywords(),
  });

  // Process Prophet data into trending insights
  useEffect(() => {
    console.log('Raw prophet data:', prophetData);
    if (prophetData?.keywords) {
      const processedData: TimeFrameData = {
        current_trending: [],
        predicted_trending: [],
        declining_trends: []
      };

      prophetData.keywords.forEach((keyword: TrendingItem) => {
        console.log('Processing keyword:', keyword.keyword, 'stage:', keyword.trend_stage);
        if (keyword.trend_stage.includes("EMERGING")) {
          processedData.predicted_trending.push(keyword);
        } else if (keyword.trend_stage.includes("PEAK")) {
          processedData.current_trending.push(keyword);
        } else if (keyword.trend_stage.includes("DECLINING")) {
          processedData.declining_trends.push(keyword);
        }
      });

      console.log('Processed trending data:', processedData);
      console.log('Selected timeframe:', selectedTimeFrame);
      setTrendingData(processedData);
    }
  }, [prophetData]);

  const getTrendIcon = (stage: string) => {
    if (stage.includes("EMERGING")) return <TrendingUp className="h-4 w-4 text-green-500" />;
    if (stage.includes("DECLINING")) return <TrendingDown className="h-4 w-4 text-red-500" />;
    return <Minus className="h-4 w-4 text-blue-500" />;
  };

  const getTrendBadgeColor = (stage: string) => {
    if (stage.includes("EMERGING")) return "bg-green-100 text-green-800";
    if (stage.includes("DECLINING")) return "bg-red-100 text-red-800";
    return "bg-blue-100 text-blue-800";
  };

  const getCurrentData = () => {
    if (!trendingData) return [];
    
    switch (selectedTimeFrame) {
      case "current":
        return trendingData.current_trending;
      case "predicted":
        return trendingData.predicted_trending;
      case "declining":
        return trendingData.declining_trends;
      default:
        return trendingData.current_trending;
    }
  };

  const getTimeFrameTitle = () => {
    switch (selectedTimeFrame) {
      case "current":
        return "Currently Trending";
      case "predicted":
        return "Predicted to Trend";
      case "declining":
        return "Declining Trends";
      default:
        return "Currently Trending";
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-32 bg-gray-200 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="space-y-6">
        <Card>
          <CardContent className="p-6 text-center">
            <XCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-red-700 mb-2">Failed to Load Trending Data</h3>
            <p className="text-red-600 mb-4">
              {error instanceof Error ? error.message : 'Unknown error occurred'}
            </p>
            <Button 
              onClick={() => window.location.reload()} 
              variant="outline"
              className="text-red-600 border-red-300 hover:bg-red-50"
            >
              Retry
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header with Time Frame Selection */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Trending Analysis</h2>
          <p className="text-gray-600">Real-time trend insights powered by Prophet forecasting</p>
        </div>
        
        <div className="flex items-center gap-2">
          <Clock className="h-4 w-4 text-gray-500" />
          <Select value={selectedTimeFrame} onValueChange={setSelectedTimeFrame}>
            <SelectTrigger className="w-48">
              <SelectValue placeholder="Select time frame" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="current">Currently Trending</SelectItem>
              <SelectItem value="predicted">Predicted to Trend</SelectItem>
              <SelectItem value="declining">Declining Trends</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5 text-green-500" />
              <div>
                <p className="text-sm text-gray-600">Emerging Trends</p>
                <p className="text-2xl font-bold text-green-600">
                  {trendingData?.predicted_trending.length || 0}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2">
              <Target className="h-5 w-5 text-blue-500" />
              <div>
                <p className="text-sm text-gray-600">Peak Trends</p>
                <p className="text-2xl font-bold text-blue-600">
                  {trendingData?.current_trending.length || 0}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-2">
              <TrendingDown className="h-5 w-5 text-red-500" />
              <div>
                <p className="text-sm text-gray-600">Declining Trends</p>
                <p className="text-2xl font-bold text-red-600">
                  {trendingData?.declining_trends.length || 0}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Trending Items Grid */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            {getTrendIcon(selectedTimeFrame)}
            {getTimeFrameTitle()}
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {getCurrentData().map((item, index) => (
              <Card key={index} className="hover:shadow-md transition-shadow cursor-pointer">
                <CardContent className="p-4">
                  <div className="flex justify-between items-start mb-3">
                    <h3 className="font-semibold text-lg capitalize">{item.keyword}</h3>
                    <Badge className={getTrendBadgeColor(item.trend_stage)}>
                      {item.trend_stage.split(' - ')[0]}
                    </Badge>
                  </div>
                  
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Accuracy:</span>
                      <span className="font-medium">{item.direction_accuracy.toFixed(1)}%</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Data Points:</span>
                      <span className="font-medium">{item.data_points}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Error Rate:</span>
                      <span className="font-medium">{item.mae.toFixed(2)}</span>
                    </div>
                  </div>

                  {/* Prophet Visualization Preview */}
                  {item.visualization_files && item.visualization_files.length > 0 && (
                    <div className="mt-3">
                      <img 
                        src={`http://localhost:5000/${item.visualization_files[0]}`}
                        alt={`${item.keyword} trend analysis`}
                        className="w-full h-24 object-cover rounded border"
                        onError={(e) => {
                          e.currentTarget.style.display = 'none';
                        }}
                      />
                    </div>
                  )}

                  <Button 
                    variant="outline" 
                    size="sm" 
                    className="w-full mt-3"
                    onClick={() => window.location.href = `/trends/${item.keyword}`}
                  >
                    View Details
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>

          {getCurrentData().length === 0 && (
            <div className="text-center py-8 text-gray-500">
              <Users className="h-12 w-12 mx-auto mb-2 opacity-50" />
              <p>No trends found for the selected time frame</p>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default TrendingDashboard;
