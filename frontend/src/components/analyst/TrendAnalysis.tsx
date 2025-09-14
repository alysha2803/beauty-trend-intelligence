import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Send, ArrowRight, Zap } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

interface Trend {
  id: string;
  name: string;
  category: string;
  roiScore: number;
  risk: "Low" | "Medium" | "High";
  stage: string;
  products: string[];
  recommendation: string;
}

const TrendAnalysis = () => {
  const [pushedTrends, setPushedTrends] = useState<Set<string>>(new Set());

  const trends: Trend[] = [
    {
      id: "1",
      name: "#GlassSkin",
      category: "Skincare",
      roiScore: 94,
      risk: "Low",
      stage: "Peak (2 weeks)",
      products: ["Revitalift Hyaluronic Serum", "Youth Code Essence"],
      recommendation: "High conversion potential among Gen Z. Perfect product-trend alignment."
    },
    {
      id: "2", 
      name: "#HairOiling",
      category: "Hair Care",
      roiScore: 87,
      risk: "Medium",
      stage: "Growth (4 weeks)",
      products: ["Elvive Extraordinary Oil", "Dream Lengths Oil"],
      recommendation: "Rising trend in natural hair care. Strong engagement on TikTok."
    },
    {
      id: "3",
      name: "#SkincareRoutine",
      category: "Skincare",
      roiScore: 82,
      risk: "Low", 
      stage: "Growth (3 weeks)",
      products: ["Age Perfect Serum", "Hydra Genius Water"],
      recommendation: "Consistent performer. Educational content drives high engagement."
    }
  ];

  const handlePushToCreators = (trend: Trend) => {
    setPushedTrends(prev => new Set([...prev, trend.id]));
    toast.success(`${trend.name} trend package sent to Creator Hub`, {
      description: "Creators can now access this trend and start creating content.",
    });
  };

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case "Low": return "text-success";
      case "Medium": return "text-warning";
      case "High": return "text-destructive";
      default: return "text-muted-foreground";
    }
  };

  return (
    <Card className="p-6 border-card-border shadow-card">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-lg font-semibold text-foreground">ROI & Forecasting Analysis</h3>
        <Button variant="ghost" size="sm">
          <Zap className="mr-2 h-4 w-4" />
          Auto-Refresh
        </Button>
      </div>

      <div className="space-y-4">
        {trends.map((trend) => (
          <div key={trend.id} className="border border-border rounded-lg p-4 hover:shadow-elevated transition-shadow">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center space-x-3 mb-2">
                  <h4 className="font-medium text-foreground">{trend.name}</h4>
                  <Badge variant="secondary" className="text-xs">
                    {trend.category}
                  </Badge>
                  <Badge variant="outline" className="text-xs">
                    {trend.stage}
                  </Badge>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-3">
                  <div>
                    <p className="text-xs text-muted-foreground">ROI Score</p>
                    <p className="text-sm font-medium text-foreground">{trend.roiScore}/100</p>
                  </div>
                  <div>
                    <p className="text-xs text-muted-foreground">Risk Level</p>
                    <p className={`text-sm font-medium ${getRiskColor(trend.risk)}`}>{trend.risk}</p>
                  </div>
                  <div className="col-span-2">
                    <p className="text-xs text-muted-foreground">Recommended Products</p>
                    <p className="text-sm text-foreground">{trend.products.join(", ")}</p>
                  </div>
                </div>

                <p className="text-sm text-muted-foreground mb-4">{trend.recommendation}</p>
              </div>

              <div className="ml-4">
                <Button
                  onClick={() => handlePushToCreators(trend)}
                  disabled={pushedTrends.has(trend.id)}
                  size="sm"
                  className={pushedTrends.has(trend.id) ? "opacity-50" : ""}
                >
                  {pushedTrends.has(trend.id) ? (
                    <>
                      <ArrowRight className="mr-2 h-4 w-4" />
                      Sent
                    </>
                  ) : (
                    <>
                      <Send className="mr-2 h-4 w-4" />
                      Push to Creators
                    </>
                  )}
                </Button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
};

export default TrendAnalysis;