#!/usr/bin/env python3
"""
Deletes users with specific names and cleans up related records.
Run with: python backend/scripts/delete_users.py
You can set DATABASE_URL in the environment to point to the target DB.
"""
import os
import sys
from sqlalchemy import or_

from backend.database.db import get_db, DATABASE_URL
from backend.database import models

TARGET_NAMES = ["aditya", "dr aditya"]


def confirm():
    print("About to delete users with names:", ", ".join(TARGET_NAMES))
    print("Database URL:", DATABASE_URL)
    ans = input("Type YES to proceed: ")
    return ans.strip() == "YES"


def main():
    if not confirm():
        print("Aborted by user.")
        sys.exit(1)

    with get_db() as db:
        users = db.query(models.User).filter(models.User.name.in_(TARGET_NAMES)).all()
        if not users:
            print("No matching users found.")
            return

        for user in users:
            uid = user.id
            print(f"Deleting user {user.name!r} (id={uid}) and related records...")

            # Delete appointments where user is patient or doctor
            deleted_appointments = db.query(models.Appointment).filter(
                or_(models.Appointment.patient_id == uid, models.Appointment.doctor_id == uid)
            ).delete(synchronize_session=False)
            print(f"  → Deleted {deleted_appointments} appointments")

            # Delete chat messages
            deleted_msgs = db.query(models.ChatMessage).filter(models.ChatMessage.user_id == uid).delete(synchronize_session=False)
            print(f"  → Deleted {deleted_msgs} chat messages")

            # For scans, delete reports first, then scans
            scans = db.query(models.MRIScan).filter(models.MRIScan.patient_id == uid).all()
            total_reports_deleted = 0
            for scan in scans:
                rdel = db.query(models.Report).filter(models.Report.scan_id == scan.id).delete(synchronize_session=False)
                total_reports_deleted += rdel
            if scans:
                sdel = db.query(models.MRIScan).filter(models.MRIScan.patient_id == uid).delete(synchronize_session=False)
            else:
                sdel = 0
            print(f"  → Deleted {total_reports_deleted} reports and {sdel} scans")

            # Delete sessions (if any)
            sss = db.query(models.Session).filter(models.Session.user_id == uid).delete(synchronize_session=False)
            print(f"  → Deleted {sss} sessions")

            # Finally delete the user
            db.delete(user)
            print(f"  → Scheduled deletion of user id={uid}")

        # Commit happens on exiting get_db() context
        print("Committing changes...")

    print("Done.")


if __name__ == '__main__':
    main()
