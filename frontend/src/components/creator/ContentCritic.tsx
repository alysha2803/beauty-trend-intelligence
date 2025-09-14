import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { Zap, CheckCircle, AlertCircle, Lightbulb } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

const ContentCritic = () => {
  const [script, setScript] = useState("");
  const [analysis, setAnalysis] = useState<any>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const handleAnalyze = async () => {
    if (!script.trim()) {
      toast.error("Please enter your content script first");
      return;
    }

    setIsAnalyzing(true);
    
    // Simulate AI analysis
    setTimeout(() => {
      const mockAnalysis = {
        overallScore: 78,
        strengths: [
          "Strong hook in the first 3 seconds",
          "Clear product demonstration",
          "Good use of trending hashtags"
        ],
        improvements: [
          "Tone too formal for Gen Z audience - suggest adding casual slang",
          "Missing emotional connection - add personal story element",
          "Call-to-action could be stronger - use urgency words"
        ],
        suggestions: [
          "Start with 'POV: You just discovered glass skin...'",
          "Add emojis throughout the text ✨💎",
          "End with 'Your skin will thank you later 💕'",
          "Include trending phrases like 'It's giving glass skin vibes'"
        ],
        audienceMatch: 85,
        trendAlignment: 72,
        engagementPotential: 79
      };
      
      setAnalysis(mockAnalysis);
      setIsAnalyzing(false);
      toast.success("AI analysis complete!");
    }, 2000);
  };

  return (
    <div className="space-y-6">
    <Card className="p-6 border-card-border shadow-card bg-gradient-to-br from-card to-secondary/30">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-foreground">AI Content Critic</h3>
          <Badge variant="outline" className="text-xs">
            Powered by L'Oréal AI
          </Badge>
        </div>

        <div className="space-y-4">
          <div>
            <label className="text-sm font-medium text-foreground mb-2 block">
              Content Script
            </label>
            <Textarea
              placeholder="Paste your content script here or describe your video idea..."
              value={script}
              onChange={(e) => setScript(e.target.value)}
              className="min-h-32 resize-none"
            />
          </div>

          <Button 
            onClick={handleAnalyze}
            disabled={isAnalyzing}
            className="w-full"
          >
            {isAnalyzing ? (
              <>
                <Zap className="mr-2 h-4 w-4 animate-pulse" />
                Analyzing Content...
              </>
            ) : (
              <>
                <Zap className="mr-2 h-4 w-4" />
                Get AI Critique
              </>
            )}
          </Button>
        </div>
      </Card>

      {analysis && (
        <Card className="p-6 border-card-border shadow-card bg-gradient-to-br from-card to-accent/10">
          <div className="space-y-6">
            {/* Overall Score */}
            <div className="text-center py-4 border-b border-border">
              <div className="text-3xl font-bold text-foreground mb-2">{analysis.overallScore}/100</div>
              <p className="text-sm text-muted-foreground">Overall Content Score</p>
            </div>

            {/* Score Breakdown */}
            <div className="grid grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-xl font-semibold text-foreground">{analysis.audienceMatch}</div>
                <div className="text-xs text-muted-foreground">Audience Match</div>
              </div>
              <div className="text-center">
                <div className="text-xl font-semibold text-foreground">{analysis.trendAlignment}</div>
                <div className="text-xs text-muted-foreground">Trend Alignment</div>
              </div>
              <div className="text-center">
                <div className="text-xl font-semibold text-foreground">{analysis.engagementPotential}</div>
                <div className="text-xs text-muted-foreground">Engagement Potential</div>
              </div>
            </div>

            {/* Strengths */}
            <div>
              <div className="flex items-center space-x-2 mb-3">
                <CheckCircle className="h-5 w-5 text-success" />
                <h4 className="font-medium text-foreground">What's Working Well</h4>
              </div>
              <div className="space-y-2">
                {analysis.strengths.map((strength: string, index: number) => (
                  <div key={index} className="flex items-start space-x-2">
                    <div className="w-2 h-2 bg-success rounded-full mt-2 flex-shrink-0" />
                    <p className="text-sm text-foreground">{strength}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Improvements */}
            <div>
              <div className="flex items-center space-x-2 mb-3">
                <AlertCircle className="h-5 w-5 text-warning" />
                <h4 className="font-medium text-foreground">Areas for Improvement</h4>
              </div>
              <div className="space-y-2">
                {analysis.improvements.map((improvement: string, index: number) => (
                  <div key={index} className="flex items-start space-x-2">
                    <div className="w-2 h-2 bg-warning rounded-full mt-2 flex-shrink-0" />
                    <p className="text-sm text-foreground">{improvement}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Suggestions */}
            <div>
              <div className="flex items-center space-x-2 mb-3">
                <Lightbulb className="h-5 w-5 text-primary" />
                <h4 className="font-medium text-foreground">AI Suggestions</h4>
              </div>
              <div className="space-y-3">
                {analysis.suggestions.map((suggestion: string, index: number) => (
                  <div key={index} className="p-3 bg-secondary/50 rounded-lg">
                    <p className="text-sm text-foreground font-mono">{suggestion}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex space-x-3 pt-4 border-t border-border">
              <Button variant="outline" size="sm" className="flex-1">
                Save Analysis
              </Button>
              <Button size="sm" className="flex-1">
                Apply Suggestions
              </Button>
            </div>
          </div>
        </Card>
      )}
    </div>
  );
};

export default ContentCritic;