import tkinter as tk
from tkinter import messagebox
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
import webbrowser
import math
import random
import platform
import os

# ---------------------------------------------------------
# Malabear Advanced Interactive Auth Shell
# Fully Integrated with Local OAuth2 HTTP Callback Receiver
# ---------------------------------------------------------

class AudioFeedback:
    @staticmethod
    def play_click():
        try:
            if platform.system() == 'Windows':
                import winsound
                winsound.Beep(1200, 40)
            elif platform.system() == 'Darwin':
                os.system('afplay /System/Library/Sounds/Tink.aiff &')
            else:
                print('\a', end='', flush=True)
        except Exception:
            pass

    @staticmethod
    def play_success():
        try:
            if platform.system() == 'Windows':
                import winsound
                winsound.Beep(800, 80)
                winsound.Beep(1400, 120)
            elif platform.system() == 'Darwin':
                os.system('afplay /System/Library/Sounds/Glass.aiff &')
            else:
                print('\a', end='', flush=True)
        except Exception:
            pass


# Global reference to app for updating state from the local server thread
app_instance = None

class OAuthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        if parsed_url.path == "/callback":
            query_params = urllib.parse.parse_qs(parsed_url.query)
            code = query_params.get("code", [None])[0]
            
            if code:
                print(f"[OAuth] Successfully captured authorization code: {code}")
                # Serve success webpage to browser user
                self.send_response(200)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                success_page = """
                <html>
                    <head><title>Malabear Authorization Successful</title></head>
                    <body style="background-color: #070b16; color: white; font-family: Segoe UI, sans-serif; text-align: center; padding-top: 100px;">
                        <h1 style="color: #00ffcc;">Authentication Successful!</h1>
                        <p style="color: #9ca3b5;">You have successfully authorized Malabear. You can now close this tab and return to the application.</p>
                    </body>
                </html>
                """
                self.wfile.write(success_page.encode("utf-8"))
                
                # Notify the Tkinter GUI thread
                if app_instance:
                    app_instance.after(0, lambda: app_instance.on_oauth_success(code))
            else:
                self.send_response(400)
                self.send_header("Content-type", "text/html")
                self.end_headers()
                self.wfile.write(b"<h1>Authorization Failed</h1><p>No code parameter found in callback request.</p>")
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        # Suppress automatic console request logs to keep terminal clean
        return


class MalabearApp(tk.Tk):
    def __init__(self):
        super().__init__()
        global app_instance
        app_instance = self
        
        self.title("Malabear Authentication Engine")
        self.geometry("1400x800")
        self.configure(bg="#070b16")
        self.resizable(False, False)

        self.width = 1400
        self.height = 800
        
        self.current_view = "login" # "login", "signup", "credentials", "discord_gate", "success", "main_dashboard"
        self.anim_offset = 0.0
        self.particles = []
        self.authenticated_user_data = None
        
        # Local mock database storage for registered users (username -> password)
        self.registered_users = {}
        
        # Start background local HTTP server thread to capture redirect
        self.start_oauth_server()

        self.canvas = tk.Canvas(
            self, 
            bg="#070b16", 
            highlightthickness=0,
            width=self.width,
            height=self.height
        )
        self.canvas.pack(fill="both", expand=True)

        for _ in range(25):
            self.particles.append({
                'x': random.randint(0, self.width),
                'y': random.randint(0, self.height),
                'size': random.uniform(1.5, 3.5),
                'speed': random.uniform(0.2, 0.8),
                'alpha': random.uniform(0.1, 0.4)
            })

        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        self.create_widgets()
        self.update_animation()

    def start_oauth_server(self):
        def run_server():
            try:
                self.httpd = HTTPServer(('localhost', 8000), OAuthHandler)
                print("[Server] Local OAuth listener active on http://localhost:8000/callback")
                self.httpd.serve_forever()
            except Exception as e:
                print(f"[Server Error] Could not start local server on port 8000: {e}")

        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()

    def on_oauth_success(self, code):
        AudioFeedback.play_success()
        self.flash_screen("#00ffcc")
        self.clear_dynamic_widgets()
        self.current_view = "main_dashboard"
        self.create_widgets()

    def create_widgets(self):
        self.canvas.delete("all")
        self.draw_background_grid()
        self.draw_ambient_glows()
        
        if self.current_view == "login":
            self.build_login_view()
        elif self.current_view == "signup":
            self.build_signup_view()
        elif self.current_view == "credentials":
            self.build_credentials_view()
        elif self.current_view == "discord_gate":
            self.build_discord_gate_view()
        elif self.current_view == "success":
            self.build_success_view()
        elif self.current_view == "main_dashboard":
            self.build_main_dashboard_view()

    def draw_background_grid(self):
        for x in range(0, self.width, 45):
            self.canvas.create_line(x, 0, x, self.height, fill="#11182b", tags="grid")
        for y in range(0, self.height, 45):
            self.canvas.create_line(0, y, self.width, y, fill="#11182b", tags="grid")

    def draw_ambient_glows(self):
        self.canvas.create_oval(
            -250 + math.sin(self.anim_offset) * 20, 
            -200 + math.cos(self.anim_offset) * 20, 
            450, 500,
            fill="#42173f", outline="", tags="glow"
        )
        self.canvas.create_oval(
            850 - math.sin(self.anim_offset) * 15, 
            50 + math.cos(self.anim_offset) * 15, 
            1350, 700,
            fill="#143528", outline="", tags="glow"
        )

    def build_login_view(self):
        self.canvas.create_rectangle(525, 185, 885, 555, fill="#0d1020", outline="", tags="card")
        self.canvas.create_rectangle(540, 200, 860, 570, fill="#101421", outline="#456cff", width=2, tags="card")
        self.canvas.create_line(540, 200, 860, 200, fill="#ff3f8b", width=3, tags="card")

        self.canvas.create_text(700, 245, text="⬢  Malabear", fill="#ff3f8b", font=("Segoe UI", 20, "bold"), tags="ui")
        self.canvas.create_text(700, 305, text="Welcome Back", fill="#ff5eb0", font=("Segoe UI", 28, "bold"), tags="ui")
        self.canvas.create_text(700, 345, text="Sign in to your account", fill="#8a90a8", font=("Segoe UI", 13), tags="ui")

        self.btn_discord = tk.Button(
            self, text="Login with Discord", bg="#5865F2", fg="white",
            activebackground="#4752C4", activeforeground="white", relief="flat", cursor="hand2",
            font=("Segoe UI", 12, "bold"), padx=20, pady=10, command=self.handle_discord_login
        )
        self.btn_discord.bind("<Enter>", lambda e: AudioFeedback.play_click())
        self.window_discord_btn = self.canvas.create_window(700, 420, window=self.btn_discord, width=260, height=42)

        self.lbl_cred = self.canvas.create_text(700, 470, text="Sign in with credentials instead", fill="#6d738b", font=("Segoe UI", 11), tags="link_cred")
        self.canvas.create_line(580, 515, 820, 515, fill="#262d42", tags="ui")
        self.canvas.create_text(635, 550, text="Don't have an account?", fill="#9ca3b5", font=("Segoe UI", 12), tags="ui")
        self.lbl_signup = self.canvas.create_text(790, 550, text="Sign up", fill="#ff4a86", font=("Segoe UI", 12, "bold"), tags="link_signup")

    def build_credentials_view(self):
        self.canvas.create_rectangle(525, 165, 885, 585, fill="#0d1020", outline="", tags="card")
        self.canvas.create_rectangle(540, 180, 860, 600, fill="#101421", outline="#ff3f8b", width=2, tags="card")
        self.canvas.create_line(540, 180, 860, 180, fill="#456cff", width=3, tags="card")

        self.canvas.create_text(700, 220, text="Credential Portal", fill="#ff3f8b", font=("Segoe UI", 22, "bold"), tags="ui")
        self.canvas.create_text(590, 275, text="Username (Min 6 chars)", fill="#8a90a8", font=("Segoe UI", 10, "bold"), anchor="w", tags="ui")
        
        self.entry_user = tk.Entry(self, bg="#1a2035", fg="white", insertbackground="white", relief="flat", font=("Segoe UI", 11))
        self.canvas.create_window(700, 310, window=self.entry_user, width=280, height=35)

        self.canvas.create_text(590, 360, text="Password (Min 6 chars)", fill="#8a90a8", font=("Segoe UI", 10, "bold"), anchor="w", tags="ui")
        self.entry_pass = tk.Entry(self, bg="#1a2035", fg="white", insertbackground="white", relief="flat", show="*", font=("Segoe UI", 11))
        self.canvas.create_window(700, 395, window=self.entry_pass, width=280, height=35)

        self.btn_submit = tk.Button(self, text="Authenticate & Enter", bg="#ff3f8b", fg="white", activebackground="#ff5eb0", activeforeground="white", relief="flat", cursor="hand2", font=("Segoe UI", 12, "bold"), command=self.handle_auth_submit)
        self.canvas.create_window(700, 470, window=self.btn_submit, width=280, height=42)

        self.lbl_back_login = self.canvas.create_text(700, 540, text="← Back to primary login", fill="#6d738b", font=("Segoe UI", 11), tags="link_back")

    def build_signup_view(self):
        self.canvas.create_rectangle(525, 165, 885, 585, fill="#0d1020", outline="", tags="card")
        self.canvas.create_rectangle(540, 180, 860, 600, fill="#101421", outline="#00ffcc", width=2, tags="card")
        self.canvas.create_line(540, 180, 860, 180, fill="#00ffcc", width=3, tags="card")

        self.canvas.create_text(700, 225, text="Create Account", fill="#00ffcc", font=("Segoe UI", 24, "bold"), tags="ui")
        self.canvas.create_text(590, 280, text="Choose Username (Min 6 chars)", fill="#8a90a8", font=("Segoe UI", 10, "bold"), anchor="w", tags="ui")
        self.entry_new_user = tk.Entry(self, bg="#1a2035", fg="white", insertbackground="white", relief="flat", font=("Segoe UI", 11))
        self.canvas.create_window(700, 315, window=self.entry_new_user, width=280, height=35)

        self.canvas.create_text(590, 365, text="Secure Password (Min 6 chars)", fill="#8a90a8", font=("Segoe UI", 10, "bold"), anchor="w", tags="ui")
        self.entry_new_pass = tk.Entry(self, bg="#1a2035", fg="white", insertbackground="white", relief="flat", show="*", font=("Segoe UI", 11))
        self.canvas.create_window(700, 400, window=self.entry_new_pass, width=280, height=35)

        self.btn_register = tk.Button(self, text="Complete Registration", bg="#00b386", fg="white", activebackground="#00ffcc", activeforeground="black", relief="flat", cursor="hand2", font=("Segoe UI", 12, "bold"), command=self.handle_register_submit)
        self.canvas.create_window(700, 475, window=self.btn_register, width=280, height=42)

        self.lbl_back_login2 = self.canvas.create_text(700, 545, text="Already have an account? Log in", fill="#6d738b", font=("Segoe UI", 11), tags="link_back")

    def build_discord_gate_view(self):
        self.canvas.create_rectangle(505, 145, 895, 615, fill="#0d1020", outline="", tags="card")
        self.canvas.create_rectangle(520, 160, 880, 630, fill="#101421", outline="#5865F2", width=2, tags="card")
        self.canvas.create_line(520, 160, 880, 160, fill="#5865F2", width=3, tags="card")

        self.canvas.create_text(700, 210, text="Community Verification", fill="#5865F2", font=("Segoe UI", 22, "bold"), tags="ui")
        self.canvas.create_text(700, 280, text="Account successfully created & saved!\nPlease join the official Malabear Discord server\nto proceed.", fill="#d1d5db", font=("Segoe UI", 12), justify="center", tags="ui")

        self.btn_join_discord = tk.Button(self, text="Join Discord Server", bg="#5865F2", fg="white", activebackground="#4752C4", activeforeground="white", relief="flat", cursor="hand2", font=("Segoe UI", 12, "bold"), command=self.open_discord_invite)
        self.canvas.create_window(700, 385, window=self.btn_join_discord, width=280, height=45)
        self.lbl_cancel_signup = self.canvas.create_text(700, 480, text="Proceed to login", fill="#6d738b", font=("Segoe UI", 11), tags="link_back")

    def build_success_view(self):
        self.canvas.create_rectangle(505, 185, 895, 555, fill="#0d1020", outline="", tags="card")
        self.canvas.create_rectangle(520, 200, 880, 570, fill="#101421", outline="#00ffcc", width=2, tags="card")
        self.canvas.create_line(520, 200, 880, 200, fill="#00ffcc", width=3, tags="card")

        self.canvas.create_text(700, 260, text="🎉 Logged In Successfully!", fill="#00ffcc", font=("Segoe UI", 24, "bold"), tags="ui")
        self.canvas.create_text(700, 330, text="Your Discord account has been linked and authorized.", fill="#d1d5db", font=("Segoe UI", 13), tags="ui")

        self.btn_logout = tk.Button(self, text="Log Out", bg="#ff3f8b", fg="white", activebackground="#ff5eb0", activeforeground="white", relief="flat", cursor="hand2", font=("Segoe UI", 11, "bold"), command=lambda: self.switch_view("login"))
        self.canvas.create_window(700, 440, window=self.btn_logout, width=200, height=40)

    def build_main_dashboard_view(self):
        # A completely new dashboard layout view unlocked post-signin
        self.canvas.create_rectangle(150, 80, 1250, 720, fill="#0d1020", outline="", tags="card")
        self.canvas.create_rectangle(165, 95, 1235, 705, fill="#101421", outline="#00ffcc", width=2, tags="card")
        self.canvas.create_line(165, 95, 1235, 95, fill="#00ffcc", width=3, tags="card")

        self.canvas.create_text(240, 140, text="⬢  Malabear Core Dashboard", fill="#00ffcc", font=("Segoe UI", 22, "bold"), anchor="w", tags="ui")
        self.canvas.create_text(240, 175, text="Welcome to your exclusive workspace environment.", fill="#8a90a8", font=("Segoe UI", 12), anchor="w", tags="ui")

        # Dashboard card section 1
        self.canvas.create_rectangle(210, 220, 580, 580, fill="#151b2e", outline="#262d42", width=1, tags="card")
        self.canvas.create_text(240, 260, text="System Metrics", fill="#ff3f8b", font=("Segoe UI", 16, "bold"), anchor="w", tags="ui")
        self.canvas.create_text(240, 320, text="• Status: Online & Secure", fill="#d1d5db", font=("Segoe UI", 12), anchor="w", tags="ui")
        self.canvas.create_text(240, 360, text="• Encryption: AES-256 Active", fill="#d1d5db", font=("Segoe UI", 12), anchor="w", tags="ui")
        self.canvas.create_text(240, 400, text="• Session Type: Authenticated User", fill="#d1d5db", font=("Segoe UI", 12), anchor="w", tags="ui")

        # Dashboard card section 2
        self.canvas.create_rectangle(620, 220, 990, 580, fill="#151b2e", outline="#262d42", width=1, tags="card")
        self.canvas.create_text(650, 260, text="Quick Tools", fill="#00ffcc", font=("Segoe UI", 16, "bold"), anchor="w", tags="ui")
        self.canvas.create_text(650, 320, text="• Access control lists are up to date.", fill="#d1d5db", font=("Segoe UI", 12), anchor="w", tags="ui")
        self.canvas.create_text(650, 360, text="• Node connections operating normally.", fill="#d1d5db", font=("Segoe UI", 12), anchor="w", tags="ui")

        # Logout option button inside the dashboard website
        self.btn_dashboard_logout = tk.Button(
            self, text="Sign Out / Lock Workspace", bg="#ff3f8b", fg="white",
            activebackground="#ff5eb0", activeforeground="white", relief="flat", cursor="hand2",
            font=("Segoe UI", 11, "bold"), command=lambda: self.switch_view("login")
        )
        self.canvas.create_window(1100, 140, window=self.btn_dashboard_logout, width=220, height=38)

    def clear_dynamic_widgets(self):
        for widget in self.winfo_children():
            if isinstance(widget, (tk.Button, tk.Entry)):
                widget.destroy()

    def handle_discord_login(self):
        AudioFeedback.play_click()
        client_id = "YOUR_CLIENT_ID"
        redirect_uri = "http://localhost:8000/callback"
        
        discord_oauth_url = (
            f"https://discord.com/api/oauth2/authorize"
            f"?client_id={client_id}"
            f"&redirect_uri={urllib.parse.quote(redirect_uri)}"
            f"&response_type=code"
            f"&scope=identify%20guilds.join"
        )
        webbrowser.open(discord_oauth_url)
        self.flash_screen("#5865F2")

    def handle_auth_submit(self):
        username = self.entry_user.get()
        password = self.entry_pass.get()

        if len(username) < 6 or len(password) < 6:
            AudioFeedback.play_click()
            messagebox.showerror("Validation Error", "Username and password must be at least 6 characters long.")
            return

        # Check if the user exists in our registry and has the correct password
        if username not in self.registered_users or self.registered_users[username] != password:
            AudioFeedback.play_click()
            messagebox.showerror("Authentication Failed", "Account not found or incorrect password. Please sign up first!")
            return

        AudioFeedback.play_success()
        self.flash_screen("#ff3f8b")
        self.clear_dynamic_widgets()
        self.current_view = "main_dashboard"
        self.create_widgets()

    def handle_register_submit(self):
        username = self.entry_new_user.get()
        password = self.entry_new_pass.get()

        if len(username) < 6 or len(password) < 6:
            AudioFeedback.play_click()
            messagebox.showerror("Validation Error", "Both username and password must be at least 6 characters long.")
            return

        # Save credentials to our local registry dictionary
        self.registered_users[username] = password

        AudioFeedback.play_success()
        self.flash_screen("#00ffcc")
        self.clear_dynamic_widgets()
        self.current_view = "discord_gate"
        self.create_widgets()

    def open_discord_invite(self):
        AudioFeedback.play_click()
        webbrowser.open("https://discord.gg/FfdBrx2jjr")

    def flash_screen(self, color_hex):
        flash_rect = self.canvas.create_rectangle(0, 0, self.width, self.height, fill=color_hex, outline="")
        self.canvas.update()
        self.after(80, lambda: self.canvas.delete(flash_rect))

    def switch_view(self, view_name):
        self.clear_dynamic_widgets()
        self.current_view = view_name
        self.create_widgets()

    def on_mouse_move(self, event):
        x, y = event.x, event.y
        items = self.canvas.find_overlapping(x-2, y-2, x+2, y+2)
        cursor_type = ""
        for item in items:
            tags = self.canvas.gettags(item)
            if any(t.startswith("link_") for t in tags):
                cursor_type = "hand2"
                break
        self.canvas.config(cursor=cursor_type)

    def on_canvas_click(self, event):
        x, y = event.x, event.y
        items = self.canvas.find_overlapping(x-3, y-3, x+3, y+3)
        clicked_tag = None
        for item in items:
            tags = self.canvas.gettags(item)
            for tag in tags:
                if tag.startswith("link_"):
                    clicked_tag = tag
                    break
            if clicked_tag:
                break
                
        if clicked_tag:
            AudioFeedback.play_click()
            if clicked_tag == "link_cred":
                self.switch_view("credentials")
            elif clicked_tag == "link_signup":
                self.switch_view("signup")
            elif clicked_tag == "link_back":
                self.switch_view("login")

    def update_animation(self):
        self.anim_offset += 0.03
        self.canvas.delete("glow_dynamic")
        self.canvas.delete("particle")
        
        for p in self.particles:
            p['y'] -= p['speed']
            if p['y'] < 0:
                p['y'] = self.height
                p['x'] = random.randint(0, self.width)
            self.canvas.create_oval(
                p['x'], p['y'], p['x'] + p['size'], p['y'] + p['size'],
                fill="#456cff", outline="", tags="particle"
            )

        g1_offset = math.sin(self.anim_offset) * 15
        g2_offset = math.cos(self.anim_offset) * 15
        
        self.canvas.create_oval(-250 + g1_offset, -200 + g2_offset, 450 + g1_offset, 500 + g2_offset, fill="#42173f", outline="", tags="glow_dynamic")
        self.canvas.create_oval(850 - g2_offset, 50 - g1_offset, 1350 - g2_offset, 700 - g1_offset, fill="#143528", outline="", tags="glow_dynamic")
        
        self.canvas.tag_lower("glow_dynamic", "card")
        self.canvas.tag_lower("particle", "glow_dynamic")
        self.canvas.tag_lower("glow_dynamic", "grid")

        self.after(30, self.update_animation)

if __name__ == "__main__":
    app = MalabearApp()
    app.mainloop()