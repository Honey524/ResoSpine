"""
MRI Scans API Blueprint
Real-time scan management
"""

from flask import Blueprint, request, jsonify
from backend.database.db import SessionLocal
from backend.database.models import MRIScan, User

scans_bp = Blueprint('scans', __name__)


@scans_bp.route('/api/scans', methods=['GET'])
def get_scans():
    """Get MRI scans for a user
    ---
    tags:
      - Scans
    parameters:
      - name: patient_id
        in: query
        type: integer
        required: true
        description: Patient ID
    responses:
      200:
        description: List of MRI scans
        schema:
          type: object
          properties:
            success:
              type: boolean
            scans:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  patient_id:
                    type: integer
                  region:
                    type: string
                  prediction:
                    type: string
                  confidence:
                    type: number
                  image_url:
                    type: string
                  heatmap_url:
                    type: string
                  diagnosis:
                    type: string
                  created_at:
                    type: string
      400:
        description: Missing patient_id
    """
    try:
        patient_id = request.args.get('patient_id')
        
        if not patient_id:
            return jsonify({'error': 'Patient ID required'}), 400
        
        db = SessionLocal()
        try:
            scans = db.query(MRIScan).filter_by(patient_id=patient_id).order_by(MRIScan.created_at.desc()).all()
            
            result = []
            for scan in scans:
                result.append({
                    'id': scan.id,
                    'patient_id': scan.patient_id,
                    'image_url': scan.image_url,
                    'region': scan.region,
                    'prediction': scan.prediction,
                    'confidence': scan.confidence,
                    'heatmap_url': scan.heatmap_url,
                    'diagnosis': scan.diagnosis,
                    'created_at': scan.created_at.isoformat() if scan.created_at else None,
                    'date': scan.created_at.strftime('%Y-%m-%d') if scan.created_at else None
                })
            
            return jsonify({
                'success': True,
                'scans': result
            }), 200
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"Error fetching scans: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@scans_bp.route('/api/scans/<int:scan_id>', methods=['GET'])
def get_scan_detail(scan_id):
    """Get detailed information about a specific scan
    ---
    tags:
      - Scans
    parameters:
      - name: scan_id
        in: path
        type: integer
        required: true
        description: Scan ID
    responses:
      200:
        description: Detailed scan information
        schema:
          type: object
          properties:
            success:
              type: boolean
            scan:
              type: object
      404:
        description: Scan not found
    """
    try:
        db = SessionLocal()
        try:
            scan = db.query(MRIScan).filter_by(id=scan_id).first()
            
            if not scan:
                return jsonify({'error': 'Scan not found'}), 404
            
            patient = db.query(User).filter_by(id=scan.patient_id).first()
            
            result = {
                'id': scan.id,
                'patient_id': scan.patient_id,
                'patient_name': patient.name if patient else 'Unknown',
                'image_url': scan.image_url,
                'image_filename': scan.image_filename,
                'region': scan.region,
                'prediction': scan.prediction,
                'confidence': scan.confidence,
                'heatmap_url': scan.heatmap_url,
                'diagnosis': scan.diagnosis,
                'treatment_suggestions': scan.treatment_suggestions,
                'created_at': scan.created_at.isoformat() if scan.created_at else None,
                'updated_at': scan.updated_at.isoformat() if scan.updated_at else None
            }
            
            return jsonify({
                'success': True,
                'scan': result
            }), 200
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"Error fetching scan detail: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500
