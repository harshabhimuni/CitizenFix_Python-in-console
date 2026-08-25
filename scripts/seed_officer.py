import sys
import os
from datetime import datetime, timedelta

# Add root project path to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models import db, User, Complaint, StatusHistory, Feedback

def seed_database():
    app = create_app()

    with app.app_context():
        print("[+] Seeding database tables for CitizenFix...")

        # 1. Create Default Municipal Officer Accounts
        officer = User.query.filter_by(email='officer@city.gov').first()
        if not officer:
            officer = User(
                name='Chief Officer Alex Vance',
                email='officer@city.gov',
                role='officer'
            )
            officer.set_password('Officer@123')
            db.session.add(officer)
            print("  [+] Created Municipal Officer account: officer@city.gov / Officer@123")
        else:
            print("  [*] Municipal Officer account already exists.")

        # Ensure user account harshabhimuni@gmail.com has officer privileges
        my_user = User.query.filter_by(email='harshabhimuni@gmail.com').first()
        if my_user:
            my_user.role = 'officer'
            print("  [+] Promoted harshabhimuni@gmail.com to Municipal Officer role!")

        # 2. Create Default Citizen Account
        citizen = User.query.filter_by(email='citizen@example.com').first()
        if not citizen:
            citizen = User(
                name='Sarah Jenkins',
                email='citizen@example.com',
                role='citizen'
            )
            citizen.set_password('Citizen@123')
            db.session.add(citizen)
            print("  [+] Created Citizen account: citizen@example.com / Citizen@123")
        else:
            print("  [*] Citizen account already exists.")

        db.session.commit()

        # Check if sample complaints exist
        if Complaint.query.count() == 0:
            print("  [+] Creating sample civic complaints and duplicate clusters...")

            now = datetime.utcnow()

            # Sample 1: Pothole (High Priority, Pending)
            c1 = Complaint(
                user_id=citizen.id,
                title="Pothole Issue near Central Market Gate 2",
                category="Pothole",
                description="Deep dangerous pothole on the main road causing traffic hazard and vehicle tire damage. Urgent repair needed before monsoon rains.",
                latitude=28.6139,
                longitude=77.2090,
                address="Central Market Gate 2, Connaught Place",
                priority="High",
                status="Pending",
                created_at=now - timedelta(days=2)
            )
            db.session.add(c1)
            db.session.flush()

            h1 = StatusHistory(
                complaint_id=c1.id,
                status="Pending",
                note="Complaint submitted by citizen. AI auto-assigned High Priority due to traffic hazard severity.",
                timestamp=c1.created_at
            )
            db.session.add(h1)

            # Sample 2: Water Leak (High Priority, In Progress)
            c2 = Complaint(
                user_id=citizen.id,
                title="Water Leak near Block B Water Tank",
                category="Water Leak",
                description="Major underground pipe leak causing severe water flooding on the walkway and wastage of clean municipal water.",
                latitude=28.6160,
                longitude=77.2110,
                address="Block B Sector 4 Walkway",
                priority="High",
                status="In Progress",
                created_at=now - timedelta(days=4)
            )
            db.session.add(c2)
            db.session.flush()

            h2_1 = StatusHistory(
                complaint_id=c2.id,
                status="Pending",
                note="Report submitted by citizen.",
                timestamp=c2.created_at
            )
            h2_2 = StatusHistory(
                complaint_id=c2.id,
                status="In Progress",
                note="Dispatched Water Works Maintenance Team B-4 to inspect main pipeline.",
                updated_by_id=officer.id,
                timestamp=now - timedelta(days=1)
            )
            db.session.add_all([h2_1, h2_2])

            # Sample 3: Garbage (Medium Priority, Resolved with Feedback)
            c3 = Complaint(
                user_id=citizen.id,
                title="Garbage Dump near Community Park",
                category="Garbage",
                description="Uncollected municipal waste pile spreading foul smell near community park entrance.",
                latitude=28.6110,
                longitude=77.2070,
                address="Community Park North Gate",
                priority="Medium",
                status="Resolved",
                resolution_notes="Sanitation truck #12 cleared all waste piles and disinfected the area.",
                created_at=now - timedelta(days=6),
                updated_at=now - timedelta(days=1)
            )
            db.session.add(c3)
            db.session.flush()

            h3_1 = StatusHistory(
                complaint_id=c3.id,
                status="Pending",
                note="Complaint logged by citizen.",
                timestamp=c3.created_at
            )
            h3_2 = StatusHistory(
                complaint_id=c3.id,
                status="Resolved",
                note="Site cleared and sanitized by Municipal Sanitation Unit.",
                updated_by_id=officer.id,
                timestamp=c3.updated_at
            )
            db.session.add_all([h3_1, h3_2])

            # Add Feedback for Complaint 3
            fb3 = Feedback(
                complaint_id=c3.id,
                rating=5,
                comment="Extremely fast response by the municipal team! Park entrance is clean again.",
                created_at=now - timedelta(hours=12)
            )
            db.session.add(fb3)

            # Sample 4: Broken Streetlight (Medium Priority, Pending)
            c4 = Complaint(
                user_id=citizen.id,
                title="Broken Streetlight near Metro Pillar 142",
                category="Broken Streetlight",
                description="Streetlight pole completely dark at night creating severe safety hazard for pedestrians.",
                latitude=28.6175,
                longitude=77.2130,
                address="Metro Pillar 142 Avenue",
                priority="Medium",
                status="Pending",
                created_at=now - timedelta(hours=18)
            )
            db.session.add(c4)
            db.session.flush()

            h4 = StatusHistory(
                complaint_id=c4.id,
                status="Pending",
                note="Complaint logged.",
                timestamp=c4.created_at
            )
            db.session.add(h4)

            # Sample 5: Duplicate Report of Pothole (Complaint 1) within 25m
            c5 = Complaint(
                user_id=citizen.id,
                title="Pothole Issue near Central Market Gate 2",
                category="Pothole",
                description="Big pothole right outside Central Market. Dangerous for motorcycles.",
                latitude=28.6140, # ~15 meters from Complaint 1
                longitude=77.2091,
                address="Central Market Gate 2 Main Crossing",
                priority="High",
                status="Pending",
                duplicate_of_id=c1.id,
                created_at=now - timedelta(hours=6)
            )
            db.session.add(c5)
            db.session.flush()

            h5 = StatusHistory(
                complaint_id=c5.id,
                status="Pending",
                note=f"AI duplicate detection automatically linked ticket to primary complaint #{c1.id}.",
                timestamp=c5.created_at
            )
            db.session.add(h5)

            db.session.commit()
            print("  [+] Successfully seeded 5 sample complaints across categories & statuses!")

        print("[+] Seeding completed successfully!")

if __name__ == '__main__':
    seed_database()
