import { useState, useRef, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const ACCEPTED_TYPES = {
  "application/pdf": { label: "PDF", icon: "document", maxSize: 10 },
  "image/jpeg": { label: "JPEG", icon: "image", maxSize: 5 },
  "image/jpg": { label: "JPG", icon: "image", maxSize: 5 },
  "image/png": { label: "PNG", icon: "image", maxSize: 5 },
};

const formatFileSize = (bytes) => {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
};

const FileIcon = ({ type }) => {
  if (type === "image") {
    return (
      <svg viewBox="0 0 24 24" fill="none" className="file-icon">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" strokeWidth="2" />
        <circle cx="8.5" cy="8.5" r="1.5" fill="currentColor" />
        <path d="M21 15L16 10L5 21" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      </svg>
    );
  }
  return (
    <svg viewBox="0 0 24 24" fill="none" className="file-icon">
      <path d="M14 2H6C5.46957 2 4.96086 2.21071 4.58579 2.58579C4.21071 2.96086 4 3.46957 4 4V20C4 20.5304 4.21071 21.0391 4.58579 21.4142C4.96086 21.7893 5.46957 22 6 22H18C18.5304 22 19.0391 21.7893 19.4142 21.4142C19.7893 21.0391 20 20.5304 20 20V8L14 2Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M14 2V8H20" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
      <path d="M12 18V12" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      <path d="M9 15L12 12L15 15" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
};

export default function FileUpload({ sessionId, onFileUploaded, onFileRemoved }) {
  const [files, setFiles] = useState([]);
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const validateFile = (file) => {
    const typeInfo = ACCEPTED_TYPES[file.type];
    if (!typeInfo) {
      return `Unsupported file type. Please upload PDF, JPEG, or PNG files.`;
    }
    if (file.size > typeInfo.maxSize * 1024 * 1024) {
      return `File too large. ${typeInfo.label} files must be under ${typeInfo.maxSize}MB.`;
    }
    return null;
  };

  const uploadFile = async (file) => {
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(
      `${API_URL}/api/documents/upload?session_id=${sessionId}`,
      {
        method: "POST",
        body: formData,
      }
    );

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "Upload failed");
    }

    return response.json();
  };

  const handleFiles = useCallback(async (newFiles) => {
    setError(null);

    for (const file of newFiles) {
      const validationError = validateFile(file);
      if (validationError) {
        setError(validationError);
        continue;
      }

      // Add file to state with uploading status
      const tempId = `temp-${Date.now()}-${Math.random()}`;
      const fileEntry = {
        id: tempId,
        name: file.name,
        size: file.size,
        type: file.type,
        status: "uploading",
        progress: 0,
        preview: file.type.startsWith("image/") ? URL.createObjectURL(file) : null,
      };

      setFiles((prev) => [...prev, fileEntry]);

      try {
        const result = await uploadFile(file);

        setFiles((prev) =>
          prev.map((f) =>
            f.id === tempId
              ? {
                  ...f,
                  id: result.file_id,
                  status: "ready",
                  fileType: result.file_type,
                  publicUrl: result.public_url,
                }
              : f
          )
        );

        onFileUploaded?.({
          file_id: result.file_id,
          filename: result.filename,
          file_type: result.file_type,
          public_url: result.public_url,
        });
      } catch (err) {
        setFiles((prev) =>
          prev.map((f) =>
            f.id === tempId
              ? { ...f, status: "error", error: err.message }
              : f
          )
        );
        setError(err.message);
      }
    }
  }, [sessionId, onFileUploaded]);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setIsDragging(false);
    const droppedFiles = Array.from(e.dataTransfer.files);
    handleFiles(droppedFiles);
  }, [handleFiles]);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleInputChange = (e) => {
    const selectedFiles = Array.from(e.target.files);
    handleFiles(selectedFiles);
    e.target.value = ""; // Reset input
  };

  const removeFile = async (fileId) => {
    const file = files.find((f) => f.id === fileId);
    if (!file) return;

    // Revoke preview URL if exists
    if (file.preview) {
      URL.revokeObjectURL(file.preview);
    }

    // Remove from UI immediately
    setFiles((prev) => prev.filter((f) => f.id !== fileId));

    // Notify parent
    onFileRemoved?.(fileId);

    // Delete from server (non-blocking)
    if (file.status === "ready" && !fileId.startsWith("temp-")) {
      try {
        await fetch(`${API_URL}/api/documents/${sessionId}/${fileId}`, {
          method: "DELETE",
        });
      } catch {
        // Ignore delete errors - file already removed from UI
      }
    }
  };

  const hasFiles = files.length > 0;

  return (
    <div className="file-upload-container">
      {/* Uploaded files list */}
      <AnimatePresence>
        {hasFiles && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="uploaded-files"
          >
            {files.map((file) => (
              <motion.div
                key={file.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 10 }}
                className={`uploaded-file ${file.status}`}
              >
                <div className="file-preview">
                  {file.preview ? (
                    <img src={file.preview} alt="" />
                  ) : (
                    <FileIcon type={ACCEPTED_TYPES[file.type]?.icon || "document"} />
                  )}
                </div>
                <div className="file-info">
                  <span className="file-name">{file.name}</span>
                  <span className="file-meta">
                    {file.status === "uploading" && "Uploading..."}
                    {file.status === "ready" && formatFileSize(file.size)}
                    {file.status === "error" && (
                      <span className="file-error">{file.error}</span>
                    )}
                  </span>
                </div>
                <button
                  type="button"
                  className="file-remove"
                  onClick={() => removeFile(file.id)}
                  aria-label="Remove file"
                >
                  <svg viewBox="0 0 24 24" fill="none">
                    <path d="M18 6L6 18M6 6L18 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
                  </svg>
                </button>
              </motion.div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Drop zone / upload button */}
      <div
        className={`upload-zone ${isDragging ? "dragging" : ""} ${hasFiles ? "compact" : ""}`}
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.jpg,.jpeg,.png"
          multiple
          onChange={handleInputChange}
          className="file-input-hidden"
        />

        {hasFiles ? (
          <span className="upload-hint-compact">
            <svg viewBox="0 0 24 24" fill="none" className="upload-icon-sm">
              <path d="M21 15V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V15" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              <path d="M17 8L12 3L7 8" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              <path d="M12 3V15" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
            Add more files
          </span>
        ) : (
          <>
            <svg viewBox="0 0 24 24" fill="none" className="upload-icon">
              <path d="M21 15V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V15" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              <path d="M17 8L12 3L7 8" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
              <path d="M12 3V15" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
            <span className="upload-text">
              <strong>Upload policy or damage photos</strong>
              <span className="upload-hint">PDF (max 10MB) or images (max 5MB)</span>
            </span>
          </>
        )}
      </div>

      {/* Error message */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="upload-error"
          >
            {error}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
