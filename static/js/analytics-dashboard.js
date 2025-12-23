/**
 * Analytics Dashboard Module
 * Provides comprehensive analytics visualization and data processing
 */

// Chart.js configuration
let activityChart = null;
let typesChart = null;
let performanceChart = null;
let threatsChart = null;

/**
 * Initialize analytics dashboard
 */
export function initAnalyticsDashboard() {
  console.log('📊 Initializing analytics dashboard...');
  setupChartJS();
  // Load data after Chart.js is ready
  setTimeout(() => {
    loadAnalyticsData();
  }, 100);
}

/**
 * Setup Chart.js library
 */
function setupChartJS() {
  // Check if Chart.js is already loaded (from CDN in HTML)
  if (typeof Chart !== 'undefined') {
    console.log('✅ Chart.js already loaded');
    return;
  }
  
  // Load Chart.js from CDN if not already loaded
  const script = document.createElement('script');
  script.src = 'https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js';
  script.onload = () => {
    console.log('✅ Chart.js loaded dynamically');
  };
  script.onerror = () => {
    console.error('❌ Failed to load Chart.js');
  };
  document.head.appendChild(script);
}

/**
 * Load analytics data from API
 */
async function loadAnalyticsData() {
  try {
    // Load search history with error handling
    let history = { items: [] };
    try {
      history = await window.API.getHistory();
      if (!history || !Array.isArray(history.items)) {
        history = { items: [] };
      }
    } catch (err) {
      console.warn('Failed to load search history:', err);
      history = { items: [] };
    }
    
    const reports = history.items || [];
    
    // Update stats cards with safe data
    try {
      updateStatsCards(reports);
    } catch (err) {
      console.error('Error updating stats cards:', err);
    }
    
    // Wait for Chart.js to be available, then create charts
    let checkChartJS = null;
    try {
      checkChartJS = setInterval(() => {
        if (typeof Chart !== 'undefined') {
          clearInterval(checkChartJS);
          console.log('📊 Creating charts with data...');
          try {
            createChartsWithData(reports);
          } catch (err) {
            console.error('Error creating charts:', err);
          }
        }
      }, 100);
      
      // Timeout after 5 seconds
      setTimeout(() => {
        if (checkChartJS) {
          clearInterval(checkChartJS);
        }
        if (typeof Chart !== 'undefined') {
          try {
            createChartsWithData(reports);
          } catch (err) {
            console.error('Error creating charts (timeout):', err);
          }
        } else {
          console.warn('⚠️ Chart.js not available, charts will not be created');
        }
      }, 5000);
    } catch (err) {
      console.error('Error setting up charts:', err);
    }
    
    // Load performance metrics if available
    try {
      const perfData = await window.API.getPerformanceMetrics();
      if (perfData && perfData.success) {
        try {
          updatePerformanceMetrics(perfData);
        } catch (err) {
          console.warn('Error updating performance metrics:', err);
        }
      }
    } catch (err) {
      console.warn('Performance metrics not available:', err);
    }
    
  } catch (err) {
    console.error('Failed to load analytics data:', err);
    // Show user-friendly error message
    const analyticsPanel = document.getElementById('analytics-panel');
    if (analyticsPanel) {
      const errorMsg = document.createElement('div');
      errorMsg.className = 'error-message';
      errorMsg.style.cssText = 'padding: 20px; background: rgba(255, 0, 0, 0.1); border: 1px solid rgba(255, 0, 0, 0.3); border-radius: 8px; color: var(--error); margin: 20px 0;';
      errorMsg.textContent = 'Failed to load analytics data. Please try refreshing the page.';
      analyticsPanel.insertBefore(errorMsg, analyticsPanel.firstChild);
    }
  }
}

/**
 * Update statistics cards with real data
 */
function updateStatsCards(reports) {
  const totalSearches = reports.length;
  const completedSearches = reports.filter(r => r.status === 'completed').length;
  const successRate = totalSearches > 0 ? Math.round((completedSearches / totalSearches) * 100) : 0;
  
  // Calculate average response time
  let totalTime = 0;
  let timeCount = 0;
  reports.forEach(report => {
    if (report.result && report.result.performance_metrics) {
      const duration = report.result.performance_metrics.total_duration_seconds;
      if (duration) {
        totalTime += duration;
        timeCount++;
      }
    }
  });
  const avgTime = timeCount > 0 ? Math.round(totalTime / timeCount) : 0;
  
  // Count total data sources
  let totalSources = 0;
  reports.forEach(report => {
    if (report.result && report.result.statistics) {
      totalSources += report.result.statistics.scraped_sources_total || 0;
    }
  });
  
  // Update DOM elements
  const totalEl = document.getElementById('stat-total-searches');
  const successEl = document.getElementById('stat-success-rate');
  const avgTimeEl = document.getElementById('stat-avg-time');
  const sourcesEl = document.getElementById('stat-data-sources');
  
  if (totalEl) {
    totalEl.textContent = totalSearches.toLocaleString();
    // Animate number
    animateValue(totalEl, 0, totalSearches, 1000);
  }
  
  if (successEl) {
    successEl.textContent = `${successRate}%`;
    animateValue(successEl, 0, successRate, 1000);
  }
  
  if (avgTimeEl) {
    avgTimeEl.textContent = `${avgTime}s`;
    animateValue(avgTimeEl, 0, avgTime, 1000);
  }
  
  if (sourcesEl) {
    sourcesEl.textContent = totalSources.toLocaleString();
    animateValue(sourcesEl, 0, totalSources, 1000);
  }
  
  // Update trend indicators
  updateTrendIndicators(reports);
}

/**
 * Animate numeric value
 */
function animateValue(element, start, end, duration) {
  const range = end - start;
  const increment = range / (duration / 16);
  let current = start;
  
  const timer = setInterval(() => {
    current += increment;
    if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
      current = end;
      clearInterval(timer);
    }
    const isFloat = element.textContent.includes('.');
    element.textContent = isFloat ? current.toFixed(1) : Math.round(current).toLocaleString();
  }, 16);
}

/**
 * Update trend indicators
 */
function updateTrendIndicators(reports) {
  // Calculate week-over-week growth
  const now = new Date();
  const lastWeek = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000);
  const thisWeek = reports.filter(r => new Date(r.created_at || r.timestamp) >= lastWeek).length;
  const prevWeek = reports.filter(r => {
    const date = new Date(r.created_at || r.timestamp);
    return date >= new Date(lastWeek.getTime() - 7 * 24 * 60 * 60 * 1000) && date < lastWeek;
  }).length;
  
  const growth = prevWeek > 0 ? Math.round(((thisWeek - prevWeek) / prevWeek) * 100) : 0;
  const trendEl = document.getElementById('stat-searches-trend');
  if (trendEl) {
    const sign = growth >= 0 ? '+' : '';
    trendEl.textContent = `${sign}${growth}% this week`;
    trendEl.parentElement.style.color = growth >= 0 ? 'var(--success)' : 'var(--error)';
  }
}

/**
 * Update performance metrics
 */
function updatePerformanceMetrics(perfData) {
  const stats = perfData.performance_stats || {};
  const recentMetrics = perfData.recent_metrics || [];
  
  // Update performance chart if available
  if (performanceChart && recentMetrics.length > 0) {
    updatePerformanceChart(recentMetrics);
  }
}

/**
 * Create charts with real data
 */
function createChartsWithData(reports) {
  // Prepare data
  const activityData = prepareActivityData(reports);
  const typesData = prepareTypesData(reports);
  const performanceData = preparePerformanceData(reports);
  const threatsData = prepareThreatsData(reports);
  
  // Create or update charts
  createActivityChart(activityData);
  createTypesChart(typesData);
  createPerformanceChart(performanceData);
  createThreatsChart(threatsData);
}

/**
 * Prepare activity data for last 7 days
 */
function prepareActivityData(reports) {
  const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  const data = new Array(7).fill(0);
  
  const now = new Date();
  reports.forEach(report => {
    const date = new Date(report.created_at || report.timestamp);
    const daysAgo = Math.floor((now - date) / (1000 * 60 * 60 * 24));
    if (daysAgo >= 0 && daysAgo < 7) {
      const dayIndex = (now.getDay() - daysAgo + 6) % 7; // Adjust for Monday start
      data[dayIndex]++;
    }
  });
  
  return { labels: days, data };
}

/**
 * Prepare search types data
 */
function prepareTypesData(reports) {
  const types = { 'dark': 0, 'surface': 0, 'both': 0 };
  
  reports.forEach(report => {
    const mode = report.mode || 'both';
    types[mode] = (types[mode] || 0) + 1;
  });
  
  const labels = Object.keys(types).filter(k => types[k] > 0);
  const data = labels.map(k => types[k]);
  const colors = {
    'dark': 'rgba(239, 68, 68, 0.8)',
    'surface': 'rgba(59, 130, 246, 0.8)',
    'both': 'rgba(255, 107, 53, 0.8)'
  };
  
  return {
    labels,
    data,
    colors: labels.map(k => colors[k] || 'rgba(255, 107, 53, 0.8)')
  };
}

/**
 * Prepare performance data
 */
function preparePerformanceData(reports) {
  const performance = [];
  
  reports.forEach(report => {
    if (report.result && report.result.performance_metrics) {
      const duration = report.result.performance_metrics.total_duration_seconds;
      if (duration) {
        performance.push({
          x: new Date(report.created_at || report.timestamp),
          y: duration
        });
      }
    }
  });
  
  // Sort by date
  performance.sort((a, b) => a.x - b.x);
  
  return performance;
}

/**
 * Prepare threats/entities data
 */
function prepareThreatsData(reports) {
  const categories = {
    'Emails': 0,
    'IPs': 0,
    'Domains': 0,
    'URLs': 0,
    'Cryptocurrency': 0,
    'Other': 0
  };
  
  reports.forEach(report => {
    if (report.result && report.result.entities) {
      const entities = report.result.entities.summary || {};
      categories['Emails'] += entities.emails || 0;
      categories['IPs'] += entities.ips || 0;
      categories['Domains'] += entities.domains || 0;
      categories['URLs'] += entities.urls || 0;
      categories['Cryptocurrency'] += entities.cryptocurrency || 0;
    }
  });
  
  const labels = Object.keys(categories).filter(k => categories[k] > 0);
  const data = labels.map(k => categories[k]);
  
  return { labels, data };
}

/**
 * Create activity chart
 */
function createActivityChart(data) {
  const ctx = document.getElementById('activity-chart');
  if (!ctx) {
    console.warn('⚠️ Activity chart canvas not found');
    return;
  }
  
  if (activityChart) {
    activityChart.destroy();
  }
  
  try {
    activityChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: data.labels,
        datasets: [{
          label: 'Searches per day',
          data: data.data,
          backgroundColor: 'rgba(255, 107, 53, 0.8)',
          borderColor: 'rgba(255, 107, 53, 1)',
          borderWidth: 2,
          borderRadius: 8,
          borderSkipped: false
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: {
          duration: 500,
          easing: 'easeOutQuad'
        },
        plugins: {
          title: {
            display: true,
            text: 'Search activity (last 7 days)',
            color: '#e2e8f0',
            font: { size: 14, weight: '600' },
            padding: { top: 4, bottom: 8 }
          },
          legend: {
            display: false
          },
          tooltip: {
            backgroundColor: 'rgba(17, 24, 39, 0.95)',
            titleColor: '#e2e8f0',
            bodyColor: '#e2e8f0',
            borderColor: 'rgba(255, 107, 53, 0.5)',
            borderWidth: 1,
            padding: 10
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            ticks: {
              color: '#94a3b8',
              stepSize: 1
            },
            grid: {
              color: 'rgba(148, 163, 184, 0.15)'
            }
          },
          x: {
            ticks: {
              color: '#94a3b8'
            },
            grid: {
              display: false
            }
          }
        }
      }
    });
  } catch (err) {
    console.error('❌ Error creating activity chart:', err);
  }
}

/**
 * Create types chart
 */
function createTypesChart(data) {
  const ctx = document.getElementById('types-chart');
  if (!ctx) {
    console.warn('⚠️ Types chart canvas not found');
    return;
  }
  
  if (typesChart) {
    typesChart.destroy();
  }
  
  if (data.labels.length === 0) {
    // Show empty state
    const ctx2d = ctx.getContext('2d');
    ctx2d.clearRect(0, 0, ctx.width, ctx.height);
    ctx2d.fillStyle = '#94a3b8';
    ctx2d.font = '14px Inter';
    ctx2d.textAlign = 'center';
    ctx2d.fillText('No search data available', ctx.width / 2, ctx.height / 2);
    return;
  }
  
  try {
    typesChart = new Chart(ctx, {
      type: 'doughnut',
      data: {
        labels: data.labels,
        datasets: [{
          data: data.data,
          backgroundColor: data.colors,
          borderColor: 'rgba(10, 14, 23, 1)',
          borderWidth: 2
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: {
          duration: 500,
          easing: 'easeOutQuad'
        },
        plugins: {
          title: {
            display: true,
            text: 'Search scope distribution',
            color: '#e2e8f0',
            font: { size: 14, weight: '600' },
            padding: { top: 4, bottom: 8 }
          },
          legend: {
            position: 'bottom',
            labels: {
              color: '#94a3b8',
              padding: 10,
              font: {
                size: 12
              }
            }
          },
          tooltip: {
            backgroundColor: 'rgba(17, 24, 39, 0.95)',
            titleColor: '#e2e8f0',
            bodyColor: '#e2e8f0',
            borderColor: 'rgba(255, 107, 53, 0.5)',
            borderWidth: 1,
            padding: 10
          }
        }
      }
    });
  } catch (err) {
    console.error('❌ Error creating types chart:', err);
  }
}

/**
 * Create performance chart
 */
function createPerformanceChart(data) {
  const ctx = document.getElementById('performance-chart');
  if (!ctx) {
    console.warn('⚠️ Performance chart canvas not found');
    return;
  }
  
  if (performanceChart) {
    performanceChart.destroy();
  }
  
  if (data.length === 0) {
    // Show empty state
    const ctx2d = ctx.getContext('2d');
    ctx2d.clearRect(0, 0, ctx.width, ctx.height);
    ctx2d.fillStyle = '#94a3b8';
    ctx2d.font = '14px Inter';
    ctx2d.textAlign = 'center';
    ctx2d.fillText('No performance data available', ctx.width / 2, ctx.height / 2);
    return;
  }
  
  try {
    performanceChart = new Chart(ctx, {
      type: 'line',
      data: {
        datasets: [{
          label: 'Response time (seconds)',
          data: data,
          borderColor: 'rgba(255, 107, 53, 1)',
          backgroundColor: 'rgba(255, 107, 53, 0.1)',
          borderWidth: 2,
          fill: true,
          tension: 0.35,
          pointRadius: 3,
          pointHoverRadius: 5,
          pointBackgroundColor: 'rgba(255, 107, 53, 1)'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: {
          duration: 500,
          easing: 'easeOutQuad'
        },
        plugins: {
          title: {
            display: true,
            text: 'Response time over time',
            color: '#e2e8f0',
            font: { size: 14, weight: '600' },
            padding: { top: 4, bottom: 8 }
          },
          legend: {
            display: false
          },
          tooltip: {
            backgroundColor: 'rgba(17, 24, 39, 0.95)',
            titleColor: '#e2e8f0',
            bodyColor: '#e2e8f0',
            borderColor: 'rgba(255, 107, 53, 0.5)',
            borderWidth: 1,
            padding: 10,
            callbacks: {
              title: (items) => {
                return new Date(items[0].parsed.x).toLocaleString();
              }
            }
          }
        },
        scales: {
          x: {
            ticks: {
              color: '#94a3b8',
              callback: function (value, index) {
                if (data[index]) {
                  return new Date(data[index].x).toLocaleDateString();
                }
                return '';
              }
            },
            grid: {
              color: 'rgba(148, 163, 184, 0.15)'
            }
          },
          y: {
            beginAtZero: true,
            ticks: {
              color: '#94a3b8'
            },
            grid: {
              color: 'rgba(148, 163, 184, 0.15)'
            }
          }
        }
      }
    });
  } catch (err) {
    console.error('❌ Error creating performance chart:', err);
  }
}

/**
 * Create threats chart
 */
function createThreatsChart(data) {
  const ctx = document.getElementById('threats-chart');
  if (!ctx) {
    console.warn('⚠️ Threats chart canvas not found');
    return;
  }
  
  if (threatsChart) {
    threatsChart.destroy();
  }
  
  if (data.labels.length === 0) {
    // Show "No data" message
    const ctx2d = ctx.getContext('2d');
    ctx2d.clearRect(0, 0, ctx.width, ctx.height);
    ctx2d.fillStyle = '#94a3b8';
    ctx2d.font = '14px Inter';
    ctx2d.textAlign = 'center';
    ctx2d.fillText('No entity data available', ctx.width / 2, ctx.height / 2);
    return;
  }
  
  try {
    const colors = [
      'rgba(255, 107, 53, 0.8)',
      'rgba(239, 68, 68, 0.8)',
      'rgba(59, 130, 246, 0.8)',
      'rgba(16, 185, 129, 0.8)',
      'rgba(139, 92, 246, 0.8)',
      'rgba(245, 158, 11, 0.8)'
    ];
  
    threatsChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels: data.labels,
        datasets: [{
          label: 'Entities found',
          data: data.data,
          backgroundColor: colors.slice(0, data.labels.length),
          borderColor: colors.slice(0, data.labels.length).map(c => c.replace('0.8', '1')),
          borderWidth: 2,
          borderRadius: 8
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: {
          duration: 500,
          easing: 'easeOutQuad'
        },
        plugins: {
          title: {
            display: true,
            text: 'Entities detected across reports',
            color: '#e2e8f0',
            font: { size: 14, weight: '600' },
            padding: { top: 4, bottom: 8 }
          },
          legend: {
            display: false
          },
          tooltip: {
            backgroundColor: 'rgba(17, 24, 39, 0.95)',
            titleColor: '#e2e8f0',
            bodyColor: '#e2e8f0',
            borderColor: 'rgba(255, 107, 53, 0.5)',
            borderWidth: 1,
            padding: 10
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            ticks: {
              color: '#94a3b8',
              stepSize: 1
            },
            grid: {
              color: 'rgba(148, 163, 184, 0.15)'
            }
          },
          x: {
            ticks: {
              color: '#94a3b8'
            },
            grid: {
              display: false
            }
          }
        }
      }
    });
  } catch (err) {
    console.error('❌ Error creating threats chart:', err);
  }
}

/**
 * Create empty charts (fallback) - not used, charts are created with data
 */
function createCharts() {
  // This function is kept for compatibility but charts are created with data in createChartsWithData
  console.log('📊 Charts will be created when data is loaded');
}

/**
 * Refresh analytics data
 */
export function refreshAnalytics() {
  loadAnalyticsData();
}

// Make refreshAnalytics globally accessible
window.refreshAnalytics = refreshAnalytics;

