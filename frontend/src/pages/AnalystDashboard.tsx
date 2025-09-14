import Sidebar from "@/components/layout/Sidebar";
import ImprovedTrendingDashboard from "@/components/analyst/ImprovedTrendingDashboard";
import DemographicsAnalysis from "@/components/analyst/DemographicsAnalysis";
import TrendCharts from "@/components/analyst/TrendCharts";
import AudioAnalysis from "@/components/analyst/AudioAnalysis";
import ApiTest from "@/components/debug/ApiTest";
import FloatingChatbot from "@/components/ui/FloatingChatbot";
import { useState } from "react";

interface AnalystDashboardProps {
  onRoleSwitch: () => void;
}

const AnalystDashboard = ({ onRoleSwitch }: AnalystDashboardProps) => {
  const [activeTab, setActiveTab] = useState("trending");

  const renderContent = () => {
    switch (activeTab) {
      case "trending":
        return <ImprovedTrendingDashboard />;
      case "demographics":
        return <DemographicsAnalysis />;
      case "charts":
        return <TrendCharts />;
      case "audio":
        return <AudioAnalysis />;
      case "debug":
        return <ApiTest />;
      default:
        return <ImprovedTrendingDashboard />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <Sidebar 
        activeTab={activeTab}
        onTabChange={setActiveTab}
        onRoleSwitch={onRoleSwitch}
      />
      
      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        <div className="p-8">
          {renderContent()}
        </div>
      </main>

      {/* Floating Chatbot */}
      <FloatingChatbot />
    </div>
  );
};

export default AnalystDashboard;