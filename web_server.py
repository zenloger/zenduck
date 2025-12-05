# web_server.py
"""
Flask веб-сервер без WebSocket - только REST API
"""
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import logging
from datetime import datetime

import config
from database import (
    init_db, get_all_users_progress, get_global_stats,
    get_session, User, Message
)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = config.FLASK_SECRET_KEY
CORS(app)

@app.route('/')
def index():
    """Главная страница с таблицами прогресса"""
    return render_template('dashboard.html')

@app.route('/hack')
def hack_page():
    """Страница "Взломан сайт" """
    return render_template('hacked.html')

@app.route('/api/progress', methods=['GET'])
def get_progress():
    """API: Получить прогресс всех студентов"""
    try:
        progress = get_all_users_progress()
        return jsonify({
            "status": "success",
            "data": progress,
            "timestamp": datetime.utcnow().isoformat(),
            "count": len(progress)
        })
    except Exception as e:
        logger.error(f"❌ Error getting progress: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """API: Получить статистику первооткрывателей"""
    try:
        stats = get_global_stats()
        return jsonify({
            "status": "success",
            "data": stats,
            "timestamp": datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"❌ Error getting stats: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/summary', methods=['GET'])
def get_summary():
    """API: Общая статистика"""
    try:
        progress = get_all_users_progress()
        stats = get_global_stats()
        
        total_students = len(progress)
        total_keys_found = len(stats)
        
        if total_students > 0:
            avg_keys = sum(u['keys_count'] for u in progress) / total_students
            completion_percent = (sum(u['keys_count'] for u in progress) / (total_students * 7)) * 100
        else:
            avg_keys = 0
            completion_percent = 0
        
        return jsonify({
            "status": "success",
            "data": {
                "total_students": total_students,
                "total_keys_found": total_keys_found,
                "avg_keys": round(avg_keys, 1),
                "completion_percent": round(completion_percent, 1)
            },
            "timestamp": datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"❌ Error getting summary: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/hack-verify', methods=['POST'])
def hack_verify():
    """API: Проверить пароль взлома сайта"""
    try:
        data = request.json
        password = data.get('password', '').strip()
        
        if password.lower() == config.ZENLOG_HACK_PASSWORD.lower() or \
           password.lower() == "root_pwd" or \
           password.lower() == "secret{root_pwd}":
            
            logger.warning("🚨 HACK ATTEMPT SUCCESSFUL! Website hacked by duck!")
            
            return jsonify({
                "status": "success",
                "message": "Website hacked! 🦆",
                "redirect": "/hack"
            })
        else:
            return jsonify({
                "status": "error",
                "message": "Wrong password..."
            }), 403
    
    except Exception as e:
        logger.error(f"❌ Error in hack verification: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/messages/<user_id>', methods=['GET'])
def get_messages(user_id):
    """API: Получить историю сообщений пользователя"""
    try:
        session = get_session()
        user = session.query(User).filter_by(telegram_id=str(user_id)).first()
        
        if not user:
            session.close()
            return jsonify({"status": "error", "message": "User not found"}), 404
        
        messages = session.query(Message).filter_by(user_id=user.id).order_by(Message.timestamp).all()
        
        message_data = [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in messages
        ]
        
        session.close()
        
        return jsonify({
            "status": "success",
            "user": user.first_name,
            "messages": message_data
        })
    
    except Exception as e:
        logger.error(f"❌ Error getting messages: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.errorhandler(404)
def not_found(e):
    return jsonify({"status": "error", "message": "Not found"}), 404

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"❌ Server error: {e}")
    return jsonify({"status": "error", "message": "Internal server error"}), 500

if __name__ == "__main__":
    init_db()
    
    logger.info(f"🚀 Flask server starting on {config.FLASK_HOST}:{config.FLASK_PORT}")
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=True
    )
