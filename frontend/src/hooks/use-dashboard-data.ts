/**
 * React hooks for L'Oréal dashboard data management
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api, BusinessDashboardData, CreatorDashboardData, TrendsSummary } from '@/lib/api';
import { toast } from 'sonner';

// Query keys
export const QUERY_KEYS = {
  BUSINESS_DASHBOARD: 'business-dashboard',
  CREATOR_DASHBOARD: 'creator-dashboard',
  TRENDS_SUMMARY: 'trends-summary',
  SYSTEM_HEALTH: 'system-health',
  ALL_DASHBOARD_DATA: 'all-dashboard-data',
} as const;

// Business Dashboard Hook
export function useBusinessDashboard() {
  return useQuery({
    queryKey: [QUERY_KEYS.BUSINESS_DASHBOARD],
    queryFn: () => api.getBusinessDashboard(),
    staleTime: 5 * 60 * 1000, // 5 minutes
    refetchInterval: 10 * 60 * 1000, // 10 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });
}

// Creator Dashboard Hook
export function useCreatorDashboard() {
  return useQuery({
    queryKey: [QUERY_KEYS.CREATOR_DASHBOARD],
    queryFn: () => api.getCreatorDashboard(),
    staleTime: 5 * 60 * 1000, // 5 minutes
    refetchInterval: 10 * 60 * 1000, // 10 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });
}

// Trends Summary Hook
export function useTrendsSummary() {
  return useQuery({
    queryKey: [QUERY_KEYS.TRENDS_SUMMARY],
    queryFn: () => api.getTrendsSummary(),
    staleTime: 5 * 60 * 1000, // 5 minutes
    refetchInterval: 10 * 60 * 1000, // 10 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });
}

// System Health Hook
export function useSystemHealth() {
  return useQuery({
    queryKey: [QUERY_KEYS.SYSTEM_HEALTH],
    queryFn: () => api.getHealth(),
    staleTime: 1 * 60 * 1000, // 1 minute
    refetchInterval: 2 * 60 * 1000, // 2 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });
}

// All Dashboard Data Hook (for comprehensive loading)
export function useAllDashboardData() {
  return useQuery({
    queryKey: [QUERY_KEYS.ALL_DASHBOARD_DATA],
    queryFn: () => api.loadAllDashboardData(),
    staleTime: 5 * 60 * 1000, // 5 minutes
    refetchInterval: 10 * 60 * 1000, // 10 minutes
    retry: 3,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  });
}

// Data Refresh Mutation
export function useDataRefresh() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => api.refreshData(),
    onSuccess: () => {
      // Invalidate all queries to refetch fresh data
      queryClient.invalidateQueries();
      toast.success('Data refreshed successfully!', {
        description: 'All dashboard data has been updated with the latest insights.',
      });
    },
    onError: (error) => {
      console.error('Data refresh failed:', error);
      toast.error('Failed to refresh data', {
        description: 'Please try again or check your connection.',
      });
    },
  });
}

// Demo Data Population Mutation
export function useDemoDataPopulation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => api.populateDemoData(),
    onSuccess: () => {
      // Invalidate all queries to show demo data
      queryClient.invalidateQueries();
      toast.success('Demo data loaded!', {
        description: 'Dashboard is now populated with demo-ready data for presentation.',
      });
    },
    onError: (error) => {
      console.error('Demo data population failed:', error);
      toast.error('Failed to load demo data', {
        description: 'Please try again or check your connection.',
      });
    },
  });
}

// Custom hook for role-specific data
export function useDashboardData(role: 'analyst' | 'creator') {
  const businessQuery = useBusinessDashboard();
  const creatorQuery = useCreatorDashboard();
  const trendsQuery = useTrendsSummary();
  const healthQuery = useSystemHealth();

  if (role === 'analyst') {
    return {
      data: businessQuery.data,
      isLoading: businessQuery.isLoading,
      error: businessQuery.error,
      refetch: businessQuery.refetch,
      trends: trendsQuery.data,
      health: healthQuery.data,
      isHealthy: healthQuery.data?.status === 'healthy',
    };
  } else {
    return {
      data: creatorQuery.data,
      isLoading: creatorQuery.isLoading,
      error: creatorQuery.error,
      refetch: creatorQuery.refetch,
      trends: trendsQuery.data,
      health: healthQuery.data,
      isHealthy: healthQuery.data?.status === 'healthy',
    };
  }
}

// Utility hook for visualization URLs
export function useVisualizationURLs() {
  return {
    correlationHeatmap: api.getVisualizationURL('correlation_heatmap.html'),
    dailyPostingVolume: api.getVisualizationURL('daily_posting_volume.html'),
    durationEngagement: api.getVisualizationURL('duration_engagement.html'),
    hashtagPerformance: api.getVisualizationURL('hashtag_performance.html'),
    viralAnalysis: api.getVisualizationURL('viral_analysis.html'),
    categoriesForecasts: api.getVisualizationURL('categories_forecasts.png'),
    demographicsForecasts: api.getVisualizationURL('demographics_forecasts.png'),
    hashtagsForecasts: api.getVisualizationURL('hashtags_forecasts.png'),
    topicsForecasts: api.getVisualizationURL('topics_forecasts.png'),
    segmentDistributions: api.getVisualizationURL('segment_distributions.png'),
    segmentPerformanceHeatmap: api.getVisualizationURL('segment_performance_heatmap.png'),
  };
}

// Auto-refresh hook
export function useAutoRefresh(intervalMinutes = 10) {
  const queryClient = useQueryClient();

  return {
    start: () => {
      const interval = setInterval(() => {
        console.log('🔄 Auto-refreshing dashboard data...');
        queryClient.invalidateQueries();
      }, intervalMinutes * 60 * 1000);

      return interval;
    },
    stop: (intervalId: NodeJS.Timeout) => {
      clearInterval(intervalId);
    },
  };
}
