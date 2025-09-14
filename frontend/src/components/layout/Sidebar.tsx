import React from 'react';
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { 
  TrendingUp, 
  BarChart3, 
  Users, 
  Search, 
  MessageCircle, 
  Sparkles,
  Calendar,
  Target,
  Activity,
  Headphones
} from "lucide-react";

interface SidebarProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
  onRoleSwitch: () => void;
}

const Sidebar = ({ activeTab, onTabChange, onRoleSwitch }: SidebarProps) => {
  const menuItems = [
    {
      id: "trending",
      label: "Trending Now",
      icon: TrendingUp,
      badge: "Live",
      badgeColor: "bg-green-100 text-green-800"
    },
    {
      id: "demographics",
      label: "Demographics",
      icon: Users,
      badge: null,
      badgeColor: ""
    },
    {
      id: "charts",
      label: "Performance",
      icon: BarChart3,
      badge: null,
      badgeColor: ""
    },
    {
      id: "audio",
      label: "Audio Analysis",
      icon: Headphones,
      badge: "Beta",
      badgeColor: "bg-orange-100 text-orange-800"
    }
  ];

  return (
    <div className="w-64 bg-white border-r border-gray-200 h-screen flex flex-col">
      {/* Header */}
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center mb-4">
          <div className="h-10 w-10 bg-gradient-to-r from-pink-500 to-orange-500 text-white flex items-center justify-center font-bold text-lg rounded-lg">
            L
          </div>
          <div className="ml-3">
            <h1 className="text-lg font-semibold text-gray-900">L'ORÉAL</h1>
            <p className="text-sm text-gray-500">Trend Intelligence</p>
          </div>
        </div>
        
        <Button
          onClick={onRoleSwitch}
          variant="outline"
          size="sm"
          className="w-full font-medium"
        >
          <Sparkles className="mr-2 h-4 w-4" />
          Switch to Creator Hub
        </Button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4">
        <div className="space-y-2">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;
            
            return (
              <button
                key={item.id}
                onClick={() => onTabChange(item.id)}
                className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-left transition-colors ${
                  isActive
                    ? 'bg-blue-50 text-blue-700 border border-blue-200'
                    : 'text-gray-700 hover:bg-gray-50'
                }`}
              >
                <div className="flex items-center">
                  <Icon className={`h-5 w-5 mr-3 ${isActive ? 'text-blue-600' : 'text-gray-500'}`} />
                  <span className="font-medium">{item.label}</span>
                </div>
                {item.badge && (
                  <Badge className={`text-xs ${item.badgeColor}`}>
                    {item.badge}
                  </Badge>
                )}
              </button>
            );
          })}
        </div>
      </nav>

      {/* Footer */}
      <div className="p-4 border-t border-gray-200">
        <div className="flex items-center text-sm text-gray-500">
          <Calendar className="h-4 w-4 mr-2" />
          December 2024
        </div>
        <div className="mt-2 flex items-center text-sm text-gray-500">
          <Target className="h-4 w-4 mr-2" />
          <span>4 Active Sections</span>
        </div>
      </div>
    </div>
  );
};

export default Sidebar;
