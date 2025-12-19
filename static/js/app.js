/* app.js - DONNA AI Intelligence Gathering System */

import { initWebSocketClient } from "./websocket-client.js";
import { renderReportView } from "./report-renderer.js";
import { ExportManager } from "./export-manager.js";
import { ThemeManager } from "./theme-manager.js";
import { initParticles } from "./particles.js";

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

// ============================================================================
// APPLICATION STATE
// ============================================================================

const state = {
  activeView: "home",
  activeSearchId: null,
  activeJobId: null,
  latestResult: null,
  suggestions: [],
  providerMode: "cloud",
  wsClient: null,
};

// ============================================================================
// UI ELEMENT REFERENCES
// ============================================================================

const UI = {
  shell: $("#app-shell"),
  sidebarItems: $$(".nav-item"),
  headerConnection: $("#header-connection"),
  sidebarStatusDot: $("#sidebar-status-dot"),
  sidebarStatusLabel: $("#sidebar-status-label"),
  heroSection: document.querySelector('[data-view-panel="home"]'),
  reportView: $("#report-view"),
  reportsPanel: $("#reports-panel"),
  savedPanel: $("#saved-panel"),
  analyticsPanel: $("#analytics-panel"),
  settingsPanel: $("#settings-panel"),
  helpPanel: $("#help-panel"),
  searchForm: $("#search-form"),
  searchInput: $("#search-query"),
  searchModeButtons: $$(".mode-pill"),
  searchDepthButtons: $$(".chip[data-depth]"),
  searchModeHidden: $("#search-mode"),
  searchDepthHidden: $("#search-depth"),
  searchSubmit: $("#search-submit"),
  suggestions: $("#live-suggestions"),
  statusPanel: $("#status-panel"),
  statusSubtitle: $("#status-subtitle"),
  statusProgressLabel: $("#status-progress-label"),
  statusProgressFill: $("#status-progress-fill"),
  statusSteps: $("#status-steps"),
  statusPause: $("#status-pause"),
  statusCancel: $("#status-cancel"),
  recentList: $("#recent-list"),
  recentViewAll: $("#recent-view-all"),
  reportBack: $("#report-back"),
  reportExportButton: $("#report-export-button"),
  exportMenu: $("#export-menu"),
  reportSave: $("#report-save"),
  reportRerun: $("#report-rerun"),
  reportQueryLabel: $("#report-query-label"),
  reportMetaLabel: $("#report-meta-label"),
  toolbarYear: $("#footer-year"),
  themeToggle: $("#theme-toggle"),
  providerToggle: $("#provider-toggle"),
};

// ============================================================================
// TOAST NOTIFICATION SYSTEM
// ============================================================================

const Toast = {
  container: null,
  ensure() {
    if (!this.container) {
      this.container = document.createElement("div");
      this.container.id = "toast-container";
      this.container.style.cssText = `
        position: fixed;
        right: 18px;
        bottom: 18px;
        z-index: 9999;
        display: flex;
        flex-direction: column;
        gap: 8px;
        pointer-events: none;
      `;
      document.body.appendChild(this.container);
    }
  },
  show(message, type = "info", duration = 2600) {
    this.ensure();
    const el = document.createElement("div");
    el.className = "toast glass";
    el.style.cssText = `
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 8px 10px;
      font-size: 0.8rem;
      min-width: 260px;
      transform: translateX(40px);
      opacity: 0;
      pointer-events: auto;
      cursor: pointer;
    `;

    const iconMap = {
      info: "fa-circle-info",
      success: "fa-circle-check",
      error: "fa-circle-xmark",
      warning: "fa-triangle-exclamation",
    };

    const icon = document.createElement("i");
    icon.className = `fa-solid ${iconMap[type] || iconMap.info}`;

    const span = document.createElement("span");
    span.textContent = message;
    
    el.appendChild(icon);
    el.appendChild(span);
    this.container.appendChild(el);

    // Click to dismiss
    el.addEventListener("click", () => {
      el.style.opacity = "0";
      el.style.transform = "translateX(40px)";
      setTimeout(() => el.remove(), 220);
    });

    requestAnimationFrame(() => {
      el.style.transition = "all 0.25s ease-out";
      el.style.transform = "translateX(0)";
      el.style.opacity = "1";
    });

    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateX(40px)";
      setTimeout(() => el.remove(), 220);
    }, duration);
  },
  success(msg, d) {
    this.show(msg, "success", d);
  },
  error(msg, d) {
    this.show(msg, "error", d);
  },
  info(msg, d) {
    this.show(msg, "info", d);
  },
  warning(msg, d) {
    this.show(msg, "warning", d);
  },
};

// Export Toast globally for use in other modules
window.Toast = Toast;

// ============================================================================
// API CLIENT
// ============================================================================

const API = {
  // Automatically detect base URL
  baseURL: (() => {
    // If running on localhost, connect to backend on port 5000
    if (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1') {
      return 'http://localhost:5000';
    }
    // Otherwise use the same origin (for production deployments)
    return window.location.origin;
  })(),

  async get(path) {
    const url = path.startsWith('http') ? path : `${this.baseURL}${path}`;
    
    try {
      const res = await fetch(url, { 
        headers: { "Content-Type": "application/json" } 
      });
      
      // Check if response is JSON before parsing
      const contentType = res.headers.get("content-type");
      if (!contentType || !contentType.includes("application/json")) {
        const text = await res.text();
        throw new Error(`Server returned ${res.status} ${res.statusText}. Response: ${text.substring(0, 100)}`);
      }
      
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || data.message || `HTTP ${res.status}: ${res.statusText}`);
      }
      return data;
    } catch (err) {
      console.error(`API GET Error [${url}]:`, err);
      throw err;
    }
  },

  async post(path, body) {
    const url = path.startsWith('http') ? path : `${this.baseURL}${path}`;
    
    try {
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      
      // Check if response is JSON before parsing
      const contentType = res.headers.get("content-type");
      if (!contentType || !contentType.includes("application/json")) {
        const text = await res.text();
        throw new Error(`Server returned ${res.status} ${res.statusText}. Response: ${text.substring(0, 100)}`);
      }
      
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.error || data.message || `HTTP ${res.status}: ${res.statusText}`);
      }
      return data;
    } catch (err) {
      console.error(`API POST Error [${url}]:`, err);
      throw err;
    }
  },

  startSearch(payload) {
    return this.post("/api/search", payload);
  },

  getSearchStatus(id) {
    return this.get(`/api/search/${id}/status`);
  },

  getHistory() {
    return this.get("/api/search/history");
  },

  async export(format, report, table) {
    const url = `${this.baseURL}/api/export`;
    
    try {
      const res = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ format, report, table }),
      });
      
      if (!res.ok) {
        const contentType = res.headers.get("content-type");
        if (contentType && contentType.includes("application/json")) {
          const data = await res.json();
          throw new Error(data.error || data.message || res.statusText);
        } else {
          throw new Error(`Export failed: ${res.status} ${res.statusText}`);
        }
      }
      
      // Handle file download
      const blob = await res.blob();
      const downloadUrl = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = downloadUrl;
      
      // Extract filename from Content-Disposition header
      const disposition = res.headers.get("content-disposition");
      const filename = disposition 
        ? disposition.split("filename=")[1]?.replace(/"/g, "")
        : `donna_export_${Date.now()}.${format}`;
      
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(downloadUrl);
      document.body.removeChild(a);
      
      Toast.success(`Export downloaded: ${filename}`);
    } catch (err) {
      console.error("Export error:", err);
      throw err;
    }
  },
};

// ============================================================================
// CONNECTION STATUS MANAGEMENT
// ============================================================================

function setConnectionStatus(label, color) {
  if (UI.headerConnection) {
    UI.headerConnection.textContent = `WebSocket: ${label}`;
  }
  if (UI.sidebarStatusDot) {
    UI.sidebarStatusDot.style.backgroundColor = color;
  }
  if (UI.sidebarStatusLabel) {
    UI.sidebarStatusLabel.textContent = label;
  }
}

// ============================================================================
// SEARCH STATUS MANAGEMENT
// ============================================================================

function setSearchStatus(phase, message, progress) {
  if (!UI.statusPanel) return;
  
  UI.statusPanel.classList.remove("hidden");
  UI.statusSubtitle.textContent = message || "Processing...";
  UI.statusProgressFill.classList.add("active");
  
  // Ensure progress is between 0 and 100
  const clampedProgress = Math.max(0, Math.min(progress || 0, 100));
  UI.statusProgressFill.style.width = `${clampedProgress}%`;
  UI.statusProgressLabel.textContent = `${Math.round(clampedProgress)}%`;

  // Update step indicators
  const phaseMap = {
    tor: "tor",
    searching: "search",
    scraping: "scrape",
    processing: "process",
    completed: "report",
  };

  const currentStep = phaseMap[phase];
  
  UI.statusSteps.querySelectorAll("li").forEach((li) => {
    const stepPhase = li.getAttribute("data-phase");
    const stateSpan = li.querySelector(".step-state");
    if (!stateSpan || !stepPhase) return;
    
    if (stepPhase === currentStep) {
      stateSpan.textContent = "Active";
      stateSpan.style.color = "var(--accent-alt)";
      li.style.opacity = "1";
    } else {
      const stepOrder = ["tor", "search", "scrape", "process", "report"];
      const currentIndex = stepOrder.indexOf(currentStep);
      const stepIndex = stepOrder.indexOf(stepPhase);
      
      if (stepIndex < currentIndex) {
        stateSpan.textContent = "✓";
        stateSpan.style.color = "var(--success)";
        li.style.opacity = "0.7";
      } else {
        stateSpan.textContent = "Pending";
        stateSpan.style.color = "var(--text-muted)";
        li.style.opacity = "0.5";
      }
    }
  });
}

function clearSearchStatus() {
  if (!UI.statusPanel) return;
  UI.statusPanel.classList.add("hidden");
  UI.statusProgressFill.classList.remove("active");
  UI.statusProgressFill.style.width = "0%";
  UI.statusProgressLabel.textContent = "0%";
}

// ============================================================================
// VIEW SWITCHING
// ============================================================================

function switchView(view) {
  state.activeView = view;
  
  const viewMap = {
    home: UI.heroSection,
    search: UI.reportView,
    reports: UI.reportsPanel,
    saved: UI.savedPanel,
    analytics: UI.analyticsPanel,
    settings: UI.settingsPanel,
    help: UI.helpPanel,
  };
  
  // Hide all views
  Object.values(viewMap).forEach((el) => el && el.classList.add("hidden"));
  
  // Show active view
  if (viewMap[view]) {
    viewMap[view].classList.remove("hidden");
  }
  
  // Update navigation active state
  UI.sidebarItems.forEach((item) => {
    const itemView = item.getAttribute("data-view");
    item.classList.toggle("active", itemView === view);
  });
}

// ============================================================================
// SEARCH SUBMISSION HANDLER
// ============================================================================

async function handleSearchSubmit(e) {
  e.preventDefault();
  
  if (!UI.searchInput) {
    Toast.error("Search input not found");
    return;
  }
  
  const query = UI.searchInput.value.trim();
  if (!query) {
    Toast.info("Please enter a search query");
    return;
  }

  const mode = UI.searchModeHidden?.value || "both";
  const depth = UI.searchDepthHidden?.value || "standard";
  const advanced = { 
    depth_profile: depth, 
    provider_mode: state.providerMode 
  };

  try {
    // Update UI to loading state
    UI.searchSubmit.disabled = true;
    UI.searchSubmit.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Queuing...`;
    setSearchStatus("tor", "Submitting search request...", 5);

    // Submit search to backend
    const res = await API.startSearch({ query, mode, advanced });
    state.activeSearchId = res.search_id;
    state.activeJobId = res.job_id;

    console.log("✅ Search queued:", res);
    Toast.success("Search queued successfully");

    // Wait for Socket.IO to be available
    let retries = 0;
    const maxRetries = 20;
    while (!window.io && retries < maxRetries) {
      await new Promise(resolve => setTimeout(resolve, 100));
      retries++;
    }

    if (!window.io) {
      console.warn("Socket.IO not available after waiting");
      Toast.warning("Real-time updates unavailable, polling for results...");
      // Fallback to polling
      pollSearchStatus(state.activeSearchId);
      return;
    }

    // Initialize WebSocket client
    state.wsClient = initWebSocketClient({
      onConnect() {
        console.log("✅ WebSocket connected");
        setConnectionStatus("Connected", "var(--success)");
      },
      onDisconnect() {
        console.log("⚠️ WebSocket disconnected");
        setConnectionStatus("Disconnected", "var(--warning)");
      },
      onError(error) {
        console.error("❌ WebSocket error:", error);
        setConnectionStatus("Error", "var(--error)");
      },
      onProgress(event) {
        console.log("📊 Progress event:", event);
        const { phase, progress, message } = event;
        setSearchStatus(phase, message, progress || 0);
        
        if (phase === "completed") {
          loadSearchResult(state.activeSearchId);
        }
      },
    });

    // Join the search room to receive updates
    if (state.wsClient) {
      state.wsClient.joinSearchRoom(state.activeSearchId);
    }

  } catch (err) {
    console.error("❌ Search submission error:", err);
    const errorMsg = err.message || "Search failed. Please check your connection and try again.";
    Toast.error(errorMsg);
    clearSearchStatus();
  } finally {
    // Reset submit button
    UI.searchSubmit.disabled = false;
    UI.searchSubmit.innerHTML = `<span>Start Intelligence Gathering</span> <i class="fa-solid fa-arrow-right"></i>`;
  }
}

// ============================================================================
// POLLING FALLBACK (if WebSocket fails)
// ============================================================================

async function pollSearchStatus(searchId, interval = 2000, maxAttempts = 60) {
  let attempts = 0;
  
  const poll = async () => {
    if (attempts >= maxAttempts) {
      Toast.error("Search timed out");
      clearSearchStatus();
      return;
    }
    
    try {
      const status = await API.getSearchStatus(searchId);
      
      if (status.status === "completed") {
        loadSearchResult(searchId);
        return;
      } else if (status.status === "failed") {
        Toast.error("Search failed");
        clearSearchStatus();
        return;
      }
      
      // Update progress if available
      if (status.progress) {
        setSearchStatus(
          status.phase || "processing",
          status.message || "Processing...",
          status.progress
        );
      }
      
      // Continue polling
      attempts++;
      setTimeout(poll, interval);
      
    } catch (err) {
      console.error("Polling error:", err);
      attempts++;
      if (attempts < maxAttempts) {
        setTimeout(poll, interval);
      } else {
        Toast.error("Failed to get search status");
        clearSearchStatus();
      }
    }
  };
  
  poll();
}

// ============================================================================
// LOAD SEARCH RESULT
// ============================================================================

async function loadSearchResult(searchId) {
  try {
    console.log(`📥 Loading search result: ${searchId}`);
    const status = await API.getSearchStatus(searchId);
    
    if (!status.result) {
      Toast.error("Search completed but no results available");
      clearSearchStatus();
      return;
    }
    
    state.latestResult = status.result;
    renderReportView(status.result);
    switchView("search");
    clearSearchStatus();
    refreshRecent();
    
    Toast.success("Report generated successfully!");
    
  } catch (err) {
    console.error("❌ Failed to load search result:", err);
    Toast.error(err.message || "Failed to load report");
    clearSearchStatus();
  }
}

// ============================================================================
// REFRESH RECENT SEARCHES
// ============================================================================

async function refreshRecent() {
  try {
    const history = await API.getHistory();
    const items = history.items || [];
    state.suggestions = items;
    
    if (!UI.recentList) return;
    
    if (items.length === 0) {
      UI.recentList.innerHTML = `<li class="recent-item">No recent searches yet.</li>`;
      return;
    }
    
    UI.recentList.innerHTML = items
      .slice(0, 5)
      .map((item) => {
        const status = item.status || "completed";
        const dotClass =
          status === "queued" || status === "running"
            ? "recent-status-processing"
            : status === "completed"
            ? "recent-status-complete"
            : "recent-status-active";
        
        return `
          <li class="recent-item" data-search-id="${item.id}" style="cursor: pointer;">
            <span class="recent-status-dot ${dotClass}"></span>
            <span class="recent-query">${item.query || "Untitled"}</span>
            <span class="recent-meta">${status}</span>
          </li>
        `;
      })
      .join("");

    // Add click handlers to recent items
    UI.recentList.querySelectorAll(".recent-item[data-search-id]").forEach((li) => {
      li.addEventListener("click", () => {
        const id = li.getAttribute("data-search-id");
        if (id) {
          loadSearchResult(id);
        }
      });
    });
    
  } catch (err) {
    console.warn("⚠️ Failed to refresh recent searches:", err);
    // Silently fail - not critical for app functionality
  }
}

// ============================================================================
// NAVIGATION WIRING
// ============================================================================

function wireNav() {
  UI.sidebarItems.forEach((btn) => {
    btn.addEventListener("click", () => {
      const view = btn.getAttribute("data-view");
      if (view) {
        switchView(view);
      }
    });
  });
}

// ============================================================================
// SEARCH CONTROLS WIRING
// ============================================================================

function wireSearchControls() {
  // Search form submission
  UI.searchForm?.addEventListener("submit", handleSearchSubmit);

  // Search mode buttons (Dark Web / Surface Web / Both)
  UI.searchModeButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      UI.searchModeButtons.forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      UI.searchModeHidden.value = btn.getAttribute("data-mode") || "both";
    });
  });

  // Search depth buttons (Quick / Standard / Deep)
  UI.searchDepthButtons.forEach((chip) => {
    chip.addEventListener("click", () => {
      UI.searchDepthButtons.forEach((c) => c.classList.remove("chip-active"));
      chip.classList.add("chip-active");
      UI.searchDepthHidden.value = chip.getAttribute("data-depth") || "standard";
    });
  });

  // Status panel controls
  UI.statusPause?.addEventListener("click", () => {
    Toast.info("Pause functionality not yet implemented");
  });

  UI.statusCancel?.addEventListener("click", () => {
    if (state.activeSearchId) {
      // TODO: Implement cancel API call
      Toast.warning("Search cancellation not yet implemented");
      clearSearchStatus();
    }
  });
}

// ============================================================================
// TOOLBAR WIRING
// ============================================================================

function wireToolbar() {
  // Back to home from report view
  UI.reportBack?.addEventListener("click", () => switchView("home"));

  // Export menu toggle
  UI.reportExportButton?.addEventListener("click", () => {
    if (!UI.exportMenu) return;
    UI.exportMenu.classList.toggle("hidden");
  });

  // Export format buttons
  UI.exportMenu?.querySelectorAll("button[data-export-format]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const format = btn.getAttribute("data-export-format");
      UI.exportMenu.classList.add("hidden");
      
      if (!format || !state.latestResult) {
        Toast.error("No report available to export");
        return;
      }
      
      try {
        await ExportManager.handleExport(format, state.latestResult);
      } catch (err) {
        Toast.error(`Export failed: ${err.message}`);
      }
    });
  });

  // Theme toggle
  UI.themeToggle?.addEventListener("click", () => {
    ThemeManager.toggle(document.body);
    Toast.info("Theme toggled");
  });

  // Provider mode toggle (Cloud LLM / Local LLM)
  if (UI.providerToggle) {
    UI.providerToggle.querySelectorAll("[data-provider-mode]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const mode = btn.getAttribute("data-provider-mode") || "cloud";
        state.providerMode = mode;
        
        // Update UI
        UI.providerToggle
          .querySelectorAll("[data-provider-mode]")
          .forEach((b) => b.classList.toggle("active", b === btn));
        
        // Save to backend and localStorage
        try {
          await fetch(`${API.baseURL}/api/providers/select`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ provider_mode: mode }),
          });
          localStorage.setItem("donna_provider_mode", mode);
          Toast.success(`Switched to ${mode === "cloud" ? "Cloud" : "Local"} LLM`);
        } catch (err) {
          console.warn("Failed to update provider mode", err);
          Toast.warning("Provider mode changed locally only");
        }
      });
    });
  }

  // Save report button
  UI.reportSave?.addEventListener("click", () => {
    Toast.info("Save functionality not yet implemented");
  });

  // Rerun search button
  UI.reportRerun?.addEventListener("click", () => {
    if (UI.searchInput && state.latestResult?.query) {
      UI.searchInput.value = state.latestResult.query;
      switchView("home");
      Toast.info("Ready to rerun search");
    }
  });
}

// ============================================================================
// INITIALIZATION
// ============================================================================

async function init() {
  console.log("🚀 Initializing DONNA AI...");
  
  // Initialize visual effects
  initParticles();
  
  // Initialize theme
  ThemeManager.init(document.body);
  
  // Wire up event listeners
  wireNav();
  wireSearchControls();
  wireToolbar();
  
  // Set current year in footer
  if (UI.toolbarYear) {
    UI.toolbarYear.textContent = new Date().getFullYear().toString();
  }
  
  // Set initial connection status
  setConnectionStatus("Initializing...", "var(--warning)");
  
  // Load recent searches
  refreshRecent();
  
  // Initialize provider mode from localStorage or backend
  const storedMode = localStorage.getItem("donna_provider_mode");
  if (storedMode === "cloud" || storedMode === "local") {
    state.providerMode = storedMode;
  }
  
  // Fetch provider mode from backend
  try {
    const res = await fetch(`${API.baseURL}/api/providers`);
    const data = await res.json();
    if (data.active_mode === "cloud" || data.active_mode === "local") {
      state.providerMode = data.active_mode;
    }
    
    // Update provider toggle UI
    if (UI.providerToggle) {
      UI.providerToggle.querySelectorAll("[data-provider-mode]").forEach((btn) => {
        const mode = btn.getAttribute("data-provider-mode");
        btn.classList.toggle("active", mode === state.providerMode);
      });
    }
  } catch (err) {
    console.warn("⚠️ Could not fetch provider mode from backend:", err);
  }
  
  // Check if Socket.IO is available
  setTimeout(() => {
    if (window.io) {
      console.log("✅ Socket.IO library loaded");
      setConnectionStatus("Ready", "var(--success)");
    } else {
      console.warn("⚠️ Socket.IO library not loaded - real-time updates disabled");
      setConnectionStatus("Limited Mode", "var(--warning)");
      Toast.warning("Real-time updates unavailable", 4000);
    }
  }, 1000);
  
  console.log("✅ DONNA AI initialized successfully");
}

// ============================================================================
// START APPLICATION
// ============================================================================

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}