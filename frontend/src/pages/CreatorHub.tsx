import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { 
  Users, 
  TrendingUp, 
  Clock, 
  DollarSign, 
  Send, 
  Upload,
  CheckCircle,
  Target,
  Lightbulb,
  BookOpen
} from 'lucide-react';
import { api } from '@/lib/api';
import Header from "@/components/layout/Header";
import CreatorTips from '@/components/creator/CreatorTips';

interface TrendPackage {
  trend_id: string;
  keyword: string;
  status: string;
  created_at: number;
  creator_brief: {
    title: string;
    description: string;
    requirements: string[];
    compensation: string;
    deadline: number;
  };
  participants?: any[];
}

interface CreatorHubProps {
  onRoleSwitch: () => void;
}

const CreatorHub: React.FC<CreatorHubProps> = ({ onRoleSwitch }) => {
  const [pushedTrends, setPushedTrends] = useState<TrendPackage[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPushedTrends();
  }, []);

  const fetchPushedTrends = async () => {
    try {
      setLoading(true);
      const response = await api.getPushedTrends();
      
      if (response.success) {
        setPushedTrends(response.trends || []);
      }
    } catch (error) {
      console.error('Error fetching pushed trends:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatTimeRemaining = (deadline: number) => {
    const now = Date.now() / 1000;
    const remaining = deadline - now;
    
    if (remaining <= 0) return 'Expired';
    
    const days = Math.floor(remaining / (24 * 3600));
    const hours = Math.floor((remaining % (24 * 3600)) / 3600);
    
    if (days > 0) return `${days}d ${hours}h remaining`;
    return `${hours}h remaining`;
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'bg-green-100 text-green-800';
      case 'expired': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading creator opportunities...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header
        title="Creator Hub"
        role="creator"
        onRoleSwitch={onRoleSwitch}
      />
      
      {/* Hero Section */}
      <div className="bg-white border-b border-gray-200 px-6 py-8">
        <div className="container mx-auto">
          <div className="text-center">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">L'Oréal Creator Hub</h1>
            <p className="text-lg text-gray-600">Join trending beauty campaigns and grow your influence</p>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-6 py-8">
        <Tabs defaultValue="campaigns" className="space-y-6">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="campaigns">Active Campaigns</TabsTrigger>
            <TabsTrigger value="tips">Creator Tips</TabsTrigger>
            <TabsTrigger value="guidelines">Guidelines</TabsTrigger>
          </TabsList>

          <TabsContent value="campaigns" className="space-y-6">
            {pushedTrends.length === 0 ? (
              <Card className="text-center py-12">
                <CardContent>
                  <TrendingUp className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">No Active Campaigns</h3>
                  <p className="text-gray-600">Check back soon for new trending opportunities!</p>
                </CardContent>
              </Card>
            ) : (
              <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
                {pushedTrends.map((trend) => (
                  <Card key={trend.trend_id} className="hover:shadow-lg transition-shadow">
                    <CardHeader>
                      <div className="flex items-start justify-between">
                        <div>
                          <CardTitle className="text-xl">#{trend.keyword}</CardTitle>
                          <CardDescription className="mt-1">
                            {trend.creator_brief?.title || 'Beauty Trend Campaign'}
                          </CardDescription>
                        </div>
                        <Badge className={getStatusColor(trend.status)}>
                          {trend.status}
                        </Badge>
                      </div>
                    </CardHeader>
                    
                    <CardContent className="space-y-4">
                      <p className="text-sm text-gray-700 line-clamp-3">
                        {trend.creator_brief?.description || 'Join this trending campaign and create engaging content.'}
                      </p>

                      <div className="grid grid-cols-2 gap-4 text-sm">
                        <div className="flex items-center space-x-2">
                          <Users className="h-4 w-4 text-blue-500" />
                          <span>{trend.participants?.length || 0} joined</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <Clock className="h-4 w-4 text-orange-500" />
                          <span>{formatTimeRemaining(trend.creator_brief?.deadline || 0)}</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <DollarSign className="h-4 w-4 text-green-500" />
                          <span>{trend.creator_brief?.compensation || 'Performance-based'}</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          <Target className="h-4 w-4 text-purple-500" />
                          <span>Active Campaign</span>
                        </div>
                      </div>

                      {trend.creator_brief?.requirements && (
                        <div>
                          <h4 className="font-medium text-sm mb-2">Requirements:</h4>
                          <ul className="text-xs text-gray-600 space-y-1">
                            {trend.creator_brief.requirements.slice(0, 2).map((req, idx) => (
                              <li key={idx} className="flex items-start">
                                <span className="text-blue-500 mr-1">•</span>
                                {req}
                              </li>
                            ))}
                            {trend.creator_brief.requirements.length > 2 && (
                              <li className="text-gray-500">+{trend.creator_brief.requirements.length - 2} more...</li>
                            )}
                          </ul>
                        </div>
                      )}

                      <div className="flex space-x-2 pt-2">
                        <Button className="flex-1" size="sm">
                          <Send className="h-4 w-4 mr-2" />
                          Join Campaign
                        </Button>
                        <Button variant="outline" size="sm">
                          <Upload className="h-4 w-4 mr-2" />
                          Upload Script
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </TabsContent>

          <TabsContent value="tips" className="space-y-6">
            <CreatorTips />
          </TabsContent>

          <TabsContent value="guidelines" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <BookOpen className="h-5 w-5 text-blue-500" />
                    Content Guidelines
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="p-4 bg-blue-50 rounded-lg">
                    <h4 className="font-semibold text-blue-900 mb-2">Product Descriptions</h4>
                    <ul className="text-sm text-blue-800 space-y-1">
                      <li>• Highlight key ingredients (hyaluronic acid, retinol, vitamin C)</li>
                      <li>• Mention skin benefits (hydration, anti-aging, brightening)</li>
                      <li>• Include application method and timing</li>
                      <li>• Share personal experience and results</li>
                    </ul>
                  </div>
                  
                  <div className="p-4 bg-green-50 rounded-lg">
                    <h4 className="font-semibold text-green-900 mb-2">Must-Use Phrases</h4>
                    <div className="text-sm text-green-800 space-y-1">
                      <p><strong>For Skincare:</strong> "glass skin", "dewy finish", "hydrating formula"</p>
                      <p><strong>For Makeup:</strong> "long-lasting", "buildable coverage", "natural glow"</p>
                      <p><strong>For Tutorials:</strong> "step-by-step", "beginner-friendly", "pro tips"</p>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Lightbulb className="h-5 w-5 text-yellow-500" />
                    Copy Ideas & Scripts
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="p-4 bg-yellow-50 rounded-lg">
                    <h4 className="font-semibold text-yellow-900 mb-2">Hook Examples</h4>
                    <ul className="text-sm text-yellow-800 space-y-1">
                      <li>• "This $15 serum gave me glass skin in 7 days"</li>
                      <li>• "POV: You finally found your perfect foundation match"</li>
                      <li>• "The makeup trick that changed everything"</li>
                      <li>• "Before vs After using this viral skincare routine"</li>
                    </ul>
                  </div>
                  
                  <div className="p-4 bg-purple-50 rounded-lg">
                    <h4 className="font-semibold text-purple-900 mb-2">Call-to-Actions</h4>
                    <ul className="text-sm text-purple-800 space-y-1">
                      <li>• "Save this for your next shopping trip"</li>
                      <li>• "Try this and let me know your results"</li>
                      <li>• "Which product should I review next?"</li>
                      <li>• "Drop a 💄 if you want the full tutorial"</li>
                    </ul>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

export default CreatorHub;