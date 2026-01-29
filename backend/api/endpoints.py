"""
Additional API endpoints for appointments, patients, and reports
NOTE: Mock appointment endpoints have been disabled. 
Use backend/api/appointments.py for real database-backed appointments.
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import uuid

api_bp = Blueprint('api', __name__)

# Mock database - DEPRECATED: Use real database endpoints
# appointments_db = []
# patients_db = {}
# reports_db = []


# DISABLED: Use /api/appointments from appointments.py blueprint instead
# This ensures all data comes from the real PostgreSQL database
# @api_bp.route('/api/appointments', methods=['GET', 'POST'])
# def manage_appointments():
#     """
#     Get all appointments or create new appointment
#     """
#     pass


# DISABLED: Patients should come from database User model
# @api_bp.route('/api/patients', methods=['GET'])
# def get_patients():
#     """
#     Get all patients (for doctor dashboard)
#     """
#     pass


# DISABLED: Patient management should use database
# @api_bp.route('/api/patients/<patient_id>', methods=['GET', 'PUT'])
# def manage_patient(patient_id):
#     """
#     Get or update patient information
#     """
#     pass

# DISABLED: Reports should use database
# @api_bp.route('/api/reports', methods=['GET', 'POST'])
# def manage_reports():
#     """
#     Get all reports or create new report
#     """
#     pass


# DISABLED: Stats are calculated in real-time from database
# Doctor dashboard calculates stats from actual appointments and scans
# @api_bp.route('/api/stats/doctor', methods=['GET'])
# def get_doctor_stats():
#     """
#     Get statistics for doctor dashboard
#     """
#     pass


# DISABLED: Stats are calculated in real-time from database
# @api_bp.route('/api/stats/patient', methods=['GET'])
# def get_patient_stats():
#     """
#     Get statistics for patient dashboard
#     """
#     pass
