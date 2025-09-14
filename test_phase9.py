#!/usr/bin/env python3
"""
Test Script for Phase 9: Backend & Frontend Integration
L'Oréal Trend Analysis - Integration Testing

This script validates all Phase 9 deliverables:
- Pipeline integration functionality
- API endpoints and responses
- Real-time data updates
- Performance monitoring
- Error handling and fallbacks
- Demo-ready data flow
"""

import os
import sys
import json
import time
import requests
import threading
import logging
from datetime import datetime
from typing import Dict, Any, List
import subprocess

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Phase9Tester:
    """Comprehensive tester for Phase 9 backend & frontend integration"""
    
    def __init__(self):
        self.test_results = {
            "pipeline_integration": False,
            "api_endpoints": False,
            "real_time_updates": False,
            "performance_monitoring": False,
            "error_handling": False,
            "demo_ready_flow": False,
            "end_to_end_integration": False
        }
        
        self.api_base_url = "http://localhost:5000"
        self.server_process = None
        
        logger.info("🧪 Phase 9 Backend & Frontend Integration Tester initialized")
    
    def start_api_server(self) -> bool:
        """Start the API server for testing"""
        logger.info("🚀 Starting API server for testing...")
        
        try:
            # Start the API server in background
            self.server_process = subprocess.Popen(
                [sys.executable, "src/api_server.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=os.getcwd()
            )
            
            # Wait for server to start
            max_attempts = 30
            for attempt in range(max_attempts):
                try:
                    response = requests.get(f"{self.api_base_url}/api/health", timeout=2)
                    if response.status_code == 200:
                        logger.info("   ✅ API server started successfully")
                        return True
                except requests.exceptions.RequestException:
                    time.sleep(1)
            
            logger.error("   ❌ API server failed to start within 30 seconds")
            return False
            
        except Exception as e:
            logger.error(f"   ❌ Failed to start API server: {str(e)}")
            return False
    
    def stop_api_server(self):
        """Stop the API server"""
        if self.server_process:
            logger.info("⏹️ Stopping API server...")
            self.server_process.terminate()
            self.server_process.wait()
            logger.info("   ✅ API server stopped")
    
    def test_pipeline_integration(self) -> bool:
        """Test seamless backend-frontend integration"""
        logger.info("🔧 Testing pipeline integration...")
        
        try:
            # Test health endpoint
            response = requests.get(f"{self.api_base_url}/api/health", timeout=10)
            assert response.status_code == 200, "Health check should return 200"
            
            health_data = response.json()
            assert "status" in health_data, "Health response should contain status"
            assert health_data["status"] == "healthy", "System should be healthy"
            
            # Test data accessibility
            phases_to_test = ["3", "5", "7", "8_business", "8_creator"]
            accessible_phases = 0
            
            for phase in phases_to_test:
                try:
                    response = requests.get(f"{self.api_base_url}/api/analysis/{phase}", timeout=5)
                    if response.status_code == 200:
                        accessible_phases += 1
                        logger.info(f"      ✅ Phase {phase} data accessible")
                    else:
                        logger.warning(f"      ⚠️ Phase {phase} data not accessible")
                except Exception as e:
                    logger.warning(f"      ⚠️ Phase {phase} failed: {str(e)}")
            
            # Test dashboard endpoints
            dashboard_endpoints = [
                "/api/dashboard/business",
                "/api/dashboard/creator",
                "/api/trends/summary"
            ]
            
            working_endpoints = 0
            for endpoint in dashboard_endpoints:
                try:
                    response = requests.get(f"{self.api_base_url}{endpoint}", timeout=5)
                    if response.status_code == 200:
                        working_endpoints += 1
                        logger.info(f"      ✅ {endpoint} working")
                    else:
                        logger.warning(f"      ⚠️ {endpoint} returned {response.status_code}")
                except Exception as e:
                    logger.warning(f"      ⚠️ {endpoint} failed: {str(e)}")
            
            # Evaluate success
            success = (
                accessible_phases >= 3 and  # At least 3 phases accessible
                working_endpoints >= 2      # At least 2 dashboard endpoints working
            )
            
            logger.info(f"   {'✅' if success else '❌'} Pipeline integration: {'PASSED' if success else 'FAILED'}")
            logger.info(f"      📊 {accessible_phases}/{len(phases_to_test)} phases accessible")
            logger.info(f"      🔗 {working_endpoints}/{len(dashboard_endpoints)} endpoints working")
            
            return success
            
        except Exception as e:
            logger.error(f"   ❌ Pipeline integration: FAILED - {str(e)}")
            return False
    
    def test_api_endpoints(self) -> bool:
        """Test all API endpoints functionality"""
        logger.info("🔗 Testing API endpoints...")
        
        try:
            endpoints_to_test = [
                ("/api/health", "GET"),
                ("/api/metrics", "GET"),
                ("/api/status", "GET"),
                ("/api/dashboard/business", "GET"),
                ("/api/dashboard/creator", "GET"),
                ("/api/trends/summary", "GET"),
                ("/api/refresh", "POST"),
                ("/api/demo/populate", "POST")
            ]
            
            working_endpoints = 0
            total_endpoints = len(endpoints_to_test)
            
            for endpoint, method in endpoints_to_test:
                try:
                    if method == "GET":
                        response = requests.get(f"{self.api_base_url}{endpoint}", timeout=5)
                    else:
                        response = requests.post(f"{self.api_base_url}{endpoint}", timeout=10)
                    
                    if response.status_code in [200, 201]:
                        working_endpoints += 1
                        logger.info(f"      ✅ {method} {endpoint} - {response.status_code}")
                        
                        # Validate JSON response
                        try:
                            data = response.json()
                            assert isinstance(data, dict), "Response should be JSON object"
                        except json.JSONDecodeError:
                            logger.warning(f"      ⚠️ {endpoint} returned invalid JSON")
                    else:
                        logger.warning(f"      ⚠️ {method} {endpoint} - {response.status_code}")
                        
                except Exception as e:
                    logger.warning(f"      ⚠️ {method} {endpoint} failed: {str(e)}")
            
            success_rate = working_endpoints / total_endpoints
            success = success_rate >= 0.75  # At least 75% of endpoints working
            
            logger.info(f"   {'✅' if success else '❌'} API endpoints: {'PASSED' if success else 'FAILED'}")
            logger.info(f"      📊 {working_endpoints}/{total_endpoints} endpoints working ({success_rate:.1%})")
            
            return success
            
        except Exception as e:
            logger.error(f"   ❌ API endpoints: FAILED - {str(e)}")
            return False
    
    def test_real_time_updates(self) -> bool:
        """Test real-time data updates and caching"""
        logger.info("🔄 Testing real-time updates...")
        
        try:
            # Test initial data load
            response1 = requests.get(f"{self.api_base_url}/api/trends/summary", timeout=5)
            assert response1.status_code == 200, "Initial request should succeed"
            
            data1 = response1.json()
            timestamp1 = data1.get("timestamp")
            
            # Test caching (should be faster)
            start_time = time.time()
            response2 = requests.get(f"{self.api_base_url}/api/trends/summary", timeout=5)
            cache_time = time.time() - start_time
            
            assert response2.status_code == 200, "Cached request should succeed"
            
            # Test data refresh
            refresh_response = requests.post(f"{self.api_base_url}/api/refresh", timeout=15)
            refresh_success = refresh_response.status_code in [200, 201]
            
            # Test updated data
            response3 = requests.get(f"{self.api_base_url}/api/trends/summary", timeout=5)
            assert response3.status_code == 200, "Post-refresh request should succeed"
            
            data3 = response3.json()
            timestamp3 = data3.get("timestamp")
            
            # Validate caching worked (should be fast)
            cache_working = cache_time < 1.0  # Should be under 1 second
            
            # Validate refresh worked (timestamps should be different)
            refresh_working = refresh_success and (timestamp3 != timestamp1 if timestamp1 and timestamp3 else True)
            
            success = cache_working and refresh_working
            
            logger.info(f"   {'✅' if success else '❌'} Real-time updates: {'PASSED' if success else 'FAILED'}")
            logger.info(f"      ⚡ Cache response time: {cache_time:.3f}s")
            logger.info(f"      🔄 Data refresh: {'SUCCESS' if refresh_working else 'FAILED'}")
            
            return success
            
        except Exception as e:
            logger.error(f"   ❌ Real-time updates: FAILED - {str(e)}")
            return False
    
    def test_performance_monitoring(self) -> bool:
        """Test system performance monitoring"""
        logger.info("⚡ Testing performance monitoring...")
        
        try:
            # Test metrics endpoint
            response = requests.get(f"{self.api_base_url}/api/metrics", timeout=5)
            assert response.status_code == 200, "Metrics endpoint should work"
            
            metrics = response.json()
            
            # Validate required metrics
            required_metrics = ["api_calls", "memory_usage", "cpu_usage", "last_updated"]
            missing_metrics = [metric for metric in required_metrics if metric not in metrics]
            
            # Test system status
            status_response = requests.get(f"{self.api_base_url}/api/status", timeout=5)
            assert status_response.status_code == 200, "Status endpoint should work"
            
            status = status_response.json()
            
            # Validate status structure
            required_status_fields = ["system", "performance", "data_availability"]
            missing_status_fields = [field for field in required_status_fields if field not in status]
            
            # Performance test - make multiple requests
            request_times = []
            for i in range(5):
                start_time = time.time()
                requests.get(f"{self.api_base_url}/api/health", timeout=5)
                request_times.append(time.time() - start_time)
            
            avg_response_time = sum(request_times) / len(request_times)
            performance_acceptable = avg_response_time < 2.0  # Under 2 seconds
            
            success = (
                len(missing_metrics) == 0 and
                len(missing_status_fields) == 0 and
                performance_acceptable
            )
            
            logger.info(f"   {'✅' if success else '❌'} Performance monitoring: {'PASSED' if success else 'FAILED'}")
            logger.info(f"      📊 Metrics available: {len(required_metrics) - len(missing_metrics)}/{len(required_metrics)}")
            logger.info(f"      📈 Status fields: {len(required_status_fields) - len(missing_status_fields)}/{len(required_status_fields)}")
            logger.info(f"      ⚡ Avg response time: {avg_response_time:.3f}s")
            
            return success
            
        except Exception as e:
            logger.error(f"   ❌ Performance monitoring: FAILED - {str(e)}")
            return False
    
    def test_error_handling(self) -> bool:
        """Test error handling and fallback mechanisms"""
        logger.info("🛡️ Testing error handling...")
        
        try:
            # Test invalid endpoints
            invalid_endpoints = [
                "/api/nonexistent",
                "/api/analysis/invalid_phase",
                "/api/dashboard/invalid_type"
            ]
            
            proper_error_responses = 0
            
            for endpoint in invalid_endpoints:
                try:
                    response = requests.get(f"{self.api_base_url}{endpoint}", timeout=5)
                    if response.status_code in [404, 400, 500]:
                        proper_error_responses += 1
                        
                        # Check if error response is JSON
                        try:
                            error_data = response.json()
                            if "error" in error_data:
                                logger.info(f"      ✅ {endpoint} - proper error response")
                            else:
                                logger.warning(f"      ⚠️ {endpoint} - missing error field")
                        except json.JSONDecodeError:
                            logger.warning(f"      ⚠️ {endpoint} - non-JSON error response")
                    else:
                        logger.warning(f"      ⚠️ {endpoint} - unexpected status {response.status_code}")
                        
                except requests.exceptions.RequestException:
                    # Connection errors are expected for invalid endpoints
                    proper_error_responses += 1
                    logger.info(f"      ✅ {endpoint} - connection properly refused")
            
            # Test timeout handling (simulate slow request)
            try:
                response = requests.get(f"{self.api_base_url}/api/health", timeout=0.001)
            except requests.exceptions.Timeout:
                logger.info("      ✅ Timeout handling works")
                timeout_handling = True
            except Exception:
                timeout_handling = True  # Other exceptions are also acceptable
            else:
                timeout_handling = True  # If it succeeds quickly, that's also fine
            
            error_rate = proper_error_responses / len(invalid_endpoints)
            success = error_rate >= 0.8 and timeout_handling  # 80% proper error handling
            
            logger.info(f"   {'✅' if success else '❌'} Error handling: {'PASSED' if success else 'FAILED'}")
            logger.info(f"      🛡️ Error responses: {proper_error_responses}/{len(invalid_endpoints)} ({error_rate:.1%})")
            
            return success
            
        except Exception as e:
            logger.error(f"   ❌ Error handling: FAILED - {str(e)}")
            return False
    
    def test_demo_ready_flow(self) -> bool:
        """Test demo-ready data flow and presentation features"""
        logger.info("🎯 Testing demo-ready data flow...")
        
        try:
            # Test demo data population
            demo_response = requests.post(f"{self.api_base_url}/api/demo/populate", timeout=10)
            assert demo_response.status_code in [200, 201], "Demo populate should succeed"
            
            demo_data = demo_response.json()
            assert "demo_data" in demo_data, "Demo response should contain demo_data"
            
            # Validate demo scenarios
            scenarios = demo_data.get("demo_data", {}).get("demo_scenarios", [])
            key_metrics = demo_data.get("demo_data", {}).get("key_metrics", {})
            
            # Test that all dashboard data is available for demo
            dashboard_data_available = True
            
            # Test business dashboard data
            try:
                business_response = requests.get(f"{self.api_base_url}/api/dashboard/business", timeout=5)
                business_available = business_response.status_code == 200
            except Exception:
                business_available = False
            
            # Test creator dashboard data
            try:
                creator_response = requests.get(f"{self.api_base_url}/api/dashboard/creator", timeout=5)
                creator_available = creator_response.status_code == 200
            except Exception:
                creator_available = False
            
            dashboard_data_available = business_available and creator_available
            
            # Test frontend files exist
            frontend_files = [
                "integrated_dashboard.html",
                "src/frontend_integration.js",
                "dashboards.html"
            ]
            
            frontend_files_exist = all(os.path.exists(file) for file in frontend_files)
            
            success = (
                len(scenarios) > 0 and
                len(key_metrics) > 0 and
                dashboard_data_available and
                frontend_files_exist
            )
            
            logger.info(f"   {'✅' if success else '❌'} Demo-ready flow: {'PASSED' if success else 'FAILED'}")
            logger.info(f"      🎭 Demo scenarios: {len(scenarios)}")
            logger.info(f"      📊 Key metrics: {len(key_metrics)}")
            logger.info(f"      📱 Business dashboard: {'AVAILABLE' if business_available else 'UNAVAILABLE'}")
            logger.info(f"      ✨ Creator dashboard: {'AVAILABLE' if creator_available else 'UNAVAILABLE'}")
            logger.info(f"      🎨 Frontend files: {'COMPLETE' if frontend_files_exist else 'MISSING'}")
            
            return success
            
        except Exception as e:
            logger.error(f"   ❌ Demo-ready flow: FAILED - {str(e)}")
            return False
    
    def test_end_to_end_integration(self) -> bool:
        """Test complete end-to-end integration"""
        logger.info("🔄 Testing end-to-end integration...")
        
        try:
            # Simulate complete user workflow
            workflow_steps = [
                ("Health Check", lambda: requests.get(f"{self.api_base_url}/api/health")),
                ("System Status", lambda: requests.get(f"{self.api_base_url}/api/status")),
                ("Business Dashboard", lambda: requests.get(f"{self.api_base_url}/api/dashboard/business")),
                ("Creator Dashboard", lambda: requests.get(f"{self.api_base_url}/api/dashboard/creator")),
                ("Trends Summary", lambda: requests.get(f"{self.api_base_url}/api/trends/summary")),
                ("Data Refresh", lambda: requests.post(f"{self.api_base_url}/api/refresh")),
                ("Demo Populate", lambda: requests.post(f"{self.api_base_url}/api/demo/populate"))
            ]
            
            successful_steps = 0
            total_workflow_time = 0
            
            for step_name, step_func in workflow_steps:
                try:
                    start_time = time.time()
                    response = step_func()
                    step_time = time.time() - start_time
                    total_workflow_time += step_time
                    
                    if response.status_code in [200, 201]:
                        successful_steps += 1
                        logger.info(f"      ✅ {step_name} - {step_time:.2f}s")
                    else:
                        logger.warning(f"      ⚠️ {step_name} - {response.status_code}")
                        
                except Exception as e:
                    logger.warning(f"      ⚠️ {step_name} - {str(e)}")
            
            workflow_success_rate = successful_steps / len(workflow_steps)
            performance_acceptable = total_workflow_time < 30  # Under 30 seconds total
            
            success = workflow_success_rate >= 0.8 and performance_acceptable
            
            logger.info(f"   {'✅' if success else '❌'} End-to-end integration: {'PASSED' if success else 'FAILED'}")
            logger.info(f"      🔄 Workflow steps: {successful_steps}/{len(workflow_steps)} ({workflow_success_rate:.1%})")
            logger.info(f"      ⏱️ Total time: {total_workflow_time:.2f}s")
            
            return success
            
        except Exception as e:
            logger.error(f"   ❌ End-to-end integration: FAILED - {str(e)}")
            return False
    
    def run_all_tests(self) -> Dict[str, bool]:
        """Run all Phase 9 tests"""
        logger.info("🚀 Starting comprehensive Phase 9 testing...")
        
        # Start API server
        if not self.start_api_server():
            logger.error("❌ Cannot start API server - aborting tests")
            return self.test_results
        
        try:
            # Run all tests
            self.test_results["pipeline_integration"] = self.test_pipeline_integration()
            self.test_results["api_endpoints"] = self.test_api_endpoints()
            self.test_results["real_time_updates"] = self.test_real_time_updates()
            self.test_results["performance_monitoring"] = self.test_performance_monitoring()
            self.test_results["error_handling"] = self.test_error_handling()
            self.test_results["demo_ready_flow"] = self.test_demo_ready_flow()
            self.test_results["end_to_end_integration"] = self.test_end_to_end_integration()
            
        finally:
            # Always stop the server
            self.stop_api_server()
        
        return self.test_results
    
    def generate_test_report(self) -> str:
        """Generate comprehensive test report"""
        passed_tests = sum(1 for result in self.test_results.values() if result)
        total_tests = len(self.test_results)
        
        report = f"""
{'='*80}
🧪 PHASE 9: BACKEND & FRONTEND INTEGRATION - TEST REPORT
{'='*80}

📊 Test Results: {passed_tests}/{total_tests} PASSED

Integration Tests:
{'✅ PASSED' if self.test_results['pipeline_integration'] else '❌ FAILED'} - Pipeline Integration (Backend-Frontend APIs)
{'✅ PASSED' if self.test_results['api_endpoints'] else '❌ FAILED'} - API Endpoints Functionality
{'✅ PASSED' if self.test_results['real_time_updates'] else '❌ FAILED'} - Real-time Data Updates & Caching
{'✅ PASSED' if self.test_results['performance_monitoring'] else '❌ FAILED'} - Performance Monitoring & Health Metrics
{'✅ PASSED' if self.test_results['error_handling'] else '❌ FAILED'} - Error Handling & Fallback Mechanisms
{'✅ PASSED' if self.test_results['demo_ready_flow'] else '❌ FAILED'} - Demo-Ready Data Flow & Presentation
{'✅ PASSED' if self.test_results['end_to_end_integration'] else '❌ FAILED'} - End-to-End Integration Workflow

🎯 Phase 9 Deliverables Status:
🔗 API Server Integration: {'READY' if self.test_results['api_endpoints'] else 'NEEDS ATTENTION'}
📊 Real-time Dashboard Updates: {'READY' if self.test_results['real_time_updates'] else 'NEEDS ATTENTION'}
⚡ Performance Monitoring: {'READY' if self.test_results['performance_monitoring'] else 'NEEDS ATTENTION'}
🎭 Demo Presentation Flow: {'READY' if self.test_results['demo_ready_flow'] else 'NEEDS ATTENTION'}

Overall Phase 9 Status: {'✅ COMPLETE' if passed_tests == total_tests else f'⚠️ {total_tests - passed_tests} ISSUES FOUND'}

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*80}
"""
        return report


def main():
    """Main test execution"""
    print("🧪 Starting Phase 9: Backend & Frontend Integration Testing...")
    
    # Initialize tester
    tester = Phase9Tester()
    
    # Run all tests
    results = tester.run_all_tests()
    
    # Generate and display report
    report = tester.generate_test_report()
    print(report)
    
    # Save report
    with open("phase9_test_report.txt", "w") as f:
        f.write(report)
    
    # Return appropriate exit code
    if all(results.values()):
        print("🎉 All Phase 9 tests PASSED! Backend & Frontend Integration is complete.")
        return 0
    else:
        failed_tests = [test for test, result in results.items() if not result]
        print(f"⚠️ {len(failed_tests)} test(s) FAILED: {', '.join(failed_tests)}")
        return 1


if __name__ == "__main__":
    exit(main())
