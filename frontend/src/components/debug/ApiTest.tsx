import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { CheckCircle, XCircle, AlertCircle, Loader2 } from "lucide-react";

const ApiTest = () => {
  const [tests, setTests] = useState({
    health: { status: 'pending', data: null, error: null },
    prophet: { status: 'pending', data: null, error: null },
    dashboard: { status: 'pending', data: null, error: null },
  });

  const runTest = async (testName: string, url: string) => {
    setTests(prev => ({
      ...prev,
      [testName]: { status: 'loading', data: null, error: null }
    }));

    try {
      const response = await fetch(url);
      const data = await response.json();
      
      setTests(prev => ({
        ...prev,
        [testName]: { 
          status: response.ok ? 'success' : 'error', 
          data: response.ok ? data : null,
          error: response.ok ? null : `HTTP ${response.status}: ${response.statusText}`
        }
      }));
    } catch (error) {
      setTests(prev => ({
        ...prev,
        [testName]: { 
          status: 'error', 
          data: null, 
          error: error instanceof Error ? error.message : 'Unknown error'
        }
      }));
    }
  };

  const runAllTests = () => {
    runTest('health', 'http://localhost:5000/api/health');
    runTest('prophet', 'http://localhost:5000/api/prophet/keywords');
    runTest('dashboard', 'http://localhost:5000/api/dashboard/business');
  };

  useEffect(() => {
    runAllTests();
  }, []);

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'loading':
        return <Loader2 className="h-4 w-4 animate-spin text-blue-500" />;
      case 'success':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'error':
        return <XCircle className="h-4 w-4 text-red-500" />;
      default:
        return <AlertCircle className="h-4 w-4 text-gray-400" />;
    }
  };

  const getStatusBadge = (status: string) => {
    const variants = {
      loading: 'bg-blue-100 text-blue-800',
      success: 'bg-green-100 text-green-800',
      error: 'bg-red-100 text-red-800',
      pending: 'bg-gray-100 text-gray-800',
    };
    
    return (
      <Badge className={variants[status as keyof typeof variants] || variants.pending}>
        {status}
      </Badge>
    );
  };

  return (
    <Card className="w-full max-w-4xl mx-auto">
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          API Connection Test
          <Button onClick={runAllTests} variant="outline" size="sm">
            Retest All
          </Button>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {Object.entries(tests).map(([testName, result]) => (
          <div key={testName} className="border rounded-lg p-4">
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                {getStatusIcon(result.status)}
                <h3 className="font-semibold capitalize">{testName} API</h3>
              </div>
              {getStatusBadge(result.status)}
            </div>
            
            {result.error && (
              <div className="bg-red-50 border border-red-200 rounded p-2 mb-2">
                <p className="text-red-700 text-sm font-medium">Error:</p>
                <p className="text-red-600 text-sm">{result.error}</p>
              </div>
            )}
            
            {result.data && (
              <div className="bg-green-50 border border-green-200 rounded p-2">
                <p className="text-green-700 text-sm font-medium">Response:</p>
                <pre className="text-green-600 text-xs overflow-x-auto">
                  {JSON.stringify(result.data, null, 2)}
                </pre>
              </div>
            )}
            
            <Button 
              onClick={() => {
                const urls = {
                  health: 'http://localhost:5000/api/health',
                  prophet: 'http://localhost:5000/api/prophet/keywords',
                  dashboard: 'http://localhost:5000/api/dashboard/business',
                };
                runTest(testName, urls[testName as keyof typeof urls]);
              }}
              variant="ghost" 
              size="sm"
              className="mt-2"
            >
              Test {testName}
            </Button>
          </div>
        ))}
        
        <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded">
          <h4 className="font-semibold text-blue-900 mb-2">Debugging Tips:</h4>
          <ul className="text-blue-800 text-sm space-y-1">
            <li>• Check browser console for CORS errors</li>
            <li>• Verify backend is running on port 5000</li>
            <li>• Check network tab in dev tools for failed requests</li>
            <li>• Ensure no ad blockers are interfering</li>
          </ul>
        </div>
      </CardContent>
    </Card>
  );
};

export default ApiTest;
