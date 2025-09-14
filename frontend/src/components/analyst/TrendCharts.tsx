import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ExternalLink, BarChart3, PieChart } from "lucide-react";
import { useVisualizationURLs } from "@/hooks/use-dashboard-data";

const TrendCharts = () => {
  const visualizations = useVisualizationURLs();
  

  return (
    <div className="space-y-6">

      {/* Backend Visualizations */}
      <Card className="p-6 border-card-border shadow-card">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <BarChart3 className="h-5 w-5 text-primary" />
            <h3 className="text-lg font-semibold text-foreground">Advanced Analytics</h3>
          </div>
          <Badge variant="outline" className="text-xs">
            <PieChart className="mr-1 h-3 w-3" />
            Real-time data
          </Badge>
        </div>

        <Tabs defaultValue="interactive" className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="interactive">Interactive Charts</TabsTrigger>
            <TabsTrigger value="forecasts">Forecasts</TabsTrigger>
          </TabsList>
          
          <TabsContent value="interactive" className="space-y-4">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {/* Correlation Heatmap */}
              <Card className="p-4">
                <div className="flex items-center justify-between mb-3">
                  <h4 className="font-medium text-foreground">Correlation Heatmap</h4>
                  <Button variant="ghost" size="sm" asChild>
                    <a href={visualizations.correlationHeatmap} target="_blank" rel="noopener noreferrer">
                      <ExternalLink className="h-4 w-4" />
                    </a>
                  </Button>
                </div>
                <div className="aspect-video bg-secondary/20 rounded-lg overflow-hidden">
                  <iframe
                    src={visualizations.correlationHeatmap}
                    className="w-full h-full border-0"
                    title="Correlation Heatmap"
                  />
                </div>
              </Card>

              {/* Daily Posting Volume */}
              <Card className="p-4">
                <div className="flex items-center justify-between mb-3">
                  <h4 className="font-medium text-foreground">Daily Posting Volume</h4>
                  <Button variant="ghost" size="sm" asChild>
                    <a href={visualizations.dailyPostingVolume} target="_blank" rel="noopener noreferrer">
                      <ExternalLink className="h-4 w-4" />
                    </a>
                  </Button>
                </div>
                <div className="aspect-video bg-secondary/20 rounded-lg overflow-hidden">
                  <iframe
                    src={visualizations.dailyPostingVolume}
                    className="w-full h-full border-0"
                    title="Daily Posting Volume"
                  />
                </div>
              </Card>

              {/* Hashtag Performance */}
              <Card className="p-4">
                <div className="flex items-center justify-between mb-3">
                  <h4 className="font-medium text-foreground">Hashtag Performance</h4>
                  <Button variant="ghost" size="sm" asChild>
                    <a href={visualizations.hashtagPerformance} target="_blank" rel="noopener noreferrer">
                      <ExternalLink className="h-4 w-4" />
                    </a>
                  </Button>
                </div>
                <div className="aspect-video bg-secondary/20 rounded-lg overflow-hidden">
                  <iframe
                    src={visualizations.hashtagPerformance}
                    className="w-full h-full border-0"
                    title="Hashtag Performance"
                  />
                </div>
              </Card>

              {/* Viral Analysis */}
              <Card className="p-4">
                <div className="flex items-center justify-between mb-3">
                  <h4 className="font-medium text-foreground">Viral Analysis</h4>
                  <Button variant="ghost" size="sm" asChild>
                    <a href={visualizations.viralAnalysis} target="_blank" rel="noopener noreferrer">
                      <ExternalLink className="h-4 w-4" />
                    </a>
                  </Button>
                </div>
                <div className="aspect-video bg-secondary/20 rounded-lg overflow-hidden">
                  <iframe
                    src={visualizations.viralAnalysis}
                    className="w-full h-full border-0"
                    title="Viral Analysis"
                  />
                </div>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="forecasts" className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {/* Categories Forecasts */}
              <Card className="p-4">
                <h4 className="font-medium text-foreground mb-3">Categories Forecast</h4>
                <div className="aspect-square bg-secondary/20 rounded-lg overflow-hidden">
                  <img
                    src={visualizations.categoriesForecasts}
                    alt="Categories Forecasts"
                    className="w-full h-full object-contain"
                  />
                </div>
              </Card>

              {/* Demographics Forecasts */}
              <Card className="p-4">
                <h4 className="font-medium text-foreground mb-3">Demographics Forecast</h4>
                <div className="aspect-square bg-secondary/20 rounded-lg overflow-hidden">
                  <img
                    src={visualizations.demographicsForecasts}
                    alt="Demographics Forecasts"
                    className="w-full h-full object-contain"
                  />
                </div>
              </Card>

              {/* Hashtags Forecasts */}
              <Card className="p-4">
                <h4 className="font-medium text-foreground mb-3">Hashtags Forecast</h4>
                <div className="aspect-square bg-secondary/20 rounded-lg overflow-hidden">
                  <img
                    src={visualizations.hashtagsForecasts}
                    alt="Hashtags Forecasts"
                    className="w-full h-full object-contain"
                  />
                </div>
              </Card>

              {/* Topics Forecasts */}
              <Card className="p-4">
                <h4 className="font-medium text-foreground mb-3">Topics Forecast</h4>
                <div className="aspect-square bg-secondary/20 rounded-lg overflow-hidden">
                  <img
                    src={visualizations.topicsForecasts}
                    alt="Topics Forecasts"
                    className="w-full h-full object-contain"
                  />
                </div>
              </Card>

              {/* Segment Distributions */}
              <Card className="p-4">
                <h4 className="font-medium text-foreground mb-3">Segment Distributions</h4>
                <div className="aspect-square bg-secondary/20 rounded-lg overflow-hidden">
                  <img
                    src={visualizations.segmentDistributions}
                    alt="Segment Distributions"
                    className="w-full h-full object-contain"
                  />
                </div>
              </Card>

              {/* Segment Performance Heatmap */}
              <Card className="p-4">
                <h4 className="font-medium text-foreground mb-3">Segment Performance</h4>
                <div className="aspect-square bg-secondary/20 rounded-lg overflow-hidden">
                  <img
                    src={visualizations.segmentPerformanceHeatmap}
                    alt="Segment Performance Heatmap"
                    className="w-full h-full object-contain"
                  />
                </div>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </Card>
    </div>
  );
};

export default TrendCharts;