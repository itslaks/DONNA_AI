export function renderReportView(result) {
  const reportPrimary = document.getElementById('report-primary');
  const reportSecondary = document.getElementById('report-secondary');
  const reportQueryLabel = document.getElementById('report-query-label');
  const reportMetaLabel = document.getElementById('report-meta-label');

  if (!reportPrimary || !reportSecondary) return;

  // Store query for highlighting
  const query = result.query || '';
  window.currentSearchQuery = query;

  // Update header
  if (reportQueryLabel) {
    reportQueryLabel.textContent = `Query: "${query || 'Unknown'}"`;
  }

  // Handle entities in both summary format and full format
  let entities = result.entities || {};
  if (entities.summary) {
    entities = { ...entities, ...entities.summary };
  }
  const stats = result.statistics || {};

  // Get entity counts (handle both number and array formats)
  const emailCount = typeof entities.emails === 'number' ? entities.emails : (entities.emails?.length || 0);
  const domainCount = typeof entities.domains === 'number' ? entities.domains : (entities.domains?.length || 0);
  const ipCount = typeof entities.ips === 'number' ? entities.ips : (entities.ips?.length || 0);

  if (reportMetaLabel) {
    reportMetaLabel.textContent = `Sources: ${stats.scraped_sources_total || 0} • Emails: ${emailCount} • Domains: ${domainCount} • IPs: ${ipCount}`;
  }

  // Render primary content - check both 'report' and 'ai_report' for compatibility
  const report = result.report || result.ai_report || {};

  reportPrimary.innerHTML = `
    <div class="report-section-block">
      <h2 class="section-heading">Executive Summary</h2>
      <div class="section-body">${highlightSearchTerms(report.executive_summary || 'No summary available.', query)}</div>
    </div>
    
    <div class="report-section-block" style="background: linear-gradient(135deg, rgba(255, 107, 53, 0.1) 0%, rgba(255, 107, 53, 0.05) 100%); border: 1px solid rgba(255, 107, 53, 0.2);">
      <h2 class="section-heading" style="display: flex; align-items: center; gap: 12px; color: var(--orange-primary);">
        <i class="fa-solid fa-mask" style="font-size: 20px;"></i>
        Dark Web Findings
        ${report.dark_web_findings && report.dark_web_findings.length > 0 ? `<span style="background: var(--orange-primary); color: white; padding: 2px 8px; border-radius: 12px; font-size: 12px; font-weight: 600;">${report.dark_web_findings.length}</span>` : ''}
      </h2>
      <div class="section-body">
        ${renderFindings(report.dark_web_findings, query)}
      </div>
    </div>
    
    <div class="report-section-block" style="background: linear-gradient(135deg, rgba(52, 152, 219, 0.1) 0%, rgba(52, 152, 219, 0.05) 100%); border: 1px solid rgba(52, 152, 219, 0.2);">
      <h2 class="section-heading" style="display: flex; align-items: center; gap: 12px; color: #3498db;">
        <i class="fa-solid fa-database" style="font-size: 20px;"></i>
        Deep Web Findings
        ${report.deep_web_findings && report.deep_web_findings.length > 0 ? `<span style="background: #3498db; color: white; padding: 2px 8px; border-radius: 12px; font-size: 12px; font-weight: 600;">${report.deep_web_findings.length}</span>` : ''}
      </h2>
      <div class="section-body">
        ${renderFindings(report.deep_web_findings || [], query)}
      </div>
    </div>
    
    <div class="report-section-block" style="background: linear-gradient(135deg, rgba(46, 204, 113, 0.1) 0%, rgba(46, 204, 113, 0.05) 100%); border: 1px solid rgba(46, 204, 113, 0.2);">
      <h2 class="section-heading" style="display: flex; align-items: center; gap: 12px; color: #2ecc71;">
        <i class="fa-solid fa-globe" style="font-size: 20px;"></i>
        Surface Web Findings
        ${report.surface_web_findings && report.surface_web_findings.length > 0 ? `<span style="background: #2ecc71; color: white; padding: 2px 8px; border-radius: 12px; font-size: 12px; font-weight: 600;">${report.surface_web_findings.length}</span>` : ''}
      </h2>
      <div class="section-body">
        ${renderFindings(report.surface_web_findings, query)}
      </div>
    </div>
    
    ${report.pattern_analysis && (report.pattern_analysis.timeline || report.pattern_analysis.source_map || report.pattern_analysis.entity_graph) ? `
    <div class="report-section-block">
      <h2 class="section-heading">Pattern Analysis</h2>
      <div class="section-body">
        ${renderPatternAnalysis(report.pattern_analysis)}
      </div>
    </div>
    ` : ''}
    
    ${result.findings && result.findings.length > 0 ? `
    <div class="report-section-block">
      <h2 class="section-heading">Key Findings</h2>
      <div class="section-body">
        ${renderFindings(result.findings, query)}
      </div>
    </div>
    ` : ''}
  `;

  // Render secondary sidebar with enhanced design
  reportSecondary.innerHTML = `
    <div class="report-section-block" style="background: linear-gradient(135deg, rgba(255, 107, 53, 0.08) 0%, rgba(255, 107, 53, 0.03) 100%); border: 1px solid rgba(255, 107, 53, 0.15);">
      <h3 class="section-heading" style="display: flex; align-items: center; gap: 10px; color: var(--orange-primary);">
        <i class="fa-solid fa-code-branch" style="font-size: 18px;"></i>
        Extracted Entities
      </h3>
      <div class="section-body">
        ${renderEntities(result.entities)}
      </div>
    </div>
    
    <div class="report-section-block" style="background: linear-gradient(135deg, rgba(52, 152, 219, 0.08) 0%, rgba(52, 152, 219, 0.03) 100%); border: 1px solid rgba(52, 152, 219, 0.15);">
      <h3 class="section-heading" style="display: flex; align-items: center; gap: 10px; color: #3498db;">
        <i class="fa-solid fa-chart-bar" style="font-size: 18px;"></i>
        Statistics
      </h3>
      <div class="section-body">
        ${renderStats(stats)}
      </div>
    </div>
    
    ${result.identifier_occurrences ? `
    <div class="report-section-block" style="background: linear-gradient(135deg, rgba(255, 193, 7, 0.12) 0%, rgba(255, 193, 7, 0.04) 100%); border: 1px solid rgba(255, 193, 7, 0.35);">
      <h3 class="section-heading" style="display: flex; align-items: center; gap: 10px; color: #f59e0b;">
        <i class="fa-solid fa-location-dot" style="font-size: 18px;"></i>
        Occurrences for this identifier
      </h3>
      <div class="section-body">
        ${renderIdentifierOccurrences(result.identifier_occurrences)}
      </div>
    </div>
    ` : ''}
    
    ${result.confidence ? `
    <div class="report-section-block" style="background: linear-gradient(135deg, rgba(46, 204, 113, 0.08) 0%, rgba(46, 204, 113, 0.03) 100%); border: 1px solid rgba(46, 204, 113, 0.15);">
      <h3 class="section-heading" style="display: flex; align-items: center; gap: 10px; color: #2ecc71;">
        <i class="fa-solid fa-shield-halved" style="font-size: 18px;"></i>
        Confidence Scores
      </h3>
      <div class="section-body">
        ${renderConfidenceScores(result.confidence)}
      </div>
    </div>
    ` : ''}
    
    ${result.sources && result.sources.length > 0 ? `
    <div class="report-section-block" style="background: linear-gradient(135deg, rgba(155, 89, 182, 0.08) 0%, rgba(155, 89, 182, 0.03) 100%); border: 1px solid rgba(155, 89, 182, 0.15); margin-top: 20px;">
      <h3 class="section-heading" style="display: flex; align-items: center; gap: 10px; color: #9b59b6;">
        <i class="fa-solid fa-list" style="font-size: 18px;"></i>
        All Sources (${result.sources.length})
      </h3>
      <div class="section-body" style="max-height: 600px; overflow-y: auto;">
        ${renderSourcesWithRelevance(result.sources, query)}
      </div>
    </div>
    ` : ''}
    
    <div class="report-section-block">
      <h3 class="section-heading">Top Sources by Relevance</h3>
      <div class="section-body">
        ${renderSourcesWithRelevance(result.sources || [], query)}
      </div>
    </div>
    
    ${result.sources && result.sources.some(s => s.threat_intel) ? `
    <div class="report-section-block">
      <h3 class="section-heading">Threat Intelligence</h3>
      <div class="section-body">
        ${renderThreatIntelligence(result.sources || [])}
      </div>
    </div>
    ` : ''}
    
    ${result.timeline && result.timeline.length > 0 ? `
    <div class="report-section-block">
      <h3 class="section-heading">Timeline</h3>
      <div class="section-body">
        ${renderTimeline(result.timeline)}
      </div>
    </div>
    ` : ''}
    
    ${result.recommendations && result.recommendations.length > 0 ? `
    <div class="report-section-block">
      <h3 class="section-heading">Recommendations</h3>
      <div class="section-body">
        ${renderRecommendations(result.recommendations)}
      </div>
    </div>
    ` : ''}
    
    ${result.report?.pattern_analysis ? `
    <div class="report-section-block">
      <h3 class="section-heading">Pattern Analysis</h3>
      <div class="section-body">
        ${renderPatternAnalysis(result.report.pattern_analysis)}
      </div>
    </div>
    ` : ''}
    
    ${result.performance_metrics ? `
    <div class="report-section-block">
      <h3 class="section-heading">Performance Metrics</h3>
      <div class="section-body">
        ${renderPerformanceMetrics(result.performance_metrics)}
      </div>
    </div>
    ` : ''}
  `;
}

// Function to highlight search terms in text
function highlightSearchTerms(text, query) {
  if (!text) return '';
  if (!query) return escapeHtml(text);

  const escapedText = escapeHtml(text);
  // Split query into terms, handling quotes and special characters
  const queryTerms = query.trim()
    .replace(/["']/g, '') // Remove quotes
    .split(/\s+/)
    .filter(term => term.length > 0)
    .map(term => term.toLowerCase());

  if (queryTerms.length === 0) return escapedText;

  let highlighted = escapedText;
  queryTerms.forEach(term => {
    if (term.length === 0) return;
    try {
      const regex = new RegExp(`(${escapeRegex(term)})`, 'gi');
      highlighted = highlighted.replace(regex, '<mark style="background: #ff6b35; color: white; padding: 2px 4px; border-radius: 3px; font-weight: 600;">$1</mark>');
    } catch (e) {
      // If regex fails, skip this term
      console.warn('Highlight regex error for term:', term, e);
    }
  });

  return highlighted;
}

function highlightSearchTermsTitle(text, query) {
  if (!text) return '';
  if (!query) return escapeHtml(text);

  const escapedText = escapeHtml(text);
  // Split query into terms, handling quotes and special characters
  const queryTerms = query.trim()
    .replace(/["']/g, '') // Remove quotes
    .split(/\s+/)
    .filter(term => term.length > 0)
    .map(term => term.toLowerCase());

  if (queryTerms.length === 0) return escapedText;

  let highlighted = escapedText;
  queryTerms.forEach(term => {
    if (term.length === 0) return;
    try {
      const regex = new RegExp(`(${escapeRegex(term)})`, 'gi');
      // Use a more visible black/white highlight with better contrast
      highlighted = highlighted.replace(regex, '<mark style="background: rgba(0, 0, 0, 0.5); color: #ffffff; padding: 2px 4px; border-radius: 3px; font-weight: 600; border: 1px solid rgba(255, 255, 255, 0.6); text-shadow: 0 1px 2px rgba(0, 0, 0, 0.7);">$1</mark>');
    } catch (e) {
      // If regex fails, skip this term
      console.warn('Highlight regex error for term:', term, e);
    }
  });

  return highlighted;
}

function highlightSearchTermsDescription(text, query) {
  if (!text) return '';
  if (!query) return escapeHtml(text);

  const escapedText = escapeHtml(text);
  // Split query into terms, handling quotes and special characters
  const queryTerms = query.trim()
    .replace(/["']/g, '') // Remove quotes
    .split(/\s+/)
    .filter(term => term.length > 0)
    .map(term => term.toLowerCase());

  if (queryTerms.length === 0) return escapedText;

  let highlighted = escapedText;
  queryTerms.forEach(term => {
    if (term.length === 0) return;
    try {
      const regex = new RegExp(`(${escapeRegex(term)})`, 'gi');
      highlighted = highlighted.replace(regex, '<mark style="background: #ff6b35; color: white; padding: 2px 4px; border-radius: 3px; font-weight: 600;">$1</mark>');
    } catch (e) {
      // If regex fails, skip this term
      console.warn('Highlight regex error for term:', term, e);
    }
  });

  return highlighted;
}

function escapeRegex(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function renderFindings(findings, query = '') {
  if (!findings || findings.length === 0) {
    return `
      <div style="padding: 40px; text-align: center; background: linear-gradient(135deg, rgba(255, 107, 53, 0.05) 0%, rgba(255, 107, 53, 0.02) 100%); border: 2px dashed rgba(255, 107, 53, 0.2); border-radius: 12px;">
        <i class="fa-solid fa-inbox" style="font-size: 48px; color: var(--text-muted); margin-bottom: 16px; opacity: 0.5;"></i>
        <p style="color: var(--text-muted); font-size: 16px; font-weight: 500; margin: 0;">No findings recorded.</p>
        <p style="color: var(--text-muted); font-size: 13px; margin-top: 8px; opacity: 0.7;">Try different search terms or expand your search parameters.</p>
      </div>
    `;
  }

  return findings.map((f, i) => {
    const confidence = f.confidence || 'medium';
    const confidenceColors = {
      'high': 'var(--success)',
      'medium': 'var(--orange-primary)',
      'low': 'var(--warning)'
    };
    const confidenceColor = confidenceColors[confidence] || 'var(--text-muted)';
    const relevanceScore = f.relevance_score || 0;
    const relevancePercent = (relevanceScore * 100).toFixed(0);

    // Get source type badge
    const sourceType = f.source_type || f.source_name || '';
    const sourceTypeColors = {
      'dark_web': { bg: 'rgba(255, 107, 53, 0.15)', border: 'rgba(255, 107, 53, 0.3)', icon: 'fa-mask', color: 'var(--orange-primary)' },
      'deep_web': { bg: 'rgba(52, 152, 219, 0.15)', border: 'rgba(52, 152, 219, 0.3)', icon: 'fa-database', color: '#3498db' },
      'surface_web': { bg: 'rgba(46, 204, 113, 0.15)', border: 'rgba(46, 204, 113, 0.3)', icon: 'fa-globe', color: '#2ecc71' }
    };
    const sourceStyle = sourceTypeColors[sourceType] || { bg: 'rgba(155, 89, 182, 0.15)', border: 'rgba(155, 89, 182, 0.3)', icon: 'fa-circle', color: '#9b59b6' };
    
    return `
    <div class="result-card-ultimate" style="margin-bottom: 20px; padding: 24px; background: linear-gradient(135deg, var(--glass-bg) 0%, rgba(18, 18, 26, 0.95) 100%); border: 1px solid var(--glass-border); border-radius: 16px; transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1); box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3); position: relative; overflow: hidden;" onmouseenter="this.style.transform='translateY(-4px)'; this.style.boxShadow='0 12px 40px rgba(255, 107, 53, 0.2)';" onmouseleave="this.style.transform='translateY(0)'; this.style.boxShadow='0 8px 32px rgba(0, 0, 0, 0.3)';">
      <div style="position: absolute; top: 0; left: 0; right: 0; height: 3px; background: linear-gradient(90deg, var(--orange-primary), #ff8c42);"></div>
      <div class="result-card-header" style="display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 16px; gap: 12px;">
        <div style="flex: 1;">
          <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
            ${sourceType ? `<span style="padding: 4px 10px; border-radius: 8px; font-size: 10px; background: ${sourceStyle.bg}; color: ${sourceStyle.color}; text-transform: uppercase; font-weight: 700; border: 1px solid ${sourceStyle.border}; display: inline-flex; align-items: center; gap: 4px;">
              <i class="fa-solid ${sourceStyle.icon}" style="font-size: 10px;"></i>
              ${sourceType.replace('_', ' ')}
            </span>` : ''}
            ${f.source_name ? `<span style="padding: 4px 10px; border-radius: 8px; font-size: 10px; background: rgba(155, 89, 182, 0.15); color: #9b59b6; font-weight: 600; border: 1px solid rgba(155, 89, 182, 0.3);">
              ${f.source_name}
            </span>` : ''}
          </div>
          <h4 style="margin: 0; color: var(--orange-primary); font-size: 18px; font-weight: 700; line-height: 1.4;">${i + 1}. ${highlightSearchTermsTitle(f.title || 'Untitled', query)}</h4>
        </div>
        <div class="result-card-meta" style="display: flex; align-items: center; gap: 8px; flex-shrink: 0;">
          ${relevanceScore > 0 ? `<div class="relevance-badge ${confidence === 'high' ? 'high' : confidence === 'medium' ? 'medium' : 'low'}" style="padding: 6px 12px; border-radius: 12px; font-size: 12px; font-weight: 700; display: flex; align-items: center; gap: 6px; background: linear-gradient(135deg, ${confidenceColor}20, ${confidenceColor}10); border: 1px solid ${confidenceColor}40;">
            <i class="fa-solid fa-star" style="color: ${confidenceColor};"></i>
            <span style="color: ${confidenceColor};">${relevancePercent}%</span>
          </div>` : ''}
          ${confidence ? `<span style="padding: 6px 12px; border-radius: 12px; font-size: 11px; background: ${confidenceColor}20; color: ${confidenceColor}; text-transform: uppercase; font-weight: 700; border: 1px solid ${confidenceColor}40; display: inline-flex; align-items: center; gap: 4px;">
            <i class="fa-solid ${confidence === 'high' ? 'fa-shield-halved' : confidence === 'medium' ? 'fa-circle-check' : 'fa-circle-info'}" style="font-size: 10px;"></i>
            ${confidence}
          </span>` : ''}
        </div>
      </div>
      <p style="margin-bottom: 16px; line-height: 1.8; color: var(--text-primary); font-size: 15px; font-weight: 400;">${highlightSearchTermsDescription(f.summary || '', query)}</p>
      ${f.evidence_snippet ? `<div class="result-card-snippet" style="padding: 16px; background: linear-gradient(135deg, rgba(255, 107, 53, 0.08) 0%, rgba(255, 107, 53, 0.03) 100%); border-left: 4px solid var(--orange-primary); border-radius: 8px; margin-bottom: 16px; position: relative;">
        <div style="position: absolute; top: 8px; right: 8px; opacity: 0.3;">
          <i class="fa-solid fa-quote-left" style="font-size: 24px; color: var(--orange-primary);"></i>
        </div>
        <p style="margin: 0; font-size: 14px; font-style: italic; color: var(--text-secondary); line-height: 1.7; padding-right: 32px;">${highlightSearchTermsDescription(f.evidence_snippet, query)}</p>
      </div>` : ''}
      ${f.source_ref && f.source_ref !== '#' && !f.source_ref.includes('deep_web') && !f.source_ref.includes('error') ? `<div class="result-card-url" style="display: flex; align-items: center; gap: 10px; padding: 12px 16px; background: linear-gradient(135deg, rgba(255, 107, 53, 0.1) 0%, rgba(255, 107, 53, 0.05) 100%); border-radius: 10px; margin-top: 12px; border: 1px solid rgba(255, 107, 53, 0.2); transition: all 0.3s;" onmouseenter="this.style.background='linear-gradient(135deg, rgba(255, 107, 53, 0.15) 0%, rgba(255, 107, 53, 0.08) 100%)';" onmouseleave="this.style.background='linear-gradient(135deg, rgba(255, 107, 53, 0.1) 0%, rgba(255, 107, 53, 0.05) 100%)';">
        <i class="fa-solid fa-link" style="color: var(--orange-primary); font-size: 16px;"></i>
        <strong style="color: var(--text-secondary); font-size: 13px; font-weight: 600;">Source:</strong> 
        <a href="${escapeHtml(f.source_ref)}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation();" style="color: var(--orange-primary); text-decoration: none; font-size: 13px; word-break: break-all; flex: 1; font-weight: 500; transition: all 0.3s;" onmouseenter="this.style.textDecoration='underline';" onmouseleave="this.style.textDecoration='none';">
          ${escapeHtml(f.source_ref.length > 60 ? f.source_ref.substring(0, 60) + '...' : f.source_ref)}
        </a>
        <i class="fa-solid fa-external-link" style="color: var(--orange-primary); font-size: 12px; opacity: 0.7;"></i>
      </div>` : ''}
    </div>
    `;
  }).join('');
}

function renderEntities(entities) {
  if (!entities) return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No entities extracted.</p>';

  // Handle both summary format and full format
  // If entities has a summary property, merge it
  let processedEntities = entities;
  if (entities.summary) {
    processedEntities = { ...entities, ...entities.summary };
  }

  // Handle both array and number formats
  const emails = Array.isArray(processedEntities.emails) ? processedEntities.emails :
    (typeof processedEntities.emails === 'number' ? [] : (processedEntities.emails || []));
  const domains = Array.isArray(processedEntities.domains) ? processedEntities.domains :
    (typeof processedEntities.domains === 'number' ? [] : (processedEntities.domains || []));
  const ips = Array.isArray(processedEntities.ips) ? processedEntities.ips :
    (typeof processedEntities.ips === 'number' ? [] : (processedEntities.ips || []));
  const hashes = Array.isArray(processedEntities.hashes) ? processedEntities.hashes :
    (typeof processedEntities.hashes === 'number' ? [] : (processedEntities.hashes || []));
  const urls = Array.isArray(processedEntities.urls) ? processedEntities.urls :
    (typeof processedEntities.urls === 'number' ? [] : (processedEntities.urls || []));

  let html = '';

  const renderEntityList = (items, type, icon, maxItems = 20) => {
    if (items.length === 0) return '';

    const typeClass = type.toLowerCase();
    return `
      <div style="margin-bottom: 20px;">
        <strong style="color: var(--orange-primary); display: flex; align-items: center; gap: 8px; margin-bottom: 12px; font-size: 14px;">
          <i class="${icon}"></i>
          <span>${type} <span style="color: var(--text-secondary); font-weight: 400;">(${items.length})</span></span>
        </strong>
        <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 8px;">
          ${items.slice(0, maxItems).map(item => {
      const displayText = item.length > 50 ? item.substring(0, 50) + '...' : item;
      return `
              <div class="entity-card-ultimate" onclick="copyToClipboard('${escapeHtml(item)}')" style="cursor: pointer;" data-tooltip="Click to copy">
                <span class="entity-type-badge ${typeClass}">${type.substring(0, 1)}</span>
                <span style="font-family: 'Courier New', monospace; font-size: 12px; word-break: break-all; color: var(--text-primary);">${escapeHtml(displayText)}</span>
                <i class="fa-solid fa-copy" style="float: right; color: var(--text-secondary); font-size: 11px; margin-top: 2px;"></i>
              </div>
            `;
    }).join('')}
        </div>
        ${items.length > maxItems ? `
          <div style="text-align: center; margin-top: 8px;">
            <button onclick="showAllEntities('${typeClass}', ${JSON.stringify(items).replace(/"/g, '&quot;')})" 
                    style="padding: 6px 16px; background: rgba(255, 107, 53, 0.1); border: 1px solid rgba(255, 107, 53, 0.3); border-radius: 8px; color: var(--orange-primary); font-size: 12px; font-weight: 600; cursor: pointer;">
              Show All ${items.length} ${type}
            </button>
          </div>
        ` : ''}
      </div>
    `;
  };

  // Extract additional entity types
  const macAddresses = Array.isArray(processedEntities.mac_addresses) ? processedEntities.mac_addresses :
    (typeof processedEntities.mac_addresses === 'number' ? [] : (processedEntities.mac_addresses || []));
  const bitcoinAddresses = Array.isArray(processedEntities.bitcoin_addresses) ? processedEntities.bitcoin_addresses :
    (typeof processedEntities.bitcoin_addresses === 'number' ? [] : (processedEntities.bitcoin_addresses || []));
  const ethereumAddresses = Array.isArray(processedEntities.ethereum_addresses) ? processedEntities.ethereum_addresses :
    (typeof processedEntities.ethereum_addresses === 'number' ? [] : (processedEntities.ethereum_addresses || []));
  const uuids = Array.isArray(processedEntities.uuids) ? processedEntities.uuids :
    (typeof processedEntities.uuids === 'number' ? [] : (processedEntities.uuids || []));

  html += renderEntityList(emails, 'Emails', 'fa-solid fa-envelope', 20);
  html += renderEntityList(domains, 'Domains', 'fa-solid fa-globe', 20);
  html += renderEntityList(ips, 'IP Addresses', 'fa-solid fa-network-wired', 20);
  html += renderEntityList(urls, 'URLs', 'fa-solid fa-link', 15);
  html += renderEntityList(hashes, 'Hashes', 'fa-solid fa-fingerprint', 10);
  html += renderEntityList(macAddresses, 'MAC Addresses', 'fa-solid fa-network-wired', 10);
  html += renderEntityList(bitcoinAddresses, 'Bitcoin Addresses', 'fa-solid fa-bitcoin', 10);
  html += renderEntityList(ethereumAddresses, 'Ethereum Addresses', 'fa-solid fa-coins', 10);
  html += renderEntityList(uuids, 'UUIDs', 'fa-solid fa-id-card', 10);

  return html || '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No entities found.</p>';
}

// Add function to show all entities in a modal
window.showAllEntities = function (type, items) {
  const modal = document.createElement('div');
  modal.style.cssText = `
    position: fixed; top: 0; left: 0; right: 0; bottom: 0;
    background: rgba(0, 0, 0, 0.8); backdrop-filter: blur(10px);
    z-index: 10000; display: flex; align-items: center; justify-content: center;
    padding: 20px;
  `;

  modal.innerHTML = `
    <div style="background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 16px; padding: 24px; max-width: 800px; max-height: 80vh; overflow-y: auto; width: 100%;">
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
        <h3 style="margin: 0; color: var(--orange-primary);">All ${type} (${items.length})</h3>
        <button onclick="this.closest('[style*=\"position: fixed\"]').remove()" 
                style="background: transparent; border: none; color: var(--text-secondary); font-size: 24px; cursor: pointer; padding: 0; width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; border-radius: 8px; transition: all 0.3s;"
                onmouseover="this.style.background='rgba(255,107,53,0.1)'; this.style.color='var(--orange-primary)'"
                onmouseout="this.style.background='transparent'; this.style.color='var(--text-secondary)'">
          <i class="fa-solid fa-times"></i>
        </button>
      </div>
      <div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px;">
        ${items.map(item => `
          <div class="entity-card-ultimate" onclick="copyToClipboard('${escapeHtml(item)}')" style="cursor: pointer;">
            <span class="entity-type-badge ${type}">${type.substring(0, 1)}</span>
            <span style="font-family: 'Courier New', monospace; font-size: 12px; word-break: break-all; color: var(--text-primary);">${escapeHtml(item)}</span>
            <i class="fa-solid fa-copy" style="float: right; color: var(--text-secondary); font-size: 11px;"></i>
          </div>
        `).join('')}
      </div>
    </div>
  `;

  modal.addEventListener('click', (e) => {
    if (e.target === modal) modal.remove();
  });

  document.body.appendChild(modal);
};

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function renderStats(stats) {
  const resultsTotal = stats.results_total || 0;
  const scrapedSources = stats.scraped_sources_total || 0;
  const tokens = stats.approx_total_tokens || 0;
  const entities = stats.entities || {};

  return `
    <div class="stat-card-ultimate" style="margin-bottom: 16px;">
      <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
        <div style="width: 48px; height: 48px; background: linear-gradient(135deg, rgba(255, 107, 53, 0.2), rgba(255, 140, 66, 0.1)); border-radius: 12px; display: flex; align-items: center; justify-content: center;">
          <i class="fa-solid fa-list" style="color: var(--orange-primary); font-size: 20px;"></i>
        </div>
        <div>
          <div style="font-size: 12px; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.5px;">Total Results</div>
          <div class="stat-value-ultimate">${resultsTotal}</div>
        </div>
      </div>
    </div>
    
    <div class="stat-card-ultimate" style="margin-bottom: 16px;">
      <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
        <div style="width: 48px; height: 48px; background: linear-gradient(135deg, rgba(16, 185, 129, 0.2), rgba(16, 185, 129, 0.1)); border-radius: 12px; display: flex; align-items: center; justify-content: center;">
          <i class="fa-solid fa-download" style="color: var(--success); font-size: 20px;"></i>
        </div>
        <div>
          <div style="font-size: 12px; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.5px;">Scraped Sources</div>
          <div class="stat-value-ultimate">${scrapedSources}</div>
        </div>
      </div>
    </div>
    
    <div class="stat-card-ultimate" style="margin-bottom: 16px;">
      <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
        <div style="width: 48px; height: 48px; background: linear-gradient(135deg, rgba(139, 92, 246, 0.2), rgba(139, 92, 246, 0.1)); border-radius: 12px; display: flex; align-items: center; justify-content: center;">
          <i class="fa-solid fa-database" style="color: #8b5cf6; font-size: 20px;"></i>
        </div>
        <div>
          <div style="font-size: 12px; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.5px;">Approx Tokens</div>
          <div class="stat-value-ultimate">${tokens.toLocaleString()}</div>
        </div>
      </div>
    </div>
    
    ${(() => {
      // Get entity counts (handle both number and array formats)
      const emailCount = typeof entities.emails === 'number' ? entities.emails : (entities.emails?.length || 0);
      const domainCount = typeof entities.domains === 'number' ? entities.domains : (entities.domains?.length || 0);
      const ipCount = typeof entities.ips === 'number' ? entities.ips : (entities.ips?.length || 0);
      const hashCount = typeof entities.hashes === 'number' ? entities.hashes : (entities.hashes?.length || 0);

      if (emailCount === 0 && domainCount === 0 && ipCount === 0 && hashCount === 0) {
        return '';
      }

      return `
    <div class="stat-card-ultimate">
      <div style="font-size: 12px; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 12px;">Entity Summary</div>
      <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px;">
        ${emailCount > 0 ? `<div style="text-align: center; padding: 12px; background: rgba(59, 130, 246, 0.1); border-radius: 8px; border: 1px solid rgba(59, 130, 246, 0.2);">
          <div style="font-size: 20px; font-weight: 700; color: #3b82f6;">${emailCount}</div>
          <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Emails</div>
        </div>` : ''}
        ${domainCount > 0 ? `<div style="text-align: center; padding: 12px; background: rgba(16, 185, 129, 0.1); border-radius: 8px; border: 1px solid rgba(16, 185, 129, 0.2);">
          <div style="font-size: 20px; font-weight: 700; color: var(--success);">${domainCount}</div>
          <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Domains</div>
        </div>` : ''}
        ${ipCount > 0 ? `<div style="text-align: center; padding: 12px; background: rgba(139, 92, 246, 0.1); border-radius: 8px; border: 1px solid rgba(139, 92, 246, 0.2);">
          <div style="font-size: 20px; font-weight: 700; color: #8b5cf6;">${ipCount}</div>
          <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">IPs</div>
        </div>` : ''}
        ${hashCount > 0 ? `<div style="text-align: center; padding: 12px; background: rgba(255, 107, 53, 0.1); border-radius: 8px; border: 1px solid rgba(255, 107, 53, 0.2);">
          <div style="font-size: 20px; font-weight: 700; color: var(--orange-primary);">${hashCount}</div>
          <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Hashes</div>
        </div>` : ''}
      </div>
    </div>
    `;
    })()}
  `;
}

function renderIdentifierOccurrences(occurrences) {
  if (!occurrences || typeof occurrences !== 'object') {
    return '<p style="color: var(--text-muted); padding: 12px 0;">No identifier occurrence data available.</p>';
  }

  const identifier = occurrences.identifier || '';
  const type = occurrences.type || 'identifier';
  const total = occurrences.total_matches || 0;
  const bySource = Array.isArray(occurrences.by_source) ? occurrences.by_source : [];

  if (!identifier || total === 0 || bySource.length === 0) {
    return '<p style="color: var(--text-muted); padding: 12px 0;">No occurrences were detected for this identifier.</p>';
  }

  const typeLabelMap = {
    email: 'Email address',
    ip: 'IP address',
    domain: 'Domain',
    username: 'Username',
    company: 'Company / organisation',
    hash: 'Hash',
    crypto_btc: 'Bitcoin address',
    crypto_eth: 'Ethereum address'
  };

  const typeLabel = typeLabelMap[type] || 'Identifier';

  const headerHtml = `
    <div style="margin-bottom: 10px;">
      <div style="font-size: 12px; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;">
        ${escapeHtml(typeLabel)}
      </div>
      <div style="font-family: 'JetBrains Mono', monospace; font-size: 13px; word-break: break-all; color: var(--text-primary); padding: 8px 10px; border-radius: 8px; background: rgba(255, 193, 7, 0.08); border: 1px solid rgba(255, 193, 7, 0.4); display: flex; align-items: center; justify-content: space-between; gap: 8px;">
        <span>${escapeHtml(identifier)}</span>
        <button onclick="copyToClipboard('${escapeHtml(identifier)}')" style="border: none; background: transparent; color: var(--text-secondary); cursor: pointer; font-size: 14px;">
          <i class="fa-solid fa-copy"></i>
        </button>
      </div>
      <div style="margin-top: 6px; font-size: 12px; color: var(--text-secondary);">
        Found in <strong>${total}</strong> result${total === 1 ? '' : 's'} across <strong>${bySource.length}</strong> source${bySource.length === 1 ? '' : 's'}.
      </div>
    </div>
  `;

  const sourcesHtml = bySource.map((src) => {
    const count = src.count || 0;
    const name = src.display_name || src.source || 'Unknown source';
    const urls = Array.isArray(src.example_urls) ? src.example_urls : [];

    return `
      <div style="margin-bottom: 10px; padding: 10px 12px; border-radius: 8px; background: rgba(255, 193, 7, 0.04); border: 1px solid rgba(255, 193, 7, 0.22);">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
          <span style="font-size: 13px; font-weight: 600; color: var(--text-primary);">${escapeHtml(name)}</span>
          <span style="font-size: 12px; color: var(--text-secondary);">
            ${count} match${count === 1 ? '' : 'es'}
          </span>
        </div>
        ${urls.length > 0 ? `
          <ul style="margin: 4px 0 0; padding-left: 16px; list-style: disc; max-height: 120px; overflow-y: auto;">
            ${urls.map(u => `
              <li style="font-size: 11px; margin-bottom: 2px;">
                <a href="${escapeHtml(u)}" target="_blank" rel="noopener noreferrer" style="color: var(--orange-primary); text-decoration: none;">
                  ${escapeHtml(u.length > 80 ? u.substring(0, 80) + '…' : u)}
                </a>
              </li>
            `).join('')}
          </ul>
        ` : ''}
      </div>
    `;
  }).join('');

  return headerHtml + sourcesHtml;
}

function renderSourcesWithRelevance(sources, query = '') {
  if (!sources || sources.length === 0) {
    return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No sources available.</p>';
  }

  // Sort by relevance score if available
  const sortedSources = [...sources].sort((a, b) => {
    const scoreA = a.relevance_score || 0;
    const scoreB = b.relevance_score || 0;
    return scoreB - scoreA;
  });

  // Show top 20 sources with relevance scores (increased from 10)
  const topSources = sortedSources.slice(0, 20);

  return topSources.map((source, index) => {
    const score = source.relevance_score || 0;
    const scorePercent = (score * 100).toFixed(0);
    const relevanceClass = score >= 0.7 ? 'high' : score >= 0.4 ? 'medium' : 'low';
    const scoreColor = score >= 0.7 ? 'var(--success)' :
      score >= 0.4 ? 'var(--orange-primary)' :
        'var(--warning)';
    const title = source.title || source.link || 'Untitled';
    const url = source.link || source.url || '';
    const snippet = source.snippet || source.content_preview || '';
    const cardId = `result-card-${index}`;
    const sourceId = `source-${index}`;

    return `
      <div class="result-card-ultimate" id="${cardId}" data-index="${index}" style="margin-bottom: 16px; padding: 18px; background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 12px; transition: all 0.3s;">
        <div class="result-card-header" style="display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 12px; gap: 12px;">
          <h3 class="result-card-title" style="margin: 0; color: var(--orange-primary); flex: 1; font-size: 15px; font-weight: 600; line-height: 1.4;">${index + 1}. ${highlightSearchTermsTitle(title, query)}</h3>
          <div class="result-card-meta" style="display: flex; align-items: center; gap: 8px; flex-shrink: 0;">
            <div class="relevance-badge ${relevanceClass}" style="padding: 4px 10px; border-radius: 12px; font-size: 11px; font-weight: 600; display: flex; align-items: center; gap: 4px; background: ${scoreColor}20; color: ${scoreColor}; border: 1px solid ${scoreColor}40;">
              <i class="fa-solid fa-star"></i>
              <span>${scorePercent}%</span>
            </div>
            <button class="expand-toggle" onclick="toggleResultCard('${cardId}')" aria-label="Expand result" style="background: transparent; border: 1px solid var(--glass-border); color: var(--text-secondary); padding: 6px 10px; border-radius: 6px; cursor: pointer; transition: all 0.3s;">
              <i class="fa-solid fa-chevron-down expand-icon"></i>
            </button>
          </div>
        </div>
        ${url ? `<div class="result-card-url" style="display: flex; align-items: center; gap: 8px; padding: 8px 12px; background: rgba(255, 107, 53, 0.05); border-radius: 6px; margin-bottom: 10px;">
          <i class="fa-solid fa-link" style="color: var(--orange-primary);"></i>
          <a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation();" style="color: var(--orange-primary); text-decoration: none; font-size: 12px; word-break: break-all; flex: 1;">
            ${escapeHtml(url)}
          </a>
        </div>` : ''}
        ${snippet ? `<div class="result-card-snippet" style="padding: 12px; background: rgba(255, 107, 53, 0.03); border-left: 3px solid var(--orange-primary); border-radius: 6px; margin-bottom: 10px;">
          <p style="margin: 0; font-size: 13px; line-height: 1.6; color: var(--text-primary);">${highlightSearchTermsDescription(snippet.substring(0, 200), query)}${snippet.length > 200 ? '...' : ''}</p>
        </div>` : ''}
        <div class="result-card-expanded" style="display: none; margin-top: 12px; padding-top: 12px; border-top: 1px solid rgba(255, 107, 53, 0.1);">
          ${snippet && snippet.length > 200 ? `<div class="result-card-snippet" style="padding: 12px; background: rgba(255, 107, 53, 0.03); border-left: 3px solid var(--orange-primary); border-radius: 6px; margin-bottom: 12px;">
            <p style="margin: 0; font-size: 13px; line-height: 1.6; color: var(--text-primary);">${highlightSearchTermsDescription(snippet.substring(200), query)}</p>
          </div>` : ''}
          ${source.threat_intel && Object.keys(source.threat_intel).length > 0 ? renderSourceThreatIntel(source.threat_intel) : ''}
          <div id="${sourceId}-ai-actions" style="margin-bottom: 12px;"></div>
          <div style="display: flex; gap: 8px; flex-wrap: wrap;">
            <a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer" 
               style="display: inline-flex; align-items: center; gap: 6px; padding: 8px 16px; background: rgba(255, 107, 53, 0.1); border: 1px solid rgba(255, 107, 53, 0.3); border-radius: 8px; color: var(--orange-primary); text-decoration: none; font-size: 13px; font-weight: 600; transition: all 0.3s;">
              <i class="fa-solid fa-external-link"></i>
              Visit Source
            </a>
            <button onclick="copyToClipboard('${escapeHtml(url)}')" 
                    style="display: inline-flex; align-items: center; gap: 6px; padding: 8px 16px; background: rgba(255, 255, 255, 0.05); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 8px; color: var(--text-secondary); font-size: 13px; font-weight: 600; cursor: pointer; transition: all 0.3s;">
              <i class="fa-solid fa-copy"></i>
              Copy URL
            </button>
            <button onclick="showAIActions('${sourceId}', ${JSON.stringify({ title, snippet, url }).replace(/"/g, '&quot;')})" 
                    style="display: inline-flex; align-items: center; gap: 6px; padding: 8px 16px; background: rgba(139, 92, 246, 0.1); border: 1px solid rgba(139, 92, 246, 0.3); border-radius: 8px; color: #8b5cf6; font-size: 13px; font-weight: 600; cursor: pointer; transition: all 0.3s;">
              <i class="fa-solid fa-robot"></i>
              AI Actions
            </button>
          </div>
        </div>
      </div>
    `;
  }).join('');
}

function renderThreatIntelligence(sources) {
  const threatData = [];

  // Extract threat intelligence from sources
  sources.forEach(source => {
    if (source.threat_intel && typeof source.threat_intel === 'object') {
      Object.entries(source.threat_intel).forEach(([entity, data]) => {
        if (data && data.indicators && data.indicators.length > 0) {
          threatData.push({
            entity: entity,
            type: data.type || 'unknown',
            threat_score: data.threat_score || 0,
            indicators: data.indicators || [],
            sources: data.sources || {}
          });
        }
      });
    }
  });

  if (threatData.length === 0) {
    return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No threat intelligence data available.</p>';
  }

  return threatData.map((threat, index) => {
    const scorePercent = (threat.threat_score * 100).toFixed(0);
    const scoreColor = threat.threat_score >= 0.7 ? 'var(--error)' :
      threat.threat_score >= 0.4 ? 'var(--orange-primary)' :
        'var(--warning)';

    const indicatorsHtml = threat.indicators.map(ind => {
      const severityColor = ind.severity === 'high' ? 'var(--error)' :
        ind.severity === 'medium' ? 'var(--orange-primary)' :
          'var(--warning)';
      return `
        <div style="padding: 8px 12px; margin: 4px 0; background: ${severityColor}15; border-left: 3px solid ${severityColor}; border-radius: 4px;">
          <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
            <span style="padding: 2px 8px; background: ${severityColor}; color: white; border-radius: 12px; font-size: 10px; font-weight: 600; text-transform: uppercase;">${ind.severity || 'low'}</span>
            <span style="font-size: 11px; color: var(--text-secondary);">${ind.source || 'unknown'}</span>
          </div>
          <div style="font-size: 13px; color: var(--text-primary);">${escapeHtml(ind.description || '')}</div>
        </div>
      `;
    }).join('');

    const sourcesHtml = Object.entries(threat.sources).map(([sourceName, sourceData]) => {
      return `
        <div style="padding: 6px 10px; margin: 2px 0; background: rgba(255, 107, 53, 0.05); border-radius: 4px; font-size: 12px;">
          <strong style="color: var(--orange-primary);">${escapeHtml(sourceName)}:</strong>
          <span style="color: var(--text-secondary); margin-left: 8px;">${JSON.stringify(sourceData).substring(0, 100)}</span>
        </div>
      `;
    }).join('');

    return `
      <div style="margin-bottom: 16px; padding: 16px; background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 8px;">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 12px;">
          <div>
            <strong style="color: var(--orange-primary); font-size: 14px;">${escapeHtml(threat.entity)}</strong>
            <span style="margin-left: 8px; padding: 2px 8px; background: rgba(255, 107, 53, 0.1); border-radius: 12px; font-size: 11px; color: var(--text-secondary); text-transform: uppercase;">${escapeHtml(threat.type)}</span>
          </div>
          <div style="padding: 4px 12px; background: ${scoreColor}20; border: 1px solid ${scoreColor}; border-radius: 12px; color: ${scoreColor}; font-weight: 600; font-size: 12px;">
            Threat Score: ${scorePercent}%
          </div>
        </div>
        <div style="margin-top: 12px;">
          <strong style="color: var(--text-primary); font-size: 12px; display: block; margin-bottom: 8px;">Indicators:</strong>
          ${indicatorsHtml}
        </div>
        ${sourcesHtml ? `
        <div style="margin-top: 12px;">
          <strong style="color: var(--text-primary); font-size: 12px; display: block; margin-bottom: 8px;">Source Data:</strong>
          ${sourcesHtml}
        </div>
        ` : ''}
      </div>
    `;
  }).join('');
}

function renderSourceThreatIntel(threatIntel) {
  if (!threatIntel || typeof threatIntel !== 'object') {
    return '';
  }

  const threatItems = [];
  Object.entries(threatIntel).forEach(([entity, data]) => {
    if (data && data.indicators && data.indicators.length > 0) {
      const scorePercent = ((data.threat_score || 0) * 100).toFixed(0);
      const scoreColor = (data.threat_score || 0) >= 0.7 ? 'var(--error)' :
        (data.threat_score || 0) >= 0.4 ? 'var(--orange-primary)' :
          'var(--warning)';

      const indicatorsHtml = data.indicators.slice(0, 3).map(ind => {
        const severityColor = ind.severity === 'high' ? 'var(--error)' :
          ind.severity === 'medium' ? 'var(--orange-primary)' :
            'var(--warning)';
        return `
          <div style="padding: 6px 10px; margin: 2px 0; background: ${severityColor}15; border-left: 2px solid ${severityColor}; border-radius: 4px; font-size: 11px;">
            <span style="padding: 1px 6px; background: ${severityColor}; color: white; border-radius: 8px; font-size: 9px; font-weight: 600; text-transform: uppercase; margin-right: 6px;">${ind.severity || 'low'}</span>
            <span style="color: var(--text-primary);">${escapeHtml(ind.description || '').substring(0, 80)}</span>
          </div>
        `;
      }).join('');

      threatItems.push(`
        <div style="margin-bottom: 12px; padding: 12px; background: rgba(255, 107, 53, 0.05); border: 1px solid rgba(255, 107, 53, 0.2); border-radius: 8px;">
          <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px;">
            <div>
              <strong style="color: var(--orange-primary); font-size: 12px;">${escapeHtml(entity)}</strong>
              <span style="margin-left: 6px; padding: 2px 6px; background: rgba(255, 107, 53, 0.1); border-radius: 8px; font-size: 10px; color: var(--text-secondary); text-transform: uppercase;">${escapeHtml(data.type || 'unknown')}</span>
            </div>
            <div style="padding: 2px 8px; background: ${scoreColor}20; border: 1px solid ${scoreColor}; border-radius: 8px; color: ${scoreColor}; font-weight: 600; font-size: 11px;">
              ${scorePercent}%
            </div>
          </div>
          ${indicatorsHtml}
        </div>
      `);
    }
  });

  if (threatItems.length === 0) {
    return '';
  }

  return `
    <div style="margin-bottom: 12px; padding-top: 12px; border-top: 1px solid rgba(255, 107, 53, 0.1);">
      <h4 style="color: var(--orange-primary); margin-bottom: 8px; font-size: 13px; display: flex; align-items: center; gap: 6px;">
        <i class="fa-solid fa-shield-halved"></i> Threat Intelligence
      </h4>
      ${threatItems.join('')}
    </div>
  `;
}

// Add toggle function for result cards
window.toggleResultCard = function (cardId) {
  const card = document.getElementById(cardId);
  if (card) {
    const expanded = card.querySelector('.result-card-expanded');
    const icon = card.querySelector('.expand-icon');
    if (expanded) {
      const isVisible = expanded.style.display !== 'none';
      expanded.style.display = isVisible ? 'none' : 'block';
      if (icon) {
        icon.style.transform = isVisible ? 'rotate(0deg)' : 'rotate(180deg)';
      }
    }
  }
};

// AI Actions for sources
window.showAIActions = function (sourceId, sourceData) {
  const actionsContainer = document.getElementById(`${sourceId}-ai-actions`);
  if (!actionsContainer) return;

  const actions = [
    { label: 'Summarize', action: 'summarize', icon: 'fa-compress' },
    { label: 'Elaborate', action: 'elaborate', icon: 'fa-expand' },
    { label: 'Make Simple', action: 'simplify', icon: 'fa-language' },
    { label: 'Key Points', action: 'keypoints', icon: 'fa-list' },
    { label: 'Explain', action: 'explain', icon: 'fa-question-circle' }
  ];

  actionsContainer.innerHTML = `
    <div style="padding: 12px; background: rgba(139, 92, 246, 0.1); border: 1px solid rgba(139, 92, 246, 0.3); border-radius: 8px; margin-bottom: 12px;">
      <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
        <i class="fa-solid fa-robot" style="color: #8b5cf6;"></i>
        <strong style="color: var(--text-primary); font-size: 13px;">AI Actions:</strong>
      </div>
      <div style="display: flex; gap: 8px; flex-wrap: wrap;">
        ${actions.map(action => `
          <button onclick="performAIAction('${sourceId}', '${action.action}', ${JSON.stringify(sourceData).replace(/"/g, '&quot;')})" 
                  style="display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; background: rgba(139, 92, 246, 0.15); border: 1px solid rgba(139, 92, 246, 0.3); border-radius: 6px; color: #8b5cf6; font-size: 12px; font-weight: 600; cursor: pointer; transition: all 0.3s;">
            <i class="fa-solid ${action.icon}"></i>
            ${action.label}
          </button>
        `).join('')}
      </div>
      <div id="${sourceId}-ai-result" style="margin-top: 12px; display: none;"></div>
    </div>
  `;
};

window.performAIAction = async function (sourceId, action, sourceData) {
  const resultContainer = document.getElementById(`${sourceId}-ai-result`);
  if (!resultContainer) return;

  resultContainer.style.display = 'block';
  resultContainer.innerHTML = '<div style="padding: 12px; text-align: center; color: var(--text-secondary);"><i class="fa-solid fa-spinner fa-spin"></i> Processing...</div>';

  try {
    const response = await fetch('/api/ai-action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        action: action,
        source: sourceData,
        query: window.currentSearchQuery || ''
      })
    });

    const data = await response.json();

    if (data.success && data.result) {
      resultContainer.innerHTML = `
        <div style="padding: 12px; background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.3); border-radius: 6px; margin-top: 8px;">
          <div style="font-size: 12px; color: var(--success); font-weight: 600; margin-bottom: 8px;">
            <i class="fa-solid fa-check-circle"></i> ${action.charAt(0).toUpperCase() + action.slice(1)} Result:
          </div>
          <div style="font-size: 13px; line-height: 1.6; color: var(--text-primary);">
            ${highlightSearchTerms(data.result, window.currentSearchQuery || '')}
          </div>
        </div>
      `;
    } else {
      throw new Error(data.error || 'AI action failed');
    }
  } catch (error) {
    resultContainer.innerHTML = `
      <div style="padding: 12px; background: rgba(255, 0, 0, 0.1); border: 1px solid rgba(255, 0, 0, 0.3); border-radius: 6px; margin-top: 8px; color: var(--error); font-size: 12px;">
        <i class="fa-solid fa-exclamation-circle"></i> ${error.message || 'Failed to perform AI action'}
      </div>
    `;
  }
};

// Add copy to clipboard function
window.copyToClipboard = function (text) {
  navigator.clipboard.writeText(text).then(() => {
    // Show toast notification
    if (window.Toast) {
      window.Toast.success('URL copied to clipboard!');
    }
  }).catch(err => {
    console.error('Failed to copy:', err);
    if (window.Toast) {
      window.Toast.error('Failed to copy URL');
    }
  });
};

function renderConfidenceScores(confidence) {
  if (!confidence || typeof confidence !== 'object') {
    return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No confidence scores available.</p>';
  }

  const scores = [];

  // Overall confidence
  if (confidence.overall !== undefined) {
    const overallScore = (confidence.overall * 100).toFixed(0);
    const overallColor = confidence.overall >= 0.7 ? 'var(--success)' :
      confidence.overall >= 0.4 ? 'var(--orange-primary)' :
        'var(--warning)';
    scores.push(`
      <div style="margin-bottom: 16px; padding: 16px; background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 8px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
          <strong style="color: var(--text-primary); font-size: 14px;">Overall Confidence</strong>
          <span style="padding: 4px 12px; background: ${overallColor}20; border: 1px solid ${overallColor}; border-radius: 12px; color: ${overallColor}; font-weight: 600; font-size: 13px;">
            ${overallScore}%
          </span>
        </div>
        <div style="width: 100%; height: 8px; background: rgba(255, 255, 255, 0.1); border-radius: 4px; overflow: hidden;">
          <div style="width: ${overallScore}%; height: 100%; background: ${overallColor}; transition: width 0.3s;"></div>
        </div>
      </div>
    `);
  }

  // Entity confidence
  if (confidence.entities && typeof confidence.entities === 'object') {
    const entityScores = Object.entries(confidence.entities).map(([type, score]) => {
      const scorePercent = ((score || 0) * 100).toFixed(0);
      const scoreColor = (score || 0) >= 0.7 ? 'var(--success)' :
        (score || 0) >= 0.4 ? 'var(--orange-primary)' :
          'var(--warning)';
      return `
        <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; margin: 4px 0; background: rgba(255, 107, 53, 0.05); border-radius: 6px;">
          <span style="color: var(--text-primary); font-size: 13px; text-transform: capitalize;">${escapeHtml(type)}</span>
          <span style="padding: 2px 8px; background: ${scoreColor}20; border: 1px solid ${scoreColor}; border-radius: 8px; color: ${scoreColor}; font-weight: 600; font-size: 12px;">
            ${scorePercent}%
          </span>
        </div>
      `;
    }).join('');

    if (entityScores) {
      scores.push(`
        <div style="margin-bottom: 16px;">
          <strong style="color: var(--text-primary); font-size: 13px; display: block; margin-bottom: 8px;">Entity Confidence</strong>
          ${entityScores}
        </div>
      `);
    }
  }

  // Source confidence
  if (confidence.sources !== undefined) {
    const sourceScore = (confidence.sources * 100).toFixed(0);
    const sourceColor = confidence.sources >= 0.7 ? 'var(--success)' :
      confidence.sources >= 0.4 ? 'var(--orange-primary)' :
        'var(--warning)';
    scores.push(`
      <div style="display: flex; justify-content: space-between; align-items: center; padding: 8px 12px; margin: 4px 0; background: rgba(255, 107, 53, 0.05); border-radius: 6px;">
        <span style="color: var(--text-primary); font-size: 13px;">Source Reliability</span>
        <span style="padding: 2px 8px; background: ${sourceColor}20; border: 1px solid ${sourceColor}; border-radius: 8px; color: ${sourceColor}; font-weight: 600; font-size: 12px;">
          ${sourceScore}%
        </span>
      </div>
    `);
  }

  return scores.length > 0 ? scores.join('') : '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No confidence scores available.</p>';
}

function renderTimeline(timeline) {
  if (!timeline || !Array.isArray(timeline) || timeline.length === 0) {
    return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No timeline data available.</p>';
  }

  return `
    <div style="position: relative; padding-left: 24px;">
      <div style="position: absolute; left: 8px; top: 0; bottom: 0; width: 2px; background: linear-gradient(to bottom, var(--orange-primary), rgba(255, 107, 53, 0.3));"></div>
      ${timeline.map((event, index) => {
    const isLast = index === timeline.length - 1;
    return `
          <div style="position: relative; margin-bottom: ${isLast ? '0' : '20px'};">
            <div style="position: absolute; left: -20px; top: 4px; width: 12px; height: 12px; background: var(--orange-primary); border: 2px solid var(--glass-bg); border-radius: 50%;"></div>
            <div style="padding: 12px; background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 8px; margin-left: 8px;">
              <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
                <strong style="color: var(--orange-primary); font-size: 12px;">${escapeHtml(event.date || 'Unknown Date')}</strong>
              </div>
              <div style="color: var(--text-primary); font-size: 13px; line-height: 1.5;">
                ${highlightSearchTerms(event.event || 'No description', window.currentSearchQuery || '')}
              </div>
            </div>
          </div>
        `;
  }).join('')}
    </div>
  `;
}

function renderRecommendations(recommendations) {
  if (!recommendations || !Array.isArray(recommendations) || recommendations.length === 0) {
    return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No recommendations available.</p>';
  }

  return recommendations.map((rec, index) => {
    const recText = typeof rec === 'string' ? rec : rec.text || rec.description || 'No description';
    return `
      <div style="margin-bottom: 12px; padding: 12px; background: rgba(16, 185, 129, 0.1); border-left: 3px solid var(--success); border-radius: 6px;">
        <div style="display: flex; align-items: flex-start; gap: 8px;">
          <div style="width: 24px; height: 24px; background: var(--success); border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 2px;">
            <span style="color: white; font-size: 12px; font-weight: 700;">${index + 1}</span>
          </div>
          <div style="flex: 1; color: var(--text-primary); font-size: 13px; line-height: 1.6;">
            ${highlightSearchTerms(recText, window.currentSearchQuery || '')}
          </div>
        </div>
      </div>
    `;
  }).join('');
}

function renderPatternAnalysis(patternAnalysis) {
  if (!patternAnalysis || typeof patternAnalysis !== 'object') {
    return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No pattern analysis available.</p>';
  }

  const sections = [];

  // Timeline
  if (patternAnalysis.timeline && patternAnalysis.timeline !== 'No temporal analysis available') {
    sections.push(`
      <div style="margin-bottom: 16px;">
        <strong style="color: var(--orange-primary); font-size: 13px; display: block; margin-bottom: 8px;">
          <i class="fa-solid fa-clock"></i> Timeline Analysis
        </strong>
        <div style="padding: 12px; background: rgba(255, 107, 53, 0.05); border-radius: 6px; font-size: 13px; line-height: 1.6; color: var(--text-primary);">
          ${highlightSearchTerms(patternAnalysis.timeline, window.currentSearchQuery || '')}
        </div>
      </div>
    `);
  }

  // Source Map
  if (patternAnalysis.source_map) {
    sections.push(`
      <div style="margin-bottom: 16px;">
        <strong style="color: var(--orange-primary); font-size: 13px; display: block; margin-bottom: 8px;">
          <i class="fa-solid fa-map"></i> Source Mapping
        </strong>
        <div style="padding: 12px; background: rgba(255, 107, 53, 0.05); border-radius: 6px; font-size: 13px; line-height: 1.6; color: var(--text-primary);">
          ${highlightSearchTerms(patternAnalysis.source_map, window.currentSearchQuery || '')}
        </div>
      </div>
    `);
  }

  // Entity Graph
  if (patternAnalysis.entity_graph) {
    sections.push(`
      <div style="margin-bottom: 16px;">
        <strong style="color: var(--orange-primary); font-size: 13px; display: block; margin-bottom: 8px;">
          <i class="fa-solid fa-project-diagram"></i> Entity Relationships
        </strong>
        <div style="padding: 12px; background: rgba(255, 107, 53, 0.05); border-radius: 6px; font-size: 13px; line-height: 1.6; color: var(--text-primary);">
          ${highlightSearchTerms(patternAnalysis.entity_graph, window.currentSearchQuery || '')}
        </div>
      </div>
    `);
  }

  return sections.length > 0 ? sections.join('') : '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No pattern analysis data available.</p>';
}

function renderPerformanceMetrics(metrics) {
  if (!metrics || typeof metrics !== 'object') {
    return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No performance metrics available.</p>';
  }

  const metricCards = [];

  // Process each metric category
  Object.entries(metrics).forEach(([category, data]) => {
    if (!data || typeof data !== 'object') return;

    const count = data.count || 0;
    const avgTime = data.avg_time || 0;
    const successRate = data.success_rate || 0;
    const errorRate = data.error_rate || 0;

    if (count === 0 && avgTime === 0) return;

    const successColor = successRate >= 0.9 ? 'var(--success)' :
      successRate >= 0.7 ? 'var(--orange-primary)' :
        'var(--warning)';

    metricCards.push(`
      <div style="margin-bottom: 16px; padding: 16px; background: var(--glass-bg); border: 1px solid var(--glass-border); border-radius: 8px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
          <strong style="color: var(--orange-primary); font-size: 14px; text-transform: capitalize;">${escapeHtml(category.replace(/_/g, ' '))}</strong>
        </div>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px;">
          <div style="text-align: center; padding: 12px; background: rgba(255, 107, 53, 0.1); border-radius: 6px;">
            <div style="font-size: 20px; font-weight: 700; color: var(--orange-primary);">${count}</div>
            <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Operations</div>
          </div>
          <div style="text-align: center; padding: 12px; background: rgba(139, 92, 246, 0.1); border-radius: 6px;">
            <div style="font-size: 20px; font-weight: 700; color: #8b5cf6;">${avgTime.toFixed(2)}s</div>
            <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Avg Time</div>
          </div>
          <div style="text-align: center; padding: 12px; background: ${successColor}20; border-radius: 6px;">
            <div style="font-size: 20px; font-weight: 700; color: ${successColor};">${(successRate * 100).toFixed(0)}%</div>
            <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Success Rate</div>
          </div>
          ${errorRate > 0 ? `
          <div style="text-align: center; padding: 12px; background: rgba(255, 0, 0, 0.1); border-radius: 6px;">
            <div style="font-size: 20px; font-weight: 700; color: var(--error);">${(errorRate * 100).toFixed(0)}%</div>
            <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Error Rate</div>
          </div>
          ` : ''}
        </div>
        ${data.min_time !== undefined && data.max_time !== undefined ? `
        <div style="margin-top: 12px; padding-top: 12px; border-top: 1px solid rgba(255, 107, 53, 0.1); display: flex; justify-content: space-between; font-size: 12px; color: var(--text-secondary);">
          <span>Min: ${data.min_time.toFixed(2)}s</span>
          <span>Max: ${data.max_time.toFixed(2)}s</span>
        </div>
        ` : ''}
      </div>
    `);
  });

  return metricCards.length > 0 ? metricCards.join('') : '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No performance metrics available.</p>';
}