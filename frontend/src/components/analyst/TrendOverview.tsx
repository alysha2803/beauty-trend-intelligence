import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { TrendingUp, DollarSign, Target, Sparkles, RefreshCw } from "lucide-react";
import { useBusinessDashboard, useDataRefresh } from "@/hooks/use-dashboard-data";

const TrendOverview = () => {
  const { data: businessData, isLoading, error, refetch } = useBusinessDashboard();
  const refreshMutation = useDataRefresh();

  const handleRefresh = () => {
    refreshMutation.mutate();
  };

  if (error) {
    return (
      <Card className="p-6 border-destructive/50">
        <div className="text-center">
          <p className="text-destructive mb-4">Failed to load trend data</p>
          <Button onClick={() => refetch()} variant="outline">
            <RefreshCw className="mr-2 h-4 w-4" />
            Retry
          </Button>
        </div>
      </Card>
    );
  }

  const stats = businessData ? [
    {
      title: "Emerging Trends",
      value: businessData.summary_metrics.emerging_trends.toString(),
      icon: TrendingUp,
      change: `${businessData.summary_metrics.peak_trends} at peak stage`
    },
    {
      title: "ROI Potential", 
      value: `$${(businessData.summary_metrics.total_roi_potential / 1000).toFixed(1)}K`,
      icon: DollarSign,
      change: `${businessData.summary_metrics.high_confidence_opportunities} high confidence`
    },
    {
      title: "Declining Trends",
      value: businessData.summary_metrics.declining_trends.toString(),
      icon: Target,
      change: "Monitor for opportunities"
    }
  ] : [];

  return (
    <div className="space-y-6">
      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {isLoading ? (
          // Loading skeletons
          Array.from({ length: 3 }).map((_, index) => (
            <Card key={index} className="p-6 border-card-border shadow-card">
              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <Skeleton className="h-4 w-24 mb-2" />
                  <Skeleton className="h-8 w-16 mb-2" />
                  <Skeleton className="h-3 w-32" />
                </div>
                <Skeleton className="h-12 w-12 rounded-lg" />
              </div>
            </Card>
          ))
        ) : (
          stats.map((stat, index) => (
            <Card key={index} className="p-6 border-card-border shadow-card hover:shadow-elevated transition-shadow">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-muted-foreground">{stat.title}</p>
                  <p className="text-2xl font-bold text-foreground mt-1">{stat.value}</p>
                  <p className="text-xs text-muted-foreground mt-2">{stat.change}</p>
                </div>
                <div className="h-12 w-12 bg-secondary rounded-lg flex items-center justify-center">
                  <stat.icon className="h-6 w-6 text-foreground" />
                </div>
              </div>
            </Card>
          ))
        )}
      </div>

      {/* Trending Keywords */}
      <Card className="p-6 border-card-border shadow-card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-foreground">Trending Keywords - Lifecycle Analysis</h3>
          <Button variant="ghost" size="sm" onClick={handleRefresh} disabled={refreshMutation.isPending}>
            {refreshMutation.isPending ? (
              <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <Sparkles className="mr-2 h-4 w-4" />
            )}
            {refreshMutation.isPending ? 'Refreshing...' : 'Refresh Data'}
          </Button>
        </div>
        
        <div className="space-y-4">
          {isLoading ? (
            // Loading skeletons for trend items
            Array.from({ length: 3 }).map((_, index) => (
              <div key={index} className="flex items-center justify-between p-4 border border-border rounded-lg">
                <div className="flex items-center space-x-4">
                  <div className="flex flex-col space-y-2">
                    <Skeleton className="h-4 w-24" />
                    <Skeleton className="h-3 w-32" />
                  </div>
                </div>
                <div className="flex items-center space-x-4">
                  <div className="text-right space-y-1">
                    <Skeleton className="h-4 w-20" />
                    <Skeleton className="h-3 w-16" />
                  </div>
                  <Skeleton className="w-24 h-8 rounded" />
                </div>
              </div>
            ))
          ) : businessData?.trend_overview ? (
            businessData.trend_overview.slice(0, 5).map((trend, index) => {
              const getStatusEmoji = (status: string) => {
                switch (status) {
                  case 'emerging': return '🚀 Rising';
                  case 'peak': return '📈 Peak';
                  case 'declining': return '📉 Declining';
                  default: return '📊 Steady';
                }
              };

              const getStatusColor = (status: string) => {
                switch (status) {
                  case 'emerging': return 'text-success';
                  case 'peak': return 'text-warning';
                  case 'declining': return 'text-destructive';
                  default: return 'text-muted-foreground';
                }
              };

              return (
                <div key={index} className="flex items-center justify-between p-4 border border-border rounded-lg">
                  <div className="flex items-center space-x-4">
                    <div className="flex flex-col">
                      <span className="font-medium text-foreground">#{trend.name}</span>
                      <span className="text-sm text-muted-foreground">
                        {trend.business_impact} impact • {trend.status} stage
                      </span>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <div className="text-right">
                      <div className="text-sm font-medium text-foreground">
                        Confidence: {trend.confidence}%
                      </div>
                      <div className={`text-xs ${getStatusColor(trend.status)}`}>
                        {trend.growth_rate > 0 ? `+${trend.growth_rate}%` : `${trend.growth_rate}%`} growth
                      </div>
                    </div>
                    <div className="w-24 h-8 bg-secondary rounded flex items-center justify-center">
                      <div className="text-xs">{getStatusEmoji(trend.status)}</div>
                    </div>
                  </div>
                </div>
              );
            })
          ) : (
            <div className="text-center py-8 text-muted-foreground">
              <p>No trend data available</p>
              <Button variant="outline" size="sm" onClick={handleRefresh} className="mt-2">
                <RefreshCw className="mr-2 h-4 w-4" />
                Load Data
              </Button>
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default TrendOverview;