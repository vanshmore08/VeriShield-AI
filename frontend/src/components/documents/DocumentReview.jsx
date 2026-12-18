import { useEffect, useState } from "react";
import api from "../../services/api";

// Reusable result section
function ResultSection({ title, children }) {
  return (
    <section style={styles.section}>
      <h4 style={styles.sectionTitle}>{title}</h4>
      {children}
    </section>
  );
}

// Display extracted fields and analysis data
function DataDisplay({ data }) {
  if (data === null || data === undefined) {
    return <span>Not available</span>;
  }

  if (typeof data === "object") {
    if (Array.isArray(data)) {
      if (data.length === 0) return <span>None detected</span>;

      return (
        <ul style={styles.list}>
          {data.map((item, index) => (
            <li key={index}>
              <DataDisplay data={item} />
            </li>
          ))}
        </ul>
      );
    }

    return (
      <div style={styles.dataObject}>
        {Object.entries(data).map(([key, value]) => (
          <div key={key} style={styles.dataRow}>
            <strong>{key.replaceAll("_", " ")}:</strong>
            <span>
              <DataDisplay data={value} />
            </span>
          </div>
        ))}
      </div>
    );
  }

  return <span>{String(data)}</span>;
}

export default function DocumentReview({ documentId, onReviewed }) {
  const [decision, setDecision] = useState("");
  const [comment, setComment] = useState("");

  const [screening, setScreening] = useState(false);
  const [screeningResult, setScreeningResult] = useState(null);

  const [faceResult, setFaceResult] = useState(null);
  const [referenceFile, setReferenceFile] = useState(null);

  const [loadingSaved, setLoadingSaved] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [generatingReport, setGeneratingReport] = useState(false);

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  // Load previously saved results
  useEffect(() => {
    let active = true;

    const loadSavedResults = async () => {
      setLoadingSaved(true);
      setError("");

      try {
        const response = await api.get(
          `/api/documents/${documentId}`
        );

        if (!active) return;

        setScreeningResult(
          response.data.screening_result || null
        );

        setFaceResult(
          response.data.face_verification_result || null
        );
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail ||
              "Unable to load saved document results."
          );
        }
      } finally {
        if (active) setLoadingSaved(false);
      }
    };

    loadSavedResults();

    return () => {
      active = false;
    };
  }, [documentId]);

  // AI Screening
  const handleScreen = async () => {
    setScreening(true);
    setError("");
    setMessage("");

    try {
      const response = await api.post(
        `/api/documents/${documentId}/screen`
      );

      setScreeningResult(response.data);
      setFaceResult(null);

      setMessage("AI screening completed successfully.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Document screening failed."
      );
    } finally {
      setScreening(false);
    }
  };

  // Face Verification
  const handleFaceVerification = async () => {
    if (!referenceFile) {
      setError("Please select a reference face image.");
      return;
    }

    const formData = new FormData();
    formData.append("reference_file", referenceFile);

    setError("");
    setMessage("");

    try {
      setSubmitting(true);

      const response = await api.post(
        `/api/documents/${documentId}/face-verify`,
        formData,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        }
      );

      setFaceResult(response.data);

      // Update displayed overall risk using fused risk
      if (response.data.fused_risk && screeningResult) {
        setScreeningResult((previous) => ({
          ...previous,
          risk_score: response.data.fused_risk.risk_score,
          risk_level: response.data.fused_risk.risk_level,
        }));
      }

      setMessage("Face verification completed.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Face verification failed."
      );
    } finally {
      setSubmitting(false);
    }
  };

  // PDF Report Download
  const handleDownloadReport = async () => {
    if (!screeningResult) {
      setError("Please complete AI screening first.");
      return;
    }

    setGeneratingReport(true);
    setError("");
    setMessage("");

    try {
      const response = await api.post(
        `/api/documents/${documentId}/report`,
        {},
        {
          responseType: "blob",
        }
      );

      const blob = new Blob(
        [response.data],
        { type: "application/pdf" }
      );

      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = url;
      link.download = `verishield_report_${documentId}.pdf`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(url);

      setMessage("PDF report downloaded successfully.");
    } catch (err) {
      if (err.response?.data instanceof Blob) {
        const text = await err.response.data.text();

        try {
          const parsed = JSON.parse(text);
          setError(parsed.detail || "Report generation failed.");
        } catch {
          setError("Report generation failed.");
        }
      } else {
        setError(
          err.response?.data?.detail ||
            "Unable to generate PDF report."
        );
      }
    } finally {
      setGeneratingReport(false);
    }
  };

  // Officer Review
  const handleReview = async () => {
    if (!decision) {
      setError("Please select a decision.");
      return;
    }

    setSubmitting(true);
    setMessage("");
    setError("");

    try {
      const response = await api.patch(
        `/api/documents/${documentId}/review`,
        null,
        {
          params: {
            decision,
            comment,
          },
        }
      );

      setMessage(
        `Document ${response.data.status.replace("_", " ")} successfully.`
      );

      if (onReviewed) {
        onReviewed(response.data);
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Failed to review document."
      );
    } finally {
      setSubmitting(false);
    }
  };

  if (loadingSaved) {
    return <p>Loading saved AI results...</p>;
  }

  return (
    <div style={styles.container}>
      <h3>AI Document Analysis</h3>

      <button
        onClick={handleScreen}
        disabled={screening}
        style={styles.primaryButton}
      >
        {screening ? "Screening Document..." : "Run AI Screening"}
      </button>

      {screeningResult && (
        <>
          <ResultSection title="Overall Risk Assessment">
            <div style={styles.metrics}>
              <div style={styles.metric}>
                <strong>Risk Score</strong>
                <h2>{screeningResult.risk_score}/100</h2>
              </div>

              <div style={styles.metric}>
                <strong>Risk Level</strong>
                <h2>{screeningResult.risk_level}</h2>
              </div>

              <div style={styles.metric}>
                <strong>Processing Type</strong>
                <h2>{screeningResult.processing_type}</h2>
              </div>
            </div>

            <p>
              <strong>Screening Reason:</strong>{" "}
              {screeningResult.screening_reason}
            </p>

            <DataDisplay
              data={screeningResult.risk_analysis}
            />
          </ResultSection>

          <ResultSection title="OCR Analysis">
            <p>
              <strong>OCR Confidence:</strong>{" "}
              {(
                Number(screeningResult.ocr?.confidence || 0) * 100
              ).toFixed(1)}%
            </p>

            <p>
              <strong>Text Elements:</strong>{" "}
              {screeningResult.ocr?.text_count ?? 0}
            </p>

            <p>
              <strong>OCR Status:</strong>{" "}
              {screeningResult.ocr?.success ? "Successful" : "Failed"}
            </p>

            <details>
              <summary>View Extracted OCR Text</summary>
              <DataDisplay data={screeningResult.ocr?.text} />
            </details>
          </ResultSection>

          <ResultSection title="Extracted Document Fields">
            <DataDisplay data={screeningResult.extracted_fields} />
          </ResultSection>

          {screeningResult.page_extracted_fields?.length > 0 && (
            <ResultSection title="PDF Page-wise Extraction">
              {screeningResult.page_extracted_fields.map(
                (page, index) => (
                  <details key={index} style={styles.page}>
                    <summary>Page {page.page}</summary>
                    <DataDisplay data={page.fields} />
                  </details>
                )
              )}
            </ResultSection>
          )}

          <ResultSection title="Image Quality Analysis">
            <p>
              <strong>Image Quality Score:</strong>{" "}
              {(Number(screeningResult.image_quality || 0) * 100).toFixed(1)}%
            </p>
          </ResultSection>

          <ResultSection title="Consistency Analysis">
            <p>
              <strong>Score:</strong>{" "}
              {(Number(screeningResult.consistency?.score || 0) * 100).toFixed(1)}%
            </p>

            <p>
              <strong>Passed Checks:</strong>{" "}
              {screeningResult.consistency?.passed_checks ?? 0}/
              {screeningResult.consistency?.total_checks ?? 0}
            </p>

            <p>
              <strong>Level:</strong>{" "}
              {screeningResult.consistency?.level || "N/A"}
            </p>

            <h5>Checks</h5>
            <DataDisplay data={screeningResult.consistency?.checks} />

            <h5>Detected Issues</h5>
            <DataDisplay data={screeningResult.consistency?.issues} />
          </ResultSection>

          <ResultSection title="Forgery Analysis">
            <p>
              <strong>Forgery Score:</strong>{" "}
              {(Number(screeningResult.forgery?.score || 0) * 100).toFixed(1)}%
            </p>

            <p>
              <strong>Forgery Risk:</strong>{" "}
              {screeningResult.forgery?.risk_level || "N/A"}
            </p>

            <h5>Forgery Indicators</h5>
            <DataDisplay data={screeningResult.forgery?.indicators} />

            <h5>Suspicious Regions</h5>
            <DataDisplay
              data={screeningResult.forgery?.suspicious_regions}
            />
          </ResultSection>

          <ResultSection title="Face Verification">
            {screeningResult.processing_type === "pdf" ? (
              <p>
                Face verification is currently available for JPG and PNG
                documents only.
              </p>
            ) : (
              <>
                <p>
                  Upload a separate reference face image to compare it
                  against the document image.
                </p>

                <input
                  type="file"
                  accept=".jpg,.jpeg,.png"
                  onChange={(event) =>
                    setReferenceFile(event.target.files?.[0] || null)
                  }
                />

                <button
                  onClick={handleFaceVerification}
                  disabled={submitting || !referenceFile}
                  style={styles.primaryButton}
                >
                  {submitting ? "Verifying..." : "Verify Face"}
                </button>
              </>
            )}

            {faceResult && (
              <div style={styles.faceResult}>
                <h5>Face Verification Result</h5>

                <p>
                  <strong>Reference Face Detected:</strong>{" "}
                  {faceResult.reference_face_detected ? "Yes" : "No"}
                </p>

                <p>
                  <strong>Document Face Detected:</strong>{" "}
                  {faceResult.document_face_detected ? "Yes" : "No"}
                </p>

                <p>
                  <strong>Similarity Score:</strong>{" "}
                  {faceResult.similarity_score != null
                    ? `${(Number(faceResult.similarity_score) * 100).toFixed(2)}%`
                    : "N/A"}
                </p>

                <p>
                  <strong>Verification Signal:</strong>{" "}
                  {faceResult.verification_signal}
                </p>

                <h5>Fused Risk Assessment</h5>
                <DataDisplay data={faceResult.fused_risk} />

                <h5>Document Signals</h5>
                <DataDisplay data={faceResult.document_signals} />

                <p>{faceResult.face_reason}</p>

                <p style={styles.notice}>
                  {faceResult.ai_notice}
                </p>
              </div>
            )}
          </ResultSection>

          <button
            onClick={handleDownloadReport}
            disabled={generatingReport}
            style={styles.reportButton}
          >
            {generatingReport
              ? "Generating PDF..."
              : "Download AI Screening Report"}
          </button>
        </>
      )}

      <hr style={{ margin: "1.5rem 0" }} />

      <h3>Officer Review</h3>

      <select
        value={decision}
        onChange={(event) => setDecision(event.target.value)}
        style={styles.input}
      >
        <option value="">Select Decision</option>
        <option value="approved">Approve</option>
        <option value="rejected">Reject</option>
        <option value="needs_review">Needs Review</option>
      </select>

      <input
        type="text"
        placeholder="Review comment"
        value={comment}
        onChange={(event) => setComment(event.target.value)}
        style={styles.input}
      />

      <button
        onClick={handleReview}
        disabled={submitting}
        style={styles.primaryButton}
      >
        {submitting ? "Saving..." : "Submit Review"}
      </button>

      {message && (
        <p style={{ color: "green" }}>{message}</p>
      )}

      {error && (
        <p style={{ color: "red" }}>{error}</p>
      )}
    </div>
  );
}

const styles = {
  container: {
    marginTop: "1rem",
    padding: "1rem",
    borderTop: "1px solid #ddd",
  },

  section: {
    marginTop: "1.2rem",
    padding: "1rem",
    border: "1px solid #ddd",
    borderRadius: "8px",
  },

  sectionTitle: {
    marginTop: 0,
    marginBottom: "1rem",
  },

  metrics: {
    display: "flex",
    flexWrap: "wrap",
    gap: "1rem",
  },

  metric: {
    minWidth: "120px",
    padding: "0.8rem",
    border: "1px solid #ddd",
    borderRadius: "8px",
  },

  primaryButton: {
    padding: "0.65rem 1rem",
    margin: "0.5rem 0.5rem 0.5rem 0",
    cursor: "pointer",
  },

  reportButton: {
    padding: "0.8rem 1.2rem",
    marginTop: "1rem",
    cursor: "pointer",
    fontWeight: "bold",
  },

  input: {
    padding: "0.6rem",
    margin: "0.5rem",
  },

  dataObject: {
    marginTop: "0.5rem",
  },

  dataRow: {
    display: "grid",
    gridTemplateColumns: "minmax(120px, 30%) 1fr",
    gap: "0.5rem",
    padding: "0.35rem 0",
    borderBottom: "1px solid #eee",
    overflowWrap: "anywhere",
  },

  list: {
    paddingLeft: "1.5rem",
  },

  page: {
    marginTop: "0.7rem",
    padding: "0.6rem",
    border: "1px solid #eee",
    borderRadius: "5px",
  },

  faceResult: {
    marginTop: "1rem",
    padding: "1rem",
    background: "#f7f7f7",
    borderRadius: "8px",
  },

  notice: {
    fontSize: "0.85rem",
    fontStyle: "italic",
  },
};