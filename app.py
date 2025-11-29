import webview
import os
import sys
import threading
import http.server
import socketserver

# We need to serve the file via HTTP because some features might not work with file:// protocol
# and to ensure relative paths work correctly.
PORT = 8001

def start_server():
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            pass # Suppress logging

    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        httpd.serve_forever()

def main():
    # Start local server in background
    t = threading.Thread(target=start_server, daemon=True)
    t.start()

    # Create a native window loading the game
    webview.create_window('Flappy Ultimate', f'http://localhost:{PORT}/index.html', width=450, height=650, resizable=False)
    webview.start()

if __name__ == '__main__':
    main()