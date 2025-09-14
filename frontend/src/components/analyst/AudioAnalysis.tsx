import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Skeleton } from "@/components/ui/skeleton";
import { 
  Mic, 
  Users, 
  TrendingUp, 
  CheckCircle, 
  AlertTriangle,
  Volume2,
  Hash,
  Target,
  BarChart3,
  Lightbulb
} from "lucide-react";
import { LoRealAPI } from '@/lib/api';

const api = new LoRealAPI();

interface AudioInsights {
  success: boolean;
  total_audio_files: number;
  top_keywords: [string, number][];
  gender_analysis: any[];
  gender_distribution: Record<string, { count: number; percentage: number }>;
  inclusivity_score: number;
  business_insights: string[];
}

interface GenderAnalysis {
  success: boolean;
  gender_distribution: Record<string, { count: number; percentage: number }>;
  inclusivity_score: number;
  business_recommendations: string[];
}

interface EnhancedKeywords {
  success: boolean;
  enhanced_keywords: Array<{
    keyword: string;
    audio_validated: boolean;
    validation_source: string;
    confidence_boost: string;
  }>;
  validation_summary: {
    total_keywords: number;
    audio_validated: number;
    validation_rate: string;
  };
}

const AudioAnalysis: React.FC = () => {
  // Fetch audio insights
  const { data: audioInsights, isLoading: insightsLoading, error: insightsError } = useQuery({
    queryKey: ['audioInsights'],
    queryFn: () => api.getAudioInsights(),
    refetchInterval: 30000,
  });

  // Fetch gender analysis
  const { data: genderAnalysis, isLoading: genderLoading, error: genderError } = useQuery({
    queryKey: ['genderAnalysis'],
    queryFn: () => api.getGenderAnalysis(),
    refetchInterval: 30000,
  });

  // Fetch enhanced keywords
  const { data: enhancedKeywords, isLoading: keywordsLoading, error: keywordsError } = useQuery({
    queryKey: ['enhancedKeywords'],
    queryFn: () => api.getEnhancedKeywords(),
    refetchInterval: 30000,
  });

  if (insightsLoading || genderLoading || keywordsLoading) {
    return (
      <div className="space-y-6">
        <div className="flex items-center space-x-2">
          <Mic className="h-6 w-6 text-purple-600" />
          <h2 className="text-2xl font-bold text-gray-900">Audio Analysis</h2>
          <Badge variant="secondary">AI-Powered</Badge>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <Card key={i}>
              <CardHeader>
                <Skeleton className="h-4 w-3/4" />
                <Skeleton className="h-3 w-1/2" />
              </CardHeader>
              <CardContent>
                <Skeleton className="h-20 w-full" />
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  if (insightsError || genderError || keywordsError) {
    return (
      <div className="space-y-6">
        <div className="flex items-center space-x-2">
          <Mic className="h-6 w-6 text-purple-600" />
          <h2 className="text-2xl font-bold text-gray-900">Audio Analysis</h2>
        </div>
        
        <Alert>
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>
            Failed to load audio analysis data. Please check your connection and try again.
          </AlertDescription>
        </Alert>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <Mic className="h-6 w-6 text-purple-600" />
          <h2 className="text-2xl font-bold text-gray-900">Audio Analysis</h2>
          <Badge variant="secondary">AI-Powered</Badge>
        </div>
        <div className="flex items-center space-x-2 text-sm text-gray-500">
          <Volume2 className="h-4 w-4" />
          <span>{audioInsights?.total_audio_files || 0} YouTube Beauty Tutorials Analyzed</span>
        </div>
      </div>

      {/* Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Audio Files</CardTitle>
            <Volume2 className="h-4 w-4 text-purple-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{audioInsights?.total_audio_files || 0}</div>
            <p className="text-xs text-gray-500">YouTube tutorials processed</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Keywords Found</CardTitle>
            <Hash className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{audioInsights?.top_keywords?.length || 0}</div>
            <p className="text-xs text-gray-500">Unique beauty terms</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Inclusivity Score</CardTitle>
            <Target className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-600">{audioInsights?.inclusivity_score || 0}%</div>
            <p className="text-xs text-gray-500">Gender balance rating</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Validation Rate</CardTitle>
            <CheckCircle className="h-4 w-4 text-green-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {enhancedKeywords?.validation_summary?.validation_rate || '0%'}
            </div>
            <p className="text-xs text-gray-500">Audio-validated trends</p>
          </CardContent>
        </Card>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Users className="h-5 w-5 text-blue-600" />
              <span>Gender Distribution</span>
            </CardTitle>
            <CardDescription>Voice analysis for inclusive targeting</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {genderAnalysis?.gender_distribution && Object.entries(genderAnalysis.gender_distribution).map(([gender, data]: [string, any]) => (
              <div key={gender} className="space-y-2">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium capitalize">{gender} Voices</span>
                  <span className="text-sm text-gray-500">{data.count} ({data.percentage}%)</span>
                </div>
                <Progress value={data.percentage} className="h-2" />
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <TrendingUp className="h-5 w-5 text-green-600" />
              <span>Top Keywords</span>
            </CardTitle>
            <CardDescription>Beauty terms from YouTube tutorials</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {audioInsights?.top_keywords?.slice(0, 6).map(([keyword, count]: [string, number], index: number) => (
                <div key={keyword} className="flex items-center justify-between p-2 rounded-lg bg-gray-50">
                  <div className="flex items-center space-x-3">
                    <div className="flex items-center justify-center w-6 h-6 bg-blue-100 text-blue-600 rounded-full text-xs font-bold">
                      {index + 1}
                    </div>
                    <span className="font-medium text-gray-900">{keyword}</span>
                  </div>
                  <Badge variant="secondary">{count} mentions</Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default AudioAnalysis;
