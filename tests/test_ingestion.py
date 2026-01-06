"""
Unit tests for ingestion modules.
"""

import pytest
import json
from pathlib import Path
from unittest.mock import Mock, patch, AsyncMock
import asyncpg

from backend.libs.asset_ingestion import (
    parse_svg_filename,
    extract_svg_metadata,
    get_or_create_system,
    ingest_svgs,
    ingest_photos
)
from backend.libs.content_ingestion import (
    get_or_create_system_for_content,
    ingest_content_blocks
)


class TestSVGFilenameParsing:
    """Tests for SVG filename parsing."""
    
    def test_parse_valid_svg_filename(self):
        """Test parsing a valid SVG filename."""
        filename = "icn-b787-a-004056-a-81205-00190-a-07-1.svg"
        result = parse_svg_filename(filename)
        
        assert result is not None
        assert result['doc_code'] == '004056'
        assert result['dmc_code'] == 'A-81205'
        assert result['sequence'] == '00190'
        assert result['ata_chapter'] == '07'
        assert result['synoptic_id'] == '00190'
    
    def test_parse_invalid_filename(self):
        """Test parsing an invalid filename."""
        filename = "invalid-filename.svg"
        result = parse_svg_filename(filename)
        assert result is None
    
    def test_parse_uppercase_extension(self):
        """Test parsing filename with uppercase extension."""
        filename = "icn-b787-a-004056-a-81205-00190-a-07-1.SVG"
        result = parse_svg_filename(filename)
        assert result is not None
        assert result['ata_chapter'] == '07'


class TestSVGMetadataExtraction:
    """Tests for SVG metadata extraction."""
    
    def test_extract_metadata_from_svg(self, tmp_path):
        """Test extracting metadata from SVG file."""
        svg_content = """<?xml version="1.0"?>
<svg xmlns="http://www.w3.org/2000/svg">
<metadata>
<catalog xmlns="http://www.boeing.com/2012/svgCatalog">
<synptRef apsType="LRU" refId="LRU_1_21-61-01" title="TEST COMPONENT"/>
</catalog>
</metadata>
</svg>"""
        
        svg_file = tmp_path / "test.svg"
        svg_file.write_text(svg_content)
        
        metadata = extract_svg_metadata(svg_file)
        
        assert metadata['title'] == 'TEST COMPONENT'
        assert len(metadata['components']) == 1
        assert metadata['components'][0]['id'] == 'LRU_1_21-61-01'
        assert metadata['components'][0]['type'] == 'LRU'


class TestSystemCreation:
    """Tests for system creation."""
    
    @pytest.mark.asyncio
    async def test_get_or_create_system_existing(self):
        """Test getting existing system."""
        mock_conn = AsyncMock()
        mock_conn.fetchrow.return_value = {'id': 'existing-uuid'}
        
        result = await get_or_create_system(
            mock_conn, 'B787', '21', '61'
        )
        
        assert result == 'existing-uuid'
        mock_conn.fetchrow.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_get_or_create_system_new(self):
        """Test creating new system."""
        mock_conn = AsyncMock()
        mock_conn.fetchrow.return_value = None  # System doesn't exist
        mock_conn.fetchval.return_value = 'new-uuid'
        
        # Mock ATA chapter lookup
        async def fetchrow_side_effect(query, *args):
            if 'ata_chapters' in query:
                return {'title': 'Air Conditioning'}
            return None
        
        mock_conn.fetchrow.side_effect = fetchrow_side_effect
        
        result = await get_or_create_system(
            mock_conn, 'B787', '21', '61'
        )
        
        assert result == 'new-uuid'
        mock_conn.fetchval.assert_called_once()


class TestContentIngestion:
    """Tests for content block ingestion."""
    
    @pytest.mark.asyncio
    async def test_get_or_create_system_for_content(self):
        """Test getting or creating system for content."""
        mock_conn = AsyncMock()
        mock_conn.fetchrow.return_value = {'id': 'system-uuid'}
        
        result = await get_or_create_system_for_content(
            mock_conn, 'B787', '21', '61'
        )
        
        assert result == 'system-uuid'
    
    def test_content_block_structure(self, tmp_path):
        """Test content block JSON structure."""
        content_data = {
            "id": "test-content-block",
            "ata": "21",
            "subAta": "61",
            "system": "Air Conditioning",
            "mode": "maintain",
            "type": "fault-logic",
            "content": {
                "rawText": "Test content"
            },
            "source": {
                "dme": "test.dme",
                "taskCode": "055C"
            },
            "status": "draft",
            "review": {
                "engineering": False,
                "ui": False
            }
        }
        
        json_file = tmp_path / "test.json"
        json_file.write_text(json.dumps(content_data))
        
        # Verify structure
        loaded = json.loads(json_file.read_text())
        assert loaded['id'] == 'test-content-block'
        assert loaded['mode'] == 'maintain'
        assert loaded['content']['rawText'] == 'Test content'


class TestIngestionIntegration:
    """Integration tests for ingestion."""
    
    @pytest.mark.asyncio
    @patch('backend.libs.asset_ingestion.db')
    async def test_ingest_svgs_mock(self, mock_db, tmp_path):
        """Test SVG ingestion with mocked database and storage."""
        # Create mock assets directory
        assets_dir = tmp_path / "assets" / "synoptic" / "cleaned"
        assets_dir.mkdir(parents=True)
        
        # Create test SVG
        svg_file = assets_dir / "icn-b787-a-004056-a-81205-00190-a-07-1.svg"
        svg_file.write_text("<svg></svg>")
        
        # Mock database connection
        mock_conn = AsyncMock()
        mock_conn.fetchrow.return_value = None  # System doesn't exist
        mock_conn.fetchval.side_effect = [
            {'title': 'Air Conditioning'},  # ATA chapter lookup
            'system-uuid',  # System creation
            'synoptic-uuid'  # Synoptic creation
        ]
        mock_conn.execute = AsyncMock()
        
        # Run ingestion
        stats = await ingest_svgs(
            mock_conn, tmp_path / "assets", limit=1
        )
        
        assert stats['synoptics'] == 1
        assert mock_conn.execute.called
