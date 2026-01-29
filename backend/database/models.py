"""
Database Models for ResoSpine
SQLAlchemy ORM models for persistent storage
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class UserRole(enum.Enum):
    """User role enumeration"""
    PATIENT = "patient"
    DOCTOR = "doctor"
    ADMIN = "admin"


class User(Base):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    specialization = Column(String(255), nullable=True)  # For doctors
    phone = Column(String(50), nullable=True)
    date_of_birth = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    sessions = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    scans = relationship("MRIScan", foreign_keys="MRIScan.patient_id", back_populates="patient")
    appointments_as_patient = relationship("Appointment", foreign_keys="Appointment.patient_id", back_populates="patient")
    appointments_as_doctor = relationship("Appointment", foreign_keys="Appointment.doctor_id", back_populates="doctor")
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'role': self.role.value,
            'specialization': self.specialization,
            'phone': self.phone,
            'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'is_active': self.is_active
        }


class Session(Base):
    """User session model for JWT refresh tokens"""
    __tablename__ = 'sessions'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    refresh_token = Column(String(500), unique=True, nullable=False, index=True)
    access_token = Column(String(500), nullable=True)
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(500), nullable=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="sessions")


class MRIScan(Base):
    """MRI scan records"""
    __tablename__ = 'mri_scans'
    
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    image_url = Column(String(500), nullable=False)  # Cloud storage URL
    image_filename = Column(String(255), nullable=False)
    region = Column(String(50), nullable=True)  # cervical, lumbar
    prediction = Column(String(50), nullable=True)  # Normal, Abnormal
    confidence = Column(Float, nullable=True)
    heatmap_url = Column(String(500), nullable=True)
    diagnosis = Column(Text, nullable=True)
    treatment_suggestions = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("User", foreign_keys=[patient_id], back_populates="scans")
    reports = relationship("Report", back_populates="scan")
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'image_url': self.image_url,
            'region': self.region,
            'prediction': self.prediction,
            'confidence': self.confidence,
            'heatmap_url': self.heatmap_url,
            'diagnosis': self.diagnosis,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Appointment(Base):
    """Appointment model"""
    __tablename__ = 'appointments'
    
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    doctor_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    appointment_date = Column(DateTime, nullable=False)
    appointment_type = Column(String(100), nullable=False)  # Consultation, Follow-up, etc.
    status = Column(String(50), default='scheduled')  # scheduled, completed, cancelled
    notes = Column(Text, nullable=True)
    # Payment fields
    payment_status = Column(String(50), default='pending')  # pending, paid, free
    payment_id = Column(String(255), nullable=True)
    payment_amount = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("User", foreign_keys=[patient_id], back_populates="appointments_as_patient")
    doctor = relationship("User", foreign_keys=[doctor_id], back_populates="appointments_as_doctor")
    
    def to_dict(self):
        return {
            'id': self.id,
            'patient_id': self.patient_id,
            'doctor_id': self.doctor_id,
            'date': self.appointment_date.isoformat() if self.appointment_date else None,
            'type': self.appointment_type,
            'status': self.status,
            'notes': self.notes
        }


class Report(Base):
    """Medical report model"""
    __tablename__ = 'reports'
    
    id = Column(Integer, primary_key=True)
    scan_id = Column(Integer, ForeignKey('mri_scans.id'), nullable=False)
    report_type = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    generated_by = Column(String(50), default='AI')  # AI, Doctor
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    scan = relationship("MRIScan", back_populates="reports")
    
    def to_dict(self):
        return {
            'id': self.id,
            'scan_id': self.scan_id,
            'type': self.report_type,
            'content': self.content,
            'generated_by': self.generated_by,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class ChatMessage(Base):
    """Chat history with AI assistants"""
    __tablename__ = 'chat_messages'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    message = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    assistant_type = Column(String(50), nullable=False)  # doctor, patient
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'message': self.message,
            'response': self.response,
            'assistant_type': self.assistant_type,
            'is_read': self.is_read,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
