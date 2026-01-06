"""
Upload B787 content archive to Riff storage.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import databutton as db
except ImportError:
    print("Warning: databutton not available. This script requires Riff/Databutton environment.")
    print("In production, this will upload to Riff storage.")
    db = None


def upload_archive(archive_path: str = "b787-content.tar.gz") -> None:
    """
    Upload B787 content archive to Riff storage.

    Args:
        archive_path: Path to the archive file.
    """
    archive_file = Path(__file__).parent.parent / archive_path
    
    if not archive_file.exists():
        raise FileNotFoundError(f"Archive not found: {archive_file}")
    
    print(f"Reading archive: {archive_file}")
    print(f"Size: {archive_file.stat().st_size / 1024 / 1024:.1f} MB")
    
    if db is None:
        print("⚠️  databutton not available - skipping upload")
        print("In Riff environment, this would upload to storage key: 'b787-content-tar-gz'")
        return
    
    with open(archive_file, 'rb') as f:
        archive_data = f.read()
    
    storage_key = 'b787-content-tar-gz'
    
    print(f"Uploading to storage key: {storage_key}")
    db.storage.binary.put(storage_key, archive_data)
    
    print(f"✅ Uploaded {len(archive_data) / 1024 / 1024:.1f} MB to storage")
    
    # Verify upload
    try:
        retrieved = db.storage.binary.get(storage_key)
        print(f"✅ Verified: Retrieved {len(retrieved) / 1024 / 1024:.1f} MB from storage")
    except Exception as e:
        print(f"⚠️  Verification failed: {e}")


if __name__ == "__main__":
    upload_archive()
