"""
Supabase Storage Service for document and image uploads
Handles file storage, retrieval, and deletion for insurance documents
"""
import os
import uuid
from typing import Optional
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")  # Use service_role key for backend
BUCKET_NAME = os.getenv("SUPABASE_BUCKET", "insurance-docs")


def get_supabase_client() -> Optional[Client]:
    """Get Supabase client, returns None if not configured"""
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def generate_file_path(session_id: str, file_type: str, original_filename: str) -> str:
    """
    Generate a storage path for the file
    Format: {type}/{session_id}/{uuid}.{ext}
    """
    ext = original_filename.rsplit(".", 1)[-1].lower() if "." in original_filename else ""
    file_uuid = str(uuid.uuid4())

    if file_type == "policy":
        return f"policies/{session_id}/{file_uuid}.{ext}"
    elif file_type == "image":
        return f"images/{session_id}/{file_uuid}.{ext}"
    else:
        return f"other/{session_id}/{file_uuid}.{ext}"


async def upload_file(
    file_bytes: bytes,
    session_id: str,
    original_filename: str,
    content_type: str,
    file_type: str = "other"
) -> dict:
    """
    Upload file to Supabase storage

    Args:
        file_bytes: Raw file content
        session_id: User session ID for organization
        original_filename: Original filename
        content_type: MIME type (e.g., 'application/pdf', 'image/jpeg')
        file_type: Category - 'policy' or 'image'

    Returns:
        dict with file_id, path, public_url, and metadata
    """
    client = get_supabase_client()
    if not client:
        raise ValueError("Supabase not configured. Set SUPABASE_URL and SUPABASE_KEY.")

    path = generate_file_path(session_id, file_type, original_filename)
    file_id = path.split("/")[-1].rsplit(".", 1)[0]  # UUID portion

    # Upload to Supabase
    response = client.storage.from_(BUCKET_NAME).upload(
        path,
        file_bytes,
        {"content-type": content_type}
    )

    # Get public URL
    public_url = client.storage.from_(BUCKET_NAME).get_public_url(path)

    return {
        "file_id": file_id,
        "path": path,
        "public_url": public_url,
        "original_filename": original_filename,
        "content_type": content_type,
        "file_type": file_type,
        "size_bytes": len(file_bytes)
    }


async def download_file(path: str) -> bytes:
    """
    Download file from Supabase storage

    Args:
        path: Full path in storage bucket

    Returns:
        Raw file bytes
    """
    client = get_supabase_client()
    if not client:
        raise ValueError("Supabase not configured.")

    response = client.storage.from_(BUCKET_NAME).download(path)
    return response


async def delete_file(path: str) -> bool:
    """
    Delete file from Supabase storage

    Args:
        path: Full path in storage bucket

    Returns:
        True if deleted successfully
    """
    client = get_supabase_client()
    if not client:
        raise ValueError("Supabase not configured.")

    response = client.storage.from_(BUCKET_NAME).remove([path])
    return True


def get_public_url(path: str) -> str:
    """Get public URL for a stored file"""
    client = get_supabase_client()
    if not client:
        raise ValueError("Supabase not configured.")

    return client.storage.from_(BUCKET_NAME).get_public_url(path)


async def list_files(session_id: str, file_type: str = None) -> list:
    """
    List all files for a session

    Args:
        session_id: User session ID
        file_type: Optional filter - 'policy' or 'image'

    Returns:
        List of file metadata
    """
    client = get_supabase_client()
    if not client:
        raise ValueError("Supabase not configured.")

    files = []

    # List from policies folder
    if file_type is None or file_type == "policy":
        try:
            policy_files = client.storage.from_(BUCKET_NAME).list(f"policies/{session_id}")
            for f in policy_files:
                f["file_type"] = "policy"
                f["path"] = f"policies/{session_id}/{f['name']}"
                files.append(f)
        except Exception:
            pass  # Folder may not exist yet

    # List from images folder
    if file_type is None or file_type == "image":
        try:
            image_files = client.storage.from_(BUCKET_NAME).list(f"images/{session_id}")
            for f in image_files:
                f["file_type"] = "image"
                f["path"] = f"images/{session_id}/{f['name']}"
                files.append(f)
        except Exception:
            pass

    return files
