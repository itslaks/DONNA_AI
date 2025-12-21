/**
 * Real-Time Analytics Dashboard
 * Displays live search metrics, relevance scores, and source quality indicators
 */

// Use global API object from app.js
const API = window.API || {
  get: async (path) => {
    const res = await fetch(`${window.location.origin}${path}`);
    return res.json();
  },
  getHistory: async () => {
    const res = await fetch(`${window.location.origin}/api/search/history`);
    return res.json();
  },
  getPerformanceMetrics: async () => {
    const res = await fetch(`${window.location.origin}/api/performance/metrics`);
    return res.json();
  }
};

// Analytics state
const analyticsState = {
  currentSearch: null,
  metrics: {
    resultsFound: 0,
    sourcesScraped: 0,
    totalSources: 0,
    entitiesExtracted: 0,
    avgRelevanceScore: 0,
    highRelevanceCount: 0,
    sources: []
  },
  updateInterval: null,
  updatePending: false,
  lastUpdateTime: 0
};

/**
 * Initialize real-time analytics panel
 */
export function initRealtimeAnalytics() {
  createAnalyticsPanel();
  setupAnalyticsStyles();
}

/**
 * Create analytics panel HTML structure
 */
function createAnalyticsPanel() {
  // Try to find analytics panel first (for analytics view)
  let analyticsPanel = document.getElementById('realtime-analytics');
  if (analyticsPanel) return; // Already exists
  
  const analyticsPage = document.getElementById('analytics-panel');
  if (analyticsPage) {
    // Create in analytics page
    analyticsPanel = document.createElement('div');
    analyticsPanel.id = 'realtime-analytics';
    analyticsPanel.className = 'realtime-analytics-panel';
    
    // Insert at the placeholder or after the header
    const placeholder = document.getElementById('realtime-analytics-placeholder');
    if (placeholder) {
      placeholder.replaceWith(analyticsPanel);
    } else {
      const header = analyticsPage.querySelector('h2');
      if (header && header.nextSibling) {
        analyticsPage.insertBefore(analyticsPanel, header.nextSibling);
      } else {
        analyticsPage.insertBefore(analyticsPanel, analyticsPage.firstChild?.nextSibling || null);
      }
    }
  } else {
    // Fallback to status panel if analytics panel doesn't exist yet
    const statusPanel = document.getElementById('status-panel');
    if (!statusPanel) return;
    
    analyticsPanel = document.createElement('div');
    analyticsPanel.id = 'realtime-analytics';
    analyticsPanel.className = 'realtime-analytics-panel';
    
    const statusContent = statusPanel.querySelector('.status-message-container');
    if (statusContent && statusContent.parentNode) {
      statusContent.parentNode.insertBefore(analyticsPanel, statusContent.nextSibling);
    }
  }

  analyticsPanel.innerHTML = `
    <div class="analytics-header">
      <h3><i class="fa-solid fa-chart-line"></i> Real-Time Analytics</h3>
      <button class="analytics-toggle" onclick="toggleAnalytics()">
        <i class="fa-solid fa-chevron-down"></i>
      </button>
    </div>
    <div class="analytics-content" id="analytics-content">
      <!-- Live Metrics Grid -->
      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-icon" style="background: rgba(255, 107, 53, 0.1);">
            <i class="fa-solid fa-list" style="color: var(--orange-primary);"></i>
          </div>
          <div class="metric-info">
            <div class="metric-label">Results Found</div>
            <div class="metric-value" id="metric-results">0</div>
          </div>
        </div>
        
        <div class="metric-card">
          <div class="metric-icon" style="background: rgba(16, 185, 129, 0.1);">
            <i class="fa-solid fa-download" style="color: var(--success);"></i>
          </div>
          <div class="metric-info">
            <div class="metric-label">Sources Scraped</div>
            <div class="metric-value" id="metric-scraped">0 / 0</div>
          </div>
        </div>
        
        <div class="metric-card">
          <div class="metric-icon" style="background: rgba(139, 92, 246, 0.1);">
            <i class="fa-solid fa-tags" style="color: #8b5cf6;"></i>
          </div>
          <div class="metric-info">
            <div class="metric-label">Entities Extracted</div>
            <div class="metric-value" id="metric-entities">0</div>
          </div>
        </div>
        
        <div class="metric-card">
          <div class="metric-icon" style="background: rgba(59, 130, 246, 0.1);">
            <i class="fa-solid fa-star" style="color: #3b82f6;"></i>
          </div>
          <div class="metric-info">
            <div class="metric-label">Avg Relevance</div>
            <div class="metric-value" id="metric-relevance">0.00</div>
          </div>
        </div>
      </div>
      
      <!-- Relevance Score Distribution -->
      <div class="relevance-chart-container">
        <h4><i class="fa-solid fa-chart-bar"></i> Relevance Score Distribution</h4>
        <div class="relevance-bars" id="relevance-bars">
          <div class="relevance-bar-group">
            <div class="relevance-label">High (0.7-1.0)</div>
            <div class="relevance-bar">
              <div class="relevance-fill" id="relevance-high" style="width: 0%; background: var(--success);"></div>
            </div>
            <span class="relevance-count" id="count-high">0</span>
          </div>
          <div class="relevance-bar-group">
            <div class="relevance-label">Medium (0.4-0.7)</div>
            <div class="relevance-bar">
              <div class="relevance-fill" id="relevance-medium" style="width: 0%; background: var(--orange-primary);"></div>
            </div>
            <span class="relevance-count" id="count-medium">0</span>
          </div>
          <div class="relevance-bar-group">
            <div class="relevance-label">Low (0.0-0.4)</div>
            <div class="relevance-bar">
              <div class="relevance-fill" id="relevance-low" style="width: 0%; background: var(--error);"></div>
            </div>
            <span class="relevance-count" id="count-low">0</span>
          </div>
        </div>
      </div>
      
      <!-- Top Sources by Relevance -->
      <div class="top-sources-container">
        <h4><i class="fa-solid fa-trophy"></i> Top Sources by Relevance</h4>
        <div class="sources-list" id="top-sources-list">
          <div class="no-sources">No sources yet. Waiting for search results...</div>
        </div>
      </div>
    </div>
  `;
}

/**
 * Update analytics with new data (throttled for performance)
 */
export function updateRealtimeAnalytics(data) {
  const {
    results_count = 0,
    scraped_count = 0,
    total_sources = 0,
    entities_count = 0,
    sources = []
  } = data;

  // Update metrics
  analyticsState.metrics.resultsFound = results_count;
  analyticsState.metrics.sourcesScraped = scraped_count;
  analyticsState.metrics.totalSources = total_sources || scraped_count;
  analyticsState.metrics.entitiesExtracted = entities_count;
  analyticsState.metrics.sources = sources || [];

  // Calculate average relevance
  if (sources && sources.length > 0) {
    const relevanceScores = sources
      .map(s => s.relevance_score || 0)
      .filter(score => score > 0);
    
    if (relevanceScores.length > 0) {
      const sum = relevanceScores.reduce((a, b) => a + b, 0);
      analyticsState.metrics.avgRelevanceScore = sum / relevanceScores.length;
      analyticsState.metrics.highRelevanceCount = relevanceScores.filter(s => s >= 0.7).length;
    }
  }

  // Throttle UI updates to reduce lag (max 10 updates per second)
  const now = Date.now();
  if (now - analyticsState.lastUpdateTime < 100) {
    if (!analyticsState.updatePending) {
      analyticsState.updatePending = true;
      setTimeout(() => {
        analyticsState.updatePending = false;
        analyticsState.lastUpdateTime = Date.now();
        requestAnimationFrame(() => {
          updateAnalyticsUI();
          updateRelevanceChart();
          updateTopSources();
        });
      }, 100);
    }
    return;
  }

  analyticsState.lastUpdateTime = now;
  requestAnimationFrame(() => {
    updateAnalyticsUI();
    updateRelevanceChart();
    updateTopSources();
  });
}

/**
 * Update analytics UI elements with improved formatting
 */
function updateAnalyticsUI() {
  const metrics = analyticsState.metrics;
  
  const resultsEl = document.getElementById('metric-results');
  const scrapedEl = document.getElementById('metric-scraped');
  const entitiesEl = document.getElementById('metric-entities');
  const relevanceEl = document.getElementById('metric-relevance');
  
  // Format numbers with better readability
  if (resultsEl) {
    const value = metrics.resultsFound;
    resultsEl.textContent = value >= 1000 ? `${(value / 1000).toFixed(1)}K` : value.toLocaleString();
  }
  
  if (scrapedEl) {
    const scraped = metrics.sourcesScraped;
    const total = metrics.totalSources || scraped;
    scrapedEl.textContent = `${scraped.toLocaleString()} / ${total.toLocaleString()}`;
  }
  
  if (entitiesEl) {
    const value = metrics.entitiesExtracted;
    entitiesEl.textContent = value >= 1000 ? `${(value / 1000).toFixed(1)}K` : value.toLocaleString();
  }
  
  if (relevanceEl) {
    const score = metrics.avgRelevanceScore;
    relevanceEl.textContent = score > 0 ? score.toFixed(2) : '0.00';
    // Color code based on score
    if (score >= 0.7) {
      relevanceEl.style.color = 'var(--success)';
    } else if (score >= 0.4) {
      relevanceEl.style.color = 'var(--orange-primary)';
    } else {
      relevanceEl.style.color = 'var(--error)';
    }
  }
}

/**
 * Update relevance score distribution chart
 */
function updateRelevanceChart() {
  const sources = analyticsState.metrics.sources || [];
  const relevanceScores = sources
    .map(s => s.relevance_score || 0)
    .filter(score => score > 0);
  
  const total = relevanceScores.length || 1;
  
  const high = relevanceScores.filter(s => s >= 0.7).length;
  const medium = relevanceScores.filter(s => s >= 0.4 && s < 0.7).length;
  const low = relevanceScores.filter(s => s < 0.4).length;
  
  const highPercent = (high / total) * 100;
  const mediumPercent = (medium / total) * 100;
  const lowPercent = (low / total) * 100;
  
  const highEl = document.getElementById('relevance-high');
  const mediumEl = document.getElementById('relevance-medium');
  const lowEl = document.getElementById('relevance-low');
  const countHigh = document.getElementById('count-high');
  const countMedium = document.getElementById('count-medium');
  const countLow = document.getElementById('count-low');
  
  if (highEl) highEl.style.width = `${highPercent}%`;
  if (mediumEl) mediumEl.style.width = `${mediumPercent}%`;
  if (lowEl) lowEl.style.width = `${lowPercent}%`;
  if (countHigh) countHigh.textContent = high;
  if (countMedium) countMedium.textContent = medium;
  if (countLow) countLow.textContent = low;
}

/**
 * Update top sources list
 */
function updateTopSources() {
  const sources = analyticsState.metrics.sources || [];
  const topSources = sources
    .filter(s => s.relevance_score !== undefined)
    .sort((a, b) => (b.relevance_score || 0) - (a.relevance_score || 0))
    .slice(0, 5);
  
  const listEl = document.getElementById('top-sources-list');
  if (!listEl) return;
  
  if (topSources.length === 0) {
    listEl.innerHTML = '<div class="no-sources">No sources yet. Waiting for search results...</div>';
    return;
  }
  
  // Use DocumentFragment for better performance
  const fragment = document.createDocumentFragment();
  const tempDiv = document.createElement('div');
  
  topSources.forEach((source, index) => {
    const score = source.relevance_score || 0;
    const scoreColor = score >= 0.7 ? 'var(--success)' : 
                      score >= 0.4 ? 'var(--orange-primary)' : 
                      'var(--error)';
    const scorePercent = (score * 100).toFixed(0);
    const title = (source.title || source.link || 'Untitled').substring(0, 60);
    const url = (source.link || '').substring(0, 80);
    
    tempDiv.innerHTML = `
      <div class="source-item">
        <div class="source-rank">#${index + 1}</div>
        <div class="source-info">
          <div class="source-title" title="${title}">${title}</div>
          <div class="source-url" title="${url}">${url}</div>
        </div>
        <div class="source-score">
          <div class="score-value" style="color: ${scoreColor};">${scorePercent}%</div>
          <div class="score-bar">
            <div class="score-fill" style="width: ${scorePercent}%; background: ${scoreColor};"></div>
          </div>
        </div>
      </div>
    `;
    fragment.appendChild(tempDiv.firstElementChild);
  });
  
  listEl.innerHTML = '';
  listEl.appendChild(fragment);
}

/**
 * Toggle analytics panel visibility
 */
window.toggleAnalytics = function() {
  const content = document.getElementById('analytics-content');
  const toggle = document.querySelector('.analytics-toggle i');
  if (content) {
    content.classList.toggle('collapsed');
    if (toggle) {
      toggle.classList.toggle('fa-chevron-down');
      toggle.classList.toggle('fa-chevron-up');
    }
  }
};

/**
 * Setup analytics panel styles
 */
function setupAnalyticsStyles() {
  if (document.getElementById('analytics-styles')) return;
  
  const style = document.createElement('style');
  style.id = 'analytics-styles';
  style.textContent = `
    .realtime-analytics-panel {
      margin-top: 24px;
      background: var(--glass-bg);
      backdrop-filter: blur(20px);
      border: 1px solid var(--glass-border);
      border-radius: 16px;
      padding: 24px;
      animation: slideDown 0.3s ease-out;
      max-width: 100%;
      box-sizing: border-box;
      will-change: transform;
    }
    
    @keyframes slideDown {
      from {
        opacity: 0;
        transform: translateY(-10px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }
    
    .analytics-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
    }
    
    .analytics-header h3 {
      font-size: 18px;
      font-weight: 600;
      color: var(--text-primary);
      display: flex;
      align-items: center;
      gap: 10px;
    }
    
    .analytics-toggle {
      background: transparent;
      border: 1px solid var(--glass-border);
      border-radius: 8px;
      padding: 8px 12px;
      color: var(--text-secondary);
      cursor: pointer;
      transition: all 0.3s;
    }
    
    .analytics-toggle:hover {
      background: rgba(255, 107, 53, 0.1);
      border-color: var(--orange-primary);
      color: var(--orange-primary);
    }
    
    .analytics-content {
      transition: all 0.3s ease;
      overflow: hidden;
      width: 100%;
      max-width: 100%;
      box-sizing: border-box;
    }
    
    .analytics-content.collapsed {
      max-height: 0;
      opacity: 0;
    }
    
    .metrics-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
      max-width: 100%;
    }
    
    @media (max-width: 768px) {
      .metrics-grid {
        grid-template-columns: repeat(2, 1fr);
      }
    }
    
    @media (max-width: 480px) {
      .metrics-grid {
        grid-template-columns: 1fr;
      }
    }
    
    .metric-card {
      background: rgba(17, 24, 39, 0.5);
      border: 1px solid var(--glass-border);
      border-radius: 12px;
      padding: 16px;
      display: flex;
      align-items: center;
      gap: 12px;
      transition: all 0.2s ease;
      min-width: 0;
      overflow: hidden;
    }
    
    .metric-card:hover {
      border-color: var(--orange-primary);
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(255, 107, 53, 0.2);
    }
    
    .metric-icon {
      width: 48px;
      height: 48px;
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
    }
    
    .metric-info {
      flex: 1;
    }
    
    .metric-label {
      font-size: 12px;
      color: var(--text-secondary);
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 4px;
    }
    
    .metric-value {
      font-size: 24px;
      font-weight: 700;
      color: var(--text-primary);
      line-height: 1.2;
      word-break: break-word;
    }
    
    .relevance-chart-container {
      background: rgba(17, 24, 39, 0.5);
      border: 1px solid var(--glass-border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 20px;
      max-width: 100%;
      box-sizing: border-box;
    }
    
    .top-sources-container {
      background: rgba(17, 24, 39, 0.5);
      border: 1px solid var(--glass-border);
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 20px;
      max-width: 100%;
      width: 100%;
      box-sizing: border-box;
      display: flex;
      flex-direction: column;
    }
    
    .sources-list {
      width: 100%;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    
    .relevance-chart-container h4,
    .top-sources-container h4 {
      font-size: 16px;
      font-weight: 600;
      color: var(--text-primary);
      margin-bottom: 16px;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    
    .relevance-bars {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    
    .relevance-bar-group {
      display: grid;
      grid-template-columns: 120px 1fr 60px;
      gap: 12px;
      align-items: center;
      min-width: 0;
    }
    
    @media (max-width: 600px) {
      .relevance-bar-group {
        grid-template-columns: 100px 1fr 50px;
        gap: 8px;
      }
    }
    
    .relevance-label {
      font-size: 13px;
      color: var(--text-secondary);
    }
    
    .relevance-bar {
      height: 24px;
      background: rgba(255, 255, 255, 0.05);
      border-radius: 12px;
      overflow: hidden;
      position: relative;
    }
    
    .relevance-fill {
      height: 100%;
      transition: width 0.3s ease;
      border-radius: 12px;
      will-change: width;
    }
    
    .relevance-count {
      font-size: 14px;
      font-weight: 600;
      color: var(--text-primary);
      text-align: right;
    }
    
    .source-item {
      display: grid;
      grid-template-columns: 40px 1fr 120px;
      gap: 16px;
      align-items: center;
      padding: 12px;
      background: rgba(255, 255, 255, 0.03);
      border-radius: 8px;
      border: 1px solid var(--glass-border);
      transition: all 0.2s ease;
      min-width: 0;
    }
    
    @media (max-width: 768px) {
      .source-item {
        grid-template-columns: 35px 1fr 100px;
        gap: 12px;
        padding: 10px;
      }
    }
    
    .source-item:hover {
      background: rgba(255, 107, 53, 0.05);
      border-color: var(--orange-primary);
    }
    
    .source-rank {
      width: 32px;
      height: 32px;
      border-radius: 8px;
      background: var(--orange-primary);
      color: white;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 14px;
    }
    
    .source-info {
      flex: 1;
      min-width: 0;
    }
    
    .source-title {
      font-size: 14px;
      font-weight: 600;
      color: var(--text-primary);
      margin-bottom: 4px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      min-width: 0;
    }
    
    .source-url {
      font-size: 12px;
      color: var(--text-secondary);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      min-width: 0;
    }
    
    .source-score {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 4px;
    }
    
    .score-value {
      font-size: 16px;
      font-weight: 700;
    }
    
    .score-bar {
      width: 100px;
      height: 6px;
      background: rgba(255, 255, 255, 0.1);
      border-radius: 3px;
      overflow: hidden;
    }
    
    .score-fill {
      height: 100%;
      transition: width 0.3s ease;
      will-change: width;
    }
    
    .no-sources {
      text-align: center;
      color: var(--text-secondary);
      padding: 20px;
      font-style: italic;
    }
  `;
  
  document.head.appendChild(style);
}

/**
 * Reset analytics for new search
 */
export function resetAnalytics() {
  analyticsState.metrics = {
    resultsFound: 0,
    sourcesScraped: 0,
    totalSources: 0,
    entitiesExtracted: 0,
    avgRelevanceScore: 0,
    highRelevanceCount: 0,
    sources: []
  };
  updateAnalyticsUI();
  updateRelevanceChart();
  updateTopSources();
}

