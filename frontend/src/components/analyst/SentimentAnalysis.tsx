import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Heart, TrendingUp } from "lucide-react";

const SentimentAnalysis = () => {
  const sentimentData = [
    { trend: "Glass Skin", positive: 78, neutral: 15, negative: 7 },
    { trend: "Clean Girl", positive: 82, neutral: 12, negative: 6 },
    { trend: "Dewy Makeup", positive: 71, neutral: 20, negative: 9 },
    { trend: "Natural Brows", positive: 65, neutral: 25, negative: 10 }
  ];

  const getSentimentColor = (type: string) => {
    switch (type) {
      case 'positive': return 'bg-chart-green';
      case 'neutral': return 'bg-chart-yellow';
      case 'negative': return 'bg-chart-pink';
      default: return 'bg-muted';
    }
  };

  return (
    <Card className="p-6 border-card-border shadow-card">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center space-x-3">
          <Heart className="h-5 w-5 text-chart-pink" />
          <h3 className="text-lg font-semibold text-foreground">Sentiment Analysis</h3>
        </div>
        <Badge variant="outline" className="text-xs">
          <TrendingUp className="mr-1 h-3 w-3" />
          Real-time
        </Badge>
      </div>

      <div className="space-y-4">
        {sentimentData.map((item) => (
          <div key={item.trend} className="space-y-2">
            <div className="flex justify-between items-center">
              <span className="text-sm font-medium text-foreground">{item.trend}</span>
              <span className="text-sm font-bold text-chart-green">{item.positive}% positive</span>
            </div>
            
            <div className="flex h-3 bg-secondary rounded-full overflow-hidden">
              <div 
                className={`${getSentimentColor('positive')} transition-all duration-500`}
                style={{ width: `${item.positive}%` }}
              />
              <div 
                className={`${getSentimentColor('neutral')} transition-all duration-500`}
                style={{ width: `${item.neutral}%` }}
              />
              <div 
                className={`${getSentimentColor('negative')} transition-all duration-500`}
                style={{ width: `${item.negative}%` }}
              />
            </div>
            
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>Positive: {item.positive}%</span>
              <span>Neutral: {item.neutral}%</span>
              <span>Negative: {item.negative}%</span>
            </div>
          </div>
        ))}
      </div>

      <div className="flex items-center justify-center space-x-6 mt-6 pt-4 border-t border-border">
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 rounded-full bg-chart-green" />
          <span className="text-sm text-foreground">Positive</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 rounded-full bg-chart-yellow" />
          <span className="text-sm text-foreground">Neutral</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-3 h-3 rounded-full bg-chart-pink" />
          <span className="text-sm text-foreground">Negative</span>
        </div>
      </div>
    </Card>
  );
};

export default SentimentAnalysis;