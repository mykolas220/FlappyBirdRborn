import http.server
import socketserver
import subprocess
import os
import webbrowser
import threading
import time

PORT = 8888
EXE_PATH = "FlappyUltimate.exe"

class LauncherHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            try:
                with open("launcher.html", "rb") as f:
                    self.wfile.write(f.read())
            except FileNotFoundError:
                self.wfile.write(b"<h1>Error: launcher.html not found</h1>")
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/launch":
            self.send_response(200)
            self.send_header("Content-type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Launching...")
            
            print("Launching game...")
            try:
                if os.path.exists(EXE_PATH):
                    subprocess.Popen([EXE_PATH])
                else:
                    # Fallback to python script if exe missing
                    subprocess.Popen(["python", "flappy.py"])
            except Exception as e:
                print(f"Error launching: {e}")

def open_browser():
    time.sleep(1.5)
    url = f"http://localhost:{PORT}"
    # Try to open in "App Mode" for Chrome/Edge to look like a standalone launcher
    try:
        subprocess.Popen(f"start msedge --app={url}", shell=True)
    except:
        webbrowser.open(url)

if __name__ == "__main__":
    # Allow reuse address
    socketserver.TCPServer.allow_reuse_address = True
    
    with socketserver.TCPServer(("", PORT), LauncherHandler) as httpd:
        print(f"Launcher running at http://localhost:{PORT}")
        threading.Thread(target=open_browser, daemon=True).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
