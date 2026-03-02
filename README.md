# 📡 notifybuild

Local build notifier.

Run a command on your PC → get notified on your phone when it finishes.

Current version:
- PC agent (FastAPI + WebSocket)
- CLI wrapper (`nr`)
- Web UI (Safari on iPhone)
- Remote access via Cloudflared tunnel
- Local/admin V0 (no APNs yet)

---

# 🏗 Architecture (V0)

Terminal
   ↓
nr (CLI wrapper)
   ↓
Local Agent (FastAPI server)
   ↓
WebSocket
   ↓
iPhone (Safari page)

Cloudflared exposes the local agent securely.

---

# 🖥 Requirements

Ubuntu PC:
- Python 3.10+
- pip
- cloudflared
- curl

Check Python:
python3 --version

---

# 🚀 Installation

## 1️⃣ Clone the repo

git clone <your-repo-url>
cd notifybuild

## 2️⃣ Install `nr`

./pc-agent/install.sh

Test:
nr "echo hello"

---

# ▶️ Running the Agent

cd pc-agent/agent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 127.0.0.1 --port 38123

Open in browser:
http://127.0.0.1:38123

---

# 🌍 Expose to iPhone (Cloudflared)

cloudflared tunnel --url http://127.0.0.1:38123

Open the generated HTTPS URL on your iPhone (Safari).
Press "Enable alerts".

---

# 🧪 Usage

Basic:
nr "sleep 2 && echo done"

With project:
PROJECT="MyProject" nr "make"

Failure example:
PROJECT="TestFail" nr "ls /does/not/exist"

On failure:
- Last 20 lines of logs are included.

---

# 🛠 Troubleshooting

## SyntaxError in Python
Cause: old broken `nr` version.
Fix:
chmod +x pc-agent/cli/nr

## ConnectionRefusedError
Cause: agent not running.
Fix:
uvicorn main:app --host 127.0.0.1 --port 38123

## nr: command not found
Fix:
./pc-agent/install.sh

## Permission denied
chmod +x pc-agent/cli/nr

## iPhone cannot connect
Make sure:
- Agent is running
- Cloudflared is running
- You opened the HTTPS tunnel URL

---

# ⚠ Limitations (V0)

- No real iOS push notifications
- Safari page must stay open
- Admin/local use only
- No authentication
- No background PC service

---

# 🗺 Roadmap

Next steps:
- Flutter iOS app
- APNs push notifications
- VS Code extension
- Package PC agent (.deb / AppImage)
- Authentication & pairing
- Background daemon on PC
