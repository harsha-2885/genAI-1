
import { useState, useEffect, useCallback } from "react";

import {
  Search,
  Bell,
  RefreshCw,
  Play,
  ExternalLink,
  TrendingDown,
  Package,
  Tag,
  Activity,
  CheckCircle2,
  Clock3,
  AlertCircle,
  LayoutDashboard,
  ShoppingBag,
  Sparkles,
  MessageSquare,
} from "lucide-react";

import Chat from "./Chat";
import "./App.css";

// Backend URL
const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  // Dashboard state
  const [deals, setDeals] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [workflowStatus, setWorkflowStatus] = useState(null);
  const [startingWorkflow, setStartingWorkflow] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");

  // Controls the active page: dashboard or chat.
  const [activePage, setActivePage] = useState("dashboard");

  // Fetch identified bargains from FastAPI.
  const fetchDeals = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const response = await fetch(`${API_BASE_URL}/api/deals/`);

      if (!response.ok) {
        throw new Error("Unable to fetch deals from backend.");
      }

      const data = await response.json();

      setDeals(Array.isArray(data.deals) ? data.deals : []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  // Fetch the current Planning Agent workflow status.
  const fetchWorkflowStatus = useCallback(async () => {
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/agents/status`
      );

      if (!response.ok) {
        throw new Error("Unable to fetch workflow status.");
      }

      const data = await response.json();

      setWorkflowStatus(data);
    } catch (err) {
      console.error("Workflow status error:", err.message);
    }
  }, []);

  // Start the Planning Agent workflow.
  const handleRunWorkflow = async () => {
    try {
      setStartingWorkflow(true);
      setError("");

      const response = await fetch(
        `${API_BASE_URL}/api/agents/run`,
        {
          method: "POST",
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to start agent workflow."
        );
      }

      setWorkflowStatus(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setStartingWorkflow(false);
    }
  };

  // Load dashboard data and periodically refresh workflow status.
  useEffect(() => {
    fetchDeals();
    fetchWorkflowStatus();

    const interval = setInterval(() => {
      fetchWorkflowStatus();
    }, 3000);

    return () => clearInterval(interval);
  }, [fetchDeals, fetchWorkflowStatus]);

  // Refresh deals when the workflow completes or fails.
  useEffect(() => {
    if (
      workflowStatus?.status === "completed" ||
      workflowStatus?.status === "failed"
    ) {
      fetchDeals();
    }
  }, [workflowStatus?.status, fetchDeals]);

  // Filter deals based on the search text.
  const filteredDeals = deals.filter((deal) => {
    const title = deal.title || deal.product_name || "";

    return title
      .toLowerCase()
      .includes(searchTerm.toLowerCase());
  });

  // Calculate combined potential savings.
  const totalSavings = deals.reduce((total, deal) => {
    return total + Number(deal.potential_savings || 0);
  }, 0);

  // Format prices in Indian Rupees.
  const formatCurrency = (value) => {
    if (value === null || value === undefined || value === "") {
      return "Not available";
    }

    return new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      maximumFractionDigits: 2,
    }).format(Number(value));
  };

  // Display workflow status.
  const getStatusLabel = () => {
    if (!workflowStatus) {
      return "Checking status...";
    }

    return workflowStatus.status;
  };

  return (
    <div className="app-container">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">
            <Tag size={23} />
          </div>

          <div>
            <h2>PriceWise</h2>
            <span>AI BARGAIN FINDER</span>
          </div>
        </div>

        <div className="sidebar-section">

          <p className="sidebar-heading">MENU</p>

          {/* Dashboard navigation */}
          <button
            className={`nav-item ${
              activePage === "dashboard" ? "active" : ""
            }`}
            onClick={() => setActivePage("dashboard")}
          >
            <LayoutDashboard size={19} />
            Dashboard
          </button>

          {/* AI Chat navigation */}
          <button
            className={`nav-item ${
              activePage === "chat" ? "active" : ""
            }`}
            onClick={() => setActivePage("chat")}
          >
            <MessageSquare size={19} />
            AI Chat
          </button>

          {/* Available deals navigation */}
          <button
            className="nav-item"
            onClick={() => setActivePage("dashboard")}
          >
            <ShoppingBag size={19} />
            Available Deals
          </button>

        </div>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span className="status-dot"></span>

            <div>
              <strong>Backend connection</strong>
              <small>Local API server</small>
            </div>
          </div>
        </div>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        {/* HEADER */}
        <header className="top-header">

          <div>
            <p className="breadcrumb">
              Workspace / {activePage === "chat" ? "AI Chat" : "Dashboard"}
            </p>

            <h1>
              {activePage === "chat" ? "AI Chat" : "Dashboard"}
            </h1>
          </div>

          <div className="header-actions">

            <button
              className="icon-button"
              title="Notifications"
            >
              <Bell size={20} />
            </button>

            <div className="user-profile">
              <div className="user-avatar">P</div>

              <div>
                <strong>PriceWise</strong>
                <small>Administrator</small>
              </div>
            </div>

          </div>

        </header>

        {/* PAGE CONTENT */}

        {activePage === "chat" ? (

          // AI CHAT PAGE
          <Chat />

        ) : (

          // EXISTING DASHBOARD PAGE
          <section
            id="dashboard"
            className="dashboard-content"
          >

            <div className="welcome-section">

              <div>
                <h2>
                  Welcome to PriceWise
                  <Sparkles size={21} />
                </h2>

                <p>
                  Discover valuable deals with AI-powered price predictions.
                </p>
              </div>

              <button
                className="primary-button"
                onClick={handleRunWorkflow}
                disabled={
                  startingWorkflow ||
                  workflowStatus?.status === "running"
                }
              >
                <Play size={17} />

                {startingWorkflow
                  ? "Starting..."
                  : workflowStatus?.status === "running"
                    ? "Workflow Running"
                    : "Run Agent Workflow"}
              </button>

            </div>

            {/* STATISTICS */}
            <div className="stats-grid">

              <div className="stat-card">

                <div className="stat-top">
                  <span>Total Bargains</span>
                  <Package size={20} />
                </div>

                <h2>{deals.length}</h2>

                <p>Identified by Bargain Finder</p>

              </div>

              <div className="stat-card">

                <div className="stat-top">
                  <span>Potential Savings</span>
                  <TrendingDown size={20} />
                </div>

                <h2>{formatCurrency(totalSavings)}</h2>

                <p>Combined estimated savings</p>

              </div>

              <div className="stat-card">

                <div className="stat-top">
                  <span>Workflow Status</span>
                  <Activity size={20} />
                </div>

                <h2 className="status-value">
                  {getStatusLabel()}
                </h2>

                <p>
                  {workflowStatus?.message || "Waiting for backend"}
                </p>

              </div>

            </div>

            {/* WORKFLOW STATUS */}
            <div className="workflow-card">

              <div className="workflow-heading">

                <div className="section-icon">
                  <Activity size={20} />
                </div>

                <div>
                  <h3>Agent Workflow</h3>
                  <p>
                    Monitor your automated bargain-finding process.
                  </p>
                </div>

              </div>

              <div className="workflow-details">

                <div className="workflow-status">

                  {workflowStatus?.status === "completed" ? (
                    <CheckCircle2
                      size={19}
                      className="success-icon"
                    />
                  ) : workflowStatus?.status === "failed" ? (
                    <AlertCircle
                      size={19}
                      className="error-icon"
                    />
                  ) : (
                    <Clock3 size={19} />
                  )}

                  <span>
                    {workflowStatus?.message || "Waiting for workflow"}
                  </span>

                </div>

                {workflowStatus?.return_code !== null &&
                  workflowStatus?.return_code !== undefined && (
                    <small>
                      Return code: {workflowStatus.return_code}
                    </small>
                  )}

              </div>

            </div>

            {/* DEALS SECTION */}
            <section
              id="deals"
              className="deals-section"
            >

              <div className="deals-heading">

                <div>
                  <h2>Identified Bargains</h2>

                  <p>
                    Products identified as potential bargains by your AI system.
                  </p>
                </div>

                <button
                  className="secondary-button"
                  onClick={fetchDeals}
                  disabled={loading}
                >
                  <RefreshCw
                    size={16}
                    className={loading ? "spin" : ""}
                  />

                  Refresh
                </button>

              </div>

              {/* SEARCH */}
              <div className="search-box">

                <Search size={19} />

                <input
                  type="text"
                  placeholder="Search products..."
                  value={searchTerm}
                  onChange={(event) =>
                    setSearchTerm(event.target.value)
                  }
                />

              </div>

              {/* ERROR MESSAGE */}
              {error && (
                <div className="error-message">
                  <AlertCircle size={18} />
                  {error}
                </div>
              )}

              {/* DEALS */}
              {loading ? (

                <div className="empty-state">
                  Loading bargains...
                </div>

              ) : filteredDeals.length === 0 ? (

                <div className="empty-state">

                  <ShoppingBag size={38} />

                  <h3>No bargains found</h3>

                  <p>
                    {deals.length === 0
                      ? "Your Bargain Finder has not identified any bargains yet."
                      : "No products match your search."}
                  </p>

                </div>

              ) : (

                <div className="deals-grid">

                  {filteredDeals.map((deal, index) => (

                    <div
                      className="deal-card"
                      key={deal.link || deal.title || index}
                    >

                      <div className="deal-card-top">

                        <div className="product-icon">
                          <Package size={26} />
                        </div>

                        <span className="discount-badge">
                          {Number(
                            deal.discount_percentage || 0
                          ).toFixed(1)}% OFF
                        </span>

                      </div>

                      <h3>
                        {deal.title ||
                          deal.product_name ||
                          "Unnamed Product"}
                      </h3>

                      <p className="deal-description">
                        {deal.description ||
                          "Product details unavailable."}
                      </p>

                      <div className="price-details">

                        <div>
                          <span>Listed Price</span>
                          <strong>
                            {formatCurrency(deal.price)}
                          </strong>
                        </div>

                        <div>
                          <span>Estimated Market Price</span>
                          <strong>
                            {formatCurrency(
                              deal.predicted_market_price
                            )}
                          </strong>
                        </div>

                      </div>

                      <div className="savings-row">

                        <TrendingDown size={17} />

                        <span>
                          Potential Savings:
                          <strong>
                            {" "}
                            {formatCurrency(
                              deal.potential_savings
                            )}
                          </strong>
                        </span>

                      </div>

                      {deal.reasoning && (
                        <p className="reasoning">
                          {deal.reasoning}
                        </p>
                      )}

                      {deal.link && (
                        <a
                          href={deal.link}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="deal-link"
                        >
                          View Product
                          <ExternalLink size={15} />
                        </a>
                      )}

                    </div>

                  ))}

                </div>

              )}

            </section>

          </section>

        )}

      </main>

    </div>
  );
}

export default App;
