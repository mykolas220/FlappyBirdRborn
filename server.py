import http.server
import socketserver
import subprocess
import sys
import os
import json
import webbrowser
import threading
import time

PORT = 8000
SCRIPT_FILE = "flappy.py"

def open_browser():
    time.sleep(1) # Wait for server to start
    url = f"http://localhost:{PORT}"
    print(f"Opening game at {url}...")
    
    # Try to open in app mode (Chrome/Edge) for a better experience
    try:
        # This command attempts to open the default browser in app mode
        # It works best if Chrome or Edge is the default
        subprocess.Popen(f"start msedge --app={url}", shell=True)
    except:
        # Fallback to standard browser open
        webbrowser.open(url)

class LauncherHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            
            # Serve the external index.html file
            try:
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html"), "rb") as f:
                    self.wfile.write(f.read())
            except FileNotFoundError:
                self.wfile.write(b"<h1>Error: index.html not found</h1>")
        else:
            # Serve other files (like favicon if requested, though we don't have one)
            super().do_GET()

# Allow reusing address to avoid "Address already in use" errors on restart
socketserver.TCPServer.allow_reuse_address = True

with socketserver.TCPServer(("", PORT), LauncherHandler) as httpd:
    print(f"Serving at http://localhost:{PORT}")
    print("Press Ctrl+C to stop.")
    
    # Open browser in a new thread
    threading.Thread(target=open_browser).start()
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
