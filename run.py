import os
import socket

from app import create_app

app = create_app()  # used by gunicorn: gunicorn run:app


def _port_available(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", port))
            return True
        except OSError:
            return False


if __name__ == "__main__":
    # macOS AirPlay Receiver often occupies 5000
    preferred = int(os.environ.get("PORT", 5001))
    port = preferred if _port_available(preferred) else 5001
    if port != preferred:
        print(f"Port {preferred} in use, using {port} instead.")
    print(f"Open http://127.0.0.1:{port}")
    # use_reloader=False avoids a second process re-opening SQLite on a flaky relative path
    app.run(host="127.0.0.1", port=port, debug=True, use_reloader=False)
