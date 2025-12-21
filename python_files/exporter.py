"""
exporter.py
Export intelligence reports in various formats
"""
import io
import json
import csv
import xml.etree.ElementTree as ET
from typing import Dict, Any, List
from datetime import datetime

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


def export_xml(report: Dict[str, Any]) -> io.BytesIO:
    """Export report as XML"""
    root = ET.Element("donna_report")
    root.set("generated", datetime.now().isoformat())
    
    # Query
    query_elem = ET.SubElement(root, "query")
    query_elem.text = report.get('query', 'Intelligence Report')
    
    # Summary
    if 'summary' in report or 'ai_report' in report:
        summary_elem = ET.SubElement(root, "summary")
        summary_text = report.get('summary') or report.get('ai_report', {}).get('executive_summary', '')
        summary_elem.text = summary_text
    
    # Statistics
    if 'statistics' in report:
        stats_elem = ET.SubElement(root, "statistics")
        stats = report['statistics']
        for key, value in stats.items():
            if key != 'results_by_type' and not isinstance(value, dict):
                stat_elem = ET.SubElement(stats_elem, "stat")
                stat_elem.set("name", key)
                stat_elem.text = str(value)
    
    # Findings
    if 'findings' in report and report['findings']:
        findings_elem = ET.SubElement(root, "findings")
        for finding in report['findings']:
            finding_elem = ET.SubElement(findings_elem, "finding")
            finding_elem.set("severity", finding.get('severity', 'unknown'))
            finding_elem.set("type", finding.get('type', 'unknown'))
            
            title_elem = ET.SubElement(finding_elem, "title")
            title_elem.text = finding.get('title', '')
            
            desc_elem = ET.SubElement(finding_elem, "description")
            desc_elem.text = finding.get('description', '')
    
    # Entities
    if 'entities' in report:
        entities_elem = ET.SubElement(root, "entities")
        entities = report['entities']
        for entity_type, items in entities.items():
            if items and isinstance(items, list) and len(items) > 0:
                type_elem = ET.SubElement(entities_elem, "entity_type")
                type_elem.set("name", entity_type)
                for item in items:
                    item_elem = ET.SubElement(type_elem, "entity")
                    item_elem.text = str(item)
    
    # Recommendations
    if 'recommendations' in report and report['recommendations']:
        recs_elem = ET.SubElement(root, "recommendations")
        for rec in report['recommendations']:
            rec_elem = ET.SubElement(recs_elem, "recommendation")
            rec_elem.text = rec
    
    # Convert to string
    ET.indent(root)
    xml_str = ET.tostring(root, encoding='utf-8', xml_declaration=True)
    
    buf = io.BytesIO()
    buf.write(xml_str)
    buf.seek(0)
    return buf


def export_html(report: Dict[str, Any]) -> io.BytesIO:
    """Export report as HTML"""
    html_lines = []
    html_lines.append("<!DOCTYPE html>")
    html_lines.append("<html lang='en'>")
    html_lines.append("<head>")
    html_lines.append("<meta charset='UTF-8'>")
    html_lines.append("<meta name='viewport' content='width=device-width, initial-scale=1.0'>")
    html_lines.append("<title>DONNA AI Intelligence Report</title>")
    html_lines.append("<style>")
    html_lines.append("""
        body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #1a237e; border-bottom: 3px solid #3949ab; padding-bottom: 10px; }
        h2 { color: #283593; margin-top: 30px; }
        h3 { color: #3949ab; }
        .summary { background: #e3f2fd; padding: 15px; border-left: 4px solid #2196f3; margin: 20px 0; }
        .finding { background: #fff3e0; padding: 15px; margin: 15px 0; border-left: 4px solid #ff9800; }
        .finding.high { border-left-color: #f44336; background: #ffebee; }
        .finding.medium { border-left-color: #ff9800; background: #fff3e0; }
        .finding.low { border-left-color: #4caf50; background: #e8f5e9; }
        .entity-list { background: #f5f5f5; padding: 10px; margin: 10px 0; }
        .entity-item { display: inline-block; background: white; padding: 5px 10px; margin: 5px; border-radius: 3px; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        th { background: #3949ab; color: white; }
        .badge { display: inline-block; padding: 3px 8px; border-radius: 3px; font-size: 0.85em; font-weight: bold; }
        .badge.high { background: #f44336; color: white; }
        .badge.medium { background: #ff9800; color: white; }
        .badge.low { background: #4caf50; color: white; }
    """)
    html_lines.append("</style>")
    html_lines.append("</head>")
    html_lines.append("<body>")
    html_lines.append("<div class='container'>")
    
    # Title
    query = report.get('query', 'Intelligence Report')
    html_lines.append(f"<h1>DONNA AI Intelligence Report</h1>")
    html_lines.append(f"<p><strong>Query:</strong> {query}</p>")
    html_lines.append(f"<p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>")
    
    # Summary
    if 'summary' in report or 'ai_report' in report:
        summary_text = report.get('summary') or report.get('ai_report', {}).get('executive_summary', '')
        html_lines.append("<h2>Executive Summary</h2>")
        html_lines.append(f"<div class='summary'>{summary_text}</div>")
    
    # Statistics
    if 'statistics' in report:
        html_lines.append("<h2>Statistics</h2>")
        html_lines.append("<table>")
        html_lines.append("<tr><th>Metric</th><th>Value</th></tr>")
        stats = report['statistics']
        for key, value in stats.items():
            if key != 'results_by_type' and not isinstance(value, dict):
                html_lines.append(f"<tr><td>{key.replace('_', ' ').title()}</td><td>{value}</td></tr>")
        html_lines.append("</table>")
    
    # Findings
    if 'findings' in report and report['findings']:
        html_lines.append("<h2>Key Findings</h2>")
        for finding in report['findings']:
            severity = finding.get('severity', 'medium').lower()
            html_lines.append(f"<div class='finding {severity}'>")
            html_lines.append(f"<h3>{finding.get('title', '')}</h3>")
            html_lines.append(f"<span class='badge {severity}'>{severity.upper()}</span>")
            html_lines.append(f"<p>{finding.get('description', '')}</p>")
            html_lines.append("</div>")
    
    # Entities
    if 'entities' in report:
        html_lines.append("<h2>Discovered Entities</h2>")
        entities = report['entities']
        for entity_type, items in entities.items():
            if items and isinstance(items, list) and len(items) > 0:
                html_lines.append(f"<h3>{entity_type.replace('_', ' ').title()} ({len(items)})</h3>")
                html_lines.append("<div class='entity-list'>")
                for item in items[:50]:  # Limit to 50
                    html_lines.append(f"<span class='entity-item'>{item}</span>")
                if len(items) > 50:
                    html_lines.append(f"<p><em>... and {len(items) - 50} more</em></p>")
                html_lines.append("</div>")
    
    # Recommendations
    if 'recommendations' in report and report['recommendations']:
        html_lines.append("<h2>Recommendations</h2>")
        html_lines.append("<ul>")
        for rec in report['recommendations']:
            html_lines.append(f"<li>{rec}</li>")
        html_lines.append("</ul>")
    
    html_lines.append("</div>")
    html_lines.append("</body>")
    html_lines.append("</html>")
    
    html_text = '\n'.join(html_lines)
    buf = io.BytesIO()
    buf.write(html_text.encode('utf-8'))
    buf.seek(0)
    return buf


def export_excel(report: Dict[str, Any]) -> io.BytesIO:
    """Export report as Excel (XLSX)"""
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
        
        wb = openpyxl.Workbook()
        
        # Summary sheet
        ws = wb.active
        ws.title = "Summary"
        ws['A1'] = "DONNA AI Intelligence Report"
        ws['A1'].font = Font(size=16, bold=True)
        ws['A2'] = f"Query: {report.get('query', 'Intelligence Report')}"
        ws['A3'] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        row = 5
        if 'summary' in report or 'ai_report' in report:
            ws['A' + str(row)] = "Executive Summary"
            ws['A' + str(row)].font = Font(bold=True, size=12)
            row += 1
            summary_text = report.get('summary') or report.get('ai_report', {}).get('executive_summary', '')
            ws['A' + str(row)] = summary_text
            ws['A' + str(row)].alignment = Alignment(wrap_text=True)
            row += 2
        
        # Statistics sheet
        if 'statistics' in report:
            ws2 = wb.create_sheet("Statistics")
            ws2['A1'] = "Metric"
            ws2['B1'] = "Value"
            ws2['A1'].font = Font(bold=True)
            ws2['B1'].font = Font(bold=True)
            
            row = 2
            stats = report['statistics']
            for key, value in stats.items():
                if key != 'results_by_type' and not isinstance(value, dict):
                    ws2['A' + str(row)] = key.replace('_', ' ').title()
                    ws2['B' + str(row)] = value
                    row += 1
        
        # Findings sheet
        if 'findings' in report and report['findings']:
            ws3 = wb.create_sheet("Findings")
            ws3['A1'] = "Title"
            ws3['B1'] = "Severity"
            ws3['C1'] = "Type"
            ws3['D1'] = "Description"
            for col in ['A', 'B', 'C', 'D']:
                ws3[col + '1'].font = Font(bold=True)
                ws3[col + '1'].fill = PatternFill(start_color="3949ab", end_color="3949ab", fill_type="solid")
                ws3[col + '1'].font = Font(bold=True, color="FFFFFF")
            
            row = 2
            for finding in report['findings']:
                ws3['A' + str(row)] = finding.get('title', '')
                ws3['B' + str(row)] = finding.get('severity', '')
                ws3['C' + str(row)] = finding.get('type', '')
                ws3['D' + str(row)] = finding.get('description', '')
                ws3['D' + str(row)].alignment = Alignment(wrap_text=True)
                row += 1
        
        # Entities sheet
        if 'entities' in report:
            ws4 = wb.create_sheet("Entities")
            ws4['A1'] = "Entity Type"
            ws4['B1'] = "Value"
            ws4['A1'].font = Font(bold=True)
            ws4['B1'].font = Font(bold=True)
            
            row = 2
            entities = report['entities']
            for entity_type, items in entities.items():
                if items and isinstance(items, list):
                    for item in items:
                        ws4['A' + str(row)] = entity_type.replace('_', ' ').title()
                        ws4['B' + str(row)] = str(item)
                        row += 1
        
        # Save to BytesIO
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        return buf
    except ImportError:
        # Fallback to CSV if openpyxl not available
        print("[EXPORTER] openpyxl not available, falling back to CSV")
        return export_csv([report.get('statistics', {})])
    except Exception as e:
        print(f"[EXPORTER] Excel generation error: {e}")
        return export_csv([report.get('statistics', {})])


def export_yaml(report: Dict[str, Any]) -> io.BytesIO:
    """Export report as YAML"""
    try:
        import yaml
        
        # Prepare YAML-friendly structure
        yaml_data = {
            'query': report.get('query', 'Intelligence Report'),
            'generated': datetime.now().isoformat(),
        }
        
        if 'summary' in report or 'ai_report' in report:
            yaml_data['summary'] = report.get('summary') or report.get('ai_report', {}).get('executive_summary', '')
        
        if 'statistics' in report:
            yaml_data['statistics'] = {k: v for k, v in report['statistics'].items() if not isinstance(v, dict)}
        
        if 'findings' in report and report['findings']:
            yaml_data['findings'] = report['findings']
        
        if 'entities' in report:
            yaml_data['entities'] = report['entities']
        
        if 'recommendations' in report and report['recommendations']:
            yaml_data['recommendations'] = report['recommendations']
        
        yaml_str = yaml.dump(yaml_data, default_flow_style=False, allow_unicode=True, sort_keys=False)
        
        buf = io.BytesIO()
        buf.write(yaml_str.encode('utf-8'))
        buf.seek(0)
        return buf
    except ImportError:
        # Fallback to JSON if PyYAML not available
        print("[EXPORTER] PyYAML not available, falling back to JSON")
        return export_json(report)
    except Exception as e:
        print(f"[EXPORTER] YAML generation error: {e}")
        return export_json(report)