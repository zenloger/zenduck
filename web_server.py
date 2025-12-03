# web_server.py
"""
Flask веб-сервер с Real-Time обновлениями для мониторинга прогресса студентов
"""
import json
import asyncio
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
import logging
from datetime import datetime
import threading

import config
from database import (
    init_db, get_all_users_progress, get_global_stats,
    get_session, User, Message, KeyProgress, GlobalStats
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
socketio = SocketIO(app, cors_allowed_origins="*")

# Хранилище для активных подключений
active_connections = {}

@app.route('/')
def index():
    """Главная страница с таблицами прогресса"""
    return render_template('dashboard.html')

@app.route('/hack', methods=['GET'])
def hack_page():
    """Страница "Взломан сайт"""
    return render_template('hacked.html')

@app.route('/api/progress', methods=['GET'])
def get_progress():
    """API: Получить прогресс всех студентов"""
    try:
        progress = get_all_users_progress()
        return jsonify({
            "status": "success",
            "data": progress,
            "timestamp": datetime.utcnow().isoformat()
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

@app.route('/api/hack-verify', methods=['POST'])
def hack_verify():
    """
    API: Проверить пароль взлома сайта
    Финальный эндпоинт для активации красного экрана
    """
    try:
        data = request.json
        password = data.get('password', '').strip()
        
        # Проверяем пароль
        if password.lower() == config.ZENLOG_HACK_PASSWORD.lower() or \
           password.lower() == "root_pwd" or \
           password.lower() == "secret{root_pwd}":
            
            # Отправляем событие WebSocket всем клиентам
            socketio.emit('hack_success', {
                "message": "🦆 САЙТ ВЗЛОМАН! 🦆",
                "timestamp": datetime.utcnow().isoformat()
            }, broadcast=True)
            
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

# WebSocket events
@socketio.on('connect')
def handle_connect():
    """При подключении клиента"""
    client_id = request.sid
    active_connections[client_id] = datetime.utcnow()
    logger.info(f"✅ Client connected: {client_id}")
    emit('connection_response', {'data': 'Connected to server'})

@socketio.on('disconnect')
def handle_disconnect():
    """При отключении клиента"""
    client_id = request.sid
    if client_id in active_connections:
        del active_connections[client_id]
    logger.info(f"❌ Client disconnected: {client_id}")

@socketio.on('request_progress_update')
def handle_progress_request():
    """Клиент запрашивает обновление прогресса"""
    try:
        progress = get_all_users_progress()
        emit('progress_update', {
            "data": progress,
            "timestamp": datetime.utcnow().isoformat(),
            "count": len(progress)
        })
    except Exception as e:
        logger.error(f"❌ Error sending progress: {e}")
        emit('error', {'message': str(e)})

@socketio.on('request_stats_update')
def handle_stats_request():
    """Клиент запрашивает обновление статистики"""
    try:
        stats = get_global_stats()
        emit('stats_update', {
            "data": stats,
            "timestamp": datetime.utcnow().isoformat()
        })
    except Exception as e:
        logger.error(f"❌ Error sending stats: {e}")
        emit('error', {'message': str(e)})

def broadcast_updates():
    """
    Периодически рассылает обновления всем подключённым клиентам
    Запускается в отдельном потоке
    """
    while True:
        try:
            asyncio.sleep(2)  # Обновляем каждые 2 секунды
            
            with app.app_context():
                progress = get_all_users_progress()
                stats = get_global_stats()
                
                socketio.emit('auto_progress_update', {
                    "data": progress,
                    "timestamp": datetime.utcnow().isoformat(),
                    "count": len(progress)
                }, broadcast=True)
                
                socketio.emit('auto_stats_update', {
                    "data": stats,
                    "timestamp": datetime.utcnow().isoformat()
                }, broadcast=True)
        
        except Exception as e:
            logger.error(f"❌ Error in broadcast: {e}")

@app.errorhandler(404)
def not_found(e):
    return jsonify({"status": "error", "message": "Not found"}), 404

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"❌ Server error: {e}")
    return jsonify({"status": "error", "message": "Internal server error"}), 500

if __name__ == "__main__":
    # Инициализируем БД
    init_db()
    
    # Запускаем фоновый поток для рассылки обновлений
    broadcast_thread = threading.Thread(target=broadcast_updates, daemon=True)
    broadcast_thread.start()
    
    logger.info(f"🚀 Flask server starting on {config.FLASK_HOST}:{config.FLASK_PORT}")
    socketio.run(
        app,
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=False,
        allow_unsafe_werkzeug=True
    )