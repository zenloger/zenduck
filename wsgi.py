# wsgi.py
from web_server import app, socketio

# объект WSGI, который будет поднимать gunicorn
application = app

if __name__ == "__main__":
    # локальный запуск без gunicorn
    socketio.run(app, host="0.0.0.0", port=5000)