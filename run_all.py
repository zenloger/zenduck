# run_all.py
import subprocess
import sys
import time

processes = []

def main():
    global processes
    # запускаем bot.py и web_server.py
    processes = [
        subprocess.Popen([sys.executable, "bot.py"]),
        subprocess.Popen([sys.executable, "web_server.py"]),
    ]
    # просто ждём, пока один из них не умрёт
    while True:
        time.sleep(1)
        for p in processes:
            if p.poll() is not None:
                # если какой‑то процесс упал — выходим, чтобы watcher перезапустил всё
                for p2 in processes:
                    if p2.poll() is None:
                        p2.terminate()
                return

if __name__ == "__main__":
    main()
