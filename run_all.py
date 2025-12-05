# run_all.py
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
PROCESSES = []

def start_all():
    global PROCESSES
    python = sys.executable

    # # Запускаем Flask через gunicorn (БЕЗ WebSocket)
    # web = subprocess.Popen(
    #     [
    #         "gunicorn",
    #         "web_server:app",
    #         "--bind", "0.0.0.0:5000",
    #         "--workers", "4",  # Можно больше workers без WebSocket
    #         "--timeout", "60",
    #         "--log-level", "info",
    #     ],
    #     cwd=ROOT,
    # )
    # Запускаем Telegram бот
    bot = subprocess.Popen(
        [python, str(ROOT / "bot.py")],
        cwd=ROOT,
    )
    
    try:
        # Запускаем Flask через gunicorn (БЕЗ WebSocket)
        web = subprocess.Popen(
            [
                "gunicorn",
                "web_server:app",
                "--bind", "0.0.0.0:5000",
                "--workers", "4",  # Можно больше workers без WebSocket
                "--timeout", "60",
                "--log-level", "info",
            ],
            cwd=ROOT,
        )
    except:
        bot.terminate()
        print("Не получилось запустить")
        exit(1)
    
    PROCESSES = [bot, web]
    print("✅ Started: Telegram Bot + Gunicorn (Flask)")

def stop_all():
    for p in PROCESSES:
        if p.poll() is None:
            p.terminate()
    
    deadline = time.time() + 5
    for p in PROCESSES:
        while p.poll() is None and time.time() < deadline:
            time.sleep(0.1)
    
    for p in PROCESSES:
        if p.poll() is None:
            p.kill()

def main():
    start_all()
    try:
        while True:
            time.sleep(1)
            for p in PROCESSES:
                if p.poll() is not None:
                    print("⚠️ Process died, restarting...")
                    stop_all()
                    return
    except KeyboardInterrupt:
        print("\n🛑 Stopping all processes...")
        stop_all()

if __name__ == "__main__":
    main()
