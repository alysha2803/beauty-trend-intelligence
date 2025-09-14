#!/usr/bin/env python3
"""
Test Script for Phase 8: Dashboard Development
L'Oréal Trend Analysis - Dashboard Integration Testing

This script validates all Phase 8 deliverables:
- Dashboard integration functionality
- Business Intelligence dashboard data
- Creator dashboard data
- API data structure
- Frontend component structure
"""

import os
import sys
import json
import logging
from datetime import datetime
from typing import Dict, Any, List

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from dashboard_integration import DashboardIntegration

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class Phase8Tester:
    """Comprehensive tester for Phase 8 dashboard development"""
    
    def __init__(self):
        self.test_results = {
            "dashboard_integration": False,
            "business_dashboard_data": False,
            "creator_dashboard_data": False,
            "api_data_structure": False,
            "frontend_components": False,
            "data_quality": False,
            "performance": False
        }
        
        self.data_dir = "data"
        self.processed_dir = os.path.join(self.data_dir, "processed")
        
        logger.info("🧪 Phase 8 Dashboard Development Tester initialized")
    
    def test_dashboard_integration(self) -> bool:
        """Test dashboard integration functionality"""
        logger.info("🔧 Testing dashboard integration functionality...")
        
        try:
            # Initialize dashboard integration
            dashboard = DashboardIntegration(self.data_dir)
            
            # Test data loading
            analysis_data = dashboard.load_all_analysis_data()
            logger.info(f"   📊 Loaded data from {len(analysis_data)} analysis phases")
            
            # Test business dashboard generation
            business_data = dashboard.generate_business_dashboard_data(analysis_data)
            assert isinstance(business_data, dict), "Business dashboard data should be a dictionary"
            assert "dashboard_type" in business_data, "Business data should have dashboard_type"
            assert business_data["dashboard_type"] == "business_intelligence", "Should be business intelligence type"
            
            # Test creator dashboard generation
            creator_data = dashboard.generate_creator_dashboard_data(analysis_data)
            assert isinstance(creator_data, dict), "Creator dashboard data should be a dictionary"
            assert "dashboard_type" in creator_data, "Creator data should have dashboard_type"
            assert creator_data["dashboard_type"] == "creator", "Should be creator type"
            
            logger.info("   ✅ Dashboard integration functionality: PASSED")
            return True
            
        except Exception as e:
            logger.error(f"   ❌ Dashboard integration functionality: FAILED - {str(e)}")
            return False
    
    def test_business_dashboard_data(self) -> bool:
        """Test business intelligence dashboard data structure and quality"""
        logger.info("💼 Testing Business Intelligence dashboard data...")
        
        try:
            business_file = os.path.join(self.processed_dir, "phase8_business_dashboard_data.json")
            
            if not os.path.exists(business_file):
                logger.warning("   ⚠️ Business dashboard data file not found, generating...")
                dashboard = DashboardIntegration(self.data_dir)
                results = dashboard.run_full_dashboard_integration()
                assert results["status"] == "success", "Dashboard integration should succeed"
            
            # Load and validate business dashboard data
            with open(business_file, 'r') as f:
                business_data = json.load(f)
            
            # Validate structure
            required_fields = [
                "dashboard_type", "generated_at", "summary_metrics", 
                "trend_overview", "marketing_opportunities", "roi_forecasts", "action_items"
            ]
            
            for field in required_fields:
                assert field in business_data, f"Business data should contain {field}"
            
            # Validate summary metrics
            metrics = business_data["summary_metrics"]
            assert isinstance(metrics, dict), "Summary metrics should be a dictionary"
            
            metric_fields = ["emerging_trends", "peak_trends", "declining_trends", "total_roi_potential"]
            for field in metric_fields:
                assert field in metrics, f"Summary metrics should contain {field}"
                assert isinstance(metrics[field], (int, float)), f"{field} should be numeric"
            
            # Validate trend overview
            trends = business_data["trend_overview"]
            assert isinstance(trends, list), "Trend overview should be a list"
            
            if trends:
                trend = trends[0]
                trend_fields = ["name", "status", "growth_rate", "business_impact", "confidence"]
                for field in trend_fields:
                    assert field in trend, f"Trend should contain {field}"
            
            # Validate marketing opportunities
            opportunities = business_data["marketing_opportunities"]
            assert isinstance(opportunities, list), "Marketing opportunities should be a list"
            
            if opportunities:
                opp = opportunities[0]
                opp_fields = ["id", "trend", "product", "roi_score", "confidence", "projected_reach"]
                for field in opp_fields:
                    assert field in opp, f"Opportunity should contain {field}"
            
            logger.info("   ✅ Business Intelligence dashboard data: PASSED")
            logger.info(f"      📊 {len(trends)} trends analyzed")
            logger.info(f"      🎯 {len(opportunities)} marketing opportunities identified")
            logger.info(f"      💰 Total ROI potential: {metrics.get('total_roi_potential', 0)}")
            
            return True
            
        except Exception as e:
            logger.error(f"   ❌ Business Intelligence dashboard data: FAILED - {str(e)}")
            return False
    
    def test_creator_dashboard_data(self) -> bool:
        """Test creator dashboard data structure and quality"""
        logger.info("✨ Testing Creator dashboard data...")
        
        try:
            creator_file = os.path.join(self.processed_dir, "phase8_creator_dashboard_data.json")
            
            if not os.path.exists(creator_file):
                logger.warning("   ⚠️ Creator dashboard data file not found, generating...")
                dashboard = DashboardIntegration(self.data_dir)
                results = dashboard.run_full_dashboard_integration()
                assert results["status"] == "success", "Dashboard integration should succeed"
            
            # Load and validate creator dashboard data
            with open(creator_file, 'r') as f:
                creator_data = json.load(f)
            
            # Validate structure
            required_fields = [
                "dashboard_type", "generated_at", "trend_spotlight", 
                "trending_keywords", "content_suggestions", "optimal_timing", 
                "hashtag_recommendations", "audio_insights"
            ]
            
            for field in required_fields:
                assert field in creator_data, f"Creator data should contain {field}"
            
            # Validate trend spotlight
            spotlight = creator_data["trend_spotlight"]
            assert isinstance(spotlight, dict), "Trend spotlight should be a dictionary"
            
            if spotlight:
                spotlight_fields = ["name", "status", "growth_rate", "demographic"]
                for field in spotlight_fields:
                    assert field in spotlight, f"Spotlight should contain {field}"
            
            # Validate trending keywords
            keywords = creator_data["trending_keywords"]
            assert isinstance(keywords, list), "Trending keywords should be a list"
            
            if keywords:
                keyword = keywords[0]
                keyword_fields = ["keyword", "category", "growth_rate"]
                for field in keyword_fields:
                    assert field in keyword, f"Keyword should contain {field}"
            
            # Validate content suggestions
            suggestions = creator_data["content_suggestions"]
            assert isinstance(suggestions, list), "Content suggestions should be a list"
            
            if suggestions:
                suggestion = suggestions[0]
                suggestion_fields = ["title", "type", "difficulty", "estimated_views"]
                for field in suggestion_fields:
                    assert field in suggestion, f"Suggestion should contain {field}"
            
            # Validate optimal timing
            timing = creator_data["optimal_timing"]
            assert isinstance(timing, dict), "Optimal timing should be a dictionary"
            
            timing_fields = ["best_duration", "best_hashtag_count", "best_posting_time"]
            for field in timing_fields:
                assert field in timing, f"Timing should contain {field}"
            
            logger.info("   ✅ Creator dashboard data: PASSED")
            logger.info(f"      ⭐ Spotlight trend: {spotlight.get('name', 'N/A')}")
            logger.info(f"      🔥 {len(keywords)} trending keywords identified")
            logger.info(f"      💡 {len(suggestions)} AI content suggestions generated")
            logger.info(f"      ⏰ Optimal posting time: {timing.get('best_posting_time', 'N/A')}")
            
            return True
            
        except Exception as e:
            logger.error(f"   ❌ Creator dashboard data: FAILED - {str(e)}")
            return False
    
    def test_api_data_structure(self) -> bool:
        """Test combined API data structure"""
        logger.info("🔗 Testing API data structure...")
        
        try:
            api_file = os.path.join(self.processed_dir, "phase8_dashboard_api_data.json")
            
            if not os.path.exists(api_file):
                logger.warning("   ⚠️ API data file not found, generating...")
                dashboard = DashboardIntegration(self.data_dir)
                results = dashboard.run_full_dashboard_integration()
                assert results["status"] == "success", "Dashboard integration should succeed"
            
            # Load and validate API data
            with open(api_file, 'r') as f:
                api_data = json.load(f)
            
            # Validate top-level structure
            assert "business" in api_data, "API data should contain business dashboard data"
            assert "creator" in api_data, "API data should contain creator dashboard data"
            assert "metadata" in api_data, "API data should contain metadata"
            
            # Validate metadata
            metadata = api_data["metadata"]
            metadata_fields = ["generated_at", "data_sources", "version"]
            for field in metadata_fields:
                assert field in metadata, f"Metadata should contain {field}"
            
            # Validate data sources
            data_sources = metadata["data_sources"]
            assert isinstance(data_sources, list), "Data sources should be a list"
            
            # Calculate file size
            file_size = os.path.getsize(api_file)
            assert file_size > 1000, "API data file should be substantial (>1KB)"
            
            logger.info("   ✅ API data structure: PASSED")
            logger.info(f"      📁 File size: {file_size:,} bytes")
            logger.info(f"      📊 Data sources: {len(data_sources)}")
            logger.info(f"      🔄 Version: {metadata.get('version', 'N/A')}")
            
            return True
            
        except Exception as e:
            logger.error(f"   ❌ API data structure: FAILED - {str(e)}")
            return False
    
    def test_frontend_components(self) -> bool:
        """Test frontend component files"""
        logger.info("🎨 Testing frontend component files...")
        
        try:
            # Check dashboard component files
            components = [
                "frontend/src/pages/AnalystDashboard.tsx",
                "frontend/src/pages/CreatorHub.tsx",
                "frontend/src/components/analyst/TrendingDashboard.tsx",
                "frontend/src/components/analyst/TrendChatbot.tsx",
                "integrated_dashboard.html"
            ]
            
            for component in components:
                assert os.path.exists(component), f"Component file should exist: {component}"
                
                # Check file size
                file_size = os.path.getsize(component)
                assert file_size > 100, f"Component file should not be empty: {component}"
                
                logger.info(f"      ✅ {component} ({file_size:,} bytes)")
            
            # Validate HTML dashboard
            with open("dashboards.html", 'r') as f:
                html_content = f.read()
            
            # Check for essential HTML elements
            assert "L'Oréal Trend Analysis" in html_content, "HTML should contain title"
            assert "Business Intelligence" in html_content, "HTML should contain business dashboard"
            assert "Creator Dashboard" in html_content, "HTML should contain creator dashboard"
            assert "Inter" in html_content, "HTML should include Inter font"
            
            # Validate TypeScript components
            tsx_files = [f for f in components if f.endswith('.tsx')]
            for tsx_file in tsx_files:
                with open(tsx_file, 'r') as f:
                    tsx_content = f.read()
                
                assert "import React" in tsx_content, f"{tsx_file} should import React"
                assert "export default" in tsx_content, f"{tsx_file} should export component"
                assert "interface" in tsx_content, f"{tsx_file} should define interfaces"
            
            logger.info("   ✅ Frontend components: PASSED")
            logger.info(f"      📱 {len(components)} component files validated")
            
            return True
            
        except Exception as e:
            logger.error(f"   ❌ Frontend components: FAILED - {str(e)}")
            return False
    
    def test_data_quality(self) -> bool:
        """Test data quality and completeness"""
        logger.info("🔍 Testing data quality and completeness...")
        
        try:
            # Load all dashboard data files
            files_to_check = [
                "phase8_business_dashboard_data.json",
                "phase8_creator_dashboard_data.json", 
                "phase8_dashboard_api_data.json"
            ]
            
            total_records = 0
            
            for filename in files_to_check:
                filepath = os.path.join(self.processed_dir, filename)
                
                if os.path.exists(filepath):
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                    
                    # Count records in different sections
                    if "business" in data or "dashboard_type" in data:
                        if "trend_overview" in data:
                            total_records += len(data["trend_overview"])
                        if "marketing_opportunities" in data:
                            total_records += len(data["marketing_opportunities"])
                        if "content_suggestions" in data:
                            total_records += len(data["content_suggestions"])
                        if "trending_keywords" in data:
                            total_records += len(data["trending_keywords"])
                    
                    # Validate JSON structure
                    assert isinstance(data, dict), f"Data in {filename} should be a dictionary"
                    
                    # Check for required timestamp
                    if "generated_at" in data:
                        generated_at = data["generated_at"]
                        # Should be a valid ISO timestamp
                        datetime.fromisoformat(generated_at.replace('Z', '+00:00'))
                    
                    logger.info(f"      ✅ {filename} validated")
            
            assert total_records > 10, "Should have substantial data records across all dashboards"
            
            logger.info("   ✅ Data quality: PASSED")
            logger.info(f"      📊 Total data records: {total_records}")
            
            return True
            
        except Exception as e:
            logger.error(f"   ❌ Data quality: FAILED - {str(e)}")
            return False
    
    def test_performance(self) -> bool:
        """Test dashboard generation performance"""
        logger.info("⚡ Testing dashboard generation performance...")
        
        try:
            import time
            
            # Time the dashboard integration process
            start_time = time.time()
            
            dashboard = DashboardIntegration(self.data_dir)
            results = dashboard.run_full_dashboard_integration()
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            assert results["status"] == "success", "Dashboard integration should succeed"
            assert execution_time < 30, "Dashboard generation should complete within 30 seconds"
            
            # Check file sizes for reasonable data volume
            business_file = results.get("business_dashboard")
            creator_file = results.get("creator_dashboard")
            api_file = results.get("api_data")
            
            total_size = 0
            if business_file and os.path.exists(business_file):
                total_size += os.path.getsize(business_file)
            if creator_file and os.path.exists(creator_file):
                total_size += os.path.getsize(creator_file)
            if api_file and os.path.exists(api_file):
                total_size += os.path.getsize(api_file)
            
            assert total_size > 5000, "Generated data should be substantial (>5KB total)"
            assert total_size < 10000000, "Generated data should be reasonable (<10MB total)"
            
            logger.info("   ✅ Performance: PASSED")
            logger.info(f"      ⏱️ Execution time: {execution_time:.2f} seconds")
            logger.info(f"      📁 Total data size: {total_size:,} bytes")
            
            return True
            
        except Exception as e:
            logger.error(f"   ❌ Performance: FAILED - {str(e)}")
            return False
    
    def run_all_tests(self) -> Dict[str, bool]:
        """Run all Phase 8 tests"""
        logger.info("🚀 Starting comprehensive Phase 8 testing...")
        
        # Run all tests
        self.test_results["dashboard_integration"] = self.test_dashboard_integration()
        self.test_results["business_dashboard_data"] = self.test_business_dashboard_data()
        self.test_results["creator_dashboard_data"] = self.test_creator_dashboard_data()
        self.test_results["api_data_structure"] = self.test_api_data_structure()
        self.test_results["frontend_components"] = self.test_frontend_components()
        self.test_results["data_quality"] = self.test_data_quality()
        self.test_results["performance"] = self.test_performance()
        
        return self.test_results
    
    def generate_test_report(self) -> str:
        """Generate comprehensive test report"""
        passed_tests = sum(1 for result in self.test_results.values() if result)
        total_tests = len(self.test_results)
        
        report = f"""
{'='*80}
🧪 PHASE 8: DASHBOARD DEVELOPMENT - TEST REPORT
{'='*80}

📊 Test Results: {passed_tests}/{total_tests} PASSED

Dashboard Integration Tests:
{'✅ PASSED' if self.test_results['dashboard_integration'] else '❌ FAILED'} - Dashboard Integration Functionality
{'✅ PASSED' if self.test_results['business_dashboard_data'] else '❌ FAILED'} - Business Intelligence Dashboard Data
{'✅ PASSED' if self.test_results['creator_dashboard_data'] else '❌ FAILED'} - Creator Dashboard Data
{'✅ PASSED' if self.test_results['api_data_structure'] else '❌ FAILED'} - API Data Structure
{'✅ PASSED' if self.test_results['frontend_components'] else '❌ FAILED'} - Frontend Components
{'✅ PASSED' if self.test_results['data_quality'] else '❌ FAILED'} - Data Quality & Completeness
{'✅ PASSED' if self.test_results['performance'] else '❌ FAILED'} - Performance & Efficiency

🎯 Phase 8 Deliverables Status:
📊 Business Intelligence Dashboard: {'READY' if self.test_results['business_dashboard_data'] else 'NEEDS ATTENTION'}
✨ Creator Dashboard: {'READY' if self.test_results['creator_dashboard_data'] else 'NEEDS ATTENTION'}
🔗 API Integration: {'READY' if self.test_results['api_data_structure'] else 'NEEDS ATTENTION'}
🎨 Frontend Components: {'READY' if self.test_results['frontend_components'] else 'NEEDS ATTENTION'}

Overall Phase 8 Status: {'✅ COMPLETE' if passed_tests == total_tests else f'⚠️ {total_tests - passed_tests} ISSUES FOUND'}

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*80}
"""
        return report


def main():
    """Main test execution"""
    print("🧪 Starting Phase 8: Dashboard Development Testing...")
    
    # Initialize tester
    tester = Phase8Tester()
    
    # Run all tests
    results = tester.run_all_tests()
    
    # Generate and display report
    report = tester.generate_test_report()
    print(report)
    
    # Save report
    with open("phase8_test_report.txt", "w") as f:
        f.write(report)
    
    # Return appropriate exit code
    if all(results.values()):
        print("🎉 All Phase 8 tests PASSED! Dashboard development is complete.")
        return 0
    else:
        failed_tests = [test for test, result in results.items() if not result]
        print(f"⚠️ {len(failed_tests)} test(s) FAILED: {', '.join(failed_tests)}")
        return 1


if __name__ == "__main__":
    exit(main())
