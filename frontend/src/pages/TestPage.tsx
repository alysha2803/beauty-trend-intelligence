import React from 'react';

const TestPage: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-100 flex items-center justify-center">
      <div className="bg-white p-8 rounded-lg shadow-lg">
        <h1 className="text-2xl font-bold text-gray-900 mb-4">
          L'Oréal Trend Analysis System
        </h1>
        <p className="text-gray-600 mb-4">
          System is loading successfully!
        </p>
        <div className="space-y-2">
          <p>✅ React is working</p>
          <p>✅ Tailwind CSS is working</p>
          <p>✅ TypeScript is working</p>
        </div>
      </div>
    </div>
  );
};

export default TestPage;
