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
    
    return `
    <div style="margin-bottom: 20px; padding: 16px; background: rgba(255, 107, 53, 0.05); border-radius: 8px; border-left: 3px solid ${confidenceColor};">
      <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 8px;">
        <h4 style="margin: 0; color: var(--orange-primary); flex: 1;">${i + 1}. ${escapeHtml(f.title || 'Untitled')}</h4>
        ${confidence ? `<span style="padding: 4px 8px; border-radius: 12px; font-size: 11px; background: ${confidenceColor}20; color: ${confidenceColor}; text-transform: uppercase; font-weight: 600;">${confidence}</span>` : ''}
      </div>
      <p style="margin-bottom: 12px; line-height: 1.6; color: var(--text-primary);">${escapeHtml(f.summary || '')}</p>
      ${f.evidence_snippet ? `<div style="margin-bottom: 12px; padding: 12px; background: rgba(0, 0, 0, 0.2); border-radius: 6px; border-left: 3px solid var(--orange-primary);">
        <p style="margin: 0; font-size: 13px; font-style: italic; color: var(--text-secondary); line-height: 1.5;">${escapeHtml(f.evidence_snippet)}</p>
      </div>` : ''}
      ${f.source_ref ? `<p style="font-size: 12px; color: var(--text-muted); margin: 0;">
        <i class="fa-solid fa-link" style="margin-right: 4px;"></i>
        <strong>Source:</strong> 
        <a href="${escapeHtml(f.source_ref)}" target="_blank" rel="noopener noreferrer" style="color: var(--orange-primary); text-decoration: none; word-break: break-all;">
          ${escapeHtml(f.source_ref)}
        </a>
      </p>` : ''}
    </div>
  `;
  }).join('');
}

function renderEntities(entities) {
  if (!entities) return '<p style="color: var(--text-muted);">No entities extracted.</p>';
  
  // Handle both summary format and full format
  const emails = entities.emails || [];
  const domains = entities.domains || [];
  const ips = entities.ips || [];
  const hashes = entities.hashes || [];
  
  let html = '';
  
  if (emails.length > 0) {
    html += `<div style="margin-bottom: 16px;">
      <strong style="color: var(--orange-primary); display: block; margin-bottom: 8px;">
        <i class="fa-solid fa-envelope" style="margin-right: 6px;"></i>Emails (${emails.length})
      </strong>
      <div style="max-height: 150px; overflow-y: auto; padding: 8px; background: rgba(255, 107, 53, 0.05); border-radius: 6px;">
        ${emails.slice(0, 20).map(email => 
          `<div style="padding: 4px 0; font-family: 'Courier New', monospace; font-size: 13px; word-break: break-all;">${escapeHtml(email)}</div>`
        ).join('')}
        ${emails.length > 20 ? `<div style="color: var(--text-muted); font-size: 12px; padding-top: 4px;">... and ${emails.length - 20} more</div>` : ''}
      </div>
    </div>`;
  }
  
  if (domains.length > 0) {
    html += `<div style="margin-bottom: 16px;">
      <strong style="color: var(--orange-primary); display: block; margin-bottom: 8px;">
        <i class="fa-solid fa-globe" style="margin-right: 6px;"></i>Domains (${domains.length})
      </strong>
      <div style="max-height: 150px; overflow-y: auto; padding: 8px; background: rgba(255, 107, 53, 0.05); border-radius: 6px;">
        ${domains.slice(0, 20).map(domain => 
          `<div style="padding: 4px 0; font-family: 'Courier New', monospace; font-size: 13px; word-break: break-all;">${escapeHtml(domain)}</div>`
        ).join('')}
        ${domains.length > 20 ? `<div style="color: var(--text-muted); font-size: 12px; padding-top: 4px;">... and ${domains.length - 20} more</div>` : ''}
      </div>
    </div>`;
  }
  
  if (ips.length > 0) {
    html += `<div style="margin-bottom: 16px;">
      <strong style="color: var(--orange-primary); display: block; margin-bottom: 8px;">
        <i class="fa-solid fa-network-wired" style="margin-right: 6px;"></i>IP Addresses (${ips.length})
      </strong>
      <div style="max-height: 150px; overflow-y: auto; padding: 8px; background: rgba(255, 107, 53, 0.05); border-radius: 6px;">
        ${ips.slice(0, 20).map(ip => 
          `<div style="padding: 4px 0; font-family: 'Courier New', monospace; font-size: 13px;">${escapeHtml(ip)}</div>`
        ).join('')}
        ${ips.length > 20 ? `<div style="color: var(--text-muted); font-size: 12px; padding-top: 4px;">... and ${ips.length - 20} more</div>` : ''}
      </div>
    </div>`;
  }
  
  if (hashes.length > 0) {
    html += `<div style="margin-bottom: 16px;">
      <strong style="color: var(--orange-primary); display: block; margin-bottom: 8px;">
        <i class="fa-solid fa-fingerprint" style="margin-right: 6px;"></i>Hashes (${hashes.length})
      </strong>
      <div style="max-height: 150px; overflow-y: auto; padding: 8px; background: rgba(255, 107, 53, 0.05); border-radius: 6px;">
        ${hashes.slice(0, 10).map(hash => 
          `<div style="padding: 4px 0; font-family: 'Courier New', monospace; font-size: 12px; word-break: break-all;">${escapeHtml(hash)}</div>`
        ).join('')}
        ${hashes.length > 10 ? `<div style="color: var(--text-muted); font-size: 12px; padding-top: 4px;">... and ${hashes.length - 10} more</div>` : ''}
      </div>
    </div>`;
  }
  
  return html || '<p style="color: var(--text-muted);">No entities found.</p>';
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function renderStats(stats) {
  return `
    <p><strong>Total Results:</strong> ${stats.results_total || 0}</p>
    <p><strong>Scraped Sources:</strong> ${stats.scraped_sources_total || 0}</p>
    <p><strong>Approx Tokens:</strong> ${stats.approx_total_tokens || 0}</p>
  `;
}