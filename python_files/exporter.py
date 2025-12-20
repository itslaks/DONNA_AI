"""
exporter.py
Export intelligence reports in various formats
"""
import io
import json
import csv
from typing import Dict, Any, List

def export_json(report: Dict[str, Any]) -> io.BytesIO:
    """Export report as JSON"""
    buf = io.BytesIO()
    json_str = json.dumps(report, indent=2, ensure_ascii=False)
    buf.write(json_str.encode('utf-8'))
    buf.seek(0)
    return buf

def export_csv(data: List[Dict[str, Any]]) -> io.BytesIO:
    """Export data as CSV"""
    buf = io.StringIO()
    
    if not data:
        return io.BytesIO(b'No data available')
    
    # Get all keys from all dicts
    fieldnames = set()
    for item in data:
        fieldnames.update(item.keys())
    fieldnames = sorted(fieldnames)
    
    writer = csv.DictWriter(buf, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(data)
    
    # Convert to BytesIO
    bytes_buf = io.BytesIO()
    bytes_buf.write(buf.getvalue().encode('utf-8'))
    bytes_buf.seek(0)
    return bytes_buf

def export_markdown(report: Dict[str, Any]) -> io.BytesIO:
    """Export report as Markdown with enhanced formatting"""
    from datetime import datetime
    
    md_lines = []
    
    # Title
    query = report.get('query', 'Intelligence Report')
    md_lines.append(f"# DONNA AI Intelligence Report")
    md_lines.append(f"## Query: {query}\n")
    md_lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    md_lines.append("---\n")
    
    # Executive Summary
    if 'summary' in report:
        md_lines.append(f"## Executive Summary\n\n{report['summary']}\n")
    elif 'ai_report' in report:
        ai_summary = report.get('ai_report', {}).get('executive_summary', '')
        if ai_summary:
            md_lines.append(f"## Executive Summary\n\n{ai_summary}\n")
    
    # Statistics
    if 'statistics' in report:
        md_lines.append("## Statistics\n")
        stats = report['statistics']
        for key, value in stats.items():
            if key != 'results_by_type' and not isinstance(value, dict):
                md_lines.append(f"- **{key.replace('_', ' ').title()}**: `{value}`")
        md_lines.append("\n")
    
    # Key Findings with severity indicators
    if 'findings' in report and report['findings']:
        md_lines.append("## Key Findings\n")
        for i, finding in enumerate(report['findings'], 1):
            title = finding.get('title', f'Finding {i}')
            desc = finding.get('description', '')
            severity = finding.get('severity', 'unknown').upper()
            finding_type = finding.get('type', 'unknown')
            source = finding.get('source', finding_type)
            
            # Severity emoji/indicator
            severity_icon = {
                'HIGH': '🔴',
                'CRITICAL': '🔴',
                'MEDIUM': '🟠',
                'MODERATE': '🟠',
                'LOW': '🟢',
                'INFO': 'ℹ️'
            }.get(severity, '⚪')
            
            # Type indicator
            type_icon = '🌑' if finding_type == 'dark_web' else '🌐'
            
            md_lines.append(f"\n### {i}. {title}")
            md_lines.append(f"**Severity:** {severity_icon} {severity}")
            md_lines.append(f"**Source:** {type_icon} {source}")
            md_lines.append(f"\n{desc}\n")
    
    # Entities
    if 'entities' in report:
        md_lines.append("\n---\n")
        md_lines.append("## Discovered Entities\n")
        entities = report['entities']
        for entity_type, items in entities.items():
            if items and isinstance(items, list) and len(items) > 0:
                md_lines.append(f"\n### {entity_type.replace('_', ' ').title()} ({len(items)})\n")
                # Show first 20, then indicate more
                display_items = items[:20]
                for item in display_items:
                    md_lines.append(f"- `{item}`")
                if len(items) > 20:
                    md_lines.append(f"\n*... and {len(items) - 20} more*")
        md_lines.append("\n")
    
    # Recommendations
    if 'recommendations' in report and report['recommendations']:
        md_lines.append("\n---\n")
        md_lines.append("## Recommendations\n")
        for i, rec in enumerate(report['recommendations'], 1):
            md_lines.append(f"{i}. {rec}")
        md_lines.append("\n")
    
    # Timeline
    if 'timeline' in report and report['timeline']:
        md_lines.append("\n---\n")
        md_lines.append("## Timeline\n")
        for event in report['timeline']:
            date = event.get('date', 'Unknown')
            event_desc = event.get('event', '')
            md_lines.append(f"- **{date}**: {event_desc}")
        md_lines.append("\n")
    
    # Convert to bytes
    markdown_text = '\n'.join(md_lines)
    buf = io.BytesIO()
    buf.write(markdown_text.encode('utf-8'))
    buf.seek(0)
    return buf

def export_pdf(title: str, report: Dict[str, Any]) -> io.BytesIO:
    """
    Export report as PDF with professional formatting and color coding.
    Uses reportlab for PDF generation.
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
        from datetime import datetime
        
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        # Container for the 'Flowable' objects
        elements = []
        styles = getSampleStyleSheet()
        
        # Custom styles with colors
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a237e'),  # Dark blue
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#283593'),  # Medium blue
            spaceAfter=12,
            spaceBefore=12
        )
        
        subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#3949ab'),  # Light blue
            spaceAfter=8
        )
        
        # Title
        query = report.get('query', 'Intelligence Report')
        elements.append(Paragraph(f"DONNA AI Intelligence Report", title_style))
        elements.append(Paragraph(f"Query: {query}", styles['Normal']))
        elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Executive Summary
        if 'summary' in report or 'ai_report' in report:
            elements.append(Paragraph("Executive Summary", heading_style))
            summary_text = report.get('summary') or report.get('ai_report', {}).get('executive_summary', 'No summary available.')
            elements.append(Paragraph(summary_text, styles['Normal']))
            elements.append(Spacer(1, 0.2*inch))
        
        # Statistics
        if 'statistics' in report:
            elements.append(Paragraph("Statistics", heading_style))
            stats = report['statistics']
            
            # Create statistics table
            stats_data = [['Metric', 'Value']]
            for key, value in stats.items():
                if key != 'results_by_type' and not isinstance(value, dict):
                    stats_data.append([key.replace('_', ' ').title(), str(value)])
            
            if stats_data:
                stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
                stats_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3949ab')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey)
                ]))
                elements.append(stats_table)
                elements.append(Spacer(1, 0.2*inch))
        
        # Key Findings with color coding
        if 'findings' in report and report['findings']:
            elements.append(Paragraph("Key Findings", heading_style))
            
            for i, finding in enumerate(report['findings'], 1):
                title = finding.get('title', f'Finding {i}')
                desc = finding.get('description', '')
                severity = finding.get('severity', 'medium').lower()
                finding_type = finding.get('type', 'unknown')
                
                # Color code by severity
                if severity in ['high', 'critical']:
                    severity_color = colors.HexColor('#c62828')  # Red
                elif severity in ['medium', 'moderate']:
                    severity_color = colors.HexColor('#f57c00')  # Orange
                elif severity in ['low', 'info']:
                    severity_color = colors.HexColor('#388e3c')  # Green
                else:
                    severity_color = colors.HexColor('#616161')  # Grey
                
                # Color code by type
                if finding_type == 'dark_web':
                    type_color = colors.HexColor('#6a1b9a')  # Purple
                else:
                    type_color = colors.HexColor('#1976d2')  # Blue
                
                elements.append(Paragraph(f"{i}. {title}", subheading_style))
                
                # Severity badge
                severity_style = ParagraphStyle(
                    'Severity',
                    parent=styles['Normal'],
                    fontSize=10,
                    textColor=severity_color,
                    backColor=colors.HexColor('#f5f5f5'),
                    borderPadding=4
                )
                elements.append(Paragraph(f"<b>Severity:</b> {severity.upper()}", severity_style))
                
                # Type badge
                type_style = ParagraphStyle(
                    'Type',
                    parent=styles['Normal'],
                    fontSize=10,
                    textColor=type_color
                )
                elements.append(Paragraph(f"<b>Source:</b> {finding.get('source', finding_type)}", type_style))
                
                elements.append(Paragraph(desc, styles['Normal']))
                elements.append(Spacer(1, 0.15*inch))
        
        # Entities
        if 'entities' in report:
            elements.append(PageBreak())
            elements.append(Paragraph("Discovered Entities", heading_style))
            
            entities = report['entities']
            for entity_type, items in entities.items():
                if items and isinstance(items, list) and len(items) > 0:
                    elements.append(Paragraph(entity_type.replace('_', ' ').title(), subheading_style))
                    
                    # Create entity table
                    entity_data = [[f"{entity_type.replace('_', ' ').title()}"]]
                    for item in items[:50]:  # Limit to 50 per type
                        entity_data.append([str(item)])
                    
                    entity_table = Table(entity_data, colWidths=[5*inch])
                    entity_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#616161')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 11),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fafafa')),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')])
                    ]))
                    elements.append(entity_table)
                    elements.append(Spacer(1, 0.15*inch))
        
        # Recommendations
        if 'recommendations' in report and report['recommendations']:
            elements.append(PageBreak())
            elements.append(Paragraph("Recommendations", heading_style))
            
            for i, rec in enumerate(report['recommendations'], 1):
                rec_style = ParagraphStyle(
                    'Recommendation',
                    parent=styles['Normal'],
                    fontSize=11,
                    leftIndent=0.3*inch,
                    bulletIndent=0.1*inch,
                    textColor=colors.HexColor('#2e7d32')
                )
                elements.append(Paragraph(f"• {rec}", rec_style))
                elements.append(Spacer(1, 0.1*inch))
        
        # Build PDF
        doc.build(elements)
        buf.seek(0)
        return buf
        
    except ImportError:
        # Fallback to markdown if reportlab not available
        return export_markdown(report)
    except Exception as e:
        # Fallback on any error
        print(f"[EXPORTER] PDF generation error: {e}")
        return export_markdown(report)