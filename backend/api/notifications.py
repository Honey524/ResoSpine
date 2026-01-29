from flask import Blueprint, request, jsonify
from backend.database.db import SessionLocal
from backend.database.models import ChatMessage
from backend.auth.jwt_handler import token_required

notifications_bp = Blueprint('notifications', __name__)


@notifications_bp.route('/api/notifications', methods=['GET'])
@token_required
def get_notifications(current_user):
    """Return unread count and recent notifications for the authenticated user"""
    try:
        db = SessionLocal()
        try:
            user_id = current_user['user_id']
            # unread count
            unread_count = db.query(ChatMessage).filter_by(user_id=user_id, is_read=False).count()
            # recent notifications (limit 20)
            msgs = db.query(ChatMessage).filter_by(user_id=user_id).order_by(ChatMessage.created_at.desc()).limit(20).all()
            return jsonify({
                'success': True,
                'unread_count': unread_count,
                'messages': [m.to_dict() for m in msgs]
            }), 200
        finally:
            db.close()
    except Exception as e:
        print(f"Error fetching notifications: {e}")
        return jsonify({'error': str(e)}), 500


@notifications_bp.route('/api/notifications/<int:msg_id>/read', methods=['PUT'])
@token_required
def mark_notification_read(current_user, msg_id):
    """Mark a notification as read"""
    try:
        db = SessionLocal()
        try:
            user_id = current_user['user_id']
            msg = db.query(ChatMessage).filter_by(id=msg_id, user_id=user_id).first()
            if not msg:
                return jsonify({'error': 'Notification not found'}), 404
            msg.is_read = True
            db.commit()
            return jsonify({'success': True, 'message': msg.to_dict()}), 200
        finally:
            db.close()
    except Exception as e:
        print(f"Error marking notification read: {e}")
        return jsonify({'error': str(e)}), 500
