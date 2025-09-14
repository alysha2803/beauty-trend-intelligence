import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Clock, Hash, Zap, Target, TrendingUp, Users, Video, MessageCircle } from "lucide-react";

interface TipCategory {
  icon: React.ReactNode;
  title: string;
  tips: {
    metric: string;
    value: string;
    description: string;
    confidence: string;
  }[];
}

const CreatorTips: React.FC = () => {
  // Data-driven tips based on the dataset analysis
  const tipCategories: TipCategory[] = [
    {
      icon: <Clock className="h-5 w-5 text-blue-500" />,
      title: "Optimal Duration",
      tips: [
        {
          metric: "Sweet Spot",
          value: "2-5 minutes",
          description: "Videos in this range show 5.02% engagement rate - the highest across all durations",
          confidence: "High"
        },
        {
          metric: "Short Form",
          value: "30-60 seconds",
          description: "Good for quick tips and tutorials with 4.19% engagement",
          confidence: "Medium"
        },
        {
          metric: "Avoid",
          value: "0-15 seconds",
          description: "Lowest engagement at 2.81% - too short for beauty content",
          confidence: "High"
        }
      ]
    },
    {
      icon: <Hash className="h-5 w-5 text-green-500" />,
      title: "Hashtag Strategy",
      tips: [
        {
          metric: "Optimal Count",
          value: "0-1 hashtags",
          description: "Surprisingly, minimal hashtags perform best with 4.03% engagement",
          confidence: "High"
        },
        {
          metric: "Trending Tags",
          value: "#skincare #brows #transformation",
          description: "Top performing hashtags based on Prophet analysis",
          confidence: "High"
        },
        {
          metric: "Avoid Overuse",
          value: "10+ hashtags",
          description: "High hashtag count shows diminishing returns",
          confidence: "Medium"
        }
      ]
    },
    {
      icon: <Zap className="h-5 w-5 text-purple-500" />,
      title: "Punchy Hooks",
      tips: [
        {
          metric: "Before/After",
          value: "6.3% engagement",
          description: "Transformation content performs exceptionally well",
          confidence: "High"
        },
        {
          metric: "Tutorial Format",
          value: "4.8% engagement",
          description: "Step-by-step makeup tutorials are highly engaging",
          confidence: "High"
        },
        {
          metric: "Product Reviews",
          value: "4.1% engagement",
          description: "Honest reviews build trust and engagement",
          confidence: "Medium"
        }
      ]
    },
    {
      icon: <Target className="h-5 w-5 text-red-500" />,
      title: "Audience Targeting",
      tips: [
        {
          metric: "Primary Audience",
          value: "Gen Z (16-24)",
          description: "42% of audience, highest engagement at 6.1%",
          confidence: "High"
        },
        {
          metric: "Secondary Audience",
          value: "Millennials (25-40)",
          description: "38% of audience, solid 4.2% engagement rate",
          confidence: "High"
        },
        {
          metric: "Best Posting Time",
          value: "6 PM",
          description: "Peak engagement time with 7.2% interaction rate",
          confidence: "High"
        }
      ]
    }
  ];

  const getConfidenceColor = (confidence: string) => {
    switch (confidence) {
      case "High": return "bg-green-100 text-green-800";
      case "Medium": return "bg-yellow-100 text-yellow-800";
      case "Low": return "bg-red-100 text-red-800";
      default: return "bg-gray-100 text-gray-800";
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          Data-Driven Creator Tips
        </h2>
        <p className="text-gray-600">
          Insights from 86K+ beauty videos to help you create trending content
        </p>
      </div>

      {/* Tip Categories */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {tipCategories.map((category, index) => (
          <Card key={index} className="h-full">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                {category.icon}
                {category.title}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {category.tips.map((tip, tipIndex) => (
                  <div key={tipIndex} className="p-3 bg-gray-50 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-semibold text-sm">{tip.metric}</span>
                      <Badge className={getConfidenceColor(tip.confidence)}>
                        {tip.confidence}
                      </Badge>
                    </div>
                    <div className="text-lg font-bold text-blue-600 mb-1">
                      {tip.value}
                    </div>
                    <p className="text-sm text-gray-600">
                      {tip.description}
                    </p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Quick Action Tips */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-orange-500" />
            Quick Win Strategies
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 bg-blue-50 rounded-lg">
              <div className="flex items-center gap-2 mb-2">
                <Video className="h-4 w-4 text-blue-600" />
                <span className="font-semibold text-blue-900">Content Format</span>
              </div>
              <p className="text-sm text-blue-800">
                Create 2-5 minute transformation videos showing clear before/after results. 
                This format has the highest engagement rate.
              </p>
            </div>
            
            <div className="p-4 bg-green-50 rounded-lg">
              <div className="flex items-center gap-2 mb-2">
                <Users className="h-4 w-4 text-green-600" />
                <span className="font-semibold text-green-900">Audience Focus</span>
              </div>
              <p className="text-sm text-green-800">
                Target Gen Z with trendy, quick beauty hacks. Use current slang and 
                reference popular culture for maximum relatability.
              </p>
            </div>
            
            <div className="p-4 bg-purple-50 rounded-lg">
              <div className="flex items-center gap-2 mb-2">
                <MessageCircle className="h-4 w-4 text-purple-600" />
                <span className="font-semibold text-purple-900">Engagement</span>
              </div>
              <p className="text-sm text-purple-800">
                Post at 6 PM for maximum visibility. Use minimal hashtags but make 
                them highly relevant to your content.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Performance Benchmarks */}
      <Card>
        <CardHeader>
          <CardTitle>Performance Benchmarks</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
            <div className="p-3 bg-gray-50 rounded-lg">
              <div className="text-2xl font-bold text-blue-600">6.1%</div>
              <div className="text-sm text-gray-600">Target Engagement Rate</div>
              <div className="text-xs text-gray-500">Gen Z Average</div>
            </div>
            
            <div className="p-3 bg-gray-50 rounded-lg">
              <div className="text-2xl font-bold text-green-600">2-5min</div>
              <div className="text-sm text-gray-600">Optimal Duration</div>
              <div className="text-xs text-gray-500">Highest Engagement</div>
            </div>
            
            <div className="p-3 bg-gray-50 rounded-lg">
              <div className="text-2xl font-bold text-purple-600">6 PM</div>
              <div className="text-sm text-gray-600">Best Posting Time</div>
              <div className="text-xs text-gray-500">7.2% Engagement</div>
            </div>
            
            <div className="p-3 bg-gray-50 rounded-lg">
              <div className="text-2xl font-bold text-orange-600">0-1</div>
              <div className="text-sm text-gray-600">Hashtag Count</div>
              <div className="text-xs text-gray-500">Optimal Range</div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default CreatorTips;
