# wsgi.py
from web_server import app

# объект WSGI, который будет поднимать gunicorn
application = app
