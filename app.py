from flask import Flask, request, render_template_string, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'sup3rs3cr3tCTFk3y'

DB_PATH = '/tmp/users.db'
FLAG_PATH = '/flag.txt'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL
    )''')
    c.execute("DELETE FROM users")
    c.execute("INSERT INTO users VALUES (1, 'admin', 'Adm!nS3cur3Pass#2024', 'administrator')")
    c.execute("INSERT INTO users VALUES (2, 'john', 'john1234', 'user')")
    c.execute("INSERT INTO users VALUES (3, 'alice', 'alicepass', 'user')")
    conn.commit()
    conn.close()

LOGIN_PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CorpNet — Secure Portal</title>
<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --bg: #04070f;
    --panel: #080e1c;
    --border: #0d2a4a;
    --accent: #00d4ff;
    --accent2: #00ff88;
    --danger: #ff3c5a;
    --text: #c8d8e8;
    --muted: #3a5070;
    --glow: 0 0 18px #00d4ff55;
  }

  body {
    background: var(--bg);
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Rajdhani', sans-serif;
    color: var(--text);
    overflow: hidden;
    position: relative;
  }

  /* Animated grid background */
  body::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
      linear-gradient(rgba(0,212,255,0.04) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,212,255,0.04) 1px, transparent 1px);
    background-size: 44px 44px;
    animation: gridScroll 20s linear infinite;
    z-index: 0;
  }

  @keyframes gridScroll {
    0% { transform: translateY(0); }
    100% { transform: translateY(44px); }
  }

  /* Scanline overlay */
  body::after {
    content: '';
    position: fixed;
    inset: 0;
    background: repeating-linear-gradient(
      0deg,
      transparent,
      transparent 2px,
      rgba(0,0,0,0.15) 2px,
      rgba(0,0,0,0.15) 4px
    );
    pointer-events: none;
    z-index: 1;
  }

  .wrapper {
    position: relative;
    z-index: 2;
    width: 100%;
    max-width: 440px;
    padding: 16px;
  }

  .corp-header {
    text-align: center;
    margin-bottom: 32px;
  }

  .corp-logo {
    font-family: 'Share Tech Mono', monospace;
    font-size: 11px;
    color: var(--muted);
    letter-spacing: 4px;
    text-transform: uppercase;
    margin-bottom: 12px;
  }

  .corp-logo span {
    color: var(--accent);
  }

  .corp-title {
    font-size: 34px;
    font-weight: 700;
    letter-spacing: 6px;
    text-transform: uppercase;
    color: var(--text);
    text-shadow: 0 0 30px rgba(0,212,255,0.3);
  }

  .corp-subtitle {
    font-family: 'Share Tech Mono', monospace;
    font-size: 10px;
    color: var(--muted);
    letter-spacing: 3px;
    margin-top: 6px;
  }

  /* Corner decorations */
  .panel {
    background: var(--panel);
    border: 1px solid var(--border);
    padding: 36px 32px;
    position: relative;
  }

  .panel::before, .panel::after,
  .panel .corner-br, .panel .corner-tl {
    content: '';
    position: absolute;
    width: 14px;
    height: 14px;
  }

  .panel::before {
    top: -1px; left: -1px;
    border-top: 2px solid var(--accent);
    border-left: 2px solid var(--accent);
  }

  .panel::after {
    top: -1px; right: -1px;
    border-top: 2px solid var(--accent);
    border-right: 2px solid var(--accent);
  }

  .panel .corner-br {
    bottom: -1px; right: -1px;
    border-bottom: 2px solid var(--accent);
    border-right: 2px solid var(--accent);
  }

  .panel .corner-tl {
    bottom: -1px; left: -1px;
    border-bottom: 2px solid var(--accent);
    border-left: 2px solid var(--accent);
  }

  .section-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 10px;
    letter-spacing: 3px;
    color: var(--accent);
    text-transform: uppercase;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .section-label::after {
    content: '';
    flex: 1;
    height: 1px;
    background: var(--border);
  }

  .field {
    margin-bottom: 18px;
  }

  label {
    display: block;
    font-size: 11px;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: var(--muted);
    margin-bottom: 7px;
    font-family: 'Share Tech Mono', monospace;
  }

  input[type="text"],
  input[type="password"] {
    width: 100%;
    background: rgba(0,212,255,0.04);
    border: 1px solid var(--border);
    color: var(--accent);
    font-family: 'Share Tech Mono', monospace;
    font-size: 14px;
    padding: 11px 14px;
    outline: none;
    transition: border-color 0.2s, box-shadow 0.2s;
    letter-spacing: 1px;
  }

  input[type="text"]:focus,
  input[type="password"]:focus {
    border-color: var(--accent);
    box-shadow: var(--glow);
    background: rgba(0,212,255,0.07);
  }

  input::placeholder { color: var(--muted); }

  .btn-login {
    width: 100%;
    background: transparent;
    border: 1px solid var(--accent);
    color: var(--accent);
    font-family: 'Rajdhani', sans-serif;
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 5px;
    text-transform: uppercase;
    padding: 13px;
    cursor: pointer;
    margin-top: 8px;
    position: relative;
    overflow: hidden;
    transition: color 0.2s, background 0.2s, box-shadow 0.2s;
  }

  .btn-login:hover {
    background: rgba(0,212,255,0.1);
    box-shadow: var(--glow);
    color: #fff;
  }

  .btn-login:active {
    background: rgba(0,212,255,0.18);
  }

  .alert {
    font-family: 'Share Tech Mono', monospace;
    font-size: 12px;
    letter-spacing: 1px;
    padding: 10px 14px;
    margin-bottom: 20px;
    border-left: 3px solid;
  }

  .alert-error {
    background: rgba(255,60,90,0.08);
    border-color: var(--danger);
    color: var(--danger);
  }

  .status-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 22px;
    padding-top: 16px;
    border-top: 1px solid var(--border);
  }

  .status-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--accent2);
    display: inline-block;
    margin-right: 6px;
    box-shadow: 0 0 8px var(--accent2);
    animation: pulse 2s infinite;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.3; }
  }

  .status-text {
    font-family: 'Share Tech Mono', monospace;
    font-size: 10px;
    color: var(--muted);
    letter-spacing: 2px;
  }

  .version {
    font-family: 'Share Tech Mono', monospace;
    font-size: 10px;
    color: var(--muted);
    letter-spacing: 1px;
  }
</style>
</head>
<body>
<div class="wrapper">
  <div class="corp-header">
    <div class="corp-logo">[ <span>CORPNET</span> ] — ENTERPRISE SYSTEMS</div>
    <div class="corp-title">PORTAL</div>
    <div class="corp-subtitle">AUTHORIZED ACCESS ONLY — ACTIVITY IS MONITORED</div>
  </div>

  <div class="panel">
    <div class="corner-br"></div>
    <div class="corner-tl"></div>

    <div class="section-label">Authentication Required</div>

    {% if error %}
    <div class="alert alert-error">⚠ {{ error }}</div>
    {% endif %}

    <form method="POST" action="/login">
      <div class="field">
        <label>Username</label>
        <input type="text" name="username" placeholder="enter username" autocomplete="off" required>
      </div>
      <div class="field">
        <label>Password</label>
        <input type="password" name="password" placeholder="enter password" autocomplete="off" required>
      </div>
      <button type="submit" class="btn-login">Authenticate</button>
    </form>

    <div class="status-bar">
      <div><span class="status-dot"></span><span class="status-text">SYSTEM ONLINE</span></div>
      <div class="version">v2.1.4-release</div>
    </div>
  </div>
</div>
</body>
</html>'''

DASHBOARD_PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>CorpNet — Dashboard</title>
<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --bg: #04070f; --panel: #080e1c; --border: #0d2a4a;
    --accent: #00d4ff; --accent2: #00ff88; --danger: #ff3c5a; --text: #c8d8e8; --muted: #3a5070;
  }
  body {
    background: var(--bg); color: var(--text); font-family: 'Rajdhani', sans-serif;
    min-height: 100vh; display: flex; align-items: center; justify-content: center;
    background-image: linear-gradient(rgba(0,212,255,0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,212,255,0.03) 1px, transparent 1px);
    background-size: 44px 44px;
  }
  .container { max-width: 600px; width: 100%; padding: 20px; }
  .panel {
    background: var(--panel); border: 1px solid var(--border);
    padding: 36px 32px; position: relative;
  }
  .panel::before { content:''; position:absolute; top:-1px; left:-1px; width:14px; height:14px;
    border-top:2px solid var(--accent2); border-left:2px solid var(--accent2); }
  .panel::after { content:''; position:absolute; bottom:-1px; right:-1px; width:14px; height:14px;
    border-bottom:2px solid var(--accent2); border-right:2px solid var(--accent2); }
  h1 { font-size: 22px; font-weight: 700; letter-spacing: 4px; text-transform: uppercase;
    color: var(--accent2); margin-bottom: 6px; }
  .mono { font-family: 'Share Tech Mono', monospace; font-size: 12px; letter-spacing: 2px; color: var(--muted); }
  .divider { border: none; border-top: 1px solid var(--border); margin: 24px 0; }
  .flag-box {
    background: rgba(0,255,136,0.05); border: 1px solid rgba(0,255,136,0.2);
    padding: 18px 20px; margin-top: 10px;
  }
  .flag-label { font-family: 'Share Tech Mono', monospace; font-size: 10px; letter-spacing: 3px;
    color: var(--accent2); text-transform: uppercase; margin-bottom: 8px; }
  .flag-value { font-family: 'Share Tech Mono', monospace; font-size: 15px;
    color: var(--accent2); word-break: break-all; text-shadow: 0 0 12px rgba(0,255,136,0.5); }
  .logout { display: inline-block; margin-top: 28px; font-family: 'Share Tech Mono', monospace;
    font-size: 11px; color: var(--muted); letter-spacing: 2px; text-decoration: none;
    border-bottom: 1px solid var(--border); padding-bottom: 2px; }
  .logout:hover { color: var(--danger); border-color: var(--danger); }
  .user-info { font-size: 13px; font-family: 'Share Tech Mono', monospace;
    color: var(--muted); letter-spacing: 1px; }
  .user-info span { color: var(--accent); }
</style>
</head>
<body>
<div class="container">
  <div class="panel">
    <h1>Access Granted</h1>
    <div class="mono">AUTHENTICATION SUCCESSFUL</div>
    <hr class="divider">
    <div class="user-info">LOGGED IN AS: <span>{{ username }}</span></div>
    {% if flag %}
    <div class="flag-box" style="margin-top:20px;">
      <div class="flag-label">🚩 Confidential — Flag Retrieved</div>
      <div class="flag-value">{{ flag }}</div>
    </div>
    {% endif %}
    <a href="/logout" class="logout">[ logout ]</a>
  </div>
</div>
</body>
</html>'''

@app.route('/', methods=['GET'])
def index():
    return render_template_string(LOGIN_PAGE, error=None)

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username', '')
    password = request.form.get('password', '')

    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # VULNERABLE: direct string interpolation — intentional for CTF
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        c.execute(query)
        user = c.fetchone()
        conn.close()
    except Exception as e:
        return render_template_string(LOGIN_PAGE, error=f"DB Error: {str(e)}")

    if user:
        session['user'] = user[1]
        flag = None
        if os.path.exists(FLAG_PATH):
            with open(FLAG_PATH, 'r') as f:
                flag = f.read().strip()
        return render_template_string(DASHBOARD_PAGE, username=user[1], flag=flag)
    else:
        return render_template_string(LOGIN_PAGE, error="Invalid credentials. Access denied.")

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 4600))
    app.run(host='0.0.0.0', port=port, debug=False)
