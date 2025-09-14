import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Users, MapPin, Clock, Target, TrendingUp, BarChart3 } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";

interface DemographicData {
  age_groups: {
    [key: string]: {
      percentage: number;
      engagement_rate: number;
      avg_duration: number;
    };
  };
  geographic_distribution: {
    [key: string]: {
      percentage: number;
      top_trends: string[];
    };
  };
  content_preferences: {
    [key: string]: {
      engagement: number;
      volume: number;
    };
  };
  optimal_posting_times: {
    [key: string]: number;
  };
}

const DemographicsAnalysis: React.FC = () => {
  const [selectedMetric, setSelectedMetric] = useState<string>("engagement");
  const [selectedSegment, setSelectedSegment] = useState<string>("age");

  // Fetch business dashboard data for demographics
  const { data: businessData, isLoading } = useQuery({
    queryKey: ['business-dashboard'],
    queryFn: () => api.getBusinessDashboard(),
  });

  // Mock demographic data based on the dataset insights
  const demographicData: DemographicData = {
    age_groups: {
      "Gen Z (16-24)": {
        percentage: 42,
        engagement_rate: 6.1,
        avg_duration: 45
      },
      "Millennials (25-40)": {
        percentage: 38,
        engagement_rate: 4.2,
        avg_duration: 120
      },
      "Gen X (41-56)": {
        percentage: 15,
        engagement_rate: 3.1,
        avg_duration: 180
      },
      "Boomers (57+)": {
        percentage: 5,
        engagement_rate: 2.8,
        avg_duration: 240
      }
    },
    geographic_distribution: {
      "North America": {
        percentage: 35,
        top_trends: ["skincare", "makeup tutorial", "clean beauty"]
      },
      "Europe": {
        percentage: 28,
        top_trends: ["sustainable beauty", "brows", "natural glow"]
      },
      "Asia Pacific": {
        percentage: 25,
        top_trends: ["glass skin", "k-beauty", "transformation"]
      },
      "Latin America": {
        percentage: 8,
        top_trends: ["contour", "bold makeup", "eyebrow"]
      },
      "Others": {
        percentage: 4,
        top_trends: ["inclusive beauty", "vitiligo", "natural"]
      }
    },
    content_preferences: {
      "Skincare Routines": {
        engagement: 5.2,
        volume: 28500
      },
      "Makeup Tutorials": {
        engagement: 4.8,
        volume: 32100
      },
      "Product Reviews": {
        engagement: 4.1,
        volume: 18900
      },
      "Before/After": {
        engagement: 6.3,
        volume: 15600
      },
      "Tips & Tricks": {
        engagement: 3.9,
        volume: 22300
      }
    },
    optimal_posting_times: {
      "6 AM": 2.1,
      "9 AM": 3.2,
      "12 PM": 4.8,
      "3 PM": 5.9,
      "6 PM": 7.2,
      "9 PM": 6.1,
      "12 AM": 3.4
    }
  };

  const getAgeGroupColor = (group: string) => {
    if (group.includes("Gen Z")) return "bg-purple-100 text-purple-800";
    if (group.includes("Millennials")) return "bg-blue-100 text-blue-800";
    if (group.includes("Gen X")) return "bg-green-100 text-green-800";
    return "bg-gray-100 text-gray-800";
  };

  const getRegionColor = (region: string) => {
    const colors = [
      "bg-red-100 text-red-800",
      "bg-blue-100 text-blue-800", 
      "bg-green-100 text-green-800",
      "bg-yellow-100 text-yellow-800",
      "bg-purple-100 text-purple-800"
    ];
    return colors[Object.keys(demographicData.geographic_distribution).indexOf(region)] || colors[0];
  };

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/3 mb-4"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="h-64 bg-gray-200 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Demographics & Segmentation</h2>
          <p className="text-gray-600">Audience insights and behavioral patterns</p>
        </div>
        
        <div className="flex gap-2">
          <Select value={selectedSegment} onValueChange={setSelectedSegment}>
            <SelectTrigger className="w-32">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="age">Age Groups</SelectItem>
              <SelectItem value="geography">Geography</SelectItem>
              <SelectItem value="content">Content Type</SelectItem>
            </SelectContent>
          </Select>
          
          <Select value={selectedMetric} onValueChange={setSelectedMetric}>
            <SelectTrigger className="w-36">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="engagement">Engagement</SelectItem>
              <SelectItem value="volume">Volume</SelectItem>
              <SelectItem value="duration">Duration</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* Age Demographics */}
      {selectedSegment === "age" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Users className="h-5 w-5" />
                Age Group Distribution
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {Object.entries(demographicData.age_groups).map(([group, data]) => (
                  <div key={group} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center gap-3">
                      <Badge className={getAgeGroupColor(group)}>
                        {data.percentage}%
                      </Badge>
                      <span className="font-medium">{group}</span>
                    </div>
                    <div className="text-right text-sm">
                      <div className="font-semibold">{data.engagement_rate}% engagement</div>
                      <div className="text-gray-600">{data.avg_duration}s avg duration</div>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BarChart3 className="h-5 w-5" />
                Engagement by Age Group
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {Object.entries(demographicData.age_groups)
                  .sort(([,a], [,b]) => b.engagement_rate - a.engagement_rate)
                  .map(([group, data]) => (
                    <div key={group} className="space-y-1">
                      <div className="flex justify-between text-sm">
                        <span>{group.split(' ')[0]} {group.split(' ')[1]}</span>
                        <span className="font-semibold">{data.engagement_rate}%</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-blue-500 h-2 rounded-full" 
                          style={{ width: `${(data.engagement_rate / 6.1) * 100}%` }}
                        ></div>
                      </div>
                    </div>
                  ))}
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Geographic Distribution */}
      {selectedSegment === "geography" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MapPin className="h-5 w-5" />
                Geographic Distribution
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {Object.entries(demographicData.geographic_distribution).map(([region, data]) => (
                  <div key={region} className="p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium">{region}</span>
                      <Badge className={getRegionColor(region)}>
                        {data.percentage}%
                      </Badge>
                    </div>
                    <div className="flex flex-wrap gap-1">
                      {data.top_trends.map((trend, index) => (
                        <Badge key={index} variant="outline" className="text-xs">
                          {trend}
                        </Badge>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Target className="h-5 w-5" />
                Regional Trend Focus
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {Object.entries(demographicData.geographic_distribution).map(([region, data]) => (
                  <div key={region} className="border-l-4 border-blue-500 pl-4">
                    <h4 className="font-semibold text-sm">{region}</h4>
                    <p className="text-xs text-gray-600 mb-2">{data.percentage}% of audience</p>
                    <p className="text-sm">
                      <strong>Top trend:</strong> {data.top_trends[0]}
                    </p>
                    <p className="text-xs text-gray-600">
                      Also trending: {data.top_trends.slice(1).join(', ')}
                    </p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Content Preferences */}
      {selectedSegment === "content" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <TrendingUp className="h-5 w-5" />
                Content Performance
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {Object.entries(demographicData.content_preferences)
                  .sort(([,a], [,b]) => b.engagement - a.engagement)
                  .map(([type, data]) => (
                    <div key={type} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                      <div>
                        <div className="font-medium">{type}</div>
                        <div className="text-sm text-gray-600">{data.volume.toLocaleString()} posts</div>
                      </div>
                      <div className="text-right">
                        <div className="font-semibold text-lg">{data.engagement}%</div>
                        <div className="text-xs text-gray-600">engagement</div>
                      </div>
                    </div>
                  ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Clock className="h-5 w-5" />
                Optimal Posting Times
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {Object.entries(demographicData.optimal_posting_times)
                  .sort(([,a], [,b]) => b - a)
                  .map(([time, engagement]) => (
                    <div key={time} className="space-y-1">
                      <div className="flex justify-between text-sm">
                        <span>{time}</span>
                        <span className="font-semibold">{engagement}% engagement</span>
                      </div>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-green-500 h-2 rounded-full" 
                          style={{ width: `${(engagement / 7.2) * 100}%` }}
                        ></div>
                      </div>
                    </div>
                  ))}
              </div>
              <div className="mt-4 p-3 bg-green-50 rounded-lg">
                <p className="text-sm text-green-800">
                  <strong>Best time:</strong> 6 PM with 7.2% engagement rate
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Action Items */}
      <Card>
        <CardHeader>
          <CardTitle>Key Insights & Recommendations</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 bg-blue-50 rounded-lg">
              <h4 className="font-semibold text-blue-900 mb-2">Target Audience</h4>
              <p className="text-sm text-blue-800">
                Focus on Gen Z (42%) and Millennials (38%) for maximum reach. 
                Gen Z shows highest engagement at 6.1%.
              </p>
            </div>
            
            <div className="p-4 bg-green-50 rounded-lg">
              <h4 className="font-semibold text-green-900 mb-2">Content Strategy</h4>
              <p className="text-sm text-green-800">
                Before/After content performs best (6.3% engagement). 
                Skincare routines have highest volume (28.5K posts).
              </p>
            </div>
            
            <div className="p-4 bg-purple-50 rounded-lg">
              <h4 className="font-semibold text-purple-900 mb-2">Timing & Geography</h4>
              <p className="text-sm text-purple-800">
                Post at 6 PM for peak engagement. 
                North America (35%) and Europe (28%) are key markets.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default DemographicsAnalysis;