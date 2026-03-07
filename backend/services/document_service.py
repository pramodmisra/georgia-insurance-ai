"""
Document Service for insurance document analysis
Handles PDF text extraction, image processing, and document metadata
"""
import io
import base64
from typing import Optional
from datetime import datetime
from pypdf import PdfReader
from PIL import Image

from services.storage_service import (
    upload_file,
    download_file,
    delete_file,
    list_files,
    get_public_url
)

# File validation constants
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/jpg"}
ALLOWED_PDF_TYPES = {"application/pdf"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB
MAX_PDF_SIZE = 10 * 1024 * 1024   # 10MB
MAX_PDF_PAGES = 20


class DocumentValidationError(Exception):
    """Raised when document validation fails"""
    pass


def validate_file(
    file_bytes: bytes,
    content_type: str,
    filename: str
) -> tuple[str, str]:
    """
    Validate uploaded file

    Args:
        file_bytes: Raw file content
        content_type: MIME type from upload
        filename: Original filename

    Returns:
        Tuple of (file_type, validated_content_type)

    Raises:
        DocumentValidationError if validation fails
    """
    size = len(file_bytes)

    # Check if it's an image
    if content_type in ALLOWED_IMAGE_TYPES:
        if size > MAX_IMAGE_SIZE:
            raise DocumentValidationError(
                f"Image too large. Maximum size is {MAX_IMAGE_SIZE // (1024*1024)}MB"
            )
        # Verify it's actually an image
        try:
            img = Image.open(io.BytesIO(file_bytes))
            img.verify()
        except Exception:
            raise DocumentValidationError("Invalid image file")

        return "image", content_type

    # Check if it's a PDF
    if content_type in ALLOWED_PDF_TYPES:
        if size > MAX_PDF_SIZE:
            raise DocumentValidationError(
                f"PDF too large. Maximum size is {MAX_PDF_SIZE // (1024*1024)}MB"
            )
        # Verify it's actually a PDF and check page count
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            if len(reader.pages) > MAX_PDF_PAGES:
                raise DocumentValidationError(
                    f"PDF has too many pages. Maximum is {MAX_PDF_PAGES} pages"
                )
        except DocumentValidationError:
            raise
        except Exception:
            raise DocumentValidationError("Invalid PDF file")

        return "policy", content_type

    raise DocumentValidationError(
        f"Unsupported file type: {content_type}. "
        f"Allowed: JPEG, PNG for images; PDF for documents"
    )


async def save_document(
    file_bytes: bytes,
    filename: str,
    content_type: str,
    session_id: str
) -> dict:
    """
    Validate and save a document

    Args:
        file_bytes: Raw file content
        filename: Original filename
        content_type: MIME type
        session_id: User session ID

    Returns:
        Document metadata including file_id, path, type
    """
    # Validate file
    file_type, validated_type = validate_file(file_bytes, content_type, filename)

    # Upload to storage
    result = await upload_file(
        file_bytes=file_bytes,
        session_id=session_id,
        original_filename=filename,
        content_type=validated_type,
        file_type=file_type
    )

    return {
        **result,
        "uploaded_at": datetime.utcnow().isoformat(),
        "status": "ready"
    }


async def get_document(session_id: str, file_id: str) -> Optional[dict]:
    """
    Get document metadata and content by file_id

    Args:
        session_id: User session ID
        file_id: Unique file identifier

    Returns:
        Document metadata and content, or None if not found
    """
    files = await list_files(session_id)

    for f in files:
        if file_id in f.get("path", "") or file_id in f.get("name", ""):
            file_bytes = await download_file(f["path"])
            return {
                **f,
                "content": file_bytes,
                "public_url": get_public_url(f["path"])
            }

    return None


async def delete_document(session_id: str, file_id: str) -> bool:
    """
    Delete a document

    Args:
        session_id: User session ID
        file_id: Unique file identifier

    Returns:
        True if deleted successfully
    """
    files = await list_files(session_id)

    for f in files:
        if file_id in f.get("path", "") or file_id in f.get("name", ""):
            return await delete_file(f["path"])

    return False


async def list_session_documents(session_id: str, file_type: str = None) -> list:
    """
    List all documents for a session

    Args:
        session_id: User session ID
        file_type: Optional filter - 'policy' or 'image'

    Returns:
        List of document metadata
    """
    files = await list_files(session_id, file_type)

    return [
        {
            "file_id": f.get("name", "").rsplit(".", 1)[0],
            "filename": f.get("name"),
            "path": f.get("path"),
            "file_type": f.get("file_type"),
            "size": f.get("metadata", {}).get("size", 0),
            "public_url": get_public_url(f["path"]) if f.get("path") else None
        }
        for f in files
    ]


def extract_pdf_text(file_bytes: bytes) -> str:
    """
    Extract text content from a PDF file

    Args:
        file_bytes: Raw PDF content

    Returns:
        Extracted text from all pages (max 20)
    """
    reader = PdfReader(io.BytesIO(file_bytes))
    text = ""

    for i, page in enumerate(reader.pages[:MAX_PDF_PAGES]):
        page_text = page.extract_text()
        if page_text:
            text += f"\n--- Page {i+1} ---\n{page_text}"

    return text.strip()


def prepare_image_for_vision(file_bytes: bytes, content_type: str) -> dict:
    """
    Prepare an image for Claude Vision API

    Args:
        file_bytes: Raw image content
        content_type: MIME type

    Returns:
        Dict with base64 data and media type for Claude Vision
    """
    # Optionally resize very large images
    try:
        img = Image.open(io.BytesIO(file_bytes))

        # Resize if larger than 2048px on any side
        max_size = 2048
        if img.width > max_size or img.height > max_size:
            img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
            buffer = io.BytesIO()
            img_format = "JPEG" if "jpeg" in content_type or "jpg" in content_type else "PNG"
            img.save(buffer, format=img_format)
            file_bytes = buffer.getvalue()
            content_type = f"image/{img_format.lower()}"
    except Exception:
        pass  # Use original if resize fails

    base64_data = base64.standard_b64encode(file_bytes).decode("utf-8")

    return {
        "type": "base64",
        "media_type": content_type,
        "data": base64_data
    }
