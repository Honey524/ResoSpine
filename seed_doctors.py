#!/usr/bin/env python3
"""
Seed script to add sample doctors to the database
"""

import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.database.db import SessionLocal, engine, init_db
from backend.database.models import User, UserRole
from werkzeug.security import generate_password_hash

def seed_doctors():
    """Add sample doctors to the database"""
    
    # Initialize database
    init_db()
    
    db = SessionLocal()
    
    try:
        # Check existing doctors
        existing_doctors = db.query(User).filter_by(role=UserRole.DOCTOR).all()
        existing_emails = {doc.email for doc in existing_doctors}
        
        if len(existing_doctors) >= 5:
            print(f"✓ Database already has {len(existing_doctors)} doctor(s)")
            print("Skipping seed...")
            return
        
        # Sample doctors data
        doctors = [
            {
                'name': 'Dr. Sarah Johnson',
                'email': 'sarah.johnson@resospine.com',
                'password': 'doctor123',  # Change in production!
                'specialization': 'Orthopedic Spine Surgeon',
                'phone': '+1-555-0101',
                'role': UserRole.DOCTOR
            },
            {
                'name': 'Dr. Michael Chen',
                'email': 'michael.chen@resospine.com',
                'password': 'doctor123',
                'specialization': 'Neurosurgeon',
                'phone': '+1-555-0102',
                'role': UserRole.DOCTOR
            },
            {
                'name': 'Dr. Emily Rodriguez',
                'email': 'emily.rodriguez@resospine.com',
                'password': 'doctor123',
                'specialization': 'Physical Medicine & Rehabilitation',
                'phone': '+1-555-0103',
                'role': UserRole.DOCTOR
            },
            {
                'name': 'Dr. James Williams',
                'email': 'james.williams@resospine.com',
                'password': 'doctor123',
                'specialization': 'Pain Management Specialist',
                'phone': '+1-555-0104',
                'role': UserRole.DOCTOR
            },
            {
                'name': 'Dr. Lisa Anderson',
                'email': 'lisa.anderson@resospine.com',
                'password': 'doctor123',
                'specialization': 'Orthopedic Surgeon',
                'phone': '+1-555-0105',
                'role': UserRole.DOCTOR
            }
        ]
        
        # Add doctors to database
        print("\n🏥 Adding doctors to database...\n")
        
        added_count = 0
        for doc_data in doctors:
            # Skip if already exists
            if doc_data['email'] in existing_emails:
                print(f"  ⊘ Skipped: {doc_data['name']} (already exists)")
                continue
                
            doctor = User(
                name=doc_data['name'],
                email=doc_data['email'],
                password_hash=generate_password_hash(doc_data['password']),
                specialization=doc_data['specialization'],
                phone=doc_data['phone'],
                role=doc_data['role'],
                is_active=True
            )
            db.add(doctor)
            added_count += 1
            print(f"  ✓ Added: {doc_data['name']} ({doc_data['specialization']})")
        
        if added_count == 0:
            print("  All doctors already exist in database!")
            return
            
        db.commit()
        
        print(f"\n✅ Successfully added {added_count} doctor(s) to the database!")
        print("\nYou can now log in with any doctor account:")
        print("  Email: [doctor-name]@resospine.com")
        print("  Password: doctor123")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Error seeding doctors: {str(e)}")
        raise
    finally:
        db.close()


if __name__ == '__main__':
    print("=" * 70)
    print("RESOSPINE - DOCTOR SEEDING SCRIPT")
    print("=" * 70)
    seed_doctors()
    print("=" * 70)
