// Update this page (the content is just a fallback if you fail to update the page)

import { useState } from "react";
import AnalystDashboard from "./AnalystDashboard";
import CreatorHub from "./CreatorHub";

const Index = () => {
  const [currentRole, setCurrentRole] = useState<"analyst" | "creator">("analyst");

  const handleRoleSwitch = () => {
    setCurrentRole(prev => prev === "analyst" ? "creator" : "analyst");
  };

  return (
    <>
      {currentRole === "analyst" ? (
        <AnalystDashboard onRoleSwitch={handleRoleSwitch} />
      ) : (
        <CreatorHub onRoleSwitch={handleRoleSwitch} />
      )}
    </>
  );
};

export default Index;
