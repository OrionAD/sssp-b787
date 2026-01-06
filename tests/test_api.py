"""
Unit tests for API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import asyncpg

from backend.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def mock_db_connection():
    """Mock database connection."""
    with patch('asyncpg.connect') as mock_connect:
        mock_conn = AsyncMock()
        mock_connect.return_value = mock_conn
        yield mock_conn


class TestHealthEndpoints:
    """Tests for health check endpoints."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "SSSP API v1.0.0"
        assert data["health"] == "ok"
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestIngestionEndpoints:
    """Tests for ingestion endpoints."""
    
    @patch.dict('os.environ', {'DATABASE_URL': 'postgresql://test'})
    @patch('backend.api.ingestion.run_asset_ingestion')
    def test_start_asset_ingestion(self, mock_ingestion, client):
        """Test asset ingestion endpoint."""
        mock_ingestion.return_value = {
            'synoptics': 10,
            'photos': 20,
            'components': 50,
            'systems': 3
        }
        
        response = client.post(
            "/ingestion/assets/start",
            json={
                "ata_chapter_filter": "21",
                "limit_svgs": 10,
                "limit_photos": 20
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["synoptics"] == 10
        assert data["photos"] == 20
    
    @patch.dict('os.environ', {'DATABASE_URL': 'postgresql://test'})
    def test_start_asset_ingestion_no_db_url(self, client):
        """Test asset ingestion without DATABASE_URL."""
        with patch.dict('os.environ', {}, clear=True):
            response = client.post(
                "/ingestion/assets/start",
                json={"ata_chapter_filter": "21"}
            )
            assert response.status_code == 500
    
    @patch.dict('os.environ', {'DATABASE_URL': 'postgresql://test'})
    @patch('backend.api.ingestion.run_content_ingestion')
    @patch('asyncpg.connect')
    def test_start_content_ingestion(self, mock_connect, mock_ingestion, client, mock_db_connection):
        """Test content ingestion endpoint."""
        mock_ingestion.return_value = {'content_blocks': 50}
        mock_connect.return_value = mock_db_connection
        
        # Mock database queries for additional counts
        mock_db_connection.fetchval = AsyncMock(side_effect=[10, 20, 30, 3])
        
        response = client.post(
            "/ingestion/content/start",
            json={
                "ata_chapter_filter": "21",
                "limit": 50
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["content_blocks"] == 50
    
    @patch.dict('os.environ', {'DATABASE_URL': 'postgresql://test'})
    @patch('asyncpg.connect')
    def test_get_ingestion_status(self, mock_connect, client, mock_db_connection):
        """Test ingestion status endpoint."""
        mock_connect.return_value = mock_db_connection
        
        # Mock database queries
        mock_db_connection.fetchval = AsyncMock(side_effect=[10, 20, 50, 30, 3])
        
        response = client.get("/ingestion/status")
        
        assert response.status_code == 200
        data = response.json()
        assert "counts" in data
        assert data["counts"]["synoptics"] == 10
        assert data["counts"]["photos"] == 20
        assert data["counts"]["content_blocks"] == 50


class TestSynopticsEndpoints:
    """Tests for synoptics endpoints."""
    
    @patch.dict('os.environ', {'DATABASE_URL': 'postgresql://test'})
    @patch('asyncpg.connect')
    def test_list_synoptics(self, mock_connect, client, mock_db_connection):
        """Test list synoptics endpoint."""
        mock_connect.return_value = mock_db_connection
        
        # Mock database queries
        mock_rows = [
            {
                'id': 'uuid-1',
                'synoptic_id': '00190',
                'title': 'Test Synoptic',
                'sheet_number': '1',
                'dm_code': 'A-81205',
                'svg_storage_key': 'synoptics/test.svg',
                'version': '1',
                'system_id': 'system-uuid',
                'system_name': 'Test System',
                'ata_chapter_id': '21',
                'system_system_id': '21-61'
            }
        ]
        
        mock_db_connection.fetch = AsyncMock(return_value=mock_rows)
        mock_db_connection.fetchval = AsyncMock(return_value=1)
        
        response = client.get("/synoptics/list?ata_chapter=21&limit=10")
        
        assert response.status_code == 200
        data = response.json()
        assert "synoptics" in data
        assert "total" in data
        assert data["total"] == 1
    
    @patch.dict('os.environ', {'DATABASE_URL': 'postgresql://test'})
    @patch('asyncpg.connect')
    def test_get_synoptic_not_found(self, mock_connect, client, mock_db_connection):
        """Test get synoptic when not found."""
        mock_connect.return_value = mock_db_connection
        mock_db_connection.fetchrow = AsyncMock(return_value=None)
        
        response = client.get("/synoptics/non-existent-id")
        
        assert response.status_code == 404
    
    @patch.dict('os.environ', {'DATABASE_URL': 'postgresql://test'})
    @patch('asyncpg.connect')
    @patch('databutton.storage.text.get')
    def test_get_synoptic_with_svg(self, mock_storage_get, mock_connect, client, mock_db_connection):
        """Test get synoptic with SVG content."""
        mock_connect.return_value = mock_db_connection
        mock_storage_get.return_value = "<svg>Test SVG</svg>"
        
        # Mock database query
        mock_row = {
            'id': 'uuid-1',
            'synoptic_id': '00190',
            'title': 'Test Synoptic',
            'description': None,
            'svg_storage_key': 'synoptics/test.svg',
            'sheet_number': '1',
            'dm_code': 'A-81205',
            'version': '1',
            'svg_size_bytes': 1000,
            'version_history': [],
            'system_id': 'system-uuid',
            'system_name': 'Test System',
            'ata_chapter_id': '21',
            'system_system_id': '21-61'
        }
        
        mock_db_connection.fetchrow = AsyncMock(return_value=mock_row)
        
        response = client.get("/synoptics/uuid-1")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == "uuid-1"
        assert data["title"] == "Test Synoptic"
        assert "svg_content" in data
