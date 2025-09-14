import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { ArrowRight, Clock, TrendingUp, Sparkles, RefreshCw } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { useCreatorDashboard, useDataRefresh } from "@/hooks/use-dashboard-data";

interface TrendPackage {
  id: string;
  name: string;
  category: string;
  stage: string;
  urgency: "High" | "Medium" | "Low";
  products: {
    name: string;
    description: string;
    benefits: string[];
  }[];
  hashtags: string[];
  audioSuggest: string;
  campaignDesc: string;
  timeTopeak: string;
}

const TrendPackages = () => {
  const [joinedTrends, setJoinedTrends] = useState<Set<string>>(new Set());
  const { data: creatorData, isLoading, error, refetch } = useCreatorDashboard();
  const refreshMutation = useDataRefresh();

  const handleRefresh = () => {
    refreshMutation.mutate();
  };

  // Transform creator data into trend packages
  const packages: TrendPackage[] = creatorData ? [
    // Trend Spotlight as main package
    {
      id: "spotlight",
      name: creatorData.trend_spotlight.name,
      category: "Spotlight Trend",
      stage: `${creatorData.trend_spotlight.status} Stage`,
      urgency: creatorData.trend_spotlight.urgency === "high" ? "High" : 
               creatorData.trend_spotlight.urgency === "medium" ? "Medium" : "Low",
      products: [
        {
          name: "L'Oréal Spotlight Product",
          description: `Perfect for ${creatorData.trend_spotlight.name} trend`,
          benefits: ["Trending appeal", "High engagement", "Viral potential"]
        }
      ],
      hashtags: [`#${creatorData.trend_spotlight.name.toLowerCase().replace(/\s+/g, '')}`, "#loreal", "#trending"],
      audioSuggest: `Trending: ${creatorData.trend_spotlight.name} content`,
      campaignDesc: `Create content around ${creatorData.trend_spotlight.name}. This trend is ${creatorData.trend_spotlight.status} with ${creatorData.trend_spotlight.growth_rate}% growth rate.`,
      timeTopeak: creatorData.trend_spotlight.time_window
    },
    // Top trending keywords as packages
    ...creatorData.trending_keywords.slice(0, 2).map((keyword, index) => ({
      id: `keyword-${index}`,
      name: `#${keyword.keyword}`,
      category: keyword.category,
      stage: "Growth Stage",
      urgency: keyword.trending_score > 85 ? "High" as const : 
               keyword.trending_score > 70 ? "Medium" as const : "Low" as const,
      products: [
        {
          name: `L'Oréal ${keyword.category} Product`,
          description: `Optimized for ${keyword.keyword} trend`,
          benefits: ["High engagement", "Trend alignment", "Growth potential"]
        }
      ],
      hashtags: [`#${keyword.keyword.toLowerCase()}`, "#loreal", `#${keyword.category.toLowerCase()}`],
      audioSuggest: `Viral sound for ${keyword.keyword} trend`,
      campaignDesc: `Create ${keyword.category} content featuring ${keyword.keyword}. This keyword has ${keyword.growth_rate}% growth with ${keyword.posts} posts.`,
      timeTopeak: "2-4 weeks"
    }))
  ] : [];

  const handleJoinTrend = (pkg: TrendPackage) => {
    setJoinedTrends(prev => new Set([...prev, pkg.id]));
    toast.success(`Joined ${pkg.name} trend!`, {
      description: "You now have access to the full trend package and AI content tools.",
    });
  };

  const getUrgencyColor = (urgency: string) => {
    switch (urgency) {
      case "High": return "text-destructive bg-destructive/10";
      case "Medium": return "text-warning bg-warning/10";
      case "Low": return "text-success bg-success/10";
      default: return "text-muted-foreground";
    }
  };

  if (error) {
    return (
      <Card className="p-6 border-destructive/50">
        <div className="text-center">
          <p className="text-destructive mb-4">Failed to load trend packages</p>
          <Button onClick={() => refetch()} variant="outline">
            <RefreshCw className="mr-2 h-4 w-4" />
            Retry
          </Button>
        </div>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-foreground">Incoming Trend Packages</h2>
        <div className="flex items-center space-x-2">
          <Badge variant="outline" className="text-xs">
            {packages.filter(p => !joinedTrends.has(p.id)).length} new packages
          </Badge>
          <Button variant="ghost" size="sm" onClick={handleRefresh} disabled={refreshMutation.isPending}>
            {refreshMutation.isPending ? (
              <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
            ) : (
              <RefreshCw className="mr-2 h-4 w-4" />
            )}
            {refreshMutation.isPending ? 'Refreshing...' : 'Refresh'}
          </Button>
        </div>
      </div>

      <div className="grid gap-6">
        {isLoading ? (
          // Loading skeletons
          Array.from({ length: 3 }).map((_, index) => (
            <Card key={index} className="p-6 border-card-border shadow-card">
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center space-x-3">
                  <Skeleton className="h-6 w-24" />
                  <Skeleton className="h-5 w-16" />
                  <Skeleton className="h-5 w-20" />
                </div>
                <div className="text-right space-y-1">
                  <Skeleton className="h-4 w-20" />
                  <Skeleton className="h-3 w-16" />
                </div>
              </div>
              <div className="space-y-4">
                <Skeleton className="h-2 w-full" />
                <div className="p-4 bg-secondary/50 rounded-lg space-y-2">
                  <Skeleton className="h-4 w-32" />
                  <Skeleton className="h-12 w-full" />
                </div>
                <div className="space-y-2">
                  <Skeleton className="h-4 w-24" />
                  <div className="flex flex-wrap gap-1">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <Skeleton key={i} className="h-6 w-16" />
                    ))}
                  </div>
                </div>
                <Skeleton className="h-10 w-full" />
              </div>
            </Card>
          ))
        ) : packages.length > 0 ? (
          packages.map((pkg) => (
          <Card key={pkg.id} className="p-6 border-card-border shadow-card hover:shadow-elevated transition-all duration-300 bg-gradient-to-br from-card to-accent/5">
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center space-x-3">
                <h3 className="text-lg font-semibold text-foreground">{pkg.name}</h3>
                <Badge variant="secondary" className="text-xs">
                  {pkg.category}
                </Badge>
                <Badge className={`text-xs ${getUrgencyColor(pkg.urgency)}`}>
                  {pkg.urgency} Urgency
                </Badge>
              </div>
              <div className="text-right">
                <p className="text-sm font-medium text-foreground">{pkg.stage}</p>
                <p className="text-xs text-muted-foreground flex items-center mt-1">
                  <Clock className="mr-1 h-3 w-3" />
                  {pkg.timeTopeak} to peak
                </p>
              </div>
            </div>

            {/* Lifecycle Sparkline */}
            <div className="mb-4">
              <div className="flex items-center space-x-2 mb-2">
                <TrendingUp className="h-4 w-4 text-success" />
                <span className="text-sm text-muted-foreground">Lifecycle Progress</span>
              </div>
              <div className="w-full bg-secondary h-2 rounded-full overflow-hidden">
                <div 
                  className="h-full bg-primary transition-all duration-500"
                  style={{ width: pkg.name === "#GlassSkin" ? "85%" : "60%" }}
                />
              </div>
            </div>

            {/* Product Spotlight */}
            <div className="mb-4 p-4 bg-secondary/50 rounded-lg">
              <h4 className="font-medium text-foreground mb-2">Recommended Product</h4>
              <div className="flex items-start space-x-3">
                <div className="w-12 h-12 bg-primary/10 rounded-lg flex items-center justify-center">
                  <Sparkles className="h-6 w-6 text-primary" />
                </div>
                <div className="flex-1">
                  <p className="font-medium text-foreground">{pkg.products[0].name}</p>
                  <p className="text-sm text-muted-foreground mb-2">{pkg.products[0].description}</p>
                  <div className="flex flex-wrap gap-1">
                    {pkg.products[0].benefits.map((benefit, index) => (
                      <Badge key={index} variant="outline" className="text-xs">
                        {benefit}
                      </Badge>
                    ))}
                  </div>
                </div>
              </div>
            </div>

            {/* Hashtags & Audio */}
            <div className="mb-4 space-y-3">
              <div>
                <p className="text-sm font-medium text-foreground mb-2">Suggested Hashtags</p>
                <div className="flex flex-wrap gap-1">
                  {pkg.hashtags.map((tag, index) => (
                    <Badge key={index} variant="secondary" className="text-xs">
                      {tag}
                    </Badge>
                  ))}
                </div>
              </div>
              <div>
                <p className="text-sm font-medium text-foreground mb-1">Audio Suggestion</p>
                <p className="text-sm text-muted-foreground">{pkg.audioSuggest}</p>
              </div>
            </div>

            {/* Campaign Description */}
            <div className="mb-4 p-3 border border-border rounded-lg">
              <p className="text-sm font-medium text-foreground mb-1">AI-Generated Campaign Brief</p>
              <p className="text-sm text-muted-foreground">{pkg.campaignDesc}</p>
            </div>

            {/* Action Button */}
            <Button
              onClick={() => handleJoinTrend(pkg)}
              disabled={joinedTrends.has(pkg.id)}
              className="w-full"
              variant={joinedTrends.has(pkg.id) ? "secondary" : "default"}
            >
              {joinedTrends.has(pkg.id) ? (
                <>
                  <TrendingUp className="mr-2 h-4 w-4" />
                  Joined - Access Tools
                </>
              ) : (
                <>
                  <ArrowRight className="mr-2 h-4 w-4" />
                  Join Trend
                </>
              )}
            </Button>
          </Card>
          ))
        ) : (
          <div className="text-center py-12">
            <div className="mb-4">
              <Sparkles className="h-12 w-12 text-muted-foreground mx-auto mb-2" />
              <p className="text-muted-foreground">No trend packages available</p>
            </div>
            <Button variant="outline" onClick={handleRefresh}>
              <RefreshCw className="mr-2 h-4 w-4" />
              Load Trend Packages
            </Button>
          </div>
        )}
      </div>
    </div>
  );
};

export default TrendPackages;