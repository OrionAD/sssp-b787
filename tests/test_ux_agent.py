"""
Pytest tests for UX Test Agent.

These tests validate the UX test agent functionality and can be run
as part of the test suite.
"""

import pytest
import httpx
from unittest.mock import patch, MagicMock
from scripts.ux_test_agent import UXTestAgent


class TestUXTestAgent:
    """Tests for UXTestAgent class."""
    
    @pytest.fixture
    def agent(self):
        """Create a UXTestAgent instance."""
        return UXTestAgent(base_url="http://localhost:8000", verbose=False)
    
    def test_agent_initialization(self, agent):
        """Test agent initialization."""
        assert agent.base_url == "http://localhost:8000"
        assert agent.verbose is False
        assert len(agent.results['test_results']) == 0
        assert agent.results['summary']['total_tests'] == 0
    
    def test_record_test(self, agent):
        """Test recording test results."""
        agent.record_test("Test 1", True, 100.5, {'key': 'value'})
        
        assert agent.results['summary']['total_tests'] == 1
        assert agent.results['summary']['passed'] == 1
        assert len(agent.results['test_results']) == 1
        
        result = agent.results['test_results'][0]
        assert result['test_name'] == "Test 1"
        assert result['passed'] is True
        assert result['duration_ms'] == 100.5
        assert result['details']['key'] == 'value'
    
    def test_record_test_with_warning(self, agent):
        """Test recording test with warning."""
        agent.record_test("Test 2", True, 200.0, warning=True)
        
        assert agent.results['summary']['warnings'] == 1
        assert agent.results['test_results'][0]['warning'] is True
    
    @patch('httpx.Client.get')
    def test_health_check_success(self, mock_get, agent):
        """Test health check with successful response."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "healthy"}
        mock_get.return_value = mock_response
        
        result = agent.test_health_check()
        
        assert result is True
        assert agent.results['summary']['passed'] == 1
        assert agent.results['summary']['total_tests'] == 1
    
    @patch('httpx.Client.get')
    def test_health_check_failure(self, mock_get, agent):
        """Test health check with failed response."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_get.return_value = mock_response
        
        result = agent.test_health_check()
        
        assert result is False
        assert agent.results['summary']['failed'] == 1
    
    @patch('httpx.Client.get')
    def test_health_check_exception(self, mock_get, agent):
        """Test health check with exception."""
        mock_get.side_effect = httpx.RequestError("Connection failed")
        
        result = agent.test_health_check()
        
        assert result is False
        assert agent.results['summary']['failed'] == 1
    
    @patch('httpx.Client.get')
    def test_list_synoptics_success(self, mock_get, agent):
        """Test listing synoptics with successful response."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'synoptics': [
                {
                    'id': 'test-id',
                    'title': 'Test Synoptic',
                    'dm_code': 'A-12345',
                    'system': {
                        'id': 'sys-id',
                        'name': 'Test System',
                        'ata_chapter_id': '21'
                    }
                }
            ],
            'total': 1
        }
        mock_get.return_value = mock_response
        
        result = agent.test_list_synoptics()
        
        assert result is True
        test_result = agent.results['test_results'][0]
        assert test_result['test_name'] == "List Synoptics"
        assert test_result['details']['synoptic_count'] == 1
    
    @patch('httpx.Client.get')
    def test_list_synoptics_performance_warning(self, mock_get, agent):
        """Test list synoptics with slow response (warning)."""
        import time
        
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'synoptics': [],
            'total': 0
        }
        
        # Simulate slow response
        def slow_get(*args, **kwargs):
            time.sleep(0.6)  # 600ms
            return mock_response
        
        mock_get.side_effect = slow_get
        
        result = agent.test_list_synoptics()
        
        assert result is True
        test_result = agent.results['test_results'][0]
        assert test_result['warning'] is True
        assert 'performance_warning' in test_result['details']
    
    @patch('httpx.Client.get')
    def test_filter_by_ata_chapter(self, mock_get, agent):
        """Test filtering by ATA chapter."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'synoptics': [
                {
                    'id': 'test-id',
                    'system': {
                        'ata_chapter_id': '21'
                    }
                }
            ],
            'total': 1
        }
        mock_get.return_value = mock_response
        
        result = agent.test_filter_by_ata_chapter("21")
        
        assert result is True
        test_result = agent.results['test_results'][0]
        assert test_result['details']['all_match_ata'] is True
    
    @patch('httpx.Client.get')
    def test_get_synoptic_detail(self, mock_get, agent):
        """Test getting synoptic detail."""
        # Mock list response
        list_response = MagicMock()
        list_response.status_code = 200
        list_response.json.return_value = {
            'synoptics': [
                {
                    'id': 'synoptic-id',
                    'title': 'Test'
                }
            ]
        }
        
        # Mock detail response
        detail_response = MagicMock()
        detail_response.status_code = 200
        detail_response.json.return_value = {
            'id': 'synoptic-id',
            'title': 'Test Synoptic',
            'dm_code': 'A-12345',
            'svg_content': '<svg>Test</svg>',
            'system': {
                'id': 'sys-id',
                'name': 'Test System'
            }
        }
        
        mock_get.side_effect = [list_response, detail_response]
        
        result = agent.test_get_synoptic_detail()
        
        assert result is True
        test_result = agent.results['test_results'][0]
        assert test_result['details']['has_svg_content'] is True
    
    @patch('httpx.Client.get')
    def test_invalid_synoptic_id(self, mock_get, agent):
        """Test error handling for invalid synoptic ID."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.json.return_value = {"detail": "Synoptic not found"}
        mock_get.return_value = mock_response
        
        result = agent.test_invalid_synoptic_id()
        
        assert result is True  # Should pass because 404 is expected
        test_result = agent.results['test_results'][0]
        assert test_result['details']['status_code'] == 404
    
    def test_calculate_performance_stats(self, agent):
        """Test performance statistics calculation."""
        agent.record_test("Test 1", True, 100.0)
        agent.record_test("Test 2", True, 200.0)
        agent.record_test("Test 3", True, 150.0)
        
        agent.calculate_performance_stats()
        
        perf = agent.results['summary']['performance']
        assert perf['avg_ms'] == 150.0
        assert perf['min_ms'] == 100.0
        assert perf['max_ms'] == 200.0
        assert perf['total_ms'] == 450.0
    
    def test_save_report(self, agent, tmp_path):
        """Test saving test report."""
        import json
        from pathlib import Path
        
        agent.record_test("Test 1", True, 100.0)
        
        # Save to temporary file
        output_file = tmp_path / "test_report.json"
        agent.save_report(str(output_file))
        
        assert output_file.exists()
        
        # Verify content
        with open(output_file) as f:
            data = json.load(f)
        
        assert 'test_results' in data
        assert 'summary' in data
        assert len(data['test_results']) == 1
