"""
User Experience Test Agent for SSSP.

This agent simulates real user interactions with the SSSP API to validate
user experience, performance, and data quality.

Usage:
    python scripts/ux_test_agent.py [--base-url BASE_URL] [--verbose]
"""

import os
import sys
import time
import json
import argparse
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import httpx
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

load_dotenv()


class UXTestAgent:
    """
    User Experience Test Agent that simulates user interactions.
    
    Tests various user journeys:
    - Browsing synoptics
    - Filtering by ATA chapter
    - Viewing synoptic details
    - Performance validation
    - Error handling
    """
    
    def __init__(self, base_url: str = "http://localhost:8000", verbose: bool = False):
        """
        Initialize the UX test agent.
        
        Args:
            base_url: Base URL of the API
            verbose: Enable verbose logging
        """
        self.base_url = base_url.rstrip('/')
        self.verbose = verbose
        self.client = httpx.Client(timeout=30.0)
        self.results: Dict[str, Any] = {
            'timestamp': datetime.now().isoformat(),
            'base_url': base_url,
            'test_results': [],
            'summary': {
                'total_tests': 0,
                'passed': 0,
                'failed': 0,
                'warnings': 0,
                'performance': {}
            }
        }
    
    def log(self, message: str, level: str = "INFO"):
        """Log a message."""
        if self.verbose or level in ["ERROR", "WARNING"]:
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] [{level}] {message}")
    
    def record_test(
        self,
        test_name: str,
        passed: bool,
        duration_ms: float,
        details: Optional[Dict[str, Any]] = None,
        warning: bool = False
    ):
        """
        Record a test result.
        
        Args:
            test_name: Name of the test
            passed: Whether the test passed
            duration_ms: Test duration in milliseconds
            details: Additional test details
            warning: Whether this is a warning (test passed but with issues)
        """
        result = {
            'test_name': test_name,
            'passed': passed,
            'warning': warning,
            'duration_ms': round(duration_ms, 2),
            'details': details or {}
        }
        self.results['test_results'].append(result)
        self.results['summary']['total_tests'] += 1
        
        if warning:
            self.results['summary']['warnings'] += 1
            self.log(f"⚠️  {test_name} (warning)", "WARNING")
        elif passed:
            self.results['summary']['passed'] += 1
            self.log(f"✅ {test_name} ({duration_ms:.2f}ms)", "INFO")
        else:
            self.results['summary']['failed'] += 1
            self.log(f"❌ {test_name} ({duration_ms:.2f}ms)", "ERROR")
    
    def test_health_check(self) -> bool:
        """Test health check endpoint."""
        start_time = time.time()
        try:
            response = self.client.get(f"{self.base_url}/health")
            duration = (time.time() - start_time) * 1000
            
            passed = response.status_code == 200
            details = {
                'status_code': response.status_code,
                'response': response.json() if passed else response.text
            }
            
            self.record_test("Health Check", passed, duration, details)
            return passed
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.record_test("Health Check", False, duration, {'error': str(e)})
            return False
    
    def test_root_endpoint(self) -> bool:
        """Test root endpoint."""
        start_time = time.time()
        try:
            response = self.client.get(f"{self.base_url}/")
            duration = (time.time() - start_time) * 1000
            
            passed = response.status_code == 200
            data = response.json() if passed else {}
            
            details = {
                'status_code': response.status_code,
                'has_endpoints': 'endpoints' in data,
                'response_keys': list(data.keys()) if isinstance(data, dict) else []
            }
            
            self.record_test("Root Endpoint", passed, duration, details)
            return passed
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.record_test("Root Endpoint", False, duration, {'error': str(e)})
            return False
    
    def test_list_synoptics(self, limit: int = 10) -> bool:
        """Test listing synoptics (user browsing scenario)."""
        start_time = time.time()
        try:
            response = self.client.get(
                f"{self.base_url}/synoptics/list",
                params={'limit': limit, 'offset': 0}
            )
            duration = (time.time() - start_time) * 1000
            
            passed = response.status_code == 200
            data = response.json() if passed else {}
            
            details = {
                'status_code': response.status_code,
                'has_synoptics': 'synoptics' in data,
                'has_total': 'total' in data,
                'synoptic_count': len(data.get('synoptics', [])),
                'total_count': data.get('total', 0)
            }
            
            # Performance check
            warning = duration > 500  # Warn if > 500ms
            if warning:
                details['performance_warning'] = f"Response time {duration:.2f}ms exceeds 500ms threshold"
            
            # Data quality checks
            if passed and data.get('synoptics'):
                synoptic = data['synoptics'][0]
                details['has_required_fields'] = all(
                    key in synoptic for key in ['id', 'title', 'dm_code', 'system']
                )
                details['has_system_info'] = 'system' in synoptic and 'name' in synoptic['system']
            
            self.record_test("List Synoptics", passed, duration, details, warning)
            return passed
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.record_test("List Synoptics", False, duration, {'error': str(e)})
            return False
    
    def test_filter_by_ata_chapter(self, ata_chapter: str = "21") -> bool:
        """Test filtering synoptics by ATA chapter."""
        start_time = time.time()
        try:
            response = self.client.get(
                f"{self.base_url}/synoptics/list",
                params={'ata_chapter': ata_chapter, 'limit': 10}
            )
            duration = (time.time() - start_time) * 1000
            
            passed = response.status_code == 200
            data = response.json() if passed else {}
            
            synoptics = data.get('synoptics', [])
            all_match_ata = all(
                s.get('system', {}).get('ata_chapter_id') == ata_chapter
                for s in synoptics
            ) if synoptics else False
            
            details = {
                'status_code': response.status_code,
                'ata_chapter': ata_chapter,
                'synoptic_count': len(synoptics),
                'all_match_ata': all_match_ata,
                'total_count': data.get('total', 0)
            }
            
            warning = not all_match_ata and synoptics
            if warning:
                details['filter_warning'] = "Some synoptics don't match the ATA chapter filter"
            
            self.record_test(f"Filter by ATA Chapter ({ata_chapter})", passed, duration, details, warning)
            return passed
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.record_test(f"Filter by ATA Chapter ({ata_chapter})", False, duration, {'error': str(e)})
            return False
    
    def test_pagination(self) -> bool:
        """Test pagination functionality."""
        start_time = time.time()
        try:
            # Get first page
            response1 = self.client.get(
                f"{self.base_url}/synoptics/list",
                params={'limit': 5, 'offset': 0}
            )
            
            # Get second page
            response2 = self.client.get(
                f"{self.base_url}/synoptics/list",
                params={'limit': 5, 'offset': 5}
            )
            
            duration = (time.time() - start_time) * 1000
            
            passed = response1.status_code == 200 and response2.status_code == 200
            data1 = response1.json() if response1.status_code == 200 else {}
            data2 = response2.json() if response2.status_code == 200 else {}
            
            synoptics1 = data1.get('synoptics', [])
            synoptics2 = data2.get('synoptics', [])
            
            # Check that pages are different
            ids1 = {s.get('id') for s in synoptics1}
            ids2 = {s.get('id') for s in synoptics2}
            no_overlap = len(ids1.intersection(ids2)) == 0
            
            details = {
                'page1_count': len(synoptics1),
                'page2_count': len(synoptics2),
                'no_overlap': no_overlap,
                'total': data1.get('total', 0)
            }
            
            warning = not no_overlap and (synoptics1 and synoptics2)
            if warning:
                details['pagination_warning'] = "Pages have overlapping results"
            
            self.record_test("Pagination", passed, duration, details, warning)
            return passed
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.record_test("Pagination", False, duration, {'error': str(e)})
            return False
    
    def test_get_synoptic_detail(self) -> bool:
        """Test getting a synoptic detail (user viewing scenario)."""
        start_time = time.time()
        try:
            # First, get a synoptic ID from the list
            list_response = self.client.get(
                f"{self.base_url}/synoptics/list",
                params={'limit': 1}
            )
            
            if list_response.status_code != 200:
                raise Exception("Failed to get synoptic list")
            
            list_data = list_response.json()
            synoptics = list_data.get('synoptics', [])
            
            if not synoptics:
                self.record_test(
                    "Get Synoptic Detail",
                    False,
                    (time.time() - start_time) * 1000,
                    {'error': 'No synoptics available to test'}
                )
                return False
            
            synoptic_id = synoptics[0].get('id')
            
            # Now get the detail
            detail_start = time.time()
            response = self.client.get(f"{self.base_url}/synoptics/{synoptic_id}")
            duration = (time.time() - start_time) * 1000
            detail_duration = (time.time() - detail_start) * 1000
            
            passed = response.status_code == 200
            data = response.json() if passed else {}
            
            details = {
                'status_code': response.status_code,
                'synoptic_id': synoptic_id,
                'has_svg_content': 'svg_content' in data,
                'has_system': 'system' in data,
                'svg_content_length': len(data.get('svg_content', '')),
                'detail_duration_ms': round(detail_duration, 2)
            }
            
            # Performance check
            warning = detail_duration > 1000  # Warn if > 1s
            if warning:
                details['performance_warning'] = f"Detail load time {detail_duration:.2f}ms exceeds 1s threshold"
            
            # Data quality checks
            if passed:
                details['has_required_fields'] = all(
                    key in data for key in ['id', 'title', 'dm_code', 'svg_content', 'system']
                )
                details['svg_valid'] = data.get('svg_content', '').strip().startswith('<svg') or \
                                       data.get('svg_content', '').strip().startswith('<!--')
            
            self.record_test("Get Synoptic Detail", passed, duration, details, warning)
            return passed
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.record_test("Get Synoptic Detail", False, duration, {'error': str(e)})
            return False
    
    def test_invalid_synoptic_id(self) -> bool:
        """Test error handling for invalid synoptic ID."""
        start_time = time.time()
        try:
            response = self.client.get(f"{self.base_url}/synoptics/invalid-id-12345")
            duration = (time.time() - start_time) * 1000
            
            # Should return 404
            passed = response.status_code == 404
            details = {
                'status_code': response.status_code,
                'expected': 404,
                'response': response.json() if response.status_code == 404 else response.text[:200]
            }
            
            self.record_test("Invalid Synoptic ID (Error Handling)", passed, duration, details)
            return passed
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.record_test("Invalid Synoptic ID (Error Handling)", False, duration, {'error': str(e)})
            return False
    
    def test_ingestion_status(self) -> bool:
        """Test ingestion status endpoint."""
        start_time = time.time()
        try:
            response = self.client.get(f"{self.base_url}/ingestion/status")
            duration = (time.time() - start_time) * 1000
            
            passed = response.status_code == 200
            data = response.json() if passed else {}
            
            counts = data.get('counts', {}) if passed else {}
            details = {
                'status_code': response.status_code,
                'has_counts': 'counts' in data,
                'synoptics': counts.get('synoptics', 0),
                'photos': counts.get('photos', 0),
                'content_blocks': counts.get('content_blocks', 0),
                'components': counts.get('components', 0),
                'systems': counts.get('systems', 0)
            }
            
            self.record_test("Ingestion Status", passed, duration, details)
            return passed
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.record_test("Ingestion Status", False, duration, {'error': str(e)})
            return False
    
    def test_user_journey_browse_and_view(self) -> bool:
        """Test complete user journey: browse synoptics, filter, view detail."""
        start_time = time.time()
        journey_steps = []
        
        try:
            # Step 1: Browse synoptics
            step1_start = time.time()
            response1 = self.client.get(
                f"{self.base_url}/synoptics/list",
                params={'limit': 10}
            )
            step1_duration = (time.time() - step1_start) * 1000
            journey_steps.append({
                'step': 'Browse synoptics',
                'duration_ms': round(step1_duration, 2),
                'status_code': response1.status_code
            })
            
            if response1.status_code != 200:
                raise Exception("Failed to browse synoptics")
            
            data1 = response1.json()
            synoptics = data1.get('synoptics', [])
            
            if not synoptics:
                raise Exception("No synoptics available")
            
            # Step 2: Filter by ATA chapter
            ata_chapter = synoptics[0].get('system', {}).get('ata_chapter_id', '21')
            step2_start = time.time()
            response2 = self.client.get(
                f"{self.base_url}/synoptics/list",
                params={'ata_chapter': ata_chapter, 'limit': 5}
            )
            step2_duration = (time.time() - step2_start) * 1000
            journey_steps.append({
                'step': f'Filter by ATA {ata_chapter}',
                'duration_ms': round(step2_duration, 2),
                'status_code': response2.status_code
            })
            
            if response2.status_code != 200:
                raise Exception("Failed to filter synoptics")
            
            data2 = response2.json()
            filtered_synoptics = data2.get('synoptics', [])
            
            if not filtered_synoptics:
                raise Exception("No synoptics after filtering")
            
            # Step 3: View synoptic detail
            synoptic_id = filtered_synoptics[0].get('id')
            step3_start = time.time()
            response3 = self.client.get(f"{self.base_url}/synoptics/{synoptic_id}")
            step3_duration = (time.time() - step3_start) * 1000
            journey_steps.append({
                'step': 'View synoptic detail',
                'duration_ms': round(step3_duration, 2),
                'status_code': response3.status_code
            })
            
            if response3.status_code != 200:
                raise Exception("Failed to view synoptic detail")
            
            data3 = response3.json()
            duration = (time.time() - start_time) * 1000
            
            details = {
                'total_duration_ms': round(duration, 2),
                'journey_steps': journey_steps,
                'synoptic_viewed': synoptic_id,
                'has_svg_content': 'svg_content' in data3,
                'svg_content_length': len(data3.get('svg_content', ''))
            }
            
            # Performance check - total journey should be < 2s
            warning = duration > 2000
            if warning:
                details['performance_warning'] = f"Total journey time {duration:.2f}ms exceeds 2s threshold"
            
            self.record_test("User Journey: Browse and View", True, duration, details, warning)
            return True
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            self.record_test("User Journey: Browse and View", False, duration, {
                'error': str(e),
                'journey_steps': journey_steps
            })
            return False
    
    def calculate_performance_stats(self):
        """Calculate performance statistics."""
        durations = [r['duration_ms'] for r in self.results['test_results']]
        if durations:
            self.results['summary']['performance'] = {
                'avg_ms': round(sum(durations) / len(durations), 2),
                'min_ms': round(min(durations), 2),
                'max_ms': round(max(durations), 2),
                'total_ms': round(sum(durations), 2)
            }
    
    def run_all_tests(self):
        """Run all UX tests."""
        self.log("Starting UX Test Agent", "INFO")
        self.log(f"Testing API at: {self.base_url}", "INFO")
        
        # Basic connectivity tests
        self.test_health_check()
        self.test_root_endpoint()
        
        # Core functionality tests
        self.test_list_synoptics()
        self.test_filter_by_ata_chapter("21")
        self.test_filter_by_ata_chapter("27")
        self.test_pagination()
        self.test_get_synoptic_detail()
        self.test_invalid_synoptic_id()
        
        # Admin/status tests
        self.test_ingestion_status()
        
        # User journey tests
        self.test_user_journey_browse_and_view()
        
        # Calculate performance stats
        self.calculate_performance_stats()
        
        self.log("UX Test Agent completed", "INFO")
    
    def print_summary(self):
        """Print test summary."""
        summary = self.results['summary']
        print("\n" + "="*60)
        print("UX TEST AGENT SUMMARY")
        print("="*60)
        print(f"Total Tests: {summary['total_tests']}")
        print(f"✅ Passed: {summary['passed']}")
        print(f"❌ Failed: {summary['failed']}")
        print(f"⚠️  Warnings: {summary['warnings']}")
        
        if summary['performance']:
            perf = summary['performance']
            print(f"\nPerformance:")
            print(f"  Average: {perf['avg_ms']}ms")
            print(f"  Min: {perf['min_ms']}ms")
            print(f"  Max: {perf['max_ms']}ms")
            print(f"  Total: {perf['total_ms']}ms")
        
        print("="*60)
        
        # Show failed tests
        failed_tests = [r for r in self.results['test_results'] if not r['passed']]
        if failed_tests:
            print("\nFailed Tests:")
            for test in failed_tests:
                print(f"  ❌ {test['test_name']}: {test.get('details', {}).get('error', 'Unknown error')}")
        
        # Show warnings
        warning_tests = [r for r in self.results['test_results'] if r.get('warning')]
        if warning_tests:
            print("\nWarnings:")
            for test in warning_tests:
                print(f"  ⚠️  {test['test_name']}: {test.get('details', {}).get('performance_warning', 'Performance issue')}")
    
    def save_report(self, output_file: Optional[str] = None):
        """Save test report to JSON file."""
        if output_file is None:
            output_file = f"ux_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        output_path = Path(__file__).parent.parent / output_file
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2, default=str)
        
        self.log(f"Report saved to: {output_path}", "INFO")
        return output_path


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="SSSP User Experience Test Agent")
    parser.add_argument(
        '--base-url',
        default=os.getenv('API_BASE_URL', 'http://localhost:8000'),
        help='Base URL of the API (default: http://localhost:8000)'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )
    parser.add_argument(
        '--output',
        help='Output file for JSON report (default: auto-generated)'
    )
    
    args = parser.parse_args()
    
    agent = UXTestAgent(base_url=args.base_url, verbose=args.verbose)
    agent.run_all_tests()
    agent.print_summary()
    agent.save_report(args.output)
    
    # Exit with error code if tests failed
    if agent.results['summary']['failed'] > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
