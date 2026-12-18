import { useEffect, useState } from "react";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";
import DocumentUpload from "./documents/DocumentUpload";
import LogoutModal from "./layout/LogoutModal";

function OfficerDashboard() {
  const { user, logout } = useAuth();

  const [showLogoutModal, setShowLogoutModal] = useState(false);

  const [documents, setDocuments] = useState([]);
  const [selectedDocument, setSelectedDocument] = useState(null);
  const [screeningResult, setScreeningResult] = useState(null);

  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  // ============================================================
  // FACE VERIFICATION STATE
  // ============================================================

  const [referenceFace, setReferenceFace] = useState(null);
  const [faceVerificationResult, setFaceVerificationResult] =
    useState(null);
  const [faceVerifying, setFaceVerifying] = useState(false);
  const [faceError, setFaceError] = useState("");

  // ============================================================
  // SCREENING REPORT STATE
  // ============================================================

  const [reportGenerating, setReportGenerating] = useState(false);
  const [reportError, setReportError] = useState("");

  // ============================================================
  // LOAD DOCUMENTS
  // ============================================================

  const loadDocuments = async () => {
    try {
      const response = await api.get("/api/documents/");
      setDocuments(response.data);
    } catch (error) {
      console.error(error);
      setMessage("Unable to load documents.");
    }
  };

  useEffect(() => {
    loadDocuments();
  }, []);

  // ============================================================
  // SCREEN DOCUMENT
  // ============================================================

  const screenDocument = async (documentId) => {
    try {
      setLoading(true);
      setMessage("");
      setScreeningResult(null);

      // Reset face verification for new screening
      setReferenceFace(null);
      setFaceVerificationResult(null);
      setFaceError("");

      // Reset report state
      setReportError("");

      const response = await api.post(
        `/api/documents/${documentId}/screen`
      );

      setScreeningResult(response.data);

      await loadDocuments();
    } catch (error) {
      console.error(error);

      setMessage(
        error.response?.data?.detail ||
          "Document screening failed."
      );
    } finally {
      setLoading(false);
    }
  };

  // ============================================================
  // FACE VERIFICATION
  // ============================================================

  const handleFaceVerification = async () => {
    if (!selectedDocument) {
      setFaceError(
        "Please select a document first."
      );
      return;
    }

    if (!referenceFace) {
      setFaceError(
        "Please select a reference face image."
      );
      return;
    }

    setFaceVerifying(true);
    setFaceError("");
    setFaceVerificationResult(null);

    try {
      const formData = new FormData();

      formData.append(
        "reference_file",
        referenceFace
      );

      const response = await api.post(
        `/api/documents/${selectedDocument.document_id}/face-verify`,
        formData,
        {
          headers: {
            "Content-Type":
              "multipart/form-data",
          },
        }
      );

      setFaceVerificationResult(
        response.data
      );

      // Refresh document list so the fused
      // risk stored in the database is visible.
      await loadDocuments();
    } catch (error) {
      console.error(
        "Face verification error:",
        error
      );

      setFaceError(
        error.response?.data?.detail ||
          "Face verification failed."
      );
    } finally {
      setFaceVerifying(false);
    }
  };

  // ============================================================
  // SCREENING REPORT
  // ============================================================

  const handleDownloadReport = async () => {
    if (!selectedDocument) {
      setReportError(
        "Please select a document first."
      );
      return;
    }

    if (!screeningResult) {
      setReportError(
        "Please run AI Screening before generating the report."
      );
      return;
    }

    setReportGenerating(true);
    setReportError("");

    try {
      const response = await api.post(
        `/api/documents/${selectedDocument.document_id}/report`,
        {
          screening: screeningResult,
          face_result:
            faceVerificationResult,
          officer_decision:
            selectedDocument.status,
        },
        {
          responseType: "blob",
          headers: {
            "Content-Type":
              "application/json",
          },
        }
      );

      const contentType =
        response.headers?.["content-type"] ||
        "application/pdf";

      const blob = new Blob(
        [response.data],
        {
          type: contentType,
        }
      );

      const url =
        window.URL.createObjectURL(blob);

      const link =
        document.createElement("a");

      link.href = url;

      const safeDocumentName =
        (
          selectedDocument.original_filename ||
          "document"
        )
          .replace(/\.[^/.]+$/, "")
          .replace(/[^a-zA-Z0-9-_]/g, "_");

      link.download =
        `verishield_${safeDocumentName}_report.pdf`;

      document.body.appendChild(link);

      link.click();

      link.remove();

      window.URL.revokeObjectURL(url);

    } catch (error) {
      console.error(
        "Report generation error:",
        error
      );

      // Blob responses may contain backend error
      // text, so keep the user-facing message simple.
      setReportError(
        "Unable to generate screening report."
      );
    } finally {
      setReportGenerating(false);
    }
  };

  // ============================================================
  // OFFICER REVIEW
  // ============================================================

  const reviewDocument = async (decision) => {
    if (!selectedDocument) return;

    try {
      setLoading(true);
      setMessage("");

      await api.patch(
        `/api/documents/${selectedDocument.document_id}/review`,
        null,
        {
          params: {
            decision: decision,
            comment: `Officer decision: ${decision}`,
          },
        }
      );

      setMessage(
        `Document ${decision.replace(
          "_",
          " "
        )} successfully.`
      );

      await loadDocuments();

      setSelectedDocument(null);
      setScreeningResult(null);

      // Reset face verification state
      setReferenceFace(null);
      setFaceVerificationResult(null);
      setFaceError("");

      // Reset report state
      setReportError("");
    } catch (error) {
      console.error(error);

      setMessage(
        error.response?.data?.detail ||
          "Review update failed."
      );
    } finally {
      setLoading(false);
    }
  };

  // ============================================================
  // RISK CLASS
  // ============================================================

  const getRiskClass = (risk) => {
    if (risk === "high") return "risk-high";
    if (risk === "medium") return "risk-medium";
    return "risk-low";
  };

  // ============================================================
  // RECOMMENDED OFFICER ACTION
  // ============================================================

  const getRecommendedAction = (risk) => {
    if (risk === "high") {
      return {
        title: "Priority Manual Review Required",
        text:
          "Multiple elevated screening signals were detected. Perform detailed manual verification before taking a final decision.",
        className: "action-high",
      };
    }

    if (risk === "medium") {
      return {
        title: "Additional Verification Recommended",
        text:
          "Some screening signals require additional attention. Review the supporting evidence before approving the document.",
        className: "action-medium",
      };
    }

    return {
      title: "Routine Officer Review",
      text:
        "No major automated risk signals were identified. Complete the standard officer verification process before approval.",
      className: "action-low",
    };
  };

  // ============================================================
  // FORMAT COMPONENT NAME
  // ============================================================

  const formatComponentName = (name) => {
    return name
      .replaceAll("_", " ")
      .replace(/\b\w/g, (char) =>
        char.toUpperCase()
      );
  };

  // ============================================================
  // DOCUMENT TYPE
  // ============================================================

  const isPDF =
    screeningResult?.processing_type === "pdf";

  // ============================================================
  // FACE SIGNAL CLASS
  // ============================================================

  const getFaceSignalClass = (signal) => {
    if (signal === "supportive") {
      return "supportive";
    }

    if (signal === "inconclusive") {
      return "inconclusive";
    }

    if (signal === "not_supportive") {
      return "not_supportive";
    }

    return "unavailable";
  };

  // ============================================================
  // FACE SIGNAL LABEL
  // ============================================================

  const getFaceSignalLabel = (signal) => {
    if (!signal) return "UNAVAILABLE";

    return signal
      .replaceAll("_", " ")
      .toUpperCase();
  };

  // ============================================================
  // MAIN UI
  // ============================================================

  return (
    <div className="dashboard">

      {/* ======================================================
          HEADER
      ====================================================== */}

      <div className="dashboard-header">

        <div>
          <h1>VeriShield AI</h1>

          <p>
            Officer Screening Dashboard
          </p>

          {user && (
            <p className="logged-in-user">
              Logged in as{" "}
              <strong>{user.full_name}</strong>{" "}
              ({user.role})
            </p>
          )}
        </div>

        <div className="dashboard-header-actions">
          <div className="dashboard-badge">
            AI ASSISTS • OFFICER DECIDES
          </div>

          <button
            className="logout-button"
            onClick={() => setShowLogoutModal(true)}
          >
            <span className="logout-icon">↪</span>
            Log Out
          </button>
        </div>

      </div>

      {/* ======================================================
          UPLOAD DOCUMENT
      ====================================================== */}

      <div className="upload-panel">
        <div className="upload-panel-header">
          <div>
            <h2>Upload Document</h2>
            <p>
              Supported formats: JPG, PNG and PDF. Upload a document
              to begin AI-assisted screening.
            </p>
          </div>

          <span className="upload-security-badge">
            SECURE SCREENING
          </span>
        </div>

        <DocumentUpload
          onUploaded={loadDocuments}
        />

        <div className="upload-workflow">
          <div className="upload-step">
            <span>1</span>
            <div>
              <strong>Upload</strong>
              <small>Select the document</small>
            </div>
          </div>

          <div className="upload-step">
            <span>2</span>
            <div>
              <strong>Analyze</strong>
              <small>AI screening signals</small>
            </div>
          </div>

          <div className="upload-step">
            <span>3</span>
            <div>
              <strong>Review</strong>
              <small>Officer makes the decision</small>
            </div>
          </div>
        </div>
      </div>

      {/* ======================================================
          MESSAGE
      ====================================================== */}

      {message && (
        <div className="dashboard-message">
          {message}
        </div>
      )}

      {/* ======================================================
          DASHBOARD GRID
      ====================================================== */}

      <div className="dashboard-grid">

        {/* ====================================================
            DOCUMENT LIST
        ==================================================== */}

        <div className="documents-panel">

          <div className="panel-header">

            <h2>
              Submitted Documents
            </h2>

            <span>
              {documents.length}
            </span>

          </div>

          {documents.length === 0 ? (

            <div className="empty-state">
              <h3>No documents uploaded yet</h3>
              <p>
                Upload a document above to start the AI-assisted
                screening workflow.
              </p>
            </div>

          ) : (

            <div className="document-list">

              {documents.map((document) => (

                <div
                  key={document.document_id}
                  className={`document-card ${
                    selectedDocument?.document_id ===
                    document.document_id
                      ? "selected"
                      : ""
                  }`}
                  onClick={() => {
                    setSelectedDocument(
                      document
                    );

                    setScreeningResult(
                      null
                    );

                    setMessage("");

                    // Reset face verification
                    setReferenceFace(null);
                    setFaceVerificationResult(
                      null
                    );
                    setFaceError("");

                    // Reset report state
                    setReportError("");
                  }}
                >

                  <div>

                    <h3>
                      {
                        document.original_filename
                      }
                    </h3>

                    <p>
                      Status:{" "}
                      <strong>
                        {document.status}
                      </strong>
                    </p>

                    {document.risk_level && (
                      <span
                        className={`risk-badge ${getRiskClass(
                          document.risk_level
                        )}`}
                      >
                        {document.risk_level.toUpperCase()}
                      </span>
                    )}

                  </div>

                  {document.risk_score !== null &&
                    document.risk_score !==
                      undefined && (

                    <div className="risk-score">
                      {document.risk_score}
                    </div>

                  )}

                </div>

              ))}

            </div>

          )}

        </div>

        {/* ====================================================
            DETAILS PANEL
        ==================================================== */}

        <div className="details-panel">

          {!selectedDocument ? (

            <div className="empty-details">

              <h2>
                Select a document
              </h2>

              <p>
                Select a submitted document to
                view its screening information.
              </p>

            </div>

          ) : (

            <div className="details-card">

              {/* =================================================
                  DOCUMENT HEADER
              ================================================= */}

              <div className="details-header">

                <div>

                  <h2>
                    {
                      selectedDocument.original_filename
                    }
                  </h2>

                  <p>
                    Document ID:{" "}
                    {
                      selectedDocument.document_id
                    }
                  </p>

                </div>

                <button
                  className="screen-button"
                  onClick={() =>
                    screenDocument(
                      selectedDocument.document_id
                    )
                  }
                  disabled={loading}
                >
                  {loading
                      ? "AI Analyzing..."
                      : "Run AI Screening"}
                </button>

              </div>

              {/* =================================================
                  SCREENING RESULT
              ================================================= */}

              {loading && (
                <div className="screening-processing-card">
                  <div className="processing-spinner" />

                  <div>
                    <strong>AI is analyzing this document...</strong>
                    <p>
                      OCR, field extraction, consistency, image quality
                      and tampering signals are being evaluated.
                    </p>
                  </div>
                </div>
              )}

              {screeningResult && (

                <div className="screening-result">

                  <div className="ai-assistance-banner">
                    <strong>AI ASSISTS • OFFICER DECIDES</strong>
                    <span>
                      Automated results are screening signals, not a final
                      authenticity decision.
                    </span>
                  </div>

                  {/* =============================================
                      DOCUMENT PROCESSING
                  ============================================= */}

                  <div className="result-section">

                    <h3>
                      Document Processing
                    </h3>

                    <div className="metric-grid">

                      <div className="metric-card">

                        <span>
                          Type
                        </span>

                        <strong>
                          {isPDF
                            ? "PDF"
                            : "IMAGE"}
                        </strong>

                      </div>

                      {isPDF &&
                        screeningResult.forgery
                          ?.pages?.length > 0 && (

                        <div className="metric-card">

                          <span>
                            Pages
                          </span>

                          <strong>
                            {
                              screeningResult
                                .forgery.pages
                                .length
                            }
                          </strong>

                        </div>

                      )}

                    </div>

                  </div>

                  {/* =============================================
                      RISK SUMMARY
                  ============================================= */}

                  <div className="risk-summary">

                    <div>

                      <p>
                        Risk Score
                      </p>

                      <strong>
                        {
                          screeningResult.risk_score
                        }

                        <span className="score-max">
                          /100
                        </span>
                      </strong>

                    </div>

                    <div>

                      <p>
                        Risk Level
                      </p>

                      <span
                        className={`risk-badge ${getRiskClass(
                          screeningResult.risk_level
                        )}`}
                      >
                        {
                          screeningResult
                            .risk_level
                            .toUpperCase()
                        }
                      </span>

                    </div>

                  </div>

                  {/* =============================================
                      RECOMMENDED OFFICER ACTION
                  ============================================= */}

                  {(() => {
                    const action = getRecommendedAction(
                      screeningResult.risk_level
                    );

                    return (
                      <div
                        className={`recommended-action ${action.className}`}
                      >
                        <div className="recommended-action-icon">
                          {screeningResult.risk_level === "high"
                            ? "!"
                            : screeningResult.risk_level === "medium"
                            ? "?"
                            : "✓"}
                        </div>

                        <div>
                          <span>Recommended Action</span>
                          <h4>{action.title}</h4>
                          <p>{action.text}</p>
                        </div>
                      </div>
                    );
                  })()}

                  {/* =============================================
                      RISK BREAKDOWN
                  ============================================= */}

                  {screeningResult.risk_analysis && (

                    <div className="result-section">

                      <h3>
                        Risk Breakdown
                      </h3>

                      <div className="risk-breakdown">

                        {Object.entries(
                          screeningResult
                            .risk_analysis
                            .components
                        ).map(
                          ([key, component]) => (

                            <div
                              className="risk-component"
                              key={key}
                            >

                              <div className="risk-component-header">

                                <span>
                                  {
                                    formatComponentName(
                                      key
                                    )
                                  }
                                </span>

                                <strong>
                                  {
                                    component
                                      .risk_contribution
                                  }
                                </strong>

                              </div>

                              <div className="risk-progress">

                                <div
                                  className="risk-progress-fill"
                                  style={{
                                    width: `${Math.min(
                                      (
                                        component
                                          .risk_contribution /
                                        component.weight
                                      ) *
                                        100,
                                      100
                                    )}%`,
                                  }}
                                />

                              </div>

                              <small>
                                Weight:{" "}
                                {
                                  component.weight
                                }
                                %
                              </small>

                            </div>

                          )
                        )}

                      </div>

                    </div>

                  )}

                  {/* =============================================
                      WHY THIS SCORE
                  ============================================= */}

                  {screeningResult.risk_analysis && (

                    <div className="result-section">

                      <h3>
                        Why This Score?
                      </h3>

                      <ul className="risk-reasons">

                        {
                          screeningResult
                            .risk_analysis
                            .reasons
                            .map(
                              (reason, index) => (

                                <li key={index}>
                                  {reason}
                                </li>

                              )
                            )
                        }

                      </ul>

                      <p className="risk-summary-text">

                        {
                          screeningResult
                            .risk_analysis
                            .summary
                        }

                      </p>

                    </div>

                  )}

                  {/* =============================================
                      OCR ANALYSIS
                  ============================================= */}

                  <div className="result-section">

                    <h3>
                      OCR Analysis
                    </h3>

                    <div className="metric-grid">

                      <div className="metric-card">

                        <span>
                          Confidence
                        </span>

                        <strong>
                          {
                            screeningResult
                              .ocr
                              .confidence
                          }
                        </strong>

                      </div>

                      <div className="metric-card">

                        <span>
                          Text Elements
                        </span>

                        <strong>
                          {
                            screeningResult
                              .ocr
                              .text_count
                          }
                        </strong>

                      </div>

                    </div>

                    {/* =========================================
                        OCR TEXT
                    ========================================= */}

                    {screeningResult.ocr.text &&
                      screeningResult.ocr.text
                        .length > 0 && (

                      <div className="ocr-text-list">

                        <h4>
                          Detected Text
                        </h4>

                        {
                          screeningResult.ocr.text.map(
                            (text, index) => (

                              <div
                                className="ocr-text-item"
                                key={index}
                              >
                                {text}
                              </div>

                            )
                          )
                        }

                      </div>

                    )}

                  </div>

                  {/* =============================================
                      EXTRACTED FIELDS
                  ============================================= */}

                  <div className="result-section">

                    <h3>
                      Extracted Fields
                    </h3>

                    <div className="field-grid">

                      {Object.entries(
                        screeningResult
                          .extracted_fields
                      ).map(([key, value]) => (

                        <div
                          className="field-item"
                          key={key}
                        >

                          <span>
                            {
                              formatComponentName(
                                key
                              )
                            }
                          </span>

                          <strong>
                            {
                              value ||
                              "Not detected"
                            }
                          </strong>

                        </div>

                      ))}

                    </div>

                  </div>

                  {/* =============================================
                      PAGE-WISE EXTRACTED FIELDS
                  ============================================= */}

                  {isPDF &&
                    screeningResult
                      .page_extracted_fields
                      ?.length > 0 && (

                    <div className="result-section">

                      <h3>
                        Page-wise Extracted Fields
                      </h3>

                      <p className="explanation">
                        Fields extracted separately
                        from each PDF page.
                      </p>

                      <div className="pdf-fields-list">

                        {
                          screeningResult
                            .page_extracted_fields
                            .map(
                              (pageData) => (

                                <div
                                  className="pdf-field-page"
                                  key={pageData.page}
                                >

                                  <div className="pdf-field-page-header">

                                    <h4>
                                      Page{" "}
                                      {
                                        pageData.page
                                      }
                                    </h4>

                                    <span>
                                      Page-specific
                                      extraction
                                    </span>

                                  </div>

                                  <div className="field-grid">

                                    {Object.entries(
                                      pageData.fields ||
                                        {}
                                    ).map(
                                      (
                                        [key, value]
                                      ) => (

                                        <div
                                          className="field-item"
                                          key={key}
                                        >

                                          <span>
                                            {
                                              formatComponentName(
                                                key
                                              )
                                            }
                                          </span>

                                          <strong>
                                            {
                                              value ||
                                              "Not detected"
                                            }
                                          </strong>

                                        </div>

                                      )
                                    )}

                                  </div>

                                </div>

                              )
                            )
                        }

                      </div>

                    </div>

                  )}

                  {/* =============================================
                      CONSISTENCY ANALYSIS
                  ============================================= */}

                  <div className="result-section">

                    <h3>
                      Consistency Analysis
                    </h3>

                    <div className="metric-grid">

                      <div className="metric-card">

                        <span>
                          Score
                        </span>

                        <strong>
                          {
                            screeningResult
                              .consistency
                              .score
                          }
                        </strong>

                      </div>

                      <div className="metric-card">

                        <span>
                          Checks Passed
                        </span>

                        <strong>
                          {
                            screeningResult
                              .consistency
                              .passed_checks
                          }
                          /
                          {
                            screeningResult
                              .consistency
                              .total_checks
                          }
                        </strong>

                      </div>

                    </div>

                    {
                      screeningResult
                        .consistency
                        .issues.length > 0 && (

                        <ul>

                          {
                            screeningResult
                              .consistency
                              .issues
                              .map(
                                (
                                  issue,
                                  index
                                ) => (

                                  <li key={index}>
                                    {issue}
                                  </li>

                                )
                              )
                          }

                        </ul>

                      )
                    }

                  </div>

                  {/* =============================================
                      FORGERY ANALYSIS
                  ============================================= */}

                  <div className="result-section">

                    <h3>
                      Forgery & Tampering Analysis
                    </h3>

                    <div className="metric-grid">

                      <div className="metric-card">

                        <span>
                          Forgery Score
                        </span>

                        <strong>
                          {
                            screeningResult
                              .forgery
                              .score
                          }
                        </strong>

                      </div>

                      <div className="metric-card">

                        <span>
                          ELA Score
                        </span>

                        <strong>
                          {
                            screeningResult
                              .forgery
                              .ela_score ??
                            "N/A"
                          }
                        </strong>

                      </div>

                      <div className="metric-card">

                        <span>
                          Edge Ratio
                        </span>

                        <strong>
                          {
                            screeningResult
                              .forgery
                              .edge_ratio ??
                            "N/A"
                          }
                        </strong>

                      </div>

                      <div className="metric-card">

                        <span>
                          Noise Score
                        </span>

                        <strong>
                          {
                            screeningResult
                              .forgery
                              .noise_score ??
                            "N/A"
                          }
                        </strong>

                      </div>

                    </div>

                    <p>
                      Risk:{" "}

                      <span
                        className={`risk-badge ${getRiskClass(
                          screeningResult
                            .forgery
                            .risk_level
                        )}`}
                      >
                        {
                          screeningResult
                            .forgery
                            .risk_level
                        }
                      </span>

                    </p>

                    <ul>

                      {
                        screeningResult
                          .forgery
                          .indicators
                          .map(
                            (
                              indicator,
                              index
                            ) => (

                              <li key={index}>
                                {indicator}
                              </li>

                            )
                          )
                      }

                    </ul>

                  </div>

                  {/* =============================================
                      SUSPICIOUS REGIONS
                  ============================================= */}

                  {screeningResult.forgery
                    ?.suspicious_regions
                    ?.length > 0 && (

                    <div className="result-section">

                      <h3>
                        Suspicious Regions
                      </h3>

                      <p className="explanation">
                        The following regions were
                        identified as visually unusual
                        and are provided only as
                        attention signals for officer
                        review.
                      </p>

                      <div className="suspicious-region-list">

                        {
                          screeningResult
                            .forgery
                            .suspicious_regions
                            .map(
                              (
                                region,
                                index
                              ) => (

                                <div
                                  className="suspicious-region-card"
                                  key={`${region.page ?? "image"}-${region.x}-${region.y}-${index}`}
                                >

                                  <div className="suspicious-region-header">

                                    <div>

                                      <h4>
                                        Region{" "}
                                        {
                                          index + 1
                                        }
                                      </h4>

                                      <span>
                                        {
                                          region.page
                                            ? `Page ${region.page} • `
                                            : ""
                                        }
                                        Visual
                                        attention
                                        signal
                                      </span>

                                    </div>

                                    <strong>
                                      {
                                        region.score
                                      }
                                    </strong>

                                  </div>

                                  <div className="region-details">

                                    {
                                      region.page !==
                                        undefined && (

                                        <div>
                                          <span>
                                            Page
                                          </span>

                                          <strong>
                                            {
                                              region.page
                                            }
                                          </strong>
                                        </div>

                                      )
                                    }

                                    <div>
                                      <span>
                                        X
                                      </span>

                                      <strong>
                                        {
                                          region.x
                                        }
                                      </strong>
                                    </div>

                                    <div>
                                      <span>
                                        Y
                                      </span>

                                      <strong>
                                        {
                                          region.y
                                        }
                                      </strong>
                                    </div>

                                    <div>
                                      <span>
                                        Width
                                      </span>

                                      <strong>
                                        {
                                          region.width
                                        }
                                      </strong>
                                    </div>

                                    <div>
                                      <span>
                                        Height
                                      </span>

                                      <strong>
                                        {
                                          region.height
                                        }
                                      </strong>
                                    </div>

                                    <div>
                                      <span>
                                        Score
                                      </span>

                                      <strong>
                                        {
                                          region.score
                                        }
                                      </strong>
                                    </div>

                                  </div>

                                </div>

                              )
                            )
                        }

                      </div>

                    </div>

                  )}

                  {/* =============================================
                      PDF PAGE ANALYSIS
                  ============================================= */}

                  {isPDF &&
                    screeningResult
                      .forgery
                      ?.pages
                      ?.length > 0 && (

                    <div className="result-section">

                      <h3>
                        PDF Page Analysis
                      </h3>

                      <div className="pdf-page-list">

                        {
                          screeningResult
                            .forgery
                            .pages
                            .map(
                              (page) => (

                                <div
                                  className="pdf-page-card"
                                  key={page.page}
                                >

                                  {/* PAGE HEADER */}

                                  <div className="pdf-page-header">

                                    <div>

                                      <h4>
                                        Page{" "}
                                        {
                                          page.page
                                        }
                                      </h4>

                                      <span>
                                        Page-level
                                        screening
                                      </span>

                                    </div>

                                    <span
                                      className={`risk-badge ${getRiskClass(
                                        page.forgery_score >=
                                          0.70
                                          ? "high"
                                          : page.forgery_score >=
                                            0.40
                                          ? "medium"
                                          : "low"
                                      )}`}
                                    >
                                      {
                                        page.forgery_score >=
                                        0.70
                                          ? "HIGH"
                                          : page.forgery_score >=
                                            0.40
                                          ? "MEDIUM"
                                          : "LOW"
                                      }
                                    </span>

                                  </div>

                                  {/* PAGE METRICS */}

                                  <div className="metric-grid">

                                    <div className="metric-card">

                                      <span>
                                        OCR Confidence
                                      </span>

                                      <strong>
                                        {
                                          page
                                            .ocr_confidence
                                        }
                                      </strong>

                                    </div>

                                    <div className="metric-card">

                                      <span>
                                        Text Elements
                                      </span>

                                      <strong>
                                        {
                                          page
                                            .text_count
                                        }
                                      </strong>

                                    </div>

                                    <div className="metric-card">

                                      <span>
                                        Image Quality
                                      </span>

                                      <strong>
                                        {
                                          page
                                            .image_quality
                                        }
                                      </strong>

                                    </div>

                                    <div className="metric-card">

                                      <span>
                                        Forgery Score
                                      </span>

                                      <strong>
                                        {
                                          page
                                            .forgery_score
                                        }
                                      </strong>

                                    </div>

                                  </div>

                                  {/* PAGE SUSPICIOUS REGIONS */}

                                  {
                                    page
                                      .suspicious_regions
                                      ?.length > 0 && (

                                      <div className="page-suspicious-regions">

                                        <h5>
                                          Suspicious
                                          Regions
                                        </h5>

                                        {
                                          page
                                            .suspicious_regions
                                            .map(
                                              (
                                                region,
                                                regionIndex
                                              ) => (

                                                <div
                                                  className="page-region-item"
                                                  key={`${region.x}-${region.y}-${regionIndex}`}
                                                >

                                                  <span>
                                                    Region{" "}
                                                    {
                                                      regionIndex +
                                                      1
                                                    }
                                                  </span>

                                                  <strong>
                                                    {
                                                      region.score
                                                    }
                                                  </strong>

                                                  <small>
                                                    X:{" "}
                                                    {
                                                      region.x
                                                    }{" "}
                                                    | Y:{" "}
                                                    {
                                                      region.y
                                                    }{" "}
                                                    | W:{" "}
                                                    {
                                                      region.width
                                                    }{" "}
                                                    | H:{" "}
                                                    {
                                                      region.height
                                                    }
                                                  </small>

                                                </div>

                                              )
                                            )
                                        }

                                      </div>

                                    )
                                  }

                                  {/* PAGE INDICATORS */}

                                  {
                                    page
                                      .forgery_indicators
                                      ?.length > 0 && (

                                      <ul>

                                        {
                                          page
                                            .forgery_indicators
                                            .map(
                                              (
                                                indicator,
                                                index
                                              ) => (

                                                <li
                                                  key={
                                                    index
                                                  }
                                                >
                                                  {
                                                    indicator
                                                  }
                                                </li>

                                              )
                                            )
                                        }

                                      </ul>

                                    )
                                  }

                                </div>

                              )
                            )
                        }

                      </div>

                    </div>

                  )}

                  {/* =============================================
                      IMAGE QUALITY
                  ============================================= */}

                  <div className="result-section">

                    <h3>
                      Image Quality
                    </h3>

                    <div className="metric-grid">

                      <div className="metric-card">

                        <span>
                          Quality Score
                        </span>

                        <strong>
                          {
                            screeningResult
                              .image_quality
                          }
                        </strong>

                      </div>

                    </div>

                  </div>

                  {/* =============================================
                      PDF PROCESSING INFORMATION
                  ============================================= */}

                  {isPDF && (

                    <div className="result-section">

                      <h3>
                        PDF Processing Information
                      </h3>

                      <p className="explanation">
                        This PDF was processed
                        page-by-page. Each page was
                        rendered and analyzed using
                        OCR, image quality analysis,
                        consistency checks and
                        forgery screening.
                      </p>

                      <p className="explanation">
                        AI screening provides
                        indicators for officer
                        review. It does not establish
                        document authenticity on its
                        own.
                      </p>

                    </div>

                  )}

                  {/* =============================================
                      AI EXPLANATION
                  ============================================= */}

                  <div className="result-section">

                    <h3>
                      AI Screening Explanation
                    </h3>

                    <p className="explanation">
                      {
                        screeningResult
                          .screening_reason
                      }
                    </p>

                  </div>

                  {/* =============================================
                      SCREENING REPORT
                  ============================================= */}

                  <div className="result-section">

                    <h3>
                      Screening Report
                    </h3>

                    <p className="explanation">
                      Generate a PDF report containing
                      the automated screening results,
                      optional face verification result,
                      risk analysis and officer-review
                      information.
                    </p>

                    <button
                      className="report-button"
                      onClick={
                        handleDownloadReport
                      }
                      disabled={
                        reportGenerating ||
                        !screeningResult
                      }
                    >
                      {reportGenerating
                        ? "Generating Report..."
                        : "Download Screening Report"}
                    </button>

                    {reportError && (
                      <div className="error-message">
                        {reportError}
                      </div>
                    )}

                  </div>

                  {/* =============================================
                      FACE VERIFICATION
                  ============================================= */}

                  <div className="result-section">

                    <h3>
                      Face Verification
                    </h3>

                    <p className="explanation">
                      Optional face similarity screening
                      for officer assistance.
                    </p>

                    <div className="face-verification-box">

                      <div className="face-upload-row">

                        <div className="face-upload-content">

                          <label htmlFor="reference-face">
                            Reference Face Image
                          </label>

                          <input
                            id="reference-face"
                            type="file"
                            accept="image/jpeg,image/png"
                            onChange={(event) => {
                              const file =
                                event.target.files?.[0] ||
                                null;

                              setReferenceFace(
                                file
                              );

                              setFaceVerificationResult(
                                null
                              );

                              setFaceError("");
                            }}
                          />

                          {referenceFace && (
                            <p className="selected-file">
                              Selected:{" "}
                              {
                                referenceFace.name
                              }
                            </p>
                          )}

                        </div>

                        <button
                          className="primary-button"
                          onClick={
                            handleFaceVerification
                          }
                          disabled={
                            faceVerifying ||
                            !selectedDocument ||
                            !referenceFace
                          }
                        >
                          {
                            faceVerifying
                              ? "Verifying..."
                              : "Verify Face"
                          }
                        </button>

                      </div>

                      {faceError && (
                        <div className="error-message">
                          {faceError}
                        </div>
                      )}

                      {faceVerificationResult && (

                        <div className="face-result-card">

                          {/* FACE RESULT HEADER */}

                          <div className="face-result-header">

                            <div>

                              <h4>
                                Face Verification Result
                              </h4>

                              <p>
                                AI-generated similarity
                                signal for officer review.
                              </p>

                            </div>

                            <span
                              className={`face-signal ${getFaceSignalClass(
                                faceVerificationResult
                                  .verification_signal
                              )}`}
                            >
                              {
                                getFaceSignalLabel(
                                  faceVerificationResult
                                    .verification_signal
                                )
                              }
                            </span>

                          </div>

                          {/* FACE METRICS */}

                          <div className="face-metrics">

                            <div className="face-metric">

                              <span>
                                Reference Face
                              </span>

                              <strong>
                                {
                                  faceVerificationResult
                                    .reference_face_detected
                                    ? "Detected"
                                    : "Not Detected"
                                }
                              </strong>

                            </div>

                            <div className="face-metric">

                              <span>
                                Document Face
                              </span>

                              <strong>
                                {
                                  faceVerificationResult
                                    .document_face_detected
                                    ? "Detected"
                                    : "Not Detected"
                                }
                              </strong>

                            </div>

                            <div className="face-metric">

                              <span>
                                Reference Faces
                              </span>

                              <strong>
                                {
                                  faceVerificationResult
                                    .reference_face_count ??
                                  0
                                }
                              </strong>

                            </div>

                            <div className="face-metric">

                              <span>
                                Document Faces
                              </span>

                              <strong>
                                {
                                  faceVerificationResult
                                    .document_face_count ??
                                  0
                                }
                              </strong>

                            </div>

                            <div className="face-metric">

                              <span>
                                Similarity
                              </span>

                              <strong>
                                {
                                  faceVerificationResult
                                    .similarity_score !==
                                    null &&
                                  faceVerificationResult
                                    .similarity_score !==
                                    undefined
                                    ? Number(
                                        faceVerificationResult
                                          .similarity_score
                                      ).toFixed(4)
                                    : "N/A"
                                }
                              </strong>

                            </div>

                          </div>

                          {/* =======================================
                              FUSED RISK FROM FACE VERIFICATION
                          ======================================= */}

                          {faceVerificationResult.fused_risk && (

                            <div className="face-fused-risk">

                              <h4>
                                Fused Screening Risk
                              </h4>

                              <div className="face-metrics">

                                <div className="face-metric">

                                  <span>
                                    Risk Score
                                  </span>

                                  <strong>
                                    {
                                      faceVerificationResult
                                        .fused_risk
                                        .risk_score
                                    }
                                    /100
                                  </strong>

                                </div>

                                <div className="face-metric">

                                  <span>
                                    Risk Level
                                  </span>

                                  <strong>
                                    {
                                      String(
                                        faceVerificationResult
                                          .fused_risk
                                          .risk_level ||
                                          "unknown"
                                      ).toUpperCase()
                                    }
                                  </strong>

                                </div>

                                <div className="face-metric">

                                  <span>
                                    Face Contribution
                                  </span>

                                  <strong>
                                    {
                                      faceVerificationResult
                                        .fused_risk
                                        .face_risk_contribution
                                    }
                                  </strong>

                                </div>

                              </div>

                              {faceVerificationResult
                                .fused_risk
                                .summary && (

                                <p className="face-result-reason-text">
                                  {
                                    faceVerificationResult
                                      .fused_risk
                                      .summary
                                  }
                                </p>

                              )}

                            </div>

                          )}

                          {/* FACE ANALYSIS */}

                          <div className="face-result-reason">

                            <strong>
                              Analysis:
                            </strong>

                            <p>
                              {
                                faceVerificationResult
                                  .reason
                              }
                            </p>

                          </div>

                          {/* RESPONSIBLE AI */}

                          <div className="responsible-ai-note">

                            <strong>
                              AI ASSISTS • OFFICER DECIDES
                            </strong>

                            <p>
                              Face similarity is an
                              automated screening signal.
                              It does not establish identity
                              or authenticity by itself.
                              The final decision must be made
                              by the authorized officer.
                            </p>

                          </div>

                        </div>

                      )}

                    </div>

                  </div>

                  {/* =============================================
                      OFFICER DECISION
                  ============================================= */}

                  <div className="officer-decision">

                    <h3>
                      Officer Decision
                    </h3>

                    <p>
                      Review the AI screening evidence and make the final
                      authorized decision. AI provides assistance only.
                    </p>

                    <div className="decision-buttons">

                      <button
                        className="approve-button"
                        onClick={() =>
                          reviewDocument(
                            "approved"
                          )
                        }
                        disabled={loading}
                      >
                        ✓ Approve
                      </button>

                      <button
                        className="review-button"
                        onClick={() =>
                          reviewDocument(
                            "needs_review"
                          )
                        }
                        disabled={loading}
                      >
                        🔍 Needs Review
                      </button>

                      <button
                        className="reject-button"
                        onClick={() =>
                          reviewDocument(
                            "rejected"
                          )
                        }
                        disabled={loading}
                      >
                        ✕ Reject
                      </button>

                    </div>

                  </div>

                </div>

              )}

            </div>

          )}

        </div>

      </div>

      {showLogoutModal && (
        <LogoutModal
          user={user}
          onCancel={() => setShowLogoutModal(false)}
          onConfirm={() => {
            setShowLogoutModal(false);
            logout();
          }}
        />
      )}

    </div>
  );
}

export default OfficerDashboard;