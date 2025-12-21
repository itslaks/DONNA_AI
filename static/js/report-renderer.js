export function renderReportView(result) {
  const reportPrimary = document.getElementById('report-primary');
  const reportSecondary = document.getElementById('report-secondary');
  const reportQueryLabel = document.getElementById('report-query-label');
  const reportMetaLabel = document.getElementById('report-meta-label');

  if (!reportPrimary || !reportSecondary) return;

  // Update header
  if (reportQueryLabel) {
    reportQueryLabel.textContent = `Query: "${result.query || 'Unknown'}"`;
  }

  const entities = result.entities?.summary || {};
  const stats = result.statistics || {};
  
  if (reportMetaLabel) {
    reportMetaLabel.textContent = `Sources: ${stats.scraped_sources_total || 0} • Emails: ${entities.emails || 0} • Domains: ${entities.domains || 0} • IPs: ${entities.ips || 0}`;
  }

  // Render primary content - check both 'report' and 'ai_report' for compatibility
  const report = result.report || result.ai_report || {};
  
  reportPrimary.innerHTML = `
    <div class="report-section-block">
      <h2 class="section-heading">Executive Summary</h2>
      <div class="section-body">${report.executive_summary || 'No summary available.'}</div>
    </div>
    
    <div class="report-section-block">
      <h2 class="section-heading">Dark Web Findings</h2>
      <div class="section-body">
        ${renderFindings(report.dark_web_findings)}
      </div>
    </div>
    
    <div class="report-section-block">
      <h2 class="section-heading">Surface Web Findings</h2>
      <div class="section-body">
        ${renderFindings(report.surface_web_findings)}
      </div>
    </div>
  `;

  // Render secondary sidebar
  reportSecondary.innerHTML = `
    <div class="report-section-block">
      <h3 class="section-heading">Extracted Entities</h3>
      <div class="section-body">
        ${renderEntities(result.entities)}
      </div>
    </div>
    
    <div class="report-section-block">
      <h3 class="section-heading">Statistics</h3>
      <div class="section-body">
        ${renderStats(stats)}
      </div>
    </div>
    
    <div class="report-section-block">
      <h3 class="section-heading">Top Sources by Relevance</h3>
      <div class="section-body">
        ${renderSourcesWithRelevance(result.sources || [])}
      </div>
    </div>
  `;
}

function renderFindings(findings) {
  if (!findings || findings.length === 0) {
    return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No findings recorded.</p>';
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
    
    return `
    <div class="result-card-ultimate" style="margin-bottom: 16px;">
      <div class="result-card-header">
        <h4 style="margin: 0; color: var(--orange-primary); flex: 1;">${i + 1}. ${escapeHtml(f.title || 'Untitled')}</h4>
        <div class="result-card-meta">
          ${relevanceScore > 0 ? `<div class="relevance-badge ${confidence === 'high' ? 'high' : confidence === 'medium' ? 'medium' : 'low'}">
            <i class="fa-solid fa-star"></i>
            <span>${relevancePercent}%</span>
          </div>` : ''}
          ${confidence ? `<span style="padding: 4px 8px; border-radius: 12px; font-size: 11px; background: ${confidenceColor}20; color: ${confidenceColor}; text-transform: uppercase; font-weight: 600;">${confidence}</span>` : ''}
        </div>
      </div>
      <p style="margin-bottom: 12px; line-height: 1.6; color: var(--text-primary);">${escapeHtml(f.summary || '')}</p>
      ${f.evidence_snippet ? `<div class="result-card-snippet">
        <p style="margin: 0; font-size: 13px; font-style: italic; color: var(--text-secondary); line-height: 1.5;">${escapeHtml(f.evidence_snippet)}</p>
      </div>` : ''}
      ${f.source_ref ? `<div class="result-card-url">
        <i class="fa-solid fa-link"></i>
        <strong>Source:</strong> 
        <a href="${escapeHtml(f.source_ref)}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation();">
          ${escapeHtml(f.source_ref)}
        </a>
      </div>` : ''}
    </div>
    `;
  }).join('');
}

function renderEntities(entities) {
  if (!entities) return '<p style="color: var(--text-muted); padding: 20px; text-align: center; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">No entities extracted.</p>';
  
  // Handle both summary format and full format
  const emails = entities.emails || [];
  const domains = entities.domains || [];
  const ips = entities.ips || [];
  const hashes = entities.hashes || [];
  const urls = entities.urls || [];
  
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
  const macAddresses = entities.mac_addresses || [];
  const bitcoinAddresses = entities.bitcoin_addresses || [];
  const ethereumAddresses = entities.ethereum_addresses || [];
  const uuids = entities.uuids || [];
  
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
window.showAllEntities = function(type, items) {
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
    
    ${Object.keys(entities).length > 0 ? `
    <div class="stat-card-ultimate">
      <div style="font-size: 12px; color: var(--text-secondary); text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 12px;">Entity Summary</div>
      <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px;">
        ${entities.emails > 0 ? `<div style="text-align: center; padding: 12px; background: rgba(59, 130, 246, 0.1); border-radius: 8px; border: 1px solid rgba(59, 130, 246, 0.2);">
          <div style="font-size: 20px; font-weight: 700; color: #3b82f6;">${entities.emails}</div>
          <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Emails</div>
        </div>` : ''}
        ${entities.domains > 0 ? `<div style="text-align: center; padding: 12px; background: rgba(16, 185, 129, 0.1); border-radius: 8px; border: 1px solid rgba(16, 185, 129, 0.2);">
          <div style="font-size: 20px; font-weight: 700; color: var(--success);">${entities.domains}</div>
          <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Domains</div>
        </div>` : ''}
        ${entities.ips > 0 ? `<div style="text-align: center; padding: 12px; background: rgba(139, 92, 246, 0.1); border-radius: 8px; border: 1px solid rgba(139, 92, 246, 0.2);">
          <div style="font-size: 20px; font-weight: 700; color: #8b5cf6;">${entities.ips}</div>
          <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">IPs</div>
        </div>` : ''}
        ${entities.hashes > 0 ? `<div style="text-align: center; padding: 12px; background: rgba(255, 107, 53, 0.1); border-radius: 8px; border: 1px solid rgba(255, 107, 53, 0.2);">
          <div style="font-size: 20px; font-weight: 700; color: var(--orange-primary);">${entities.hashes}</div>
          <div style="font-size: 11px; color: var(--text-secondary); margin-top: 4px;">Hashes</div>
        </div>` : ''}
      </div>
    </div>
    ` : ''}
  `;
}

function renderSourcesWithRelevance(sources) {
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
    
    return `
      <div class="result-card-ultimate" id="${cardId}" data-index="${index}">
        <div class="result-card-header">
          <h3 class="result-card-title">${index + 1}. ${escapeHtml(title)}</h3>
          <div class="result-card-meta">
            <div class="relevance-badge ${relevanceClass}">
              <i class="fa-solid fa-star"></i>
              <span>${scorePercent}%</span>
            </div>
            <button class="expand-toggle" onclick="toggleResultCard('${cardId}')" aria-label="Expand result">
              <i class="fa-solid fa-chevron-down expand-icon"></i>
            </button>
          </div>
        </div>
        ${url ? `<div class="result-card-url">
          <i class="fa-solid fa-link"></i>
          <a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation();">
            ${escapeHtml(url)}
          </a>
        </div>` : ''}
        ${snippet ? `<div class="result-card-snippet">
          ${escapeHtml(snippet.substring(0, 200))}${snippet.length > 200 ? '...' : ''}
        </div>` : ''}
        <div class="result-card-expanded">
          ${snippet && snippet.length > 200 ? `<div class="result-card-snippet" style="margin-top: 12px;">
            ${escapeHtml(snippet.substring(200))}
          </div>` : ''}
          <div style="display: flex; gap: 12px; margin-top: 12px; padding-top: 12px; border-top: 1px solid rgba(255, 107, 53, 0.1);">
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
          </div>
        </div>
      </div>
    `;
  }).join('');
}

// Add toggle function for result cards
window.toggleResultCard = function(cardId) {
  const card = document.getElementById(cardId);
  if (card) {
    card.classList.toggle('expanded');
  }
};

// Add copy to clipboard function
window.copyToClipboard = function(text) {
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