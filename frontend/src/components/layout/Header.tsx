import { Button } from "@/components/ui/button";
import { Calendar, BarChart3, Sparkles } from "lucide-react";

interface HeaderProps {
  title: string;
  role: "analyst" | "creator";
  onRoleSwitch: () => void;
}

const Header = ({ title, role, onRoleSwitch }: HeaderProps) => {
  return (
    <header className="border-b border-border bg-background px-6 py-4">
      <div className="flex items-center justify-between">
        {/* L'Oréal Logo */}
        <div className="flex items-center space-x-4">
          <div className="flex items-center">
            <div className="h-8 w-8 bg-primary text-primary-foreground flex items-center justify-center font-bold text-sm rounded">
              L
            </div>
            <span className="ml-2 text-sm font-medium text-muted-foreground">L'ORÉAL</span>
          </div>
        </div>

        {/* Title */}
        <div className="flex-1 text-center">
          <h1 className="text-xl font-semibold text-foreground">{title}</h1>
        </div>

        {/* Right Actions */}
        <div className="flex items-center space-x-4">
          <Button
            variant="outline"
            size="sm"
            onClick={onRoleSwitch}
            className="font-medium"
          >
            {role === "analyst" ? (
              <>
                <Sparkles className="mr-2 h-4 w-4" />
                Creator Hub
              </>
            ) : (
              <>
                <BarChart3 className="mr-2 h-4 w-4" />
                Analytics
              </>
            )}
          </Button>
          
          {role === "analyst" && (
            <Button variant="ghost" size="sm">
              <Calendar className="mr-2 h-4 w-4" />
              Dec 2024
            </Button>
          )}
          
          {role === "creator" && (
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 bg-secondary rounded-full flex items-center justify-center">
                <span className="text-xs font-medium">V</span>
              </div>
              <span className="text-sm font-medium">Varsha</span>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};

export default Header;