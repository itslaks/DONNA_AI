/* app.js - DONNA AI Intelligence Gathering System */

import { initWebSocketClient } from "./websocket-client.js";
import { renderReportView } from "./report-renderer.js";
import { ExportManager } from "./export-manager.js";
import { ThemeManager } from "./theme-manager.js";
import { initParticles } from "./particles.js";
import { initRealtimeAnalytics, updateRealtimeAnalytics, resetAnalytics } from "./realtime-analytics.js";
import { initKeyboardShortcuts } from "./keyboard-shortcuts.js";
import { initAnalyticsDashboard, refreshAnalytics } from "./analytics-dashboard.js";
// Authentication removed - no login/register required
import UIEnhancer from "./ui-enhancements.js";

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

// Add clipboard utility
function copyToClipboard(text) {
  navigator.clipboard.writeText(text).then(() => {
    Toast.success(`Copied: ${text.substring(0, 30)}...`);
  }).catch(err => {
    Toast.error('Failed to copy to clipboard');
  });
}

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
  sidebarStatusLogo: $("#sidebar-status-logo"),
  sidebarStatusLabel: $("#sidebar-status-label"),
  heroSection: document.querySelector('[data-view-panel="home"]'),
  reportView: $("#report-view"),
  reportsPanel: $("#reports-panel"),
  newsPanel: $("#news-panel"),
  analyticsPanel: $("#analytics-panel"),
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
  statusSteps: document.querySelector(".steps-container-3d"),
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
// KEYBOARD SHORTCUTS MODAL
// ============================================================================

function showKeyboardShortcutsModal() {
  // Check if modal already exists
  let modal = document.getElementById('keyboard-shortcuts-modal');

  if (!modal) {
    modal = document.createElement('div');
    modal.id = 'keyboard-shortcuts-modal';
    modal.style.cssText = `
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      bottom: 0;
      background: rgba(0, 0, 0, 0.8);
      backdrop-filter: blur(10px);
      z-index: 10000;
      display: flex;
      align-items: center;
      justify-content: center;
      animation: fadeIn 0.3s ease-out;
    `;

    const isMac = navigator.platform.toUpperCase().indexOf('MAC') >= 0;
    const cmdKey = isMac ? '⌘' : 'Ctrl';

    modal.innerHTML = `
      <div style="
        background: var(--glass-bg);
        border: 2px solid var(--orange-primary);
        border-radius: 20px;
        padding: 40px;
        max-width: 700px;
        width: 90%;
        max-height: 80vh;
        overflow-y: auto;
        box-shadow: 0 20px 60px rgba(255, 107, 53, 0.3);
      ">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 32px;">
          <h2 style="font-size: 28px; font-weight: 700; color: var(--orange-primary);">
            <i class="fa-solid fa-keyboard"></i> Keyboard Shortcuts
          </h2>
          <button id="close-shortcuts-modal" style="
            background: rgba(255, 107, 53, 0.1);
            border: 1px solid var(--orange-primary);
            border-radius: 8px;
            padding: 8px 12px;
            cursor: pointer;
            color: var(--orange-primary);
            font-size: 16px;
          ">
            <i class="fa-solid fa-xmark"></i>
          </button>
        </div>
        
        <div style="display: grid; gap: 24px;">
          <div>
            <h3 style="font-size: 16px; font-weight: 600; color: var(--text-primary); margin-bottom: 12px; text-transform: uppercase; letter-spacing: 1px;">
              <i class="fa-solid fa-magnifying-glass"></i> Search
            </h3>
            <div style="display: grid; gap: 8px;">
              <div class="shortcut-row"><kbd>${cmdKey} K</kbd><span>Focus search bar</span></div>
              <div class="shortcut-row"><kbd>${cmdKey} ↵</kbd><span>Submit search</span></div>
              <div class="shortcut-row"><kbd>${cmdKey} A</kbd><span>Select all text</span></div>
              <div class="shortcut-row"><kbd>${cmdKey} ⌫</kbd><span>Delete previous word</span></div>
              <div class="shortcut-row"><kbd>${cmdKey} Del</kbd><span>Clear search</span></div>
              <div class="shortcut-row"><kbd>Esc</kbd><span>Clear/close search</span></div>
            </div>
          </div>
          
          <div>
            <h3 style="font-size: 16px; font-weight: 600; color: var(--text-primary); margin-bottom: 12px; text-transform: uppercase; letter-spacing: 1px;">
              <i class="fa-solid fa-file-lines"></i> Reports
            </h3>
            <div style="display: grid; gap: 8px;">
              <div class="shortcut-row"><kbd>${cmdKey} E</kbd><span>Export current report</span></div>
              <div class="shortcut-row"><kbd>${cmdKey} S</kbd><span>Save/bookmark report</span></div>
              <div class="shortcut-row"><kbd>${cmdKey} R</kbd><span>Rerun search</span></div>
            </div>
          </div>
          
          <div>
            <h3 style="font-size: 16px; font-weight: 600; color: var(--text-primary); margin-bottom: 12px; text-transform: uppercase; letter-spacing: 1px;">
              <i class="fa-solid fa-compass"></i> Navigation
            </h3>
            <div style="display: grid; gap: 8px;">
              <div class="shortcut-row"><kbd>Alt 1</kbd><span>Go to Home</span></div>
              <div class="shortcut-row"><kbd>Alt 2</kbd><span>Go to Search</span></div>
              <div class="shortcut-row"><kbd>Alt 3</kbd><span>Go to Reports</span></div>
              <div class="shortcut-row"><kbd>Alt 4</kbd><span>Go to News</span></div>
              <div class="shortcut-row"><kbd>Alt 5</kbd><span>Go to Analytics</span></div>
            </div>
          </div>
          
          <div>
            <h3 style="font-size: 16px; font-weight: 600; color: var(--text-primary); margin-bottom: 12px; text-transform: uppercase; letter-spacing: 1px;">
              <i class="fa-solid fa-question-circle"></i> Help
            </h3>
            <div style="display: grid; gap: 8px;">
              <div class="shortcut-row"><kbd>${cmdKey} /</kbd><span>Show this dialog</span></div>
            </div>
          </div>
        </div>
        
        <div style="margin-top: 32px; padding-top: 24px; border-top: 1px solid var(--border-color); text-align: center; color: var(--text-secondary); font-size: 13px;">
          <i class="fa-solid fa-lightbulb"></i> Pro tip: Use keyboard shortcuts to navigate faster!
        </div>
      </div>
    `;

    // Add styles for shortcut rows
    const style = document.createElement('style');
    style.textContent = `
      @keyframes fadeIn {
        from { opacity: 0; transform: scale(0.95); }
        to { opacity: 1; transform: scale(1); }
      }
      
      .shortcut-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 10px 16px;
        background: rgba(255, 107, 53, 0.05);
        border-radius: 8px;
        border: 1px solid rgba(255, 107, 53, 0.1);
      }
      
      .shortcut-row kbd {
        background: var(--bg-tertiary);
        border: 1px solid var(--orange-primary);
        border-radius: 6px;
        padding: 4px 10px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 12px;
        font-weight: 600;
        color: var(--orange-primary);
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
        min-width: 80px;
        text-align: center;
      }
      
      .shortcut-row span {
        color: var(--text-secondary);
        font-size: 14px;
        flex: 1;
        text-align: right;
      }
      
      #keyboard-shortcuts-modal::-webkit-scrollbar {
        width: 8px;
      }
      
      #keyboard-shortcuts-modal::-webkit-scrollbar-track {
        background: var(--bg-tertiary);
        border-radius: 4px;
      }
      
      #keyboard-shortcuts-modal::-webkit-scrollbar-thumb {
        background: var(--orange-primary);
        border-radius: 4px;
      }
    `;
    document.head.appendChild(style);

    document.body.appendChild(modal);

    // Close button handler
    document.getElementById('close-shortcuts-modal').addEventListener('click', () => {
      modal.style.animation = 'fadeOut 0.3s ease-out';
      setTimeout(() => modal.remove(), 300);
    });

    // Close on backdrop click
    modal.addEventListener('click', (e) => {
      if (e.target === modal) {
        modal.style.animation = 'fadeOut 0.3s ease-out';
        setTimeout(() => modal.remove(), 300);
      }
    });

    // Close on Escape
    const escapeHandler = (e) => {
      if (e.key === 'Escape') {
        modal.style.animation = 'fadeOut 0.3s ease-out';
        setTimeout(() => modal.remove(), 300);
        document.removeEventListener('keydown', escapeHandler);
      }
    };
    document.addEventListener('keydown', escapeHandler);
  }
}

// Export for use in other modules
window.showKeyboardShortcutsModal = showKeyboardShortcutsModal;

// ============================================================================
// API CLIENT
// ============================================================================

const API = {
  // Automatically detect base URL
  baseURL: window.location.origin,

  async get(path) {
    const url = path.startsWith('http') ? path : `${this.baseURL}${path}`;

    console.log(`🌐 API GET: ${url}`);

    try {
      // Authentication removed - no headers needed
      const headers = { "Content-Type": "application/json" };

      const res = await fetch(url, {
        headers: headers,
        credentials: 'same-origin',  // Important for session cookies
        signal: AbortSignal.timeout(30000)  // 30 second timeout
      }).catch(fetchError => {
        console.error(`Fetch error for ${url}:`, fetchError);
        if (fetchError.name === 'AbortError') {
          throw new Error('Request timeout - server took too long to respond');
        }
        throw new Error(`Network error: ${fetchError.message}`);
      });

      // Check if response is JSON before parsing
      const contentType = res.headers.get("content-type");
      if (!contentType || !contentType.includes("application/json")) {
        const text = await res.text();
        console.error(`Non-JSON response from ${url}:`, text.substring(0, 200));
        throw new Error(`Server returned ${res.status} ${res.statusText}. Response: ${text.substring(0, 100)}`);
      }

      const data = await res.json();
      if (!res.ok) {
        // Handle errors
        if (res.status === 401) {
          throw new Error('Unauthorized access');
        }
        const errorMsg = data.error || data.message || `HTTP ${res.status}: ${res.statusText}`;
        console.error(`API error response [${url}]:`, errorMsg);
        throw new Error(errorMsg);
      }
      return data;
    } catch (err) {
      // Suppress errors from blocked requests (browser extensions, ad blockers)
      if (err.message && (
        err.message.includes('Failed to fetch') && url.includes('amplitude') ||
        err.message.includes('ERR_BLOCKED_BY_CLIENT') ||
        err.message.includes('network error')
      )) {
        // Silently ignore blocked analytics/tracking requests
        return null;
      }
      console.error(`API GET Error [${url}]:`, err);
      throw err;
    }
  },

  async post(path, body) {
    const url = path.startsWith('http') ? path : `${this.baseURL}${path}`;

    console.log(`🌐 API POST: ${url}`, body);

    try {
      // Authentication removed - no headers needed
      const headers = { "Content-Type": "application/json" };

      const res = await fetch(url, {
        method: "POST",
        headers: headers,
        credentials: 'same-origin',  // Important for session cookies
        body: JSON.stringify(body),
        signal: AbortSignal.timeout(30000)  // 30 second timeout
      }).catch(fetchError => {
        console.error(`Fetch error for ${url}:`, fetchError);
        if (fetchError.name === 'AbortError') {
          throw new Error('Request timeout - server took too long to respond');
        }
        throw new Error(`Network error: ${fetchError.message}`);
      });

      // Check if response is JSON before parsing
      const contentType = res.headers.get("content-type");
      if (!contentType || !contentType.includes("application/json")) {
        const text = await res.text();
        console.error(`Non-JSON response from ${url}:`, text.substring(0, 200));
        throw new Error(`Server returned ${res.status} ${res.statusText}. Response: ${text.substring(0, 100)}`);
      }

      const data = await res.json();
      if (!res.ok) {
        // Handle errors
        if (res.status === 401) {
          throw new Error('Unauthorized access');
        }
        const errorMsg = data.error || data.message || `HTTP ${res.status}: ${res.statusText}`;
        console.error(`API error response [${url}]:`, errorMsg);
        throw new Error(errorMsg);
      }
      return data;
    } catch (err) {
      // Suppress errors from blocked requests (browser extensions, ad blockers)
      if (err.message && (
        err.message.includes('Failed to fetch') && url.includes('amplitude') ||
        err.message.includes('ERR_BLOCKED_BY_CLIENT') ||
        err.message.includes('network error')
      )) {
        // Silently ignore blocked analytics/tracking requests
        return null;
      }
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
        credentials: 'same-origin',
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

  // Provider management
  getProviders() {
    return this.get("/api/providers");
  },

  selectProvider(mode) {
    return this.post("/api/providers/select", { provider_mode: mode });
  },

  // Performance metrics
  getPerformanceMetrics() {
    return this.get("/api/performance/metrics");
  },

  // Cache management
  clearCache() {
    return this.post("/api/cache/clear");
  },
};

// Export API for use in other modules
window.API = API;

// ============================================================================
// CONNECTION STATUS MANAGEMENT
// ============================================================================

function setConnectionStatus(label, color) {
  if (UI.headerConnection) {
    UI.headerConnection.textContent = `WebSocket: ${label}`;
  }
  // Logo doesn't need color change, status is shown via text
  if (UI.sidebarStatusLabel) {
    UI.sidebarStatusLabel.textContent = label;
  }
}

// ============================================================================
// SEARCH STATUS MANAGEMENT
// ============================================================================

function setSearchStatus(phase, message, progress, additionalData = {}) {
  if (!UI.statusPanel) return;

  UI.statusPanel.classList.remove("hidden");
  UI.statusSubtitle.textContent = message || "Processing...";

  // Ensure progress is between 0 and 100
  const clampedProgress = Math.max(0, Math.min(progress || 0, 100));

  // Update progress bar with smooth animation
  UI.statusProgressFill.style.width = `${clampedProgress}%`;
  UI.statusProgressFill.style.transition = "width 0.3s ease-in-out";

  // Update step indicators with new structure
  const phaseMap = {
    tor: "tor",
    searching: "searching",
    scraping: "scraping",
    processing: "processing",
    ai_analysis: "processing",  // Map ai_analysis to processing step
    completed: "completed",
    failed: "failed"
  };

  const currentStep = phaseMap[phase] || phase;
  const stepOrder = ["tor", "searching", "scraping", "processing", "completed"];
  const currentIndex = stepOrder.indexOf(currentStep);

  // Update step cards
  UI.statusSteps.querySelectorAll(".step-card").forEach((card) => {
    const stepPhase = card.getAttribute("data-phase");
    const stateSpan = card.querySelector(".step-state");
    if (!stateSpan || !stepPhase) return;

    // Remove all state classes
    card.classList.remove("active", "completed", "failed");

    if (stepPhase === currentStep) {
      stateSpan.textContent = "Active";
      card.classList.add("active");
    } else {
      const stepIndex = stepOrder.indexOf(stepPhase);

      if (stepIndex < currentIndex && currentIndex >= 0) {
        stateSpan.textContent = "✓ Complete";
        card.classList.add("completed");
      } else if (currentStep === "failed") {
        stateSpan.textContent = "Failed";
        card.classList.add("failed");
      } else {
        stateSpan.textContent = "Pending";
      }
    }
  });

  // Log additional data if available
  if (additionalData.results_count !== undefined) {
    console.log(`📊 Results found: ${additionalData.results_count}`);
  }
  if (additionalData.scraped_count !== undefined) {
    console.log(`📊 Sources scraped: ${additionalData.scraped_count}/${additionalData.total_sources || '?'}`);
  }
  if (additionalData.entities_count !== undefined) {
    console.log(`📊 Entities extracted: ${additionalData.entities_count}`);
  }
}

function clearSearchStatus() {
  if (!UI.statusPanel) return;
  UI.statusPanel.classList.add("hidden");

  if (UI.statusProgressFill) {
    UI.statusProgressFill.style.width = "0%";
  }
  if (UI.statusProgressLabel) {
    UI.statusProgressLabel.textContent = "0%";
  }
  if (UI.statusSubtitle) {
    UI.statusSubtitle.textContent = "";
  }

  // Reset all step cards
  if (UI.statusSteps) {
    UI.statusSteps.querySelectorAll(".step-card").forEach((card) => {
      card.classList.remove("active", "completed");
      const stateSpan = card.querySelector(".step-state");
      if (stateSpan) {
        stateSpan.textContent = "Pending";
      }
    });
  }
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
    news: UI.newsPanel,
    analytics: UI.analyticsPanel,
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

// Expose view switcher globally so keyboard-shortcuts module can use it
window.switchView = switchView;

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

    console.log("📤 Submitting search:", { query, mode, advanced });

    // Submit search to backend
    let res;
    try {
      res = await API.startSearch({ query, mode, advanced });
      console.log("✅ Search API response:", res);
    } catch (apiError) {
      console.error("❌ Search API error:", apiError);
      throw new Error(`Failed to submit search: ${apiError.message || 'Unknown error'}`);
    }

    // Validate response
    if (!res) {
      throw new Error("Empty response from server");
    }

    // Use search_id if available, otherwise fall back to job_id
    state.activeSearchId = res.search_id || res.job_id;
    state.activeJobId = res.job_id;

    if (!state.activeSearchId) {
      throw new Error("No search ID returned from server");
    }

    console.log("✅ Search queued successfully:", state.activeSearchId);
    Toast.success("Search queued successfully");

    // Smooth reveal and scroll to status panel with animation
    setTimeout(() => {
      if (UI.statusPanel) {
        // Add reveal animation
        UI.statusPanel.style.opacity = '0';
        UI.statusPanel.style.transform = 'translateY(30px)';

        requestAnimationFrame(() => {
          UI.statusPanel.style.transition = 'opacity 0.6s ease-out, transform 0.6s cubic-bezier(0.4, 0, 0.2, 1)';
          UI.statusPanel.style.opacity = '1';
          UI.statusPanel.style.transform = 'translateY(0)';
        });

        // Smooth scroll with offset
        const yOffset = -80;
        const element = UI.statusPanel;
        const y = element.getBoundingClientRect().top + window.pageYOffset + yOffset;

        window.scrollTo({
          top: y,
          behavior: 'smooth'
        });
      }
    }, 300);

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

    // Reset analytics for new search
    resetAnalytics();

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
        const { phase, progress, message, status, results_count, scraped_count, total_sources, entities_count, sources, performance_metrics, result } = event;

        // Update UI with all available data
        setSearchStatus(phase, message, progress || 0, {
          results_count,
          scraped_count,
          total_sources,
          entities_count,
          status
        });

        // Update real-time analytics
        const sourcesData = sources || result?.sources || event.sources || [];
        updateRealtimeAnalytics({
          results_count,
          scraped_count,
          total_sources,
          entities_count,
          sources: sourcesData,
          performance_metrics
        });

        // Handle completion
        if (phase === "completed" || status === "completed") {
          // Small delay to ensure final progress is shown
          setTimeout(() => {
            loadSearchResult(state.activeSearchId);
            // Clear search input after search completes
            if (UI.searchInput) {
              UI.searchInput.value = '';
              try {
                localStorage.removeItem('donna_search_draft');
              } catch (e) {
                // Ignore localStorage errors
              }
            }
          }, 500);
        }

        // Handle failures
        if (phase === "failed" || status === "failed") {
          Toast.error(message || "Search failed");
          clearSearchStatus();
        }
      },
    });

    // Join the search room to receive updates
    if (state.wsClient) {
      state.wsClient.joinSearchRoom(state.activeSearchId);
    }

  } catch (err) {
    console.error("❌ Search submission error:", err);
    console.error("Error details:", {
      message: err.message,
      stack: err.stack,
      name: err.name
    });
    
    // Provide user-friendly error messages
    let errorMsg = "Search failed. Please check your connection and try again.";
    if (err.message) {
      if (err.message.includes("Failed to fetch") || err.message.includes("network")) {
        errorMsg = "Network error. Please check your internet connection and ensure the server is running.";
      } else if (err.message.includes("404")) {
        errorMsg = "Server endpoint not found. Please check if the server is running correctly.";
      } else if (err.message.includes("500")) {
        errorMsg = "Server error occurred. Please try again later or check server logs.";
      } else {
        errorMsg = err.message;
      }
    }
    
    Toast.error(errorMsg);
    clearSearchStatus();
    
    // Show error in status panel if available
    if (UI.statusPanel) {
      UI.statusPanel.classList.remove("hidden");
      if (UI.statusSubtitle) {
        UI.statusSubtitle.textContent = `Error: ${errorMsg}`;
      }
      if (UI.statusProgressFill) {
        UI.statusProgressFill.style.width = "0%";
      }
    }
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
      // Check if search is still running
      if (status.status === 'running' || status.status === 'queued') {
        console.log("Search still in progress, will wait for completion");
        return;
      }
      // If completed but no result, show a message but still try to render
      console.warn("Search completed but result structure not found, attempting to render anyway");
    }

    // Always try to render, even if result structure is minimal
    if (status.result) {
      state.latestResult = status.result;
      renderReportView(status.result);
    } else {
      // Create a minimal result structure for display
      const minimalResult = {
        query: status.query || 'Unknown',
        mode: status.mode || 'both',
        search_id: searchId,
        statistics: { results_total: 0, scraped_sources_total: 0 },
        entities: { emails: [], domains: [], ips: [], hashes: [] },
        report: {
          executive_summary: `Search for "${status.query || 'Unknown'}" completed but no results were found. This may indicate that the search term is not present in indexed sources, or the search engines may have rate-limited the request.`,
          dark_web_findings: [],
          surface_web_findings: [{
            title: "No Results Found",
            summary: "The search did not return any results from the configured search engines.",
            evidence_snippet: "No sources were discovered during the search process.",
            source_ref: "DONNA AI Search System",
            confidence: "low"
          }]
        }
      };
      state.latestResult = minimalResult;
      renderReportView(minimalResult);
    }

    switchView("search");
    clearSearchStatus();
    refreshRecent();

    // Clear search input after results load
    if (UI.searchInput) {
      UI.searchInput.value = '';
      // Clear any saved draft
      try {
        localStorage.removeItem('donna_search_draft');
      } catch (e) {
        // Ignore localStorage errors
      }
    }

    Toast.success("Report generated successfully!");

  } catch (err) {
    console.error("❌ Failed to load search result:", err);

    // Enhanced error handling with user-friendly messages
    let errorMessage = "Failed to load report";
    if (err.message) {
      if (err.message.includes("404") || err.message.includes("not found")) {
        errorMessage = "Search result not found. It may have expired or been deleted.";
      } else if (err.message.includes("500") || err.message.includes("server error")) {
        errorMessage = "Server error occurred. Please try again later.";
      } else if (err.message.includes("network") || err.message.includes("fetch")) {
        errorMessage = "Network error. Please check your connection and try again.";
      } else {
        errorMessage = err.message;
      }
    }

    Toast.error(errorMessage);
    clearSearchStatus();

    // Show error in UI
    const reportPrimary = document.getElementById('report-primary');
    const reportSecondary = document.getElementById('report-secondary');
    if (reportPrimary && reportSecondary) {
      reportPrimary.innerHTML = `
        <div style="padding: 40px; text-align: center; background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 16px;">
          <div style="font-size: 48px; color: var(--error); margin-bottom: 16px;">
            <i class="fa-solid fa-exclamation-triangle"></i>
          </div>
          <h2 style="color: var(--text-primary); margin-bottom: 12px;">Error Loading Report</h2>
          <p style="color: var(--text-secondary); margin-bottom: 24px;">${errorMessage}</p>
          <button onclick="location.reload()" class="primary-button" style="padding: 12px 24px;">
            <i class="fa-solid fa-refresh"></i> Retry
          </button>
        </div>
      `;
      reportSecondary.innerHTML = '';
    }
  }
}

// Update report meta label with better spacing
if (UI.reportMetaLabel) {
  UI.reportMetaLabel.style.cssText = `
    font-size: 13px; 
    color: var(--text-muted);
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
    align-items: center;
  `;
}

// ============================================================================
// LOAD REPORT BY ID (Helper function)
// ============================================================================

// Make it globally accessible for onclick handlers in HTML
window.loadReportById = function (id) {
  switchView('search');
  loadSearchResult(id);
};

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
// LOAD ALL REPORTS VIEW
// ============================================================================

// Make loadAllReports globally accessible for onclick handlers
async function loadAllReports() {
  // Check for new reports list structure first
  const reportsList = document.getElementById('reports-list');

  if (reportsList) {
    // New structure
    try {
      reportsList.innerHTML = '<div style="text-align: center; padding: 20px;"><i class="fa-solid fa-spinner fa-spin" style="font-size: 24px; color: var(--orange-primary);"></i></div>';

      const history = await API.getHistory();
      const reports = history.items || [];

      if (reports.length === 0) {
        reportsList.innerHTML = `
          <div style="text-align: center; padding: 60px 20px; color: var(--text-secondary);">
            <i class="fa-solid fa-folder-open" style="font-size: 64px; margin-bottom: 20px; opacity: 0.3;"></i>
            <h3 style="font-size: 20px; margin-bottom: 8px; color: var(--text-primary);">No reports yet</h3>
            <p style="font-size: 14px;">Start a search to generate your first intelligence report.</p>
          </div>
        `;
        return;
      }

      // Load full report data for previews
      const reportsWithData = await Promise.all(
        reports.map(async (report) => {
          try {
            if (report.status === 'completed') {
              const status = await API.getSearchStatus(report.id);
              return { ...report, result: status.result };
            }
            return report;
          } catch (err) {
            return report;
          }
        })
      );

      reportsList.innerHTML = reportsWithData.map(report => {
        const date = new Date(report.created_at || report.timestamp);
        const statusColor = report.status === 'completed' ? 'var(--success)' :
          report.status === 'failed' ? 'var(--error)' :
            report.status === 'running' ? 'var(--orange-primary)' : 'var(--warning)';

        const result = report.result || {};
        const stats = result.statistics || {};
        const entities = result.entities?.summary || {};

        // Get preview summary
        const summary = result.report?.executive_summary || result.ai_report?.executive_summary || '';
        const preview = summary.length > 150 ? summary.substring(0, 150) + '...' : summary;

        return `
          <div class="report-card-enhanced" style="background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 16px; padding: 24px; cursor: pointer; transition: all 0.3s; position: relative; overflow: hidden;" 
               onclick="loadReportById('${report.id}')"
               onmouseenter="this.style.borderColor='var(--orange-primary)'; this.style.transform='translateY(-2px)'; this.style.boxShadow='0 8px 24px rgba(255, 107, 53, 0.2)'"
               onmouseleave="this.style.borderColor='var(--glass-border)'; this.style.transform='translateY(0)'; this.style.boxShadow='none'">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 16px;">
              <div style="flex: 1;">
                <h3 style="font-size: 20px; font-weight: 700; color: var(--text-primary); margin-bottom: 8px; display: flex; align-items: center; gap: 12px;">
                  <i class="fa-solid fa-file-lines" style="color: var(--orange-primary); font-size: 18px;"></i>
                  ${report.query || 'Untitled Search'}
                </h3>
                <div style="display: flex; gap: 16px; color: var(--text-secondary); font-size: 13px; margin-bottom: 12px; flex-wrap: wrap;">
                  <span style="display: flex; align-items: center; gap: 6px;">
                    <i class="fa-solid fa-layer-group"></i> ${(report.mode || 'both').toUpperCase()}
                  </span>
                  <span style="display: flex; align-items: center; gap: 6px;">
                    <i class="fa-solid fa-clock"></i> ${date.toLocaleDateString()} ${date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                  ${stats.scraped_sources_total ? `
                    <span style="display: flex; align-items: center; gap: 6px;">
                      <i class="fa-solid fa-database"></i> ${stats.scraped_sources_total} sources
                    </span>
                  ` : ''}
                </div>
              </div>
              <span style="padding: 6px 14px; background: ${statusColor}20; color: ${statusColor}; border-radius: 8px; font-size: 12px; font-weight: 600; text-transform: uppercase; white-space: nowrap;">
                ${report.status}
              </span>
            </div>
            
            ${preview ? `
              <div style="background: rgba(255, 255, 255, 0.03); border-left: 3px solid var(--orange-primary); padding: 12px; border-radius: 8px; margin-bottom: 16px;">
                <p style="color: var(--text-secondary); font-size: 14px; line-height: 1.6; margin: 0;">${preview}</p>
              </div>
            ` : ''}
            
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 12px; margin-top: 16px;">
              ${stats.results_total ? `
                <div style="text-align: center; padding: 12px; background: rgba(255, 107, 53, 0.1); border-radius: 8px;">
                  <div style="font-size: 20px; font-weight: 700; color: var(--orange-primary);">${stats.results_total}</div>
                  <div style="font-size: 11px; color: var(--text-secondary); text-transform: uppercase; margin-top: 4px;">Results</div>
                </div>
              ` : ''}
              ${entities.emails ? `
                <div style="text-align: center; padding: 12px; background: rgba(59, 130, 246, 0.1); border-radius: 8px;">
                  <div style="font-size: 20px; font-weight: 700; color: #3b82f6;">${entities.emails}</div>
                  <div style="font-size: 11px; color: var(--text-secondary); text-transform: uppercase; margin-top: 4px;">Emails</div>
                </div>
              ` : ''}
              ${entities.domains ? `
                <div style="text-align: center; padding: 12px; background: rgba(16, 185, 129, 0.1); border-radius: 8px;">
                  <div style="font-size: 20px; font-weight: 700; color: var(--success);">${entities.domains}</div>
                  <div style="font-size: 11px; color: var(--text-secondary); text-transform: uppercase; margin-top: 4px;">Domains</div>
                </div>
              ` : ''}
              ${entities.ips ? `
                <div style="text-align: center; padding: 12px; background: rgba(139, 92, 246, 0.1); border-radius: 8px;">
                  <div style="font-size: 20px; font-weight: 700; color: #8b5cf6;">${entities.ips}</div>
                  <div style="font-size: 11px; color: var(--text-secondary); text-transform: uppercase; margin-top: 4px;">IPs</div>
                </div>
              ` : ''}
            </div>
            
            <div style="margin-top: 16px; padding-top: 16px; border-top: 1px solid var(--glass-border); display: flex; justify-content: space-between; align-items: center;">
              <span style="color: var(--text-muted); font-size: 12px;">
                <i class="fa-solid fa-arrow-right"></i> Click to view full report
              </span>
              <button onclick="event.stopPropagation(); loadReportById('${report.id}');" 
                      style="padding: 6px 16px; background: var(--orange-primary); color: white; border: none; border-radius: 6px; font-size: 12px; font-weight: 600; cursor: pointer; transition: all 0.2s;"
                      onmouseenter="this.style.background='var(--orange-glow)'"
                      onmouseleave="this.style.background='var(--orange-primary)'">
                View Report
              </button>
            </div>
          </div>
        `;
      }).join('');

      // Update badge
      const badge = document.getElementById('reports-badge');
      if (badge) badge.textContent = reports.length;
    } catch (err) {
      console.error('Failed to load reports:', err);
      reportsList.innerHTML = `
        <div style="text-align: center; padding: 40px; color: var(--error);">
          <i class="fa-solid fa-exclamation-triangle" style="font-size: 48px; margin-bottom: 16px;"></i>
          <p>Failed to load reports. Please try again.</p>
          <button onclick="loadAllReports()" style="margin-top: 16px; padding: 10px 20px; background: var(--orange-primary); color: white; border: none; border-radius: 8px; cursor: pointer;">
            Retry
          </button>
        </div>
      `;
    }
    return;
  }

  // Fallback to old structure
  try {
    const history = await API.getHistory();
    const items = history.items || [];

    if (!UI.reportsPanel) return;

    const reportsContainer = UI.reportsPanel.querySelector('.reports-grid') || UI.reportsPanel;

    if (items.length === 0) {
      reportsContainer.innerHTML = `
        <div style="text-align: center; padding: 40px; color: var(--text-muted);">
          <i class="fa-solid fa-folder-open" style="font-size: 48px; margin-bottom: 16px; opacity: 0.5;"></i>
          <p>No reports found</p>
        </div>
      `;
      return;
    }

    const statusColors = {
      completed: 'var(--success)',
      running: 'var(--orange-primary)',
      queued: 'var(--warning)',
      failed: 'var(--error)'
    };

    reportsContainer.innerHTML = items.map((item) => {
      const timestamp = item.created_at || item.timestamp || item.completed_at;
      return `
        <div class="report-card glass" data-search-id="${item.id}" style="cursor: pointer; padding: 20px; border-radius: 12px;">
          <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 12px;">
            <h3 style="margin: 0; font-size: 16px;">${item.query || 'Untitled'}</h3>
            <span style="padding: 4px 12px; border-radius: 20px; font-size: 12px; background: ${statusColors[item.status] || 'var(--text-muted)'}20; color: ${statusColors[item.status] || 'var(--text-muted)'};">
              ${item.status || 'unknown'}
            </span>
          </div>
          <p style="color: var(--text-muted); font-size: 13px; margin: 0;">
            ${timestamp ? new Date(timestamp).toLocaleString() : 'Date unknown'}
          </p>
        </div>
      `;
    }).join('');

    // Add click handlers
    reportsContainer.querySelectorAll('.report-card[data-search-id]').forEach((card) => {
      card.addEventListener('click', () => {
        const id = card.getAttribute('data-search-id');
        if (id) loadSearchResult(id);
      });
    });

  } catch (err) {
    console.error('Failed to load reports:', err);
    Toast.error('Failed to load reports');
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

  // Enhanced search input keyboard handling
  if (UI.searchInput) {
    // Ctrl/Cmd + A - Select all text
    UI.searchInput.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'a') {
        // Let default behavior happen (select all)
        return;
      }

      // Delete - Clear search completely
      if (e.key === 'Delete' && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        UI.searchInput.value = '';
        Toast.info('Search cleared', 1500);
      }

      // Ctrl/Cmd + Backspace - Delete word
      if ((e.ctrlKey || e.metaKey) && e.key === 'Backspace') {
        e.preventDefault();
        const cursorPos = UI.searchInput.selectionStart;
        const text = UI.searchInput.value;
        const beforeCursor = text.substring(0, cursorPos);
        const afterCursor = text.substring(cursorPos);

        // Find last word boundary
        const lastSpace = beforeCursor.trimEnd().lastIndexOf(' ');
        const newText = beforeCursor.substring(0, lastSpace + 1) + afterCursor;

        UI.searchInput.value = newText;
        UI.searchInput.setSelectionRange(lastSpace + 1, lastSpace + 1);
      }

      // Ctrl/Cmd + Z - Undo (browser default)
      // Ctrl/Cmd + Y - Redo (browser default)

      // Ctrl/Cmd + X - Cut (browser default)
      // Ctrl/Cmd + C - Copy (browser default)
      // Ctrl/Cmd + V - Paste (browser default)

      // Arrow keys with Ctrl/Cmd - Jump to start/end
      if ((e.ctrlKey || e.metaKey) && e.key === 'ArrowLeft') {
        e.preventDefault();
        UI.searchInput.setSelectionRange(0, 0);
      }

      if ((e.ctrlKey || e.metaKey) && e.key === 'ArrowRight') {
        e.preventDefault();
        const len = UI.searchInput.value.length;
        UI.searchInput.setSelectionRange(len, len);
      }

      // Enter - Submit search
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        UI.searchForm?.dispatchEvent(new Event('submit'));
      }
    });

    // Real-time character counter (optional)
    UI.searchInput.addEventListener('input', (e) => {
      const length = e.target.value.length;
      if (length > 200) {
        Toast.warning('Search query is very long', 2000);
      }
    });

    // Show hint on focus
    UI.searchInput.addEventListener('focus', () => {
      if (!UI.searchInput.value) {
        Toast.info('💡 Tip: Press ⌘↵ to search quickly', 2500);
      }
    });
  }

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

  // Keyboard shortcuts button
  const keyboardShortcutsBtn = document.getElementById('keyboard-shortcuts-btn');
  if (keyboardShortcutsBtn) {
    keyboardShortcutsBtn.addEventListener('click', () => {
      showKeyboardShortcutsModal();
    });
  }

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
          await API.selectProvider(mode);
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
// CYBERSECURITY NEWS
// ============================================================================

let newsRefreshInterval = null;

async function loadCybersecurityNews() {
  const newsList = document.getElementById('news-list');
  const lastUpdate = document.getElementById('news-last-update');
  if (!newsList) return;

  try {
    // For now, use mock data. In production, this would call an API
    const mockNews = [
      {
        title: "Critical Zero-Day Exploit Discovered in Popular Web Framework",
        date: new Date().toISOString(),
        source: "Security Research Team",
        summary: "A newly discovered zero-day vulnerability allows remote code execution in millions of web applications. Immediate patching recommended.",
        severity: "critical",
        category: "Vulnerability"
      },
      {
        title: "Ransomware Group Targets Healthcare Sector",
        date: new Date(Date.now() - 3600000).toISOString(),
        source: "Threat Intelligence",
        summary: "A sophisticated ransomware campaign has targeted 15+ healthcare facilities, encrypting patient records and demanding cryptocurrency payments.",
        severity: "high",
        category: "Ransomware"
      },
      {
        title: "New Phishing Campaign Uses AI-Generated Content",
        date: new Date(Date.now() - 7200000).toISOString(),
        source: "Email Security",
        summary: "Attackers are leveraging AI to create highly convincing phishing emails that bypass traditional detection systems.",
        severity: "medium",
        category: "Phishing"
      },
      {
        title: "Supply Chain Attack Compromises Software Update Mechanism",
        date: new Date(Date.now() - 10800000).toISOString(),
        source: "Supply Chain Security",
        summary: "A malicious actor compromised the update server of a popular software vendor, distributing trojanized updates to thousands of users.",
        severity: "high",
        category: "Supply Chain"
      },
      {
        title: "IoT Botnet Expands to 2 Million Devices",
        date: new Date(Date.now() - 14400000).toISOString(),
        source: "Network Security",
        summary: "A massive botnet has infected over 2 million IoT devices worldwide, launching DDoS attacks and data exfiltration operations.",
        severity: "medium",
        category: "Botnet"
      }
    ];

    newsList.innerHTML = mockNews.map((news, index) => {
      const date = new Date(news.date);
      const severityColors = {
        critical: 'var(--error)',
        high: '#f59e0b',
        medium: 'var(--warning)',
        low: 'var(--text-secondary)'
      };

      return `
        <div class="news-item" style="background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 16px; padding: 24px; transition: all 0.3s;">
          <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 12px;">
            <div style="flex: 1;">
              <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 8px;">
                <span style="padding: 4px 12px; background: ${severityColors[news.severity]}20; color: ${severityColors[news.severity]}; border-radius: 6px; font-size: 12px; font-weight: 600; text-transform: uppercase;">
                  ${news.severity}
                </span>
                <span style="color: var(--text-secondary); font-size: 13px;">${news.category}</span>
              </div>
              <h3 style="font-size: 18px; font-weight: 600; margin-bottom: 8px; color: var(--text-primary);">${news.title}</h3>
            </div>
          </div>
          <p style="color: var(--text-secondary); line-height: 1.6; margin-bottom: 16px;">${news.summary}</p>
          <div style="display: flex; justify-content: space-between; align-items: center; font-size: 13px; color: var(--text-muted);">
            <span><i class="fa-solid fa-source"></i> ${news.source}</span>
            <span><i class="fa-solid fa-clock"></i> ${formatRelativeTime(date)}</span>
          </div>
        </div>
      `;
    }).join('');

    if (lastUpdate) {
      lastUpdate.textContent = `Last updated: ${new Date().toLocaleTimeString()}`;
    }
  } catch (err) {
    console.error('Failed to load cybersecurity news:', err);
    newsList.innerHTML = '<p style="color: var(--text-secondary);">Failed to load news. Please try again later.</p>';
  }
}

function formatRelativeTime(date) {
  const now = new Date();
  const diff = now - date;
  const minutes = Math.floor(diff / 60000);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);

  if (minutes < 1) return 'Just now';
  if (minutes < 60) return `${minutes}m ago`;
  if (hours < 24) return `${hours}h ago`;
  return `${days}d ago`;
}

function startNewsAutoRefresh() {
  // Clear existing interval
  if (newsRefreshInterval) {
    clearInterval(newsRefreshInterval);
  }

  // Load immediately
  loadCybersecurityNews();

  // Refresh every 2 hours (7200000 ms)
  newsRefreshInterval = setInterval(() => {
    loadCybersecurityNews();
    Toast.info('Cybersecurity news refreshed');
  }, 7200000);
}

// ============================================================================
// ANALYTICS & CHARTS
// ============================================================================

let chartInstances = {};

async function loadAnalytics() {
  try {
    // Load search history for analytics
    const history = await API.getHistory();

    // Update stats
    updateAnalyticsStats(history.items || []);

    // Create charts
    createActivityChart(history.items || []);
    createTypesChart(history.items || []);
    createPerformanceChart(history.items || []);
    createThreatsChart(history.items || []);
  } catch (err) {
    console.error('Failed to load analytics:', err);
  }
}

function updateAnalyticsStats(searches) {
  const total = searches.length;
  const completed = searches.filter(s => s.status === 'completed').length;
  const successRate = total > 0 ? Math.round((completed / total) * 100) : 0;

  // Calculate average time from completed searches
  let totalTime = 0;
  let timeCount = 0;
  searches.forEach(s => {
    if (s.status === 'completed' && s.created_at && s.completed_at) {
      const start = new Date(s.created_at);
      const end = new Date(s.completed_at);
      const duration = Math.round((end - start) / 1000); // seconds
      if (duration > 0) {
        totalTime += duration;
        timeCount++;
      }
    }
  });
  const avgTime = timeCount > 0 ? Math.round(totalTime / timeCount) : 0;

  // Count unique data sources from results
  const sourceSet = new Set();
  searches.forEach(s => {
    if (s.result) {
      const sources = s.result.sources || [];
      sources.forEach(src => {
        const url = src.link || src.url;
        if (url) {
          try {
            const domain = new URL(url).hostname;
            sourceSet.add(domain);
          } catch (e) {
            sourceSet.add(url);
          }
        }
      });
    }
  });

  document.getElementById('stat-total-searches').textContent = total;
  document.getElementById('stat-success-rate').textContent = `${successRate}%`;
  document.getElementById('stat-avg-time').textContent = `${avgTime}s`;
  document.getElementById('stat-data-sources').textContent = sourceSet.size || '0';
}

function createActivityChart(searches) {
  const canvas = document.getElementById('activity-chart');
  if (!canvas) return;

  // Set proper canvas dimensions
  const rect = canvas.getBoundingClientRect();
  canvas.width = rect.width * window.devicePixelRatio;
  canvas.height = 300 * window.devicePixelRatio;
  canvas.style.width = rect.width + 'px';
  canvas.style.height = '300px';

  const ctx = canvas.getContext('2d');
  ctx.scale(window.devicePixelRatio, window.devicePixelRatio);

  // Calculate actual activity for last 7 days
  const last7Days = Array.from({ length: 7 }, (_, i) => {
    const date = new Date();
    date.setDate(date.getDate() - (6 - i));
    date.setHours(0, 0, 0, 0);
    return date;
  });

  const counts = last7Days.map(date => {
    return searches.filter(s => {
      if (!s.created_at) return false;
      const searchDate = new Date(s.created_at);
      searchDate.setHours(0, 0, 0, 0);
      return searchDate.getTime() === date.getTime();
    }).length;
  });

  const dayLabels = last7Days.map(d => d.toLocaleDateString('en-US', { weekday: 'short' }));

  // Simple bar chart
  const max = Math.max(...counts, 1);
  const barWidth = canvas.width / last7Days.length;
  const barSpacing = barWidth * 0.2;

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  counts.forEach((count, i) => {
    const height = (count / max) * (canvas.height - 40);
    const x = i * barWidth + barSpacing;
    const y = canvas.height - height - 20;

    // Gradient
    const gradient = ctx.createLinearGradient(0, y, 0, canvas.height);
    gradient.addColorStop(0, 'rgba(255, 107, 53, 0.8)');
    gradient.addColorStop(1, 'rgba(255, 107, 53, 0.2)');

    ctx.fillStyle = gradient;
    ctx.fillRect(x, y, barWidth - barSpacing * 2, height);

    // Label
    ctx.fillStyle = 'var(--text-secondary)';
    ctx.font = '12px Inter';
    ctx.textAlign = 'center';
    ctx.fillText(dayLabels[i], x + (barWidth - barSpacing * 2) / 2, canvas.height - 5);
    ctx.fillText(count.toString(), x + (barWidth - barSpacing * 2) / 2, y - 5);
  });
}

function createTypesChart(searches) {
  const canvas = document.getElementById('types-chart');
  if (!canvas) return;

  // Set proper canvas dimensions
  const rect = canvas.getBoundingClientRect();
  canvas.width = rect.width * window.devicePixelRatio;
  canvas.height = 300 * window.devicePixelRatio;
  canvas.style.width = rect.width + 'px';
  canvas.style.height = '300px';

  const ctx = canvas.getContext('2d');
  ctx.scale(window.devicePixelRatio, window.devicePixelRatio);

  // Calculate actual search types from searches
  const types = { 'both': 0, 'dark': 0, 'surface': 0 };
  searches.forEach(s => {
    const mode = s.mode || 'both';
    if (types.hasOwnProperty(mode)) {
      types[mode]++;
    } else {
      types['both']++;
    }
  });

  const colors = ['#ff6b35', '#ff8c42', '#ffaa00'];
  const typeLabels = { 'both': 'Both', 'dark': 'Dark Web', 'surface': 'Surface Web' };

  let currentAngle = -Math.PI / 2;
  const total = Object.values(types).reduce((a, b) => a + b, 0);

  if (total === 0) {
    // Show empty state
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = 'var(--text-muted)';
    ctx.font = '14px Inter';
    ctx.textAlign = 'center';
    ctx.fillText('No data available', canvas.width / 2, canvas.height / 2);
    return;
  }

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  let colorIndex = 0;
  Object.entries(types).forEach(([type, value]) => {
    if (value === 0) return;

    const sliceAngle = (value / total) * 2 * Math.PI;
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const radius = Math.min(centerX, centerY) - 20;

    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.arc(centerX, centerY, radius, currentAngle, currentAngle + sliceAngle);
    ctx.closePath();
    ctx.fillStyle = colors[colorIndex % colors.length];
    ctx.fill();

    // Label
    const labelAngle = currentAngle + sliceAngle / 2;
    const labelX = centerX + Math.cos(labelAngle) * (radius * 0.7);
    const labelY = centerY + Math.sin(labelAngle) * (radius * 0.7);
    ctx.fillStyle = '#fff';
    ctx.font = 'bold 12px Inter';
    ctx.textAlign = 'center';
    ctx.fillText(typeLabels[type] || type, labelX, labelY);

    currentAngle += sliceAngle;
    colorIndex++;
  });
}

function createPerformanceChart(searches) {
  const canvas = document.getElementById('performance-chart');
  if (!canvas) return;

  // Set proper canvas dimensions
  const rect = canvas.getBoundingClientRect();
  canvas.width = rect.width * window.devicePixelRatio;
  canvas.height = 250 * window.devicePixelRatio;
  canvas.style.width = rect.width + 'px';
  canvas.style.height = '250px';

  const ctx = canvas.getContext('2d');
  ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
  const data = Array.from({ length: 12 }, () => Math.random() * 30 + 10);

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const max = Math.max(...data);
  const pointSpacing = canvas.width / (data.length - 1);

  ctx.strokeStyle = '#ff6b35';
  ctx.lineWidth = 3;
  ctx.beginPath();

  data.forEach((value, i) => {
    const x = i * pointSpacing;
    const y = canvas.height - (value / max) * (canvas.height - 40) - 20;

    if (i === 0) {
      ctx.moveTo(x, y);
    } else {
      ctx.lineTo(x, y);
    }

    // Point
    ctx.fillStyle = '#ff6b35';
    ctx.beginPath();
    ctx.arc(x, y, 4, 0, Math.PI * 2);
    ctx.fill();
  });

  ctx.stroke();
}

function createThreatsChart(searches) {
  const canvas = document.getElementById('threats-chart');
  if (!canvas) return;

  // Set proper canvas dimensions
  const rect = canvas.getBoundingClientRect();
  canvas.width = rect.width * window.devicePixelRatio;
  canvas.height = 250 * window.devicePixelRatio;
  canvas.style.width = rect.width + 'px';
  canvas.style.height = '250px';

  const ctx = canvas.getContext('2d');
  ctx.scale(window.devicePixelRatio, window.devicePixelRatio);

  // Calculate entity types from search results
  const entityCounts = {
    'Emails': 0,
    'Domains': 0,
    'IPs': 0,
    'Hashes': 0
  };

  searches.forEach(s => {
    if (s.result && s.result.entities) {
      const entities = s.result.entities;
      if (entities.emails && Array.isArray(entities.emails)) {
        entityCounts['Emails'] += entities.emails.length;
      } else if (entities.summary && entities.summary.emails) {
        entityCounts['Emails'] += entities.summary.emails;
      }

      if (entities.domains && Array.isArray(entities.domains)) {
        entityCounts['Domains'] += entities.domains.length;
      } else if (entities.summary && entities.summary.domains) {
        entityCounts['Domains'] += entities.summary.domains;
      }

      if (entities.ips && Array.isArray(entities.ips)) {
        entityCounts['IPs'] += entities.ips.length;
      } else if (entities.summary && entities.summary.ips) {
        entityCounts['IPs'] += entities.summary.ips;
      }

      if (entities.hashes && Array.isArray(entities.hashes)) {
        entityCounts['Hashes'] += entities.hashes.length;
      } else if (entities.summary && entities.summary.hashes) {
        entityCounts['Hashes'] += entities.summary.hashes;
      }
    }
  });

  // Filter out zero values and sort by count
  const threats = Object.entries(entityCounts)
    .filter(([_, count]) => count > 0)
    .sort(([_, a], [__, b]) => b - a)
    .slice(0, 5); // Top 5

  if (threats.length === 0) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = 'var(--text-muted)';
    ctx.font = '14px Inter';
    ctx.textAlign = 'center';
    ctx.fillText('No entity data available', canvas.width / 2, canvas.height / 2);
    return;
  }

  const colors = ['#ef4444', '#f59e0b', '#ff6b35', '#8b5cf6', '#64748b'];
  const total = threats.reduce((sum, [_, count]) => sum + count, 0);

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  const max = Math.max(...threats.map(([_, count]) => count));
  const barHeight = (canvas.height - 60) / threats.length;
  const barSpacing = 10;

  threats.forEach(([threat, value], i) => {
    const percentage = total > 0 ? Math.round((value / total) * 100) : 0;
    const barWidth = (value / max) * (canvas.width - 100);
    const y = i * (barHeight + barSpacing) + 20;

    ctx.fillStyle = colors[i % colors.length];
    ctx.fillRect(20, y, barWidth, barHeight - barSpacing);

    ctx.fillStyle = 'var(--text-primary)';
    ctx.font = '12px Inter';
    ctx.textAlign = 'left';
    ctx.fillText(threat, 25, y + barHeight / 2 + 4);

    ctx.textAlign = 'right';
    ctx.fillText(`${value} (${percentage}%)`, canvas.width - 20, y + barHeight / 2 + 4);
  });
}



// ============================================================================
// INITIALIZATION
// ============================================================================

async function init() {
  console.log("🚀 Initializing DONNA AI...");

  try {
    // Check if server is reachable
    try {
      const healthCheck = await fetch(`${API.baseURL}/diag/health`, {
        method: 'GET',
        credentials: 'same-origin',
        signal: AbortSignal.timeout(5000)
      }).catch(() => null);
      
      if (healthCheck && healthCheck.ok) {
        const health = await healthCheck.json();
        console.log("✅ Server health check:", health);
      } else {
        console.warn("⚠️ Server health check failed - continuing anyway");
      }
    } catch (healthError) {
      console.warn("⚠️ Could not perform health check:", healthError);
    }

    // Initialize visual effects
    initParticles();

    // Initialize theme
    ThemeManager.init(document.body);

    // Initialize real-time analytics
    initRealtimeAnalytics();

    // Initialize keyboard shortcuts
    initKeyboardShortcuts();
  } catch (initError) {
    console.error("❌ Initialization error:", initError);
    Toast.error("Some features may not work correctly. Please refresh the page.");
  }

  // Add comprehensive keyboard shortcuts
  document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + K - Quick search (focus search bar)
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
      e.preventDefault();
      switchView('home');
      UI.searchInput?.focus();
      UI.searchInput?.select(); // Select all text for easy replacement
      Toast.info('Quick search activated (⌘K)', 2000);
    }

    // Ctrl/Cmd + / - Show keyboard shortcuts help
    if ((e.ctrlKey || e.metaKey) && e.key === '/') {
      e.preventDefault();
      showKeyboardShortcutsModal();
    }

    // Escape - Clear search or close modals
    if (e.key === 'Escape') {
      if (state.activeView === 'search') {
        switchView('home');
      } else if (UI.searchInput === document.activeElement) {
        UI.searchInput.blur();
      }
      // Close export menu if open
      UI.exportMenu?.classList.add('hidden');
    }

    // Ctrl/Cmd + Enter - Submit search from anywhere
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      if (state.activeView === 'home' && UI.searchInput?.value.trim()) {
        e.preventDefault();
        UI.searchForm?.dispatchEvent(new Event('submit'));
      }
    }

    // Ctrl/Cmd + B - Toggle sidebar (future feature)
    if ((e.ctrlKey || e.metaKey) && e.key === 'b') {
      e.preventDefault();
      Toast.info('Sidebar toggle coming soon');
    }

    // Ctrl/Cmd + E - Export current report
    if ((e.ctrlKey || e.metaKey) && e.key === 'e') {
      if (state.activeView === 'search' && state.latestResult) {
        e.preventDefault();
        UI.reportExportButton?.click();
        Toast.info('Export menu opened (⌘E)');
      }
    }

    // Ctrl/Cmd + S - Save/bookmark report
    if ((e.ctrlKey || e.metaKey) && e.key === 's') {
      if (state.activeView === 'search') {
        e.preventDefault();
        UI.reportSave?.click();
      }
    }

    // Ctrl/Cmd + R - Rerun search
    if ((e.ctrlKey || e.metaKey) && e.key === 'r') {
      if (state.activeView === 'search' && state.latestResult) {
        e.preventDefault();
        UI.reportRerun?.click();
      }
    }

    // Alt + 1-5 - Quick navigation
    if (e.altKey && !e.ctrlKey && !e.metaKey) {
      const num = parseInt(e.key);
      if (num >= 1 && num <= 5) {
        e.preventDefault();
        const views = ['home', 'search', 'reports', 'news', 'analytics'];
        if (views[num - 1]) {
          switchView(views[num - 1]);
          Toast.info(`Switched to ${views[num - 1]}`, 1500);
        }
      }
    }
  });

  // Wire up event listeners
  wireNav();
  wireSearchControls();
  wireToolbar();

  // Wire up recent searches "View All" button
  UI.recentViewAll?.addEventListener("click", () => {
    switchView("reports");
    loadAllReports();
  });

  // Set current year in footer
  if (UI.toolbarYear) {
    UI.toolbarYear.textContent = new Date().getFullYear().toString();
  }

  // Set initial connection status
  setConnectionStatus("Initializing...", "var(--warning)");

  // Load recent searches
  refreshRecent();

  // Initialize news auto-refresh
  startNewsAutoRefresh();

  // Load analytics when analytics panel is viewed
  const analyticsNav = document.querySelector('[data-view="analytics"]');
  if (analyticsNav) {
    analyticsNav.addEventListener('click', () => {
      setTimeout(() => {
        // Initialize realtime analytics in analytics panel if not already done
        initRealtimeAnalytics();
        // Initialize analytics dashboard with charts
        initAnalyticsDashboard();
      }, 100);
    });
  }

  // Load reports when reports panel is viewed
  const reportsNav = document.querySelector('[data-view="reports"]');
  if (reportsNav) {
    reportsNav.addEventListener('click', () => {
      setTimeout(() => loadAllReports(), 100);
    });
  }

  // Refresh news button
  const refreshNewsBtn = document.getElementById('refresh-news-btn');
  if (refreshNewsBtn) {
    refreshNewsBtn.addEventListener('click', () => {
      loadCybersecurityNews();
      Toast.success('News refreshed');
    });
  }

  // Refresh reports button
  const refreshReportsBtn = document.getElementById('refresh-reports-btn');
  if (refreshReportsBtn) {
    refreshReportsBtn.addEventListener('click', () => {
      loadAllReports();
      Toast.success('Reports refreshed');
    });
  }

  // Initialize provider mode from localStorage or backend
  const storedMode = localStorage.getItem("donna_provider_mode");
  if (storedMode === "cloud" || storedMode === "local") {
    state.providerMode = storedMode;
  }

  // Fetch provider mode from backend
  try {
    const data = await API.getProviders();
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
      console.log("🔌 Socket.IO version:", window.io.version || 'unknown');
      setConnectionStatus("Ready", "var(--success)");
    } else {
      console.error("❌ Socket.IO library not loaded - real-time updates disabled");
      setConnectionStatus("Limited Mode", "var(--warning)");
      Toast.warning("Real-time updates unavailable", 4000);
    }
  }, 1000);

  // Initialize UI enhancements
  if (window.uiEnhancer) {
    console.log("✅ UI enhancements initialized");
  }

  console.log("✅ DONNA AI initialized successfully");
  
  // Expose loadAllReports globally for onclick handlers
  window.loadAllReports = loadAllReports;
}

// ============================================================================
// START APPLICATION
// ============================================================================

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", init);
} else {
  init();
}