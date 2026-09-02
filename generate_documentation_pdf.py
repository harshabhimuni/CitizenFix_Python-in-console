"""
CitizenFix – PDF Documentation Generator
=========================================
Generates a comprehensive PDF documentation report for the CitizenFix platform.
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
from reportlab.lib.units import inch

def build_pdf(filename="CitizenFix_Project_Documentation.pdf"):
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )

    styles = getSampleStyleSheet()
    
    # Custom Palette
    PRIMARY = colors.HexColor("#1e1b4b")   # Dark Indigo
    ACCENT = colors.HexColor("#4f46e5")    # Indigo Accent
    SECONDARY = colors.HexColor("#0284c7") # Ocean Blue
    DARK_BG = colors.HexColor("#0f172a")   # Slate Dark
    LIGHT_BG = colors.HexColor("#f8fafc")  # Off-white
    BORDER = colors.HexColor("#e2e8f0")

    # Custom Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.white,
        alignment=1
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#cbd5e1"),
        alignment=1
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=PRIMARY,
        spaceBefore=14,
        spaceAfter=6
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=15,
        textColor=ACCENT,
        spaceBefore=10,
        spaceAfter=4
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6
    )

    code_style = ParagraphStyle(
        'Code_Custom',
        parent=styles['Code'],
        fontName='Courier',
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#0f172a")
    )

    elements = []

    # 1. HEADER BANNER
    banner_data = [
        [Paragraph("CitizenFix – Project Documentation", title_style)],
        [Paragraph("Civic Issue Intelligence & Municipal Command Platform | Comprehensive Architecture & Code Guide", subtitle_style)]
    ]
    banner_table = Table(banner_data, colWidths=[7.5*inch])
    banner_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), PRIMARY),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 16),
        ('BOTTOMPADDING', (0,0), (-1,-1), 16),
        ('ROUNDEDCORNERS', [6, 6, 6, 6])
    ]))
    elements.append(banner_table)
    elements.append(Spacer(1, 14))

    # 2. EXECUTIVE SUMMARY
    elements.append(Paragraph("1. Executive Summary", h1_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceBefore=2, spaceAfter=8))
    summary_text = (
        "<b>CitizenFix</b> is a full-stack civic complaint intelligence and municipal issue tracking system. "
        "It provides a seamless interface for citizens to report infrastructure problems (potholes, garbage dumps, "
        "water leakage, broken streetlights) and an integrated command center for municipal officers to route, track, "
        "and resolve reported issues in real-time."
    )
    elements.append(Paragraph(summary_text, body_style))
    elements.append(Spacer(1, 8))

    # 3. SYSTEM ARCHITECTURE
    elements.append(Paragraph("2. System Architecture & Core Modules", h1_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceBefore=2, spaceAfter=8))
    
    arch_data = [
        [Paragraph("<b>File Name</b>", body_style), Paragraph("<b>Component Type</b>", body_style), Paragraph("<b>Description & Key Responsibilities</b>", body_style)],
        [Paragraph("<b>server.py</b>", body_style), Paragraph("Python HTTP Server", body_style), Paragraph("Custom HTTP server using Python standard library (http.server). Serves index.html and routes REST API requests.", body_style)],
        [Paragraph("<b>database.py</b>", body_style), Paragraph("SQLite Database Engine", body_style), Paragraph("In-memory SQLite database manager. Handles user accounts, complaint tickets, status updates, and feedback.", body_style)],
        [Paragraph("<b>index.html</b>", body_style), Paragraph("Frontend UI (SPA)", body_style), Paragraph("Modern Single Page Application with glassmorphism UI. Contains Citizen Portal and Officer Command Center.", body_style)],
        [Paragraph("<b>run.py</b>", body_style), Paragraph("Entry Point Launcher", body_style), Paragraph("Launches the web server on http://localhost:8000 (or CLI mode with --cli flag).", body_style)]
    ]
    arch_table = Table(arch_data, colWidths=[1.3*inch, 1.6*inch, 4.6*inch])
    arch_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), LIGHT_BG),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(arch_table)
    elements.append(Spacer(1, 12))

    # 4. DATABASE SCHEMA DOCUMENTATION
    elements.append(Paragraph("3. Database Schema (SQLite)", h1_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceBefore=2, spaceAfter=8))

    db_text = "The system uses an in-memory SQLite database (`:memory:`) with 3 relational tables:"
    elements.append(Paragraph(db_text, body_style))

    schema_data = [
        [Paragraph("<b>Table</b>", body_style), Paragraph("<b>Columns & Data Types</b>", body_style), Paragraph("<b>Purpose</b>", body_style)],
        [
            Paragraph("<b>users</b>", body_style),
            Paragraph("id (INT PK), name (TEXT), email (TEXT UNIQUE), password (TEXT), role (TEXT), created_at (TEXT)", body_style),
            Paragraph("Stores citizen and municipal officer credentials.", body_style)
        ],
        [
            Paragraph("<b>complaints</b>", body_style),
            Paragraph("id (INT PK), user_id (INT FK), category (TEXT), description (TEXT), location (TEXT), priority (TEXT), status (TEXT), resolution_notes (TEXT), created_at (TEXT)", body_style),
            Paragraph("Stores reported civic issues and status progression.", body_style)
        ],
        [
            Paragraph("<b>feedback</b>", body_style),
            Paragraph("id (INT PK), complaint_id (INT FK UNIQUE), rating (INT), comment (TEXT), created_at (TEXT)", body_style),
            Paragraph("Stores 1–5 star ratings for resolved complaints.", body_style)
        ]
    ]
    schema_table = Table(schema_data, colWidths=[1.2*inch, 3.8*inch, 2.5*inch])
    schema_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), LIGHT_BG),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(schema_table)
    elements.append(Spacer(1, 12))

    # 5. REST API ENDPOINTS
    elements.append(Paragraph("4. REST API Specification", h1_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceBefore=2, spaceAfter=8))

    api_data = [
        [Paragraph("<b>Endpoint</b>", body_style), Paragraph("<b>Method</b>", body_style), Paragraph("<b>Request Body / Query</b>", body_style), Paragraph("<b>Response Output</b>", body_style)],
        [Paragraph("<b>/api/login</b>", body_style), Paragraph("POST", body_style), Paragraph("{email, password}", body_style), Paragraph("{success: true, user: {...}}", body_style)],
        [Paragraph("<b>/api/register</b>", body_style), Paragraph("POST", body_style), Paragraph("{name, email, password, role}", body_style), Paragraph("{success: true, message: '...'}", body_style)],
        [Paragraph("<b>/api/complaints</b>", body_style), Paragraph("GET", body_style), Paragraph("?user_id=1 or ?status=Pending", body_style), Paragraph("{success: true, complaints: [...]}", body_style)],
        [Paragraph("<b>/api/complaints</b>", body_style), Paragraph("POST", body_style), Paragraph("{user_id, category, location, description, priority}", body_style), Paragraph("{success: true, complaint_id: X}", body_style)],
        [Paragraph("<b>/api/update-status</b>", body_style), Paragraph("POST", body_style), Paragraph("{complaint_id, status, resolution_notes}", body_style), Paragraph("{success: true, message: '...'}", body_style)],
        [Paragraph("<b>/api/feedback</b>", body_style), Paragraph("POST", body_style), Paragraph("{complaint_id, rating, comment}", body_style), Paragraph("{success: true, message: '...'}", body_style)],
        [Paragraph("<b>/api/analytics</b>", body_style), Paragraph("GET", body_style), Paragraph("None", body_style), Paragraph("{success: true, analytics: {...}}", body_style)]
    ]
    api_table = Table(api_data, colWidths=[1.5*inch, 0.8*inch, 2.7*inch, 2.5*inch])
    api_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), LIGHT_BG),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    elements.append(api_table)
    elements.append(Spacer(1, 12))

    # 6. DEMO CREDENTIALS & HOW TO RUN
    elements.append(Paragraph("5. How to Run & Demo Accounts", h1_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=ACCENT, spaceBefore=2, spaceAfter=8))

    run_text = (
        "<b>Running the Application:</b><br/>"
        "1. Open Terminal inside project directory.<br/>"
        "2. Execute: <code>.venv\\Scripts\\python.exe run.py</code><br/>"
        "3. Open web browser at: <b>http://localhost:8000</b><br/><br/>"
        "<b>Default Demo Login Credentials:</b><br/>"
        "• <b>Citizen Account:</b> <code>citizen@example.com</code> / Password: <code>Citizen@123</code><br/>"
        "• <b>Municipal Officer Account:</b> <code>officer@city.gov</code> / Password: <code>Officer@123</code>"
    )
    elements.append(Paragraph(run_text, body_style))

    doc.build(elements)
    print(f"[+] Successfully generated PDF documentation: {filename}")

if __name__ == "__main__":
    build_pdf()
