"""
Document upload and management API routes
Handles file uploads for insurance policies and damage images
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from services.document_service import (
    save_document,
    get_document,
    delete_document,
    list_session_documents,
    DocumentValidationError
)

router = APIRouter()


class DocumentResponse(BaseModel):
    file_id: str
    filename: str
    file_type: str
    size_bytes: int
    public_url: Optional[str] = None
    status: str


class DocumentListResponse(BaseModel):
    documents: list[dict]
    count: int


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    session_id: str = Query(..., description="Session ID for the upload")
):
    """
    Upload a document (PDF) or image (JPEG/PNG) for analysis

    - **file**: The file to upload (PDF max 10MB/20 pages, Images max 5MB)
    - **session_id**: User session ID to associate with the upload

    Returns file metadata including file_id for later reference.
    """
    # Read file content
    file_bytes = await file.read()

    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Empty file uploaded")

    try:
        result = await save_document(
            file_bytes=file_bytes,
            filename=file.filename,
            content_type=file.content_type,
            session_id=session_id
        )

        return DocumentResponse(
            file_id=result["file_id"],
            filename=result["original_filename"],
            file_type=result["file_type"],
            size_bytes=result["size_bytes"],
            public_url=result.get("public_url"),
            status=result["status"]
        )

    except DocumentValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ValueError as e:
        # Supabase not configured
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/{session_id}", response_model=DocumentListResponse)
async def list_documents(
    session_id: str,
    file_type: Optional[str] = Query(None, description="Filter by type: 'policy' or 'image'")
):
    """
    List all uploaded documents for a session

    - **session_id**: Session ID to list documents for
    - **file_type**: Optional filter - 'policy' for PDFs, 'image' for photos
    """
    try:
        documents = await list_session_documents(session_id, file_type)
        return DocumentListResponse(
            documents=documents,
            count=len(documents)
        )
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list documents: {str(e)}")


@router.delete("/{session_id}/{file_id}")
async def remove_document(session_id: str, file_id: str):
    """
    Delete an uploaded document

    - **session_id**: Session ID the document belongs to
    - **file_id**: The file ID to delete
    """
    try:
        deleted = await delete_document(session_id, file_id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Document not found")

        return {"status": "deleted", "file_id": file_id}

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")


@router.get("/{session_id}/{file_id}")
async def get_document_info(session_id: str, file_id: str):
    """
    Get metadata for a specific document

    - **session_id**: Session ID the document belongs to
    - **file_id**: The file ID to retrieve
    """
    try:
        doc = await get_document(session_id, file_id)
        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        # Don't return raw content in API response
        return {
            "file_id": file_id,
            "filename": doc.get("name"),
            "file_type": doc.get("file_type"),
            "path": doc.get("path"),
            "public_url": doc.get("public_url")
        }

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get document: {str(e)}")
