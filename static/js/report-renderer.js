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

  // Render primary content
  const report = result.report || {};
  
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
    return '<p style="color: var(--text-muted);">No findings recorded.</p>';
  }
  
  return findings.map((f, i) => `
    <div style="margin-bottom: 20px; padding: 16px; background: rgba(255, 107, 53, 0.05); border-radius: 8px;">
      <h4 style="margin-bottom: 8px; color: var(--orange-primary);">${i + 1}. ${f.title || 'Untitled'}</h4>
      <p style="margin-bottom: 8px;">${f.summary || ''}</p>
      ${f.source_ref ? `<p style="font-size: 13px; color: var(--text-muted);"><strong>Source:</strong> ${f.source_ref}</p>` : ''}
      ${f.confidence ? `<p style="font-size: 13px; color: var(--text-muted);"><strong>Confidence:</strong> ${f.confidence}</p>` : ''}
    </div>
  `).join('');
}

function renderEntities(entities) {
  if (!entities) return '<p style="color: var(--text-muted);">No entities extracted.</p>';
  
  const items = [];
  if (entities.emails?.length) items.push(`<strong>Emails:</strong> ${entities.emails.length}`);
  if (entities.domains?.length) items.push(`<strong>Domains:</strong> ${entities.domains.length}`);
  if (entities.ips?.length) items.push(`<strong>IPs:</strong> ${entities.ips.length}`);
  if (entities.hashes?.length) items.push(`<strong>Hashes:</strong> ${entities.hashes.length}`);
  
  return items.length ? items.join('<br>') : '<p style="color: var(--text-muted);">No entities found.</p>';
}

function renderStats(stats) {
  return `
    <p><strong>Total Results:</strong> ${stats.results_total || 0}</p>
    <p><strong>Scraped Sources:</strong> ${stats.scraped_sources_total || 0}</p>
    <p><strong>Approx Tokens:</strong> ${stats.approx_total_tokens || 0}</p>
  `;
}