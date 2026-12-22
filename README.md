# SkyCAst

**SkyCAst** is a lightweight, responsive real-time weather forecast web application built with **Python Flask** and the **Open-Meteo API**. It is designed for clean local development and straightforward deployment on **AWS EC2** (with Ubuntu, Gunicorn, and Nginx).

---

## Project Overview

Users can search for any city worldwide to view live weather conditions without needing an API key. The Flask backend validates user input, resolves city coordinates through the Open-Meteo Geocoding API, fetches current weather data from the Open-Meteo Forecast API, maps WMO weather codes to human-readable conditions, and returns a clean JSON response to the frontend dashboard.

---

## Features

- **Real-time city weather search** powered by Open-Meteo (no API key required).
- **Geocoding + forecast integration** with input validation, timeouts, and graceful error handling.
- **Displays key weather metrics:**
  - City, region, and country
  - Current temperature (`°C`)
  - Feels-like (apparent) temperature (`°C`)
  - Weather condition mapped from Open-Meteo WMO codes
  - Relative humidity (`%`)
  - Wind speed (`km/h`)
  - Matching day/night SVG weather icons
  - Last updated local time and coordinates
- **Modern, responsive UI** with a sky blue, navy, and white palette across desktop, tablet, and mobile screens.
- **User-friendly states:** attractive empty state before searching, loading indicator, clear error messages, and quick-search city shortcuts.
- **Deployment-ready** with `requirements.txt`, Gunicorn compatibility, and a `/health` endpoint.

---

## Technology Stack

- **Backend:** Python 3, Flask, Requests
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Weather APIs:** Open-Meteo Geocoding API & Open-Meteo Forecast API
- **Production Server (Linux/EC2):** Gunicorn (behind Nginx)

No database or extra frontend framework is required.

---

## Project Structure

```text
SkyCAst/
├── app.py              # Flask routes, input validation, and Open-Meteo API client
├── requirements.txt    # Python dependencies (Gunicorn included for non-Windows hosts)
├── README.md           # Project and AWS EC2 deployment documentation
├── .gitignore          # Excludes virtual environments, caches, and secrets
├── templates/
│   └── index.html      # Semantic HTML5 layout
└── static/
    ├── style.css       # Responsive sky-blue, navy, and white theme
    └── script.js       # Search handling, loading/error states, SVG weather icons
```

---

## Local Setup Instructions

### Windows (PowerShell)

If `pip install ...` is blocked by Windows Application Control policy, invoke pip through Python directly (`python -m pip`). Do **not** disable Windows security policies.

```powershell
# 1. Open the project directory
cd E:\Projects\SyCast

# 2. Create a virtual environment (if not already created)
python -m venv venv

# 3. Install dependencies using the venv Python module runner
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

> **Note:** In `requirements.txt`, `gunicorn` is guarded with `; sys_platform != "win32"` because Gunicorn is Unix-only. It is automatically skipped on Windows and installed on Ubuntu EC2.

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

---

## Running the Application Locally

### Windows (PowerShell)

```powershell
.\venv\Scripts\python.exe app.py
```

### Linux / macOS

```bash
source venv/bin/activate
python app.py
```

Then open your browser to: `http://127.0.0.1:5000`

Optional environment variables:
- `PORT` — server port (default: `5000`)
- `FLASK_DEBUG` — set to `1` for local development debugging (never enable in production)

### Health Check Endpoint

```text
GET /health
```

Returns HTTP `200` with `{"status": "ok", "service": "SkyCAst"}`.

---

## Weather API Information

SkyCAst uses two free, keyless **Open-Meteo** endpoints:

1. **Geocoding API**
   `https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json`
   Resolves a city name to latitude, longitude, region, and country.

2. **Forecast API**
   `https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m&wind_speed_unit=kmh&timezone=auto`
   Retrieves live current weather conditions and local observation timestamp.

No API key is required. All weather codes are mapped to readable labels and icons in `app.py` (`WEATHER_CODE_MAP`).

---

## AWS EC2 Deployment Instructions (Ubuntu)

The following steps prepare SkyCAst to run on an Ubuntu EC2 instance using **Gunicorn** behind **Nginx**. **AWS S3** can be used separately for private project backups and file storage.

### 1. Configure the EC2 Security Group

Allow only the ports you need:

| Type  | Port | Source      | Purpose                          |
| ----- | ---- | ----------- | -------------------------------- |
| SSH   | 22   | My IP       | Administrative SSH access only   |
| HTTP  | 80   | 0.0.0.0/0   | Public web traffic via Nginx     |
| HTTPS | 443  | 0.0.0.0/0   | TLS/HTTPS traffic (recommended)  |

Keep Gunicorn bound to `127.0.0.1:8000` so port `8000` does not need to be exposed publicly.

### 2. Install System Packages on Ubuntu

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx git
```

### 3. Deploy the Project Code

```bash
cd /var/www
sudo git clone <your-repository-url> skycast
sudo chown -R $USER:$USER /var/www/skycast
cd /var/www/skycast

python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Test Running with Gunicorn

```bash
source /var/www/skycast/venv/bin/activate
gunicorn --workers 3 --bind 127.0.0.1:8000 app:app
```

Verify from the instance:

```bash
curl http://127.0.0.1:8000/health
```

### 5. Run Gunicorn as a `systemd` Service

Create `/etc/systemd/system/skycast.service`:

```ini
[Unit]
Description=SkyCAst Flask Weather Application (Gunicorn)
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/var/www/skycast
Environment="PATH=/var/www/skycast/venv/bin"
ExecStart=/var/www/skycast/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:8000 app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now skycast
sudo systemctl status skycast
```

### 6. Configure Nginx as a Reverse Proxy

Create `/etc/nginx/sites-available/skycast`:

```nginx
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 30;
    }
}
```

Enable the site and restart Nginx:

```bash
sudo ln -s /etc/nginx/sites-available/skycast /etc/nginx/sites-enabled/skycast
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx
```

### 7. Optional: S3 for Private Backups

If you use Amazon S3 to back up project files:
- Keep the bucket **private** (Block All Public Access enabled).
- Attach an **EC2 IAM Role** with least-privilege S3 permissions rather than storing AWS access keys on the instance or in source code.

---

## Security Considerations

- **No secrets in Git:** Never commit `.env` files, SSH keys (`*.pem`), or AWS credentials. Use IAM roles on EC2.
- **No public Flask dev server:** Always run behind Gunicorn and Nginx in production with debug mode disabled (`FLASK_DEBUG=0`).
- **Input validation:** City queries are validated for length and allowed characters before calling Open-Meteo.
- **Safe error handling:** Upstream timeouts, connection errors, and unexpected failures return clean JSON messages without exposing stack traces.
- **Restricted SSH:** Limit EC2 Security Group port `22` to your own IP address.
- **HTTPS:** When you attach a domain name, enable TLS with Certbot / Let's Encrypt on Nginx (or terminate TLS at an AWS Application Load Balancer).
- **Virtual environment excluded:** `.gitignore` excludes `venv/` and local cache files from version control.

---

## Attribution

Weather data is provided by [Open-Meteo](https://open-meteo.com/) under the CC BY 4.0 license.
