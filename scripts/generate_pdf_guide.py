import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

def generate_pdf():
    pdf_path = os.path.join(os.path.dirname(__file__), '..', 'CitizenFix_Interview_Guide.pdf')
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom Color Palette
    primary_color = colors.HexColor("#0f172a") # Slate Dark
    accent_color = colors.HexColor("#2563eb")  # Blue Accent
    secondary_color = colors.HexColor("#06b6d4")# Cyan
    bg_light = colors.HexColor("#f8fafc")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=primary_color,
        alignment=TA_CENTER,
        spaceAfter=6
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=14,
        textColor=accent_color,
        alignment=TA_CENTER,
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=primary_color,
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1e293b"),
        alignment=TA_LEFT,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=body_style,
        leftIndent=12,
        spaceAfter=4
    )

    story = []

    # Title Banner
    story.append(Paragraph("CitizenFix – Civic Issue Intelligence Platform", title_style))
    story.append(Paragraph("Complete Technical Architecture & Interview Presentation Guide", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=accent_color, spaceAfter=12))

    # Section 1: Executive Elevator Pitch
    story.append(Paragraph("1. Executive Summary & 30-Second Elevator Pitch", h1_style))
    summary_text = (
        "<b>CitizenFix</b> is an AI-powered civic complaint management system built for smart city governance. "
        "Citizens report infrastructure issues (potholes, garbage dumps, water leaks, broken streetlights, stray animals) "
        "by uploading photos and tagging GPS coordinates. The platform leverages computer vision to classify issue categories, "
        "perceptual image hashing (dHash/pHash) and Haversine geo-fencing to detect duplicate reports within 50m, "
        "and a Scikit-Learn Random Forest Classifier to score resolution priority (High/Medium/Low). "
        "Complaints are automatically routed to a Government Officer Command Center featuring GIS mapping and Chart.js velocity analytics."
    )
    story.append(Paragraph(summary_text, body_style))
    story.append(Spacer(1, 8))

    # Section 2: Tools & Tech Stack Table
    story.append(Paragraph("2. Tools & Technology Stack Summary", h1_style))
    
    table_data = [
        [Paragraph("<b>Domain</b>", body_style), Paragraph("<b>Tools / Tech Used</b>", body_style), Paragraph("<b>Architectural Purpose</b>", body_style)],
        [Paragraph("Backend", body_style), Paragraph("Python 3.11, Flask 3.0", body_style), Paragraph("Application Factory pattern & modular Blueprints (auth, citizen, officer, api).", body_style)],
        [Paragraph("Database & ORM", body_style), Paragraph("SQLAlchemy ORM, SQLite", body_style), Paragraph("Database-agnostic ORM allowing seamless swapping to MySQL/PostgreSQL.", body_style)],
        [Paragraph("Auth & Security", body_style), Paragraph("Flask-Login, Werkzeug", body_style), Paragraph("PBKDF2/SHA256 password hashing, RBAC, and Government Badge Code verification.", body_style)],
        [Paragraph("Machine Learning", body_style), Paragraph("Scikit-Learn", body_style), Paragraph("RandomForestClassifier scoring priority based on category, NLP keywords & duplicate count.", body_style)],
        [Paragraph("Computer Vision", body_style), Paragraph("OpenCV, Pillow, MobileNetV2", body_style), Paragraph("Color histogram & texture feature extraction for auto-photo classification.", body_style)],
        [Paragraph("Duplicate AI", body_style), Paragraph("ImageHash, Haversine", body_style), Paragraph("Spatial geo-distance check (<50m) + perceptual hash similarity to cluster tickets.", body_style)],
        [Paragraph("GIS & Maps", body_style), Paragraph("Google Maps, Leaflet.js", body_style), Paragraph("Interactive pin picker & government multi-marker GIS map view.", body_style)],
        [Paragraph("Analytics", body_style), Paragraph("Chart.js", body_style), Paragraph("Doughnut, Bar, and Resolution Velocity charts for municipal SLA monitoring.", body_style)],
        [Paragraph("DevOps & QA", body_style), Paragraph("Pytest, Docker, VS Code", body_style), Paragraph("Automated unit test suite (11 tests), Docker containerization, F5 debug configs.", body_style)],
    ]

    t = Table(table_data, colWidths=[90, 140, 310])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), bg_light),
        ('TEXTCOLOR', (0, 0), (-1, 0), primary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))

    # Section 3: The 3 AI/ML Modules
    story.append(Paragraph("3. Deep Dive: The 3 AI/ML Engines", h1_style))
    story.append(Paragraph("• <b>Image Classification Engine (app/ai/classify.py)</b>: Analyzes uploaded photo features using color histograms, texture clutter variance, and illumination. Example: Asphalt grey tones ➔ Pothole; Blue cyan dominance ➔ Water Leak; Top-half dark contrast ➔ Broken Streetlight.", bullet_style))
    story.append(Paragraph("• <b>Duplicate Detection Engine (app/ai/duplicate_detect.py)</b>: Uses the Haversine formula to compute spatial distance in meters between GPS points, combined with ImageHash pHash visual difference. Flags tickets within 50m radius as duplicates and auto-resolves linked tickets when the master issue is fixed.", bullet_style))
    story.append(Paragraph("• <b>Priority Prediction Engine (app/ai/priority_predict.py)</b>: Scikit-Learn Random Forest classifier evaluating feature vectors [CategoryWeight, TextLength, SeverityKeywordCount, HasHazardWord, DuplicateCount, HasExclamation] to output High, Medium, or Low priority.", bullet_style))
    story.append(Spacer(1, 8))

    # Section 4: Key Interview Talking Points
    story.append(Paragraph("4. Key Architecture Talking Points for Interviewers", h1_style))
    story.append(Paragraph("1. <b>Dual Authentication Security</b>: Role-isolated portals for Citizen Login (/auth/login) and Government Officer Login (/auth/officer-login) requiring a Government Badge Security Passcode (<code>GOV-SEC-2026</code>).", bullet_style))
    story.append(Paragraph("2. <b>High System Reliability & Graceful Degradation</b>: Maps automatically fall back from Google Maps to Leaflet.js (OpenStreetMap) if no API key is present. AI engines fall back to visual feature extraction if heavy ML models are offline.", bullet_style))
    story.append(Paragraph("3. <b>End-to-End SLA Lifecycle</b>: Citizen submission ➔ AI auto-classification & duplicate check ➔ Priority prediction ➔ Officer resolution proof upload ➔ Citizen 5-star rating feedback.", bullet_style))

    doc.build(story)
    print(f"[+] Successfully generated PDF guide at: {pdf_path}")

if __name__ == '__main__':
    generate_pdf()
