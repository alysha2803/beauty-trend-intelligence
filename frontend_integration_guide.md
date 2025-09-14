# Frontend-Backend Integration Guide
## L'Oréal Trend Analysis System

### 🎯 Integration Overview

This guide provides everything needed to integrate your frontend with our L'Oréal Trend Analysis backend system.

### 🚀 Backend API Endpoints

**Base URL**: `http://localhost:5000`

#### Core Data Endpoints:
```javascript
// Business Intelligence Dashboard
GET /api/dashboard/business
Response: {
  dashboard_type: "business_intelligence",
  summary_metrics: {
    emerging_trends: 27,
    peak_trends: 6,
    declining_trends: 9,
    total_roi_potential: 1132.61,
    high_confidence_opportunities: 0
  },
  trend_overview: [...],
  marketing_opportunities: [...],
  roi_analysis: {...}
}

// Creator Dashboard  
GET /api/dashboard/creator
Response: {
  dashboard_type: "creator",
  trend_spotlight: {
    name: "Glass Skin",
    status: "emerging", 
    growth_rate: 240,
    avg_views: "120K",
    demographic: "Gen Z Favorite"
  },
  trending_keywords: [...],
  content_suggestions: [...],
  best_practices: {...}
}

// Trends Summary
GET /api/trends/summary
Response: {
  trending_hashtags: [...],
  top_topics: [...], 
  roi_opportunities: [...],
  product_matches: [...]
}
```

#### System Endpoints:
```javascript
GET /api/health          // System health check
GET /api/metrics         // Performance metrics
GET /api/status          // Comprehensive system status
POST /api/refresh        // Refresh all data
POST /api/demo/populate  // Populate demo data
```

### 📊 Data Structures

#### Business Dashboard Structure:
```typescript
interface BusinessDashboard {
  dashboard_type: "business_intelligence";
  generated_at: string;
  summary_metrics: {
    emerging_trends: number;
    peak_trends: number;
    declining_trends: number;
    total_roi_potential: number;
    high_confidence_opportunities: number;
  };
  trend_overview: TrendItem[];
  marketing_opportunities: MarketingOpportunity[];
  roi_analysis: ROIAnalysis;
}

interface TrendItem {
  name: string;
  status: "emerging" | "peak" | "declining";
  growth_rate: number;
  business_impact: "low" | "medium" | "high";
  matched_products: Product[];
  confidence: number;
  incremental_reach: number;
}

interface MarketingOpportunity {
  id: string;
  trend: string;
  product: string;
  roi_score: number;
  confidence: number;
  projected_reach: number;
  priority: "low" | "medium" | "high";
  time_window: string;
  campaign_ready: boolean;
}
```

#### Creator Dashboard Structure:
```typescript
interface CreatorDashboard {
  dashboard_type: "creator";
  generated_at: string;
  trend_spotlight: {
    name: string;
    status: "emerging" | "peak" | "declining";
    growth_rate: number;
    avg_views: string;
    demographic: string;
    time_window: string;
    urgency: "low" | "medium" | "high";
  };
  trending_keywords: TrendingKeyword[];
  content_suggestions: ContentSuggestion[];
  best_practices: BestPractices;
}

interface TrendingKeyword {
  keyword: string;
  category: string;
  growth_rate: number;
  posts: string;
  trending_score: number;
}
```

### 🎨 Visualization Integration

#### Available Visualizations:
1. **Interactive HTML Charts** (embed directly):
   - `/visualizations/correlation_heatmap.html`
   - `/visualizations/daily_posting_volume.html`
   - `/visualizations/duration_engagement.html`
   - `/visualizations/hashtag_performance.html`
   - `/visualizations/viral_analysis.html`

2. **Static PNG Charts** (display as images):
   - `/visualizations/categories_forecasts.png`
   - `/visualizations/demographics_forecasts.png`
   - `/visualizations/hashtags_forecasts.png`
   - `/visualizations/topics_forecasts.png`
   - `/visualizations/segment_distributions.png`
   - `/visualizations/segment_performance_heatmap.png`

### 🔧 Frontend Integration Code Examples

#### React/JavaScript API Client:
```javascript
class LoRealAPI {
  constructor(baseURL = 'http://localhost:5000') {
    this.baseURL = baseURL;
  }

  async getBusinessDashboard() {
    const response = await fetch(`${this.baseURL}/api/dashboard/business`);
    return response.json();
  }

  async getCreatorDashboard() {
    const response = await fetch(`${this.baseURL}/api/dashboard/creator`);
    return response.json();
  }

  async getTrendsSummary() {
    const response = await fetch(`${this.baseURL}/api/trends/summary`);
    return response.json();
  }

  async refreshData() {
    const response = await fetch(`${this.baseURL}/api/refresh`, {
      method: 'POST'
    });
    return response.json();
  }

  async getSystemHealth() {
    const response = await fetch(`${this.baseURL}/api/health`);
    return response.json();
  }
}

// Usage Example
const api = new LoRealAPI();

// Load business dashboard
api.getBusinessDashboard().then(data => {
  console.log('Emerging trends:', data.summary_metrics.emerging_trends);
  console.log('Marketing opportunities:', data.marketing_opportunities);
});

// Load creator dashboard  
api.getCreatorDashboard().then(data => {
  console.log('Trend spotlight:', data.trend_spotlight);
  console.log('Trending keywords:', data.trending_keywords);
});
```

#### Vue.js Integration:
```javascript
// In your Vue component
export default {
  data() {
    return {
      businessData: null,
      creatorData: null,
      loading: true
    }
  },
  async mounted() {
    await this.loadDashboardData();
  },
  methods: {
    async loadDashboardData() {
      try {
        const [businessResponse, creatorResponse] = await Promise.all([
          fetch('http://localhost:5000/api/dashboard/business'),
          fetch('http://localhost:5000/api/dashboard/creator')
        ]);
        
        this.businessData = await businessResponse.json();
        this.creatorData = await creatorResponse.json();
        this.loading = false;
      } catch (error) {
        console.error('Error loading dashboard data:', error);
      }
    }
  }
}
```

### 🚀 Quick Start Integration Steps

1. **Start the Backend Server**:
   ```bash
   cd /path/to/loreal_hackathon
   python src/api_server.py
   ```

2. **Test API Endpoints**:
   ```bash
   curl http://localhost:5000/api/health
   curl http://localhost:5000/api/dashboard/business
   curl http://localhost:5000/api/dashboard/creator
   ```

3. **Integrate with Your Frontend**:
   - Copy the API client code above
   - Replace the data loading logic in your components
   - Update your UI to display the new data structures

4. **Embed Visualizations**:
   ```html
   <!-- Embed interactive charts -->
   <iframe src="http://localhost:5000/visualizations/correlation_heatmap.html" 
           width="100%" height="500px"></iframe>
   
   <!-- Display static charts -->
   <img src="http://localhost:5000/visualizations/categories_forecasts.png" 
        alt="Categories Forecast" />
   ```

### 🎯 Key Integration Points

#### Business Dashboard:
- **Metrics Cards**: Display summary_metrics (emerging trends, ROI potential)
- **Trend Table**: Show trend_overview with status indicators
- **Opportunities Panel**: List marketing_opportunities with ROI scores
- **Charts**: Embed correlation heatmap, performance charts

#### Creator Dashboard:
- **Spotlight Section**: Feature trend_spotlight prominently
- **Keywords Grid**: Display trending_keywords with growth indicators
- **Content Ideas**: Show content_suggestions as cards
- **Best Practices**: Display optimization tips

#### Real-time Updates:
- **Auto-refresh**: Call `/api/refresh` periodically
- **Health Monitoring**: Check `/api/health` for system status
- **Performance**: Monitor `/api/metrics` for response times

### 🔄 Data Refresh Strategy

```javascript
// Auto-refresh every 5 minutes
setInterval(async () => {
  try {
    await fetch('http://localhost:5000/api/refresh', { method: 'POST' });
    // Reload dashboard data
    await this.loadDashboardData();
  } catch (error) {
    console.error('Auto-refresh failed:', error);
  }
}, 5 * 60 * 1000);
```

### 🎨 UI Components Suggestions

Based on the data structure, consider these components:

1. **MetricsCard**: Display key numbers (trends count, ROI potential)
2. **TrendSpotlight**: Highlight the main trending item
3. **TrendingKeywords**: Grid/list of keywords with growth indicators
4. **MarketingOpportunities**: Cards with ROI scores and priorities
5. **ContentSuggestions**: AI-generated content ideas
6. **VisualizationEmbed**: Wrapper for charts and graphs
7. **SystemStatus**: Health and performance indicators

### 🚀 Demo-Ready Features

The backend includes demo data population:
```javascript
// Populate demo data for presentation
await fetch('http://localhost:5000/api/demo/populate', { method: 'POST' });
```

This provides:
- **92K+ videos analyzed**
- **50+ trends identified** 
- **22 product matches**
- **5 ROI opportunities**
- **< 1 second processing time**

### 🔧 CORS Configuration

The backend already has CORS enabled, so your frontend can make requests from any origin during development.

### 📱 Responsive Design Data

The data structure supports responsive design with:
- **Compact metrics** for mobile cards
- **Detailed views** for desktop tables
- **Progressive disclosure** for trend details
- **Touch-friendly** interaction patterns

---

## Next Steps

1. **Share your frontend repository URL** (correct one)
2. **I'll analyze your frontend structure**
3. **Create specific integration code** for your framework
4. **Test the integration** end-to-end
5. **Optimize for demo presentation**

The backend is fully ready and waiting for your frontend! 🚀
