export const ExportManager = {
  async handleExport(format, result) {
    console.log(`📤 Exporting as ${format}...`);
    
    const API_BASE = window.location.hostname === 'localhost' 
      ? 'http://localhost:5000' 
      : window.location.origin;
    
    try {
      const res = await fetch(`${API_BASE}/api/export`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          format,
          report: result.report,
          table: result.statistics ? [result.statistics] : []
        })
      });
      
      if (!res.ok) {
        throw new Error(`Export failed: ${res.statusText}`);
      }
      
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `donna_report_${Date.now()}.${format}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      window.Toast?.success(`Report exported as ${format.toUpperCase()}`);
    } catch (err) {
      console.error('Export error:', err);
      throw err;
    }
  }
};