import React, { useState, useEffect } from 'react';
import { Search, Sparkles, TrendingUp, Users, Target, BarChart3, Lightbulb, Clock, ArrowRight } from 'lucide-react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { api } from '@/lib/api';
import { useQuery } from '@tanstack/react-query';

interface SearchSuggestion {
  category: string;
  queries: string[];
}

interface SearchResponse {
  success: boolean;
  query: string;
  response: string;
  timestamp: string;
  source: string;
  context_used: boolean;
}

interface QuickSearchData {
  title: string;
  data: Record<string, any>;
  timestamp: number;
}

const IntelligentSearch = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResult, setSearchResult] = useState<SearchResponse | null>(null);
  const [isSearching, setIsSearching] = useState(false);
  const [selectedSuggestion, setSelectedSuggestion] = useState<string | null>(null);

  // Fetch search suggestions
  const { data: suggestions, isLoading: suggestionsLoading } = useQuery({
    queryKey: ['searchSuggestions'],
    queryFn: () => api.request('/api/search/suggest'),
    staleTime: 10 * 60 * 1000, // 10 minutes
  });

  // Fetch quick search data
  const { data: trendsData } = useQuery({
    queryKey: ['quickSearch', 'trends'],
    queryFn: () => api.request('/api/search/quick?type=trends'),
    staleTime: 5 * 60 * 1000,
  });

  const { data: roiData } = useQuery({
    queryKey: ['quickSearch', 'roi'],
    queryFn: () => api.request('/api/search/quick?type=roi'),
    staleTime: 5 * 60 * 1000,
  });

  const { data: audienceData } = useQuery({
    queryKey: ['quickSearch', 'audience'],
    queryFn: () => api.request('/api/search/quick?type=audience'),
    staleTime: 5 * 60 * 1000,
  });

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;

    setIsSearching(true);
    try {
      const response = await api.request('/api/search/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query: searchQuery }),
      });

      setSearchResult(response);
    } catch (error) {
      console.error('Search error:', error);
      setSearchResult({
        success: false,
        query: searchQuery,
        response: 'Sorry, I encountered an error while processing your request. Please try again.',
        timestamp: new Date().toISOString(),
        source: 'error',
        context_used: false,
      });
    } finally {
      setIsSearching(false);
    }
  };

  const handleSuggestionClick = (suggestion: string) => {
    setSearchQuery(suggestion);
    setSelectedSuggestion(suggestion);
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSearch();
    }
  };

  const formatResponse = (response: string) => {
    // Convert markdown-like formatting to JSX
    const lines = response.split('\n');
    return lines.map((line, index) => {
      if (line.startsWith('**') && line.endsWith('**')) {
        return (
          <h3 key={index} className="font-bold text-lg mt-4 mb-2 text-primary">
            {line.replace(/\*\*/g, '')}
          </h3>
        );
      }
      if (line.startsWith('🚀') || line.startsWith('🎯') || line.startsWith('📉') || line.startsWith('📊')) {
        return (
          <h4 key={index} className="font-semibold text-md mt-3 mb-2 text-blue-600">
            {line}
          </h4>
        );
      }
      if (line.startsWith('- ')) {
        return (
          <li key={index} className="ml-4 mb-1 text-gray-700">
            {line.substring(2)}
          </li>
        );
      }
      if (line.startsWith('1.') || line.startsWith('2.') || line.startsWith('3.') || line.startsWith('4.') || line.startsWith('5.')) {
        return (
          <li key={index} className="ml-4 mb-1 text-gray-700 list-decimal">
            {line.substring(3)}
          </li>
        );
      }
      if (line.trim() === '') {
        return <br key={index} />;
      }
      return (
        <p key={index} className="mb-2 text-gray-700">
          {line}
        </p>
      );
    });
  };

  const QuickInsightCard = ({ title, icon: Icon, data, color }: any) => (
    <Card className="hover:shadow-md transition-shadow">
      <CardHeader className="pb-3">
        <CardTitle className="flex items-center gap-2 text-sm">
          <Icon className={`h-4 w-4 ${color}`} />
          {title}
        </CardTitle>
      </CardHeader>
      <CardContent className="pt-0">
        <div className="space-y-2">
          {Object.entries(data?.data || {}).slice(0, 3).map(([key, value]) => (
            <div key={key} className="flex justify-between items-center text-sm">
              <span className="text-gray-600 capitalize">{key.replace(/_/g, ' ')}</span>
              <span className="font-medium text-gray-900">
                {Array.isArray(value) ? value.join(', ') : String(value)}
              </span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );

  return (
    <div className="space-y-6">
      {/* Main Search Interface */}
      <Card className="border-2 border-primary/20">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Sparkles className="h-5 w-5 text-primary" />
            AI-Powered Business Intelligence Search
          </CardTitle>
          <p className="text-sm text-gray-600">
            Ask me anything about beauty trends, market insights, ROI analysis, or strategic recommendations
          </p>
        </CardHeader>
        <CardContent>
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <Input
                placeholder="e.g., What are the top emerging beauty trends right now?"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={handleKeyPress}
                className="pl-10 pr-4 py-3 text-base"
              />
            </div>
            <Button 
              onClick={handleSearch} 
              disabled={isSearching || !searchQuery.trim()}
              className="px-6"
            >
              {isSearching ? (
                <div className="flex items-center gap-2">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  Analyzing...
                </div>
              ) : (
                <div className="flex items-center gap-2">
                  <Sparkles className="h-4 w-4" />
                  Analyze
                </div>
              )}
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Search Result */}
      {searchResult && (
        <Card className="border-l-4 border-l-primary">
          <CardHeader>
            <div className="flex items-start justify-between">
              <CardTitle className="text-lg">AI Analysis Results</CardTitle>
              <div className="flex items-center gap-2">
                <Badge variant={searchResult.success ? "default" : "destructive"}>
                  {searchResult.source}
                </Badge>
                <Badge variant="outline" className="text-xs">
                  {new Date(searchResult.timestamp).toLocaleTimeString()}
                </Badge>
              </div>
            </div>
            <p className="text-sm text-gray-600 font-medium">
              Query: "{searchResult.query}"
            </p>
          </CardHeader>
          <CardContent>
            <div className="prose prose-sm max-w-none">
              {formatResponse(searchResult.response)}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Quick Insights Dashboard */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <QuickInsightCard
          title="Trend Status"
          icon={TrendingUp}
          data={trendsData}
          color="text-green-600"
        />
        <QuickInsightCard
          title="ROI Opportunities"
          icon={BarChart3}
          data={roiData}
          color="text-blue-600"
        />
        <QuickInsightCard
          title="Audience Insights"
          icon={Users}
          data={audienceData}
          color="text-purple-600"
        />
      </div>

      {/* Search Suggestions */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Lightbulb className="h-5 w-5 text-yellow-500" />
            Suggested Business Queries
          </CardTitle>
          <p className="text-sm text-gray-600">
            Click on any suggestion to get instant AI-powered insights
          </p>
        </CardHeader>
        <CardContent>
          {suggestionsLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
            </div>
          ) : (
            <Tabs defaultValue="0" className="w-full">
              <TabsList className="grid w-full grid-cols-4">
                {suggestions?.suggestions?.map((category: SearchSuggestion, index: number) => (
                  <TabsTrigger key={index} value={index.toString()} className="text-xs">
                    {category.category.split(' ')[0]}
                  </TabsTrigger>
                ))}
              </TabsList>
              {suggestions?.suggestions?.map((category: SearchSuggestion, index: number) => (
                <TabsContent key={index} value={index.toString()} className="mt-4">
                  <div className="space-y-2">
                    <h4 className="font-semibold text-sm text-gray-800 mb-3">
                      {category.category}
                    </h4>
                    <div className="grid gap-2">
                      {category.queries.map((query, queryIndex) => (
                        <button
                          key={queryIndex}
                          onClick={() => handleSuggestionClick(query)}
                          className={`text-left p-3 rounded-lg border transition-all hover:border-primary hover:bg-primary/5 ${
                            selectedSuggestion === query 
                              ? 'border-primary bg-primary/10' 
                              : 'border-gray-200'
                          }`}
                        >
                          <div className="flex items-center justify-between">
                            <span className="text-sm text-gray-700">{query}</span>
                            <ArrowRight className="h-4 w-4 text-gray-400" />
                          </div>
                        </button>
                      ))}
                    </div>
                  </div>
                </TabsContent>
              ))}
            </Tabs>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

export default IntelligentSearch;
