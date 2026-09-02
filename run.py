"""
CitizenFix Launcher
Launches the CitizenFix Web Server (http.server) by default.

To run Web Frontend UI:
    python server.py  (or python run.py)

To run Terminal CLI Console:
    python main.py
"""

import sys
from server import run_server

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        import main
        main.main()
    else:
        run_server()
