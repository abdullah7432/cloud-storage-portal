#!/bin/bash
# =============================================================
#  CloudVault — EC2 Automated Setup Script
#  Ubuntu 22.04 / 24.04 LTS
#  Usage: chmod +x setup.sh && sudo ./setup.sh
# =============================================================
set -e

APP_DIR="/var/www/cloud-storage-portal"
DOMAIN="${DOMAIN:-_}"       # set DOMAIN env var before running for a real domain
APP_USER="ubuntu"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  CloudVault EC2 Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# ── System packages ────────────────────────────────
apt-get update -y
apt-get install -y python3 python3-pip python3-venv nginx git curl

# ── Copy app code ──────────────────────────────────
mkdir -p "$APP_DIR"
cp -r . "$APP_DIR"
chown -R "$APP_USER":"$APP_USER" "$APP_DIR"

# ── Python virtualenv ──────────────────────────────
cd "$APP_DIR"
sudo -u "$APP_USER" python3 -m venv .venv
sudo -u "$APP_USER" .venv/bin/pip install --upgrade pip
sudo -u "$APP_USER" .venv/bin/pip install -r requirements.txt

echo ""
echo "⚠️  ACTION REQUIRED: Edit $APP_DIR/.env and fill in your credentials."
echo "   Credentials are NEVER stored in source code — only in .env."
echo ""

# ── Gunicorn systemd service ───────────────────────
cat > /etc/systemd/system/cloudvault.service << EOF
[Unit]
Description=CloudVault Gunicorn
After=network.target

[Service]
User=$APP_USER
Group=www-data
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/.venv/bin/gunicorn --workers 4 --bind unix:$APP_DIR/cloudvault.sock app:application
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable cloudvault
systemctl start cloudvault

# ── Nginx config ───────────────────────────────────
cat > /etc/nginx/sites-available/cloudvault << EOF
server {
    listen 80;
    server_name $DOMAIN;

    client_max_body_size 110M;

    location / {
        proxy_pass         http://unix:$APP_DIR/cloudvault.sock;
        proxy_set_header   Host \$host;
        proxy_set_header   X-Real-IP \$remote_addr;
        proxy_set_header   X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto \$scheme;
    }

    location /static/ {
        alias $APP_DIR/app/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
EOF

ln -sf /etc/nginx/sites-available/cloudvault /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl restart nginx

echo ""
echo "✅  Setup complete!"
echo "   1. Fill in $APP_DIR/.env with your credentials"
echo "   2. sudo systemctl restart cloudvault"
echo "   3. Visit http://$(curl -s ifconfig.me)"
echo ""
