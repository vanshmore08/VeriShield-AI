import DocumentReview from "./DocumentReview";
import { useEffect, useState } from "react";
import api from "../../services/api";

export default function DocumentList({ refreshKey }) {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadDocuments = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("/api/documents/");
      setDocuments(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Failed to load documents."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDocuments();
  }, [refreshKey]);

  if (loading) {
    return <p>Loading documents...</p>;
  }

  if (error) {
    return <p style={{ color: "red" }}>{error}</p>;
  }

  return (
    <div style={{ marginTop: "2rem" }}>
      <h2>Uploaded Documents</h2>

      {documents.length === 0 ? (
        <p>No documents uploaded yet.</p>
      ) : (
        <div>
          {documents.map((document) => (
            <div
              key={document.document_id}
              style={{
                border: "1px solid #ddd",
                padding: "1rem",
                marginBottom: "1rem",
                borderRadius: "8px",
              }}
            >
              <p>
                <strong>File:</strong>{" "}
                {document.original_filename}
              </p>

              <p>
                <strong>Type:</strong>{" "}
                {document.content_type}
              </p>

              <p>
                <strong>Status:</strong>{" "}
                {document.status}
              </p>

              <p>
                <strong>Uploaded By:</strong>{" "}
                {document.uploaded_by}
              </p>

              <p>
  <strong>Uploaded At:</strong>{" "}
  {new Date(
    document.created_at
  ).toLocaleString()}
</p>

<DocumentReview
  documentId={document.document_id}
  onReviewed={loadDocuments}
/>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}