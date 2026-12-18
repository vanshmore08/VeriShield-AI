import { useRef, useState } from "react";
import api from "../../services/api";

export default function DocumentUpload({ onUploaded }) {
  const inputRef = useRef(null);

  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0] || null;

    setFile(selectedFile);
    setMessage("");
    setError("");
  };

  const handleUpload = async (event) => {
    event.preventDefault();

    if (!file) {
      setError("Please select a JPG, PNG or PDF document.");
      return;
    }

    setUploading(true);
    setMessage("");
    setError("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await api.post(
        "/api/documents/upload",
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      setMessage(
        response.data?.message || "Document uploaded successfully."
      );

      setFile(null);

      if (inputRef.current) {
        inputRef.current.value = "";
      }

      if (onUploaded) {
        await onUploaded();
      }
    } catch (err) {
      console.error("Document upload error:", err);

      setError(
        err.response?.data?.detail ||
          "Document upload failed."
      );
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="document-upload">

      <form
        className="document-upload-form"
        onSubmit={handleUpload}
      >
        <input
          ref={inputRef}
          id="document-file-input"
          type="file"
          accept=".jpg,.jpeg,.png,.pdf"
          onChange={handleFileChange}
          className="document-file-input"
        />

        <label
          htmlFor="document-file-input"
          className="file-picker-button"
        >
          <span className="file-picker-icon">＋</span>
          <span>
            {file ? "Change Document" : "Choose Document"}
          </span>
        </label>

        <button
          type="submit"
          className="upload-submit-button"
          disabled={uploading || !file}
        >
          {uploading ? (
            <>
              <span className="button-spinner" />
              Uploading...
            </>
          ) : (
            <>
              <span>↑</span>
              Upload Document
            </>
          )}
        </button>
      </form>

      {file && (
        <div className="selected-upload-file">
          <span className="selected-upload-icon">✓</span>

          <div>
            <strong>{file.name}</strong>

            <small>
              {(file.size / 1024 / 1024).toFixed(2)} MB
            </small>
          </div>
        </div>
      )}

      {message && (
        <div className="upload-success-message">
          <span>✓</span>
          {message}
        </div>
      )}

      {error && (
        <div className="error-message upload-error">
          {error}
        </div>
      )}

    </div>
  );
}
