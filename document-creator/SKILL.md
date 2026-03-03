---
name: document-creator
description: "Create documents in Word (DOCX), Excel (XLSX), and PDF formats. Use when: user needs to generate documents, spreadsheets, or PDFs programmatically. Supports text, tables, images, and formatting."
homepage: https://github.com/openclaw/openclaw
metadata: { "openclaw": { "emoji": "📄", "requires": { "bins": ["pandoc", "libreoffice", "python3"] } } }
---

# Document Creator Skill

Generate Word documents, Excel spreadsheets, and PDF files from the command line.

## When to Use

✅ **USE this skill when:**

- "Create a Word document"
- "Generate an Excel spreadsheet"
- "Make a PDF from this text"
- "Create a report in DOCX"
- "Export data to Excel"
- "Convert markdown to PDF"

## When NOT to Use

❌ **DON'T use this skill when:**

- Complex document editing → use desktop applications
- Interactive form creation → use specialized tools
- Advanced Excel formulas/macros → use Python with openpyxl directly
- High-fidelity PDF design → use LaTeX or professional tools

## Required Tools Installation

### Ubuntu/Debian
```bash
# Pandoc (document conversion)
sudo apt install pandoc

# LibreOffice (headless conversion)
sudo apt install libreoffice-calc libreoffice-writer

# Python with libraries
sudo apt install python3-pip
pip3 install python-docx openpyxl reportlab

# For PDF generation via pandoc
sudo apt install texlive-latex-base texlive-fonts-recommended
```

### macOS
```bash
brew install pandoc libreoffice
pip3 install python-docx openpyxl reportlab
```

## Creating Word Documents (DOCX)

### Using Pandoc (Markdown → DOCX)

```bash
# Simple conversion
pandoc input.md -o output.docx

# With template
pandoc input.md -o output.docx --reference-doc=template.docx

# From text directly
echo "# Title\n\nContent here" | pandoc -o output.docx
```

### Using Python (python-docx)

```bash
# Create a simple Word document
python3 << 'EOF'
from docx import Document
doc = Document()
doc.add_heading('Document Title', 0)
doc.add_paragraph('This is a paragraph.')
doc.add_heading('Section 1', level=1)
doc.add_paragraph('More content here.')
table = doc.add_table(rows=2, cols=2)
table.cell(0, 0).text = 'Cell 1'
table.cell(0, 1).text = 'Cell 2'
doc.save('output.docx')
EOF
```

### Quick Word Document

```bash
# Minimal document
cat > /tmp/doc.md << 'EOF'
# Report Title

Date: $(date +%Y-%m-%d)

## Summary

This is the summary section.

## Details

- Point 1
- Point 2
- Point 3
EOF
pandoc /tmp/doc.md -o report.docx
```

## Creating Excel Spreadsheets (XLSX)

### Using Python (openpyxl)

```bash
# Create a simple spreadsheet
python3 << 'EOF'
from openpyxl import Workbook
wb = Workbook()
ws = wb.active
ws.title = "Data"

# Headers
ws['A1'] = 'Name'
ws['B1'] = 'Value'
ws['C1'] = 'Date'

# Data
ws.append(['Item 1', 100, '2024-01-01'])
ws.append(['Item 2', 200, '2024-01-02'])
ws.append(['Item 3', 300, '2024-01-03'])

# Formula
ws['B5'] = '=SUM(B2:B4)'

wb.save('spreadsheet.xlsx')
EOF
```

### From CSV to Excel

```bash
# Convert CSV to Excel
python3 << 'EOF'
import csv
from openpyxl import Workbook

wb = Workbook()
ws = wb.active

with open('data.csv', 'r') as f:
    reader = csv.reader(f)
    for row in reader:
        ws.append(row)

wb.save('output.xlsx')
EOF
```

### Multiple Sheets

```bash
python3 << 'EOF'
from openpyxl import Workbook
wb = Workbook()

# Sheet 1
ws1 = wb.active
ws1.title = "Sales"
ws1.append(['Product', 'Q1', 'Q2', 'Q3', 'Q4'])
ws1.append(['Widget', 100, 150, 200, 250])

# Sheet 2
ws2 = wb.create_sheet("Inventory")
ws2.append(['Item', 'Stock'])
ws2.append(['Widget A', 50])

wb.save('multi_sheet.xlsx')
EOF
```

## Creating PDFs

### Using Pandoc (Markdown → PDF)

```bash
# Markdown to PDF
pandoc input.md -o output.pdf

# With custom margins
pandoc input.md -o output.pdf -V geometry:margin=1in

# From text directly
echo "# Title\n\nContent" | pandoc -o output.pdf
```

### Using LibreOffice (Headless)

```bash
# Convert DOCX to PDF
libreoffice --headless --convert-to pdf input.docx --outdir /path/to/output

# Convert ODT to PDF
libreoffice --headless --convert-to pdf input.odt --outdir /path/to/output

# Convert XLSX to PDF
libreoffice --headless --convert-to pdf input.xlsx --outdir /path/to/output
```

### Using Python (ReportLab)

```bash
# Create PDF programmatically
python3 << 'EOF'
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

c = canvas.Canvas("output.pdf", pagesize=letter)
width, height = letter

# Title
c.setFont("Helvetica-Bold", 24)
c.drawString(100, height - 100, "Document Title")

# Content
c.setFont("Helvetica", 12)
c.drawString(100, height - 150, "This is a line of text.")
c.drawString(100, height - 170, "This is another line.")

# Save
c.save()
EOF
```

### HTML to PDF (wkhtmltopdf)

```bash
# Install: sudo apt install wkhtmltopdf
wkhtmltopdf input.html output.pdf
```

## Quick Templates

### Simple Report (DOCX)

```bash
python3 << 'EOF'
from docx import Document
from datetime import datetime

doc = Document()
doc.add_heading('Monthly Report', 0)
doc.add_paragraph(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}')
doc.add_paragraph()
doc.add_heading('Executive Summary', level=1)
doc.add_paragraph('This report covers...')
doc.add_heading('Key Metrics', level=1)

# Add table
metrics = [
    ('Revenue', '$100,000'),
    ('Expenses', '$75,000'),
    ('Profit', '$25,000')
]
table = doc.add_table(rows=1, cols=2)
table.style = 'Light Grid Accent 1'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Metric'
hdr_cells[1].text = 'Value'
for metric, value in metrics:
    row_cells = table.add_row().cells
    row_cells[0].text = metric
    row_cells[1].text = value

doc.save('monthly_report.docx')
EOF
```

### Data Table (Excel)

```bash
python3 << 'EOF'
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

wb = Workbook()
ws = wb.active
ws.title = "Report"

# Header style
header_font = Font(bold=True, color="FFFFFF")
header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")

# Headers
headers = ['ID', 'Name', 'Status', 'Amount']
for col, header in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=header)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal='center')

# Sample data
data = [
    [1, 'Project A', 'Active', 5000],
    [2, 'Project B', 'Pending', 7500],
    [3, 'Project C', 'Completed', 10000],
]

for row_data in data:
    ws.append(row_data)

# Auto-adjust column widths
for column in ws.columns:
    max_length = 0
    column_letter = column[0].column_letter
    for cell in column:
        try:
            if len(str(cell.value)) > max_length:
                max_length = len(str(cell.value))
        except:
            pass
    adjusted_width = min(max_length + 2, 50)
    ws.column_dimensions[column_letter].width = adjusted_width

wb.save('styled_report.xlsx')
EOF
```

### Simple PDF Invoice

```bash
python3 << 'EOF'
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

def create_invoice(filename, invoice_num, customer, items):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter
    
    # Header
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 50, "INVOICE")
    c.setFont("Helvetica", 10)
    c.drawString(400, height - 50, f"Invoice #: {invoice_num}")
    
    # Customer
    c.drawString(50, height - 100, f"Bill To: {customer}")
    
    # Items table header
    y = height - 150
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Description")
    c.drawString(300, y, "Qty")
    c.drawString(400, y, "Price")
    c.drawString(500, y, "Total")
    
    # Items
    c.setFont("Helvetica", 10)
    y -= 20
    total = 0
    for desc, qty, price in items:
        c.drawString(50, y, desc)
        c.drawString(300, y, str(qty))
        c.drawString(400, y, f"${price:.2f}")
        c.drawString(500, y, f"${qty * price:.2f}")
        total += qty * price
        y -= 20
    
    # Total
    c.setFont("Helvetica-Bold", 12)
    c.drawString(400, y - 20, "Total:")
    c.drawString(500, y - 20, f"${total:.2f}")
    
    c.save()

create_invoice(
    "invoice.pdf",
    "INV-001",
    "Acme Corp",
    [
        ("Consulting Services", 10, 150.00),
        ("Software License", 1, 500.00),
    ]
)
EOF
```

## Conversion Matrix

| From | To | Command |
|------|-----|---------|
| Markdown | DOCX | `pandoc input.md -o output.docx` |
| Markdown | PDF | `pandoc input.md -o output.pdf` |
| DOCX | PDF | `libreoffice --headless --convert-to pdf input.docx` |
| HTML | PDF | `pandoc input.html -o output.pdf` or `wkhtmltopdf` |
| CSV | XLSX | Python with openpyxl |
| TXT | DOCX | `pandoc input.txt -o output.docx` |

## Notes

- LibreOffice headless mode requires X11 display; use `xvfb-run` if needed: `xvfb-run libreoffice --headless ...`
- For complex documents, consider using Python libraries directly
- Pandoc requires TeX for PDF generation; alternative: use LibreOffice conversion
- Large datasets in Excel may need memory optimization
