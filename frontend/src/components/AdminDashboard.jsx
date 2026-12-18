import { useEffect, useMemo, useState } from "react";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";
import LogoutModal from "./layout/LogoutModal";

function AdminDashboard() {
  const { user, logout } = useAuth();

  // ============================================================
  // LOGOUT MODAL
  // ============================================================

  const [showLogoutModal, setShowLogoutModal] = useState(false);

  // ============================================================
  // DOCUMENT STATE
  // ============================================================

  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");

  const [searchTerm, setSearchTerm] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [riskFilter, setRiskFilter] = useState("all");

  // ============================================================
  // USER MANAGEMENT STATE
  // ============================================================

  const [users, setUsers] = useState([]);
  const [usersLoading, setUsersLoading] = useState(true);

  const [showCreateOfficerModal, setShowCreateOfficerModal] =
    useState(false);

  const [creatingOfficer, setCreatingOfficer] = useState(false);

  const [userMessage, setUserMessage] = useState("");
  const [userError, setUserError] = useState("");

  const [showOfficerPassword, setShowOfficerPassword] =
    useState(false);

  const [officerForm, setOfficerForm] = useState({
    full_name: "",
    username: "",
    password: "",
  });

  // ============================================================
  // LOAD DOCUMENTS
  // ============================================================

  const loadDocuments = async () => {
    try {
      setLoading(true);
      setMessage("");

      const response = await api.get("/api/admin/documents");
      setDocuments(response.data);
    } catch (error) {
      console.error("Admin dashboard error:", error);

      setMessage(
        error.response?.data?.detail ||
          "Unable to load admin dashboard data."
      );
    } finally {
      setLoading(false);
    }
  };

  // ============================================================
  // LOAD USERS
  // ============================================================

  const loadUsers = async () => {
    try {
      setUsersLoading(true);
      setUserError("");

      const response = await api.get("/api/admin/users");
      setUsers(response.data);
    } catch (error) {
      console.error("User management error:", error);

      setUserError(
        error.response?.data?.detail ||
          "Unable to load users."
      );
    } finally {
      setUsersLoading(false);
    }
  };

  // ============================================================
  // INITIAL LOAD
  // ============================================================

  useEffect(() => {
    loadDocuments();
    loadUsers();
  }, []);

  // ============================================================
  // FILTER DOCUMENTS
  // ============================================================

  const filteredDocuments = useMemo(() => {
    const search = searchTerm.trim().toLowerCase();

    return documents.filter((document) => {
      const matchesSearch =
        !search ||
        document.original_filename
          ?.toLowerCase()
          .includes(search) ||
        document.uploaded_by
          ?.toLowerCase()
          .includes(search) ||
        document.uploaded_by_name
          ?.toLowerCase()
          .includes(search) ||
        document.reviewed_by
          ?.toLowerCase()
          .includes(search) ||
        document.reviewed_by_name
          ?.toLowerCase()
          .includes(search);

      const matchesStatus =
        statusFilter === "all" ||
        document.status === statusFilter;

      const matchesRisk =
        riskFilter === "all" ||
        document.risk_level === riskFilter;

      return (
        matchesSearch &&
        matchesStatus &&
        matchesRisk
      );
    });
  }, [
    documents,
    searchTerm,
    statusFilter,
    riskFilter,
  ]);

  // ============================================================
  // CLEAR FILTERS
  // ============================================================

  const clearFilters = () => {
    setSearchTerm("");
    setStatusFilter("all");
    setRiskFilter("all");
  };

  const filtersApplied =
    searchTerm.trim() !== "" ||
    statusFilter !== "all" ||
    riskFilter !== "all";

  // ============================================================
  // DOCUMENT STATISTICS
  // ============================================================

  const totalDocuments = documents.length;

  const completedDocuments = documents.filter(
    (document) => document.status === "completed"
  ).length;

  const approvedDocuments = documents.filter(
    (document) => document.status === "approved"
  ).length;

  const rejectedDocuments = documents.filter(
    (document) => document.status === "rejected"
  ).length;

  const needsReviewDocuments = documents.filter(
    (document) => document.status === "needs_review"
  ).length;

  const highRiskDocuments = documents.filter(
    (document) => document.risk_level === "high"
  ).length;

  const mediumRiskDocuments = documents.filter(
    (document) => document.risk_level === "medium"
  ).length;

  const lowRiskDocuments = documents.filter(
    (document) => document.risk_level === "low"
  ).length;

  // ============================================================
  // RISK CLASS
  // ============================================================

  const getRiskClass = (risk) => {
    if (risk === "high") return "risk-high";
    if (risk === "medium") return "risk-medium";
    return "risk-low";
  };

  // ============================================================
  // FORMAT STATUS
  // ============================================================

  const formatStatus = (status) => {
    if (!status) return "N/A";

    return status
      .replaceAll("_", " ")
      .replace(/\b\w/g, (letter) =>
        letter.toUpperCase()
      );
  };

  // ============================================================
  // FORMAT ROLE
  // ============================================================

  const formatRole = (role) => {
    if (!role) return "N/A";

    return role
      .replaceAll("_", " ")
      .replace(/\b\w/g, (letter) =>
        letter.toUpperCase()
      );
  };

  // ============================================================
  // OFFICER FORM HANDLER
  // ============================================================

  const handleOfficerFormChange = (event) => {
    const { name, value } = event.target;

    setOfficerForm((previous) => ({
      ...previous,
      [name]: value,
    }));

    setUserError("");
    setUserMessage("");
  };

  // ============================================================
  // OPEN CREATE OFFICER MODAL
  // ============================================================

  const openCreateOfficerModal = () => {
    setOfficerForm({
      full_name: "",
      username: "",
      password: "",
    });

    setShowOfficerPassword(false);
    setUserError("");
    setUserMessage("");
    setShowCreateOfficerModal(true);
  };

  // ============================================================
  // CLOSE CREATE OFFICER MODAL
  // ============================================================

  const closeCreateOfficerModal = () => {
    if (creatingOfficer) return;

    setShowCreateOfficerModal(false);

    setOfficerForm({
      full_name: "",
      username: "",
      password: "",
    });

    setShowOfficerPassword(false);
    setUserError("");
    setUserMessage("");
  };

  // ============================================================
  // CREATE OFFICER
  // ============================================================

  const handleCreateOfficer = async (event) => {
    event.preventDefault();

    const fullName = officerForm.full_name.trim();
    const username = officerForm.username.trim();
    const password = officerForm.password;

    if (!fullName) {
      setUserError(
        "Please enter the officer's full name."
      );
      return;
    }

    if (fullName.length < 2) {
      setUserError(
        "Full name must contain at least 2 characters."
      );
      return;
    }

    if (!username) {
      setUserError(
        "Please enter a username."
      );
      return;
    }

    if (username.length < 3) {
      setUserError(
        "Username must contain at least 3 characters."
      );
      return;
    }

    if (!password) {
      setUserError(
        "Please enter a password."
      );
      return;
    }

    if (password.length < 8) {
      setUserError(
        "Password must contain at least 8 characters."
      );
      return;
    }

    try {
      setCreatingOfficer(true);
      setUserError("");
      setUserMessage("");

      const response = await api.post(
        "/api/admin/users",
        {
          full_name: fullName,
          username: username,
          password: password,
        }
      );

      const createdOfficer = response.data;

      setUserMessage(
        `Officer account "${createdOfficer.username}" created successfully.`
      );

      setOfficerForm({
        full_name: "",
        username: "",
        password: "",
      });

      setShowOfficerPassword(false);

      await loadUsers();

      setTimeout(() => {
        setShowCreateOfficerModal(false);
        setUserMessage("");
      }, 1200);
    } catch (error) {
      console.error(
        "Create officer error:",
        error
      );

      setUserError(
        error.response?.data?.detail ||
          "Unable to create officer account."
      );
    } finally {
      setCreatingOfficer(false);
    }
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

          <p>Admin Dashboard</p>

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
            ADMIN • SYSTEM OVERVIEW
          </div>

          <button
            className="logout-button"
            onClick={() =>
              setShowLogoutModal(true)
            }
          >
            <span className="logout-icon">
              ↪
            </span>
            Log Out
          </button>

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
          STATISTICS
      ====================================================== */}

      <div className="admin-stats-grid">

        <div className="admin-stat-card">
          <span>Total Documents</span>
          <strong>{totalDocuments}</strong>
        </div>

        <div className="admin-stat-card">
          <span>Completed</span>
          <strong>{completedDocuments}</strong>
        </div>

        <div className="admin-stat-card">
          <span>Approved</span>
          <strong>{approvedDocuments}</strong>
        </div>

        <div className="admin-stat-card">
          <span>Rejected</span>
          <strong>{rejectedDocuments}</strong>
        </div>

        <div className="admin-stat-card">
          <span>Needs Review</span>
          <strong>{needsReviewDocuments}</strong>
        </div>

      </div>

      {/* ======================================================
          USER MANAGEMENT
      ====================================================== */}

      <div className="result-section">

        <div className="admin-table-header">

          <div>
            <h3>User Management</h3>

            <p className="admin-result-count">
              Manage authorized system users and officer accounts.
            </p>
          </div>

          <div className="admin-user-actions">

            <button
              className="admin-refresh-users-button"
              onClick={loadUsers}
              disabled={usersLoading}
            >
              {usersLoading
                ? "Refreshing..."
                : "Refresh Users"}
            </button>

            <button
              className="admin-create-user-button"
              onClick={openCreateOfficerModal}
            >
              <span>＋</span>
              Create Officer ID
            </button>

          </div>

        </div>

        {userError && (
          <div className="error-message">
            {userError}
          </div>
        )}

        {usersLoading ? (

          <div className="empty-state">
            Loading users...
          </div>

        ) : users.length === 0 ? (

          <div className="empty-state">

            <h3>No users available</h3>

            <p>
              Create an officer account to give an
              authorized officer access to the
              screening dashboard.
            </p>

          </div>

        ) : (

          <div className="admin-table-wrapper">

            <table className="admin-table">

              <thead>

                <tr>
                  <th>Full Name</th>
                  <th>Username</th>
                  <th>Role</th>
                  <th>Account Type</th>
                </tr>

              </thead>

              <tbody>

                {users.map((account) => (

                  <tr key={account.id}>

                    <td>
                      <strong>
                        {account.full_name}
                      </strong>
                    </td>

                    <td>
                      <strong>
                        {account.username}
                      </strong>
                    </td>

                    <td>

                      <span
                        className={`admin-status ${
                          account.role === "admin"
                            ? "admin-role"
                            : "officer-role"
                        }`}
                      >
                        {formatRole(
                          account.role
                        )}
                      </span>

                    </td>

                    <td>

                      {account.id === user?.id
                        ? "Current Account"
                        : account.role === "officer"
                        ? "Authorized Officer"
                        : "Administrator"}

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

        )}

      </div>

      {/* ======================================================
          RISK STATISTICS
      ====================================================== */}

      <div className="result-section">

        <h3>Risk Overview</h3>

        <div className="admin-risk-grid">

          <div className="admin-risk-card">
            <span>Low Risk</span>
            <strong>{lowRiskDocuments}</strong>
          </div>

          <div className="admin-risk-card">
            <span>Medium Risk</span>
            <strong>{mediumRiskDocuments}</strong>
          </div>

          <div className="admin-risk-card">
            <span>High Risk</span>
            <strong>{highRiskDocuments}</strong>
          </div>

        </div>

      </div>

      {/* ======================================================
          DOCUMENT HISTORY
      ====================================================== */}

      <div className="result-section">

        <div className="admin-table-header">

          <div>

            <h3>Document History</h3>

            <p className="admin-result-count">
              Showing{" "}
              <strong>
                {filteredDocuments.length}
              </strong>{" "}
              of{" "}
              <strong>
                {totalDocuments}
              </strong>{" "}
              documents
            </p>

          </div>

          <button
            className="screen-button"
            onClick={loadDocuments}
            disabled={loading}
          >
            {loading
              ? "Refreshing..."
              : "Refresh"}
          </button>

        </div>

        <div className="admin-filters">

          <div className="admin-search-box">

            <label htmlFor="document-search">
              Search
            </label>

            <input
              id="document-search"
              type="text"
              placeholder="Search by file, username or reviewer..."
              value={searchTerm}
              onChange={(event) =>
                setSearchTerm(
                  event.target.value
                )
              }
            />

          </div>

          <div className="admin-filter-box">

            <label htmlFor="status-filter">
              Status
            </label>

            <select
              id="status-filter"
              value={statusFilter}
              onChange={(event) =>
                setStatusFilter(
                  event.target.value
                )
              }
            >

              <option value="all">
                All Statuses
              </option>

              <option value="completed">
                Completed
              </option>

              <option value="approved">
                Approved
              </option>

              <option value="rejected">
                Rejected
              </option>

              <option value="needs_review">
                Needs Review
              </option>

              <option value="pending">
                Pending
              </option>

              <option value="processing">
                Processing
              </option>

              <option value="flagged">
                Flagged
              </option>

              <option value="failed">
                Failed
              </option>

            </select>

          </div>

          <div className="admin-filter-box">

            <label htmlFor="risk-filter">
              Risk
            </label>

            <select
              id="risk-filter"
              value={riskFilter}
              onChange={(event) =>
                setRiskFilter(
                  event.target.value
                )
              }
            >

              <option value="all">
                All Risks
              </option>

              <option value="low">
                Low Risk
              </option>

              <option value="medium">
                Medium Risk
              </option>

              <option value="high">
                High Risk
              </option>

            </select>

          </div>

          {filtersApplied && (

            <div className="admin-clear-filter-box">

              <button
                className="admin-clear-button"
                onClick={clearFilters}
              >
                Clear Filters
              </button>

            </div>

          )}

        </div>

        {loading ? (

          <div className="empty-state">
            Loading documents...
          </div>

        ) : documents.length === 0 ? (

          <div className="empty-state">

            <h3>No documents available</h3>

            <p>
              Uploaded and processed documents will
              appear here.
            </p>

          </div>

        ) : filteredDocuments.length === 0 ? (

          <div className="empty-state">

            <h3>No matching documents</h3>

            <p>
              Try changing the search text or filters.
            </p>

            <button
              className="screen-button"
              onClick={clearFilters}
            >
              Clear Filters
            </button>

          </div>

        ) : (

          <div className="admin-table-wrapper">

            <table className="admin-table">

              <thead>

                <tr>
                  <th>File</th>
                  <th>Type</th>
                  <th>Status</th>
                  <th>Risk</th>
                  <th>Score</th>
                  <th>Uploaded By</th>
                  <th>Created At</th>
                  <th>Reviewed By</th>
                </tr>

              </thead>

              <tbody>

                {filteredDocuments.map(
                  (document) => (

                    <tr
                      key={document.document_id}
                    >

                      <td>
                        <strong>
                          {
                            document.original_filename
                          }
                        </strong>
                      </td>

                      <td>
                        {
                          document.content_type ||
                          "N/A"
                        }
                      </td>

                      <td>
                        <span className="admin-status">
                          {formatStatus(
                            document.status
                          )}
                        </span>
                      </td>

                      <td>

                        {document.risk_level ? (

                          <span
                            className={`risk-badge ${getRiskClass(
                              document.risk_level
                            )}`}
                          >
                            {
                              document.risk_level.toUpperCase()
                            }
                          </span>

                        ) : (

                          "N/A"

                        )}

                      </td>

                      <td>
                        {
                          document.risk_score ??
                          "N/A"
                        }
                      </td>

                      <td>

                        <strong>
                          {
                            document.uploaded_by ||
                            "N/A"
                          }
                        </strong>

                        {document.uploaded_by_name && (
                          <small className="table-secondary-text">
                            {
                              document.uploaded_by_name
                            }
                          </small>
                        )}

                      </td>

                      <td>

                        {document.created_at
                          ? new Date(
                              document.created_at
                            ).toLocaleString()
                          : "N/A"}

                      </td>

                      <td>

                        {document.reviewed_by ? (

                          <>

                            <strong>
                              {
                                document.reviewed_by
                              }
                            </strong>

                            {document.reviewed_by_name && (
                              <small className="table-secondary-text">
                                {
                                  document.reviewed_by_name
                                }
                              </small>
                            )}

                          </>

                        ) : (

                          "Not reviewed"

                        )}

                      </td>

                    </tr>

                  )
                )}

              </tbody>

            </table>

          </div>

        )}

      </div>

      {/* ======================================================
          RESPONSIBLE AI
      ====================================================== */}

      <div className="officer-decision">

        <h3>Responsible AI Notice</h3>

        <p>
          VeriShield AI provides automated screening
          assistance using OCR, document consistency,
          image-quality and tampering signals.
        </p>

        <p>
          <strong>
            AI ASSISTS. OFFICER DECIDES.
          </strong>
        </p>

        <p>
          The system does not independently establish
          document authenticity or replace authorized
          human review.
        </p>

      </div>

      {/* ======================================================
          CREATE OFFICER MODAL
      ====================================================== */}

      {showCreateOfficerModal && (

        <div
          className="logout-modal-overlay"
          onMouseDown={(event) => {
            if (
              event.target ===
              event.currentTarget
            ) {
              closeCreateOfficerModal();
            }
          }}
        >

          <div
            className="admin-create-user-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="create-officer-title"
          >

            <div className="admin-create-user-icon">
              +
            </div>

            <div className="admin-create-user-content">

              <div className="admin-create-user-heading">

                <span className="admin-modal-eyebrow">
                  AUTHORIZED ACCESS
                </span>

                <h2 id="create-officer-title">
                  Create Officer Account
                </h2>

                <p>
                  Create secure login credentials for
                  an authorized VeriShield AI officer.
                </p>

              </div>

              <form
                onSubmit={handleCreateOfficer}
              >

                {/* FULL NAME */}

                <div className="admin-form-group">

                  <label htmlFor="officer-full-name">
                    Full Name
                  </label>

                  <input
                    id="officer-full-name"
                    name="full_name"
                    type="text"
                    placeholder="e.g. Rahul Sharma"
                    value={
                      officerForm.full_name
                    }
                    onChange={
                      handleOfficerFormChange
                    }
                    disabled={
                      creatingOfficer
                    }
                    autoComplete="name"
                  />

                </div>

                {/* USERNAME */}

                <div className="admin-form-group">

                  <label htmlFor="officer-username">
                    Username
                  </label>

                  <input
                    id="officer-username"
                    name="username"
                    type="text"
                    placeholder="e.g. officer02"
                    value={
                      officerForm.username
                    }
                    onChange={
                      handleOfficerFormChange
                    }
                    disabled={
                      creatingOfficer
                    }
                    autoComplete="username"
                  />

                  <small>
                    This username will be used
                    for officer login.
                  </small>

                </div>

                {/* PASSWORD */}

                <div className="admin-form-group">

                  <label htmlFor="officer-password">
                    Password
                  </label>

                  <div className="admin-password-field">

                    <input
                      id="officer-password"
                      name="password"
                      type={
                        showOfficerPassword
                          ? "text"
                          : "password"
                      }
                      placeholder="Minimum 8 characters"
                      value={
                        officerForm.password
                      }
                      onChange={
                        handleOfficerFormChange
                      }
                      disabled={
                        creatingOfficer
                      }
                      autoComplete="new-password"
                    />

                    <button
                      type="button"
                      className="admin-password-toggle"
                      onClick={() =>
                        setShowOfficerPassword(
                          (previous) =>
                            !previous
                        )
                      }
                      disabled={
                        creatingOfficer
                      }
                    >
                      {showOfficerPassword
                        ? "Hide"
                        : "Show"}
                    </button>

                  </div>

                  <small>
                    Use a strong password with
                    at least 8 characters.
                  </small>

                </div>

                {/* ERROR */}

                {userError && (
                  <div className="admin-create-error">
                    {userError}
                  </div>
                )}

                {/* SUCCESS */}

                {userMessage && (
                  <div className="admin-create-success">
                    {userMessage}
                  </div>
                )}

                {/* ACTIONS */}

                <div className="admin-create-user-actions">

                  <button
                    type="button"
                    className="admin-modal-cancel-button"
                    onClick={
                      closeCreateOfficerModal
                    }
                    disabled={
                      creatingOfficer
                    }
                  >
                    Cancel
                  </button>

                  <button
                    type="submit"
                    className="admin-modal-create-button"
                    disabled={
                      creatingOfficer
                    }
                  >

                    <span>
                      {creatingOfficer
                        ? "..."
                        : "＋"}
                    </span>

                    {creatingOfficer
                      ? "Creating..."
                      : "Create Officer"}

                  </button>

                </div>

              </form>

            </div>

          </div>

        </div>

      )}

      {/* ======================================================
          LOGOUT MODAL
      ====================================================== */}

      {showLogoutModal && (
        <LogoutModal
          user={user}
          onCancel={() =>
            setShowLogoutModal(false)
          }
          onConfirm={() => {
            setShowLogoutModal(false);
            logout();
          }}
        />
      )}

    </div>
  );
}

export default AdminDashboard;