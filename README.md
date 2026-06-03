# CloudVault — Multi-Tenant Cloud Storage Portal

**Powered by AWS | Developed by Muhammad Abdullah**

A production-ready, multi-tenant cloud storage application built with Flask, AWS S3, and Amazon RDS (MySQL).

---

## ⚠️ Security First

All credentials live in `.env` — **never** in source code.  
`.env` and `*.pem` are in `.gitignore` and must never be committed.

---

## Tech Stack

| Layer       | Technology                        |
|-------------|-----------------------------------|
| Backend     | Python 3.11 · Flask 3             |
| Auth        | Flask-Login · Werkzeug bcrypt     |
| Database    | MySQL (Amazon RDS) · SQLAlchemy   |
| Storage     | AWS S3 · boto3 · pre-signed URLs  |
| Frontend    | Jinja2 · Vanilla JS · Lucide icons|
| Server      | Gunicorn · Nginx (EC2)            |

---

## Local Development

```bash
# 1. Clone / copy the project
cd cloud-storage-portal

# 2. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure credentials
cp .env.example .env
# Fill in all placeholder values in .env

# 5. Run dev server
./run_local.sh
# or on Windows:
# start_local.bat
# → http://localhost:5000
```

---

## EC2 Production Deployment

```bash
# 1. SSH into your EC2 instance
ssh -i key.pem ubuntu@<YOUR_EC2_IP>

# 2. Upload the project (from local machine)
scp -i key.pem -r cloud-storage-portal ubuntu@<EC2_IP>:~

# 3. Run the setup script (on EC2)
cd cloud-storage-portal
chmod +x setup.sh
sudo ./setup.sh

# 4. Fill in credentials
sudo nano /var/www/cloud-storage-portal/.env

# 5. Restart app
sudo systemctl restart nimbusvault
```

---

## Project Structure

```
cloud-storage-portal/
├── app/
│   ├── __init__.py          # App factory
│   ├── models/
│   │   └── models.py        # User + FileRecord ORM models
│   ├── routes/
│   │   ├── auth.py          # Register / Login / Logout
│   │   ├── main.py          # Dashboard
│   │   └── upload.py        # Upload / Download / Delete
│   ├── services/
│   │   └── s3_service.py    # S3 helpers (upload, presign, delete)
│   ├── static/
│   │   ├── css/main.css     # Premium dark/light theme
│   │   └── js/main.js       # Drag-drop, search, theme toggle
│   └── templates/
│       ├── base.html
│       ├── auth/            # login.html, register.html
│       └── main/            # dashboard.html
├── app.py                   # Entry point
├── config.py                # Config from env vars
├── requirements.txt
├── .env                     # 🔒 Credentials (never commit)
├── .gitignore
└── setup.sh                 # One-shot EC2 deployment
```

---

## Features

- **Multi-tenancy** — strict per-user file isolation (User A cannot see User B's files)
- **S3 Integration** — upload, download via pre-signed URLs, delete
- **RDS Integration** — file metadata, user management, storage quotas
- **Dark / Light mode** — persisted in localStorage
- **Drag & Drop upload** — glassmorphism drop zone with progress indication
- **Search** — real-time client-side file filtering
- **Grid / List view** — toggle between both layouts
- **Responsive** — collapsible sidebar on mobile

---

## Environment Variables Reference

| Variable                  | Description                          |
|---------------------------|--------------------------------------|
| `FLASK_SECRET_KEY`        | Random secret for sessions           |
| `AWS_ACCESS_KEY_ID`       | IAM user access key                  |
| `AWS_SECRET_ACCESS_KEY`   | IAM user secret                      |
| `AWS_REGION`              | e.g. `us-east-2`                     |
| `S3_BUCKET_NAME`          | S3 bucket (auto-created if missing)  |
| `DB_HOST`                 | RDS endpoint                         |
| `DB_USER`                 | Database username                    |
| `DB_PASSWORD`             | Database password                    |
| `DB_NAME`                 | Database name                        |
| `DB_PORT`                 | Default `3306`                       |
| `TOTAL_STORAGE_PER_USER`  | Quota in bytes (default 10 GB)       |
