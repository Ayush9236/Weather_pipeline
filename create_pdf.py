#!/usr/bin/env python
"""Convert HTML documentation to PDF using fpdf2"""

from fpdf import FPDF
from pathlib import Path
import html

class PDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.cell(0, 10, f"Weather Data Pipeline - Page {self.page_no()}", 0, 1, "R")
            self.ln(10)
    
    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.cell(0, 10, f"{self.page_no()}", 0, 0, "C")

def create_pdf():
    """Create PDF from the comprehensive documentation"""
    
    pdf = PDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # Title Page
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(31, 71, 136)
    pdf.ln(40)
    pdf.cell(0, 20, "Weather Data Pipeline System", 0, 1, "C")
    
    pdf.set_font("Helvetica", "", 14)
    pdf.set_text_color(46, 80, 144)
    pdf.cell(0, 20, "Complete Documentation Package", 0, 1, "C")
    
    pdf.set_text_color(100, 100, 100)
    pdf.ln(30)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 10, "Version 1.0 - Production Ready", 0, 1, "C")
    pdf.ln(40)
    pdf.cell(0, 10, "Generated: " + str(Path('SUBMISSION_DOCUMENTATION.md').stat().st_mtime), 0, 1, "C")
    
    # Add main content from submission documentation
    pdf.add_page()
    pdf.set_text_color(0, 0, 0)
    
    # Read documentation
    submission_file = Path('SUBMISSION_DOCUMENTATION.md')
    if submission_file.exists():
        with open(submission_file, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Split into sections and add to PDF
            lines = content.split('\n')
            for line in lines:
                try:
                    # Clean up special characters
                    clean_line = line.replace('✅', '[OK]').replace('✓', '[OK]').replace('🌤️', '').replace('⚠️', '[WARN]')
                    clean_line = clean_line.replace('•', '-').replace('—', '-').replace('●', '-')
                    clean_line = clean_line.replace('└', '|').replace('├', '|').replace('┌', '+').replace('─', '-')
                    
                    if clean_line.startswith('# ') and not clean_line.startswith('## '):
                        # New section - add page break
                        if pdf.page_no() > 1:
                            pdf.add_page()
                        pdf.set_font("Helvetica", "B", 14)
                        pdf.set_text_color(31, 71, 136)
                        title = clean_line.replace('# ', '').strip()
                        pdf.cell(0, 10, title[:80], 0, 1)  # Limit title length
                        pdf.set_text_color(0, 0, 0)
                        pdf.ln(5)
                    
                    elif clean_line.startswith('## '):
                        pdf.set_font("Helvetica", "B", 12)
                        pdf.set_text_color(46, 80, 144)
                        subtitle = clean_line.replace('## ', '').strip()
                        pdf.cell(0, 8, subtitle[:80], 0, 1)
                        pdf.set_text_color(0, 0, 0)
                        pdf.ln(3)
                    
                    elif clean_line.startswith('### '):
                        pdf.set_font("Helvetica", "B", 11)
                        subsubtitle = clean_line.replace('### ', '').strip()
                        pdf.cell(0, 8, subsubtitle[:80], 0, 1)
                        pdf.ln(2)
                    
                    elif '[OK]' in clean_line or '[WARN]' in clean_line:
                        pdf.set_font("Helvetica", "", 10)
                        pdf.set_text_color(0, 100, 0)
                        text = clean_line.strip()[:150]
                        if text:
                            pdf.multi_cell(0, 5, text)
                        pdf.set_text_color(0, 0, 0)
                    
                    elif clean_line.strip().startswith('-') or clean_line.strip().startswith('*'):
                        pdf.set_font("Helvetica", "", 10)
                        text = clean_line.strip()[2:] if len(clean_line.strip()) > 2 else clean_line.strip()
                        if text:
                            text = text[:150]  # Limit line length
                            pdf.multi_cell(0, 5, "- " + text)
                    
                    elif clean_line.strip() and len(clean_line.strip()) > 5:
                        pdf.set_font("Helvetica", "", 10)
                        # Remove markdown
                        text = clean_line.replace('**', '').replace('`', '').replace('__', '')
                        text = text.strip()[:150]  # Limit line length
                        if text:
                            pdf.multi_cell(0, 5, text)
                except Exception as e:
                    # Silently skip lines that cause encoding errors
                    pass
    
    # Save PDF
    output_file = 'WEATHER_PIPELINE_COMPLETE_DOCUMENTATION.pdf'
    pdf.output(output_file)
    
    file_size = Path(output_file).stat().st_size / (1024 * 1024)
    print(f"✅ PDF created successfully!")
    print(f"📄 File: {output_file}")
    print(f"📊 Size: {file_size:.2f} MB")
    print(f"📍 Location: {Path(output_file).absolute()}")

if __name__ == '__main__':
    print("🔄 Creating PDF from documentation...")
    create_pdf()
