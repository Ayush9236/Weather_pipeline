#!/usr/bin/env python
"""
Generate a comprehensive PDF from all documentation files.
"""

import os
from pathlib import Path
from datetime import datetime

# Try to import PDF library - will install if needed
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
except ImportError:
    print("Installing required packages...")
    os.system("pip install reportlab")
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY


def create_documentation_pdf():
    """Create comprehensive documentation PDF."""
    
    # PDF file setup
    output_file = Path('WEATHER_PIPELINE_COMPLETE_DOCUMENTATION.pdf')
    doc = SimpleDocTemplate(
        str(output_file),
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f4788'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#2e5090'),
        spaceAfter=12,
        spaceBefore=12,
        fontName='Helvetica-Bold'
    )
    
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=11,
        alignment=TA_JUSTIFY,
        spaceAfter=12,
    )
    
    code_style = ParagraphStyle(
        'Code',
        parent=styles['Normal'],
        fontSize=9,
        fontName='Courier',
        textColor=colors.HexColor('#444444'),
        spaceAfter=12,
        backColor=colors.HexColor('#f5f5f5'),
    )
    
    # Content list
    elements = []
    
    # Title Page
    elements.append(Spacer(1, 1*inch))
    elements.append(Paragraph("🌤️ Weather Data Pipeline System", title_style))
    elements.append(Paragraph("Complete Documentation Package", heading_style))
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", normal_style))
    elements.append(Paragraph("Version: 1.0 - Production Ready", normal_style))
    elements.append(Spacer(1, 0.5*inch))
    
    # Add Table of Contents
    elements.append(PageBreak())
    elements.append(Paragraph("📋 Table of Contents", heading_style))
    elements.append(Spacer(1, 0.2*inch))
    
    toc_items = [
        "1. Project Overview & Setup",
        "2. Architecture & Design Patterns",
        "3. Code Structure & Modules",
        "4. Database Schema & Relationships",
        "5. Complete API Reference",
        "6. Configuration Guide",
        "7. Testing & Validation",
        "8. Deployment Instructions",
        "9. Troubleshooting & Support",
    ]
    
    for item in toc_items:
        elements.append(Paragraph(f"• {item}", normal_style))
    
    # Read and add SUBMISSION_DOCUMENTATION content
    elements.append(PageBreak())
    
    submission_file = Path('SUBMISSION_DOCUMENTATION.md')
    if submission_file.exists():
        with open(submission_file, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Split by headers and add to PDF
            lines = content.split('\n')
            for line in lines:
                if line.startswith('# '):
                    elements.append(PageBreak())
                    elements.append(Paragraph(line.replace('# ', '').strip(), title_style))
                elif line.startswith('## '):
                    elements.append(Spacer(1, 0.15*inch))
                    elements.append(Paragraph(line.replace('## ', '').strip(), heading_style))
                elif line.startswith('### '):
                    elements.append(Paragraph(line.replace('### ', '').strip(), heading_style))
                elif line.startswith('```'):
                    continue
                elif line.strip() and not line.startswith('|') and len(line.strip()) > 3:
                    # Clean up markdown syntax
                    clean_line = line.replace('**', '').replace('`', '')
                    if clean_line.strip():
                        elements.append(Paragraph(clean_line, normal_style))
                elif line.strip().startswith('|'):
                    elements.append(Spacer(1, 0.1*inch))
                else:
                    if line.strip():
                        elements.append(Spacer(1, 0.05*inch))
    
    # Add footer info
    elements.append(PageBreak())
    elements.append(Paragraph("📞 Support & Contact", heading_style))
    elements.append(Spacer(1, 0.1*inch))
    elements.append(Paragraph(
        "For issues, questions, or contributions, please refer to the project repository or contact the development team.",
        normal_style
    ))
    
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph("✅ Project Status: PRODUCTION READY", heading_style))
    elements.append(Paragraph(
        "All components tested and documented. Ready for deployment and submission.",
        normal_style
    ))
    
    # Build PDF
    try:
        doc.build(elements)
        return output_file
    except Exception as e:
        print(f"Error creating PDF: {e}")
        return None


if __name__ == '__main__':
    print("🔄 Generating comprehensive documentation PDF...")
    result = create_documentation_pdf()
    
    if result:
        file_size = result.stat().st_size / (1024 * 1024)  # Convert to MB
        print(f"✅ PDF created successfully!")
        print(f"📄 File: {result.name}")
        print(f"📊 Size: {file_size:.2f} MB")
        print(f"📍 Location: {result.absolute()}")
    else:
        print("❌ Failed to create PDF")
