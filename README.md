# SkyCAst – Weather Forecast Application

A responsive, real-time weather forecast web application built with **Python Flask**, **JavaScript**, and the **Open-Meteo API**, deployed live on **AWS EC2 (Ubuntu)** with **Nginx**, **Gunicorn**, **DuckDNS**, and **HTTPS**.

[![Live Website](https://img.shields.io/badge/Live%20Website-skycast--sky.duckdns.org-1c6fd1?style=for-the-badge)](https://skycast-sky.duckdns.org/)
[![GitHub Repository](https://img.shields.io/badge/GitHub-SkyCast--Weather--Forecast-0f2140?style=for-the-badge&logo=github)](https://github.com/andhony07/SkyCast-Weather-Forecast)

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1+-000000?logo=flask&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?logo=javascript&logoColor=black)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?logo=css3&logoColor=white)
![Gunicorn](https://img.shields.io/badge/Gunicorn-23.x-499848?logo=gunicorn&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-Reverse%20Proxy-009639?logo=nginx&logoColor=white)
![AWS EC2](https://img.shields.io/badge/AWS-EC2%20%7C%20IAM%20%7C%20S3-FF9900?logo=amazonaws&logoColor=white)
![Open-Meteo](https://img.shields.io/badge/API-Open--Meteo-2e86de)

> **Live Application:** [https://skycast-sky.duckdns.org/](https://skycast-sky.duckdns.org/)  
> **Source Code:** [https://github.com/andhony07/SkyCast-Weather-Forecast](https://github.com/andhony07/SkyCast-Weather-Forecast)

![SkyCAst Weather Results over HTTPS](docs/screenshots/03-weather-result-https.png)

---

## Table of Contents

1. [Live Application](#live-application)
2. [Application Screenshots](#application-screenshots)
3. [Project Overview](#project-overview)
4. [Features](#features)
5. [Technology Stack](#technology-stack)
6. [Application Architecture](#application-architecture)
7. [Project Folder Structure](#project-folder-structure)
8. [Open-Meteo API Integration](#open-meteo-api-integration)
9. [Local Installation and Setup](#local-installation-and-setup)
10. [Running the Application](#running-the-application)
11. [API Endpoints](#api-endpoints)
12. [AWS EC2 Deployment Architecture](#aws-ec2-deployment-architecture)
13. [AWS EC2 Instance Configuration](#aws-ec2-instance-configuration)
14. [IAM Role and Permissions](#iam-role-and-permissions)
15. [Amazon S3 Backup Configuration](#amazon-s3-backup-configuration)
16. [Domain Configuration and HTTPS Deployment](#domain-configuration-and-https-deployment)
17. [Security Best Practices](#security-best-practices)
18. [Troubleshooting](#troubleshooting)
19. [Future Improvements](#future-improvements)
20. [Attribution](#attribution)
21. [Author and Repository](#author-and-repository)

---

## Live Application

The production deployment of **SkyCAst** is publicly accessible over HTTPS:

- **URL:** [https://skycast-sky.duckdns.org/](https://skycast-sky.duckdns.org/)
- **Health Check:** [https://skycast-sky.duckdns.org/health](https://skycast-sky.duckdns.org/health)

---

## Application Screenshots

| Homepage & City Search | Loading State |
| :---: | :---: |
| ![SkyCAst Homepage and City Search](docs/screenshots/01-home-search.png) | ![SkyCAst Loading State](docs/screenshots/02-loading-state.png) |
| Clean initial state with search bar and quick-search chips for 10 Tamil Nadu cities. | Disabled search button, highlighted city chip, and spinner while querying the backend. |

| Live Weather Dashboard (HTTPS) |
| :---: |
| ![SkyCAst Weather Results over HTTPS](docs/screenshots/03-weather-result-https.png) |
| Live weather results for Coimbatore, Tamil Nadu served over HTTPS at `skycast-sky.duckdns.org`. |

---

## Project Overview

SkyCAst is a lightweight, full-stack weather forecast application that delivers current weather conditions for cities worldwide without requiring an API key.

The application follows a clean client-server workflow:

1. A user enters a city name or clicks one of the quick-search city chips in the web interface.
2. Client-side JavaScript sends a `GET` request to `/api/weather?city=<name>` on the Flask backend with a 25-second timeout (`AbortController`).
3. Flask validates and normalizes the city name, applying known spelling aliases where needed (for example, `kanyakumari` maps to `Kanniyakumari`).
4. Flask queries the **Open-Meteo Geocoding API** to resolve the city to latitude, longitude, region, and country metadata.
5. Using those coordinates, Flask queries the **Open-Meteo Forecast API** for current meteorological readings.
6. The backend maps WMO weather interpretation codes to human-readable labels and icon identifiers, formats the local observation timestamp, and returns structured JSON.
7. The frontend updates the weather dashboard with matching day/night SVG icons and metric cards.

No database or external frontend framework is required.

---

## Features

### Weather Information

- Search for cities worldwide by name.
- Display current temperature in degrees Celsius (`°C`).
- Display feels-like (apparent) temperature in `°C`.
- Show relative humidity (`%`).
- Display wind speed at 10 m height (`km/h`).
- Map Open-Meteo WMO weather interpretation codes to readable conditions (clear sky, fog, drizzle, rain, snow, showers, thunderstorm, overcast, and more).
- Display resolved city name, administrative region, and country.
- Display formatted geographical coordinates (`N`/`S`, `E`/`W`) and local timezone with observation timestamp.

### User Interface

- Responsive layout adapted for desktop, tablet, and mobile viewports (`760px` and `560px` breakpoints).
- Sky-blue, navy, and white visual theme built with custom CSS variables.
- Custom inline SVG weather icons with day and night variants (clear sky and partly cloudy).
- Quick-search shortcut chips for 10 Tamil Nadu cities: Chennai, Coimbatore, Madurai, Tiruchirappalli, Salem, Tirunelveli, Erode, Thanjavur, Vellore, and Kanyakumari.
- Distinct UI states for initial empty view, loading spinner, error alert, and live weather dashboard.

### Reliability and Backend Safeguards

- Server-side input validation (non-empty check, 100-character limit, Unicode-aware city pattern regex).
- City alias resolution (`CITY_ALIASES` in `app.py`) for alternate Open-Meteo spellings.
- Outbound HTTP timeout configuration (`5s` connect, `10s` read) and structured exception handling returning safe user-facing messages (`400`, `404`, `502`, `504`, `500`).
- Client-side `AbortController` timeout (`25s`) to prevent hung requests.
- Lightweight `/health` endpoint for deployment monitoring.
- Production serving via Gunicorn behind Nginx.

---

## Technology Stack

| Layer | Technology | Role |
| :--- | :--- | :--- |
| Backend | Python 3, Flask (`>=3.1,<4.0`) | Routing, validation, API orchestration, JSON responses |
| HTTP Client | Python `requests` (`>=2.32,<3.0`) | Outbound requests to Open-Meteo APIs |
| Frontend | HTML5, CSS3, Vanilla JavaScript | Responsive UI, state management, dynamic SVG icons |
| Weather Data | Open-Meteo Forecast API | Current weather metrics and local observation time |
| Geocoding | Open-Meteo Geocoding API | City-to-coordinate resolution |
| WSGI Server | Gunicorn (`>=23.0,<24.0`, non-Windows) | Production Python application server (`127.0.0.1:8000`) |
| Web Server / Proxy | Nginx | Public HTTP/HTTPS handling and reverse proxy |
| Operating System | Ubuntu Server (on AWS EC2) | Production host environment |
| Cloud Platform | Amazon Web Services (AWS) | Compute (`EC2`), access control (`IAM`), private backups (`S3`) |
| Domain & TLS | DuckDNS + SSL/TLS | Custom subdomain pointing to EC2 with HTTPS |
| Version Control | Git and GitHub | Source code management |

---

## Application Architecture

### Request Flow

```mermaid
flowchart TD
    User["User (Web Browser)"] -->|"HTTP/HTTPS GET /"| Frontend["HTML / CSS / JavaScript"]
    Frontend -->|"GET /api/weather?city=..."| Flask["Flask Backend (app.py)"]
    Flask --> Validate["Input Validation & Alias Mapping"]
    Validate --> Geocode["Open-Meteo Geocoding API"]
    Geocode -->|"Latitude & Longitude"| Forecast["Open-Meteo Forecast API"]
    Forecast -->|"Current Metrics & WMO Code"| Process["Weather Data Normalization"]
    Process -->|"Structured JSON Response"| Frontend
    Frontend -->|"Render Metrics & Day/Night SVG"| Dashboard["Weather Dashboard"]
```

---

## Project Folder Structure

```text
SkyCast/
├── app.py                              # Flask app, validation, Open-Meteo integration, routes
├── requirements.txt                    # Python dependencies (platform-conditional Gunicorn)
├── README.md                           # Project documentation and deployment guide
├── .gitignore                          # Excludes venv, caches, secrets, keys, test-results
├── docs/
│   └── screenshots/
│       ├── 01-home-search.png          # Application homepage and city search
│       ├── 02-loading-state.png        # Weather loading interface
│       ├── 03-weather-result-https.png # Live weather results over HTTPS
│       ├── 04-ec2-instance.png         # AWS EC2 instance overview
│       ├── 05-iam-role-policy.png      # AWS IAM role and inline policy
│       └── 06-s3-backup-bucket.png     # AWS S3 private backup bucket
├── templates/
│   └── index.html                      # Main Jinja2 HTML template
└── static/
    ├── style.css                       # Responsive styling and design tokens
    └── script.js                       # Client-side fetch, state handling, SVG weather icons
```

---

## Open-Meteo API Integration

SkyCAst integrates with two public Open-Meteo endpoints. **No API key is required** for standard eligible non-commercial usage (refer to the [Open-Meteo Terms](https://open-meteo.com/en/terms) for applicable limits and attribution rules).

### 1. Geocoding API

```text
GET https://geocoding-api.open-meteo.com/v1/search
```

Query parameters sent by `geocode_city()`:

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `name` | User query (or mapped alias) | City name to resolve |
| `count` | `1` | Return top matching location |
| `language` | `en` | English localization |
| `format` | `json` | JSON response format |

### 2. Forecast API

```text
GET https://api.open-meteo.com/v1/forecast
```

Query parameters sent by `fetch_current_weather()`:

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `latitude` | Resolved latitude | Geographic latitude |
| `longitude` | Resolved longitude | Geographic longitude |
| `current` | `temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m` | Requested current weather fields |
| `wind_speed_unit` | `kmh` | Wind speed reported in km/h |
| `timezone` | `auto` | Local timezone and observation timestamp |

Official reference: [Open-Meteo API Documentation](https://open-meteo.com/en/docs)

---

## Local Installation and Setup

### Prerequisites

- Python 3
- Git
- Modern web browser
- Internet connection (to reach Open-Meteo APIs)

### Windows (PowerShell)

```powershell
git clone https://github.com/andhony07/SkyCast-Weather-Forecast.git
cd SkyCast-Weather-Forecast

python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

If Windows Application Control blocks direct execution of `pip.exe`, invoke `python -m pip` as shown above.

### Linux / macOS

```bash
git clone https://github.com/andhony07/SkyCast-Weather-Forecast.git
cd SkyCast-Weather-Forecast

python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**Note:** `requirements.txt` uses the environment marker `sys_platform != "win32"` for Gunicorn, so it is installed automatically on Linux/macOS and skipped on Windows.

---

## Running the Application

### Windows (PowerShell)

```powershell
.\venv\Scripts\python.exe app.py
```

### Linux / macOS

```bash
source venv/bin/activate
python app.py
```

Open your browser at:

```text
http://127.0.0.1:5000
```

### Environment Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `PORT` | `5000` | Port used when running Flask directly via `app.py` |
| `FLASK_DEBUG` | `0` | Set to `1` for local debugging only; keep `0` in production |

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Renders the SkyCAst web interface (`templates/index.html`) |
| `GET` | `/api/weather?city=<name>` | Returns normalized current weather JSON for the requested city |
| `GET` | `/health` | Lightweight health-check endpoint for uptime monitoring |

### `GET /api/weather?city=Coimbatore`

Successful response (`200 OK`):

```json
{
  "city": "Coimbatore",
  "region": "Tamil Nadu",
  "country": "India",
  "country_code": "IN",
  "latitude": 11.01,
  "longitude": 76.97,
  "temperature": 24.2,
  "feels_like": 25.9,
  "humidity": 66,
  "wind_speed": 7.0,
  "weather_code": 3,
  "condition": "Overcast",
  "icon": "cloudy",
  "is_day": false,
  "updated_at": "Dec 22, 2026 · 10:00 PM",
  "timezone": "GMT+5:30"
}
```

Error responses return a JSON object containing a safe message:

```json
{
  "error": "No matching city found for \"...\". Try checking the spelling or adding a country."
}
```

| Status Code | Cause |
| :--- | :--- |
| `400` | Missing, overly long (`> 100` chars), or invalid city name |
| `404` | City not found in Open-Meteo Geocoding (or unknown `/api/*` route) |
| `502` | Upstream Open-Meteo connection error, HTTP error, or incomplete payload |
| `504` | Upstream Open-Meteo request timed out |
| `500` | Unexpected internal server error |

### `GET /health`

Successful response (`200 OK`):

```json
{
  "status": "ok",
  "service": "SkyCAst"
}
```

---

## AWS EC2 Deployment Architecture

SkyCAst is deployed in production using the following request pipeline:

```mermaid
flowchart LR
    Internet["Internet / Users"] --> DuckDNS["DuckDNS<br/>(skycast-sky.duckdns.org)"]
    DuckDNS -->|"HTTPS (443) / HTTP (80)"| EC2["AWS EC2 Instance<br/>(Ubuntu · t3.micro)"]
    subgraph EC2Box["AWS EC2 · ap-south-1b"]
        direction LR
        Nginx["Nginx<br/>Reverse Proxy"] -->|"127.0.0.1:8000"| Gunicorn["Gunicorn<br/>WSGI Server"]
        Gunicorn --> Flask["Flask App<br/>(app.py)"]
    end
    EC2 --> Nginx
    Flask -->|"HTTPS Outbound"| OpenMeteo["Open-Meteo APIs<br/>(Geocoding + Forecast)"]
    EC2 -.->|"IAM Role<br/>(SkyCast-EC2-S3-Backup-Role)"| S3["Amazon S3<br/>(Private Project Backups)"]
```

### Component Responsibilities

| Component | Responsibility |
| :--- | :--- |
| **Internet** | End-user browsers requesting the web application |
| **DuckDNS** | Dynamic DNS domain (`skycast-sky.duckdns.org`) resolving to the EC2 server |
| **AWS EC2 (Ubuntu)** | Cloud compute hosting the operating system, web server, and Python runtime |
| **Nginx** | Public-facing reverse proxy handling HTTP/HTTPS traffic and forwarding requests to Gunicorn |
| **Gunicorn** | Production WSGI server running the Flask app locally on `127.0.0.1:8000` |
| **Flask (`app.py`)** | Application backend handling validation, routing, API calls, and data formatting |
| **Open-Meteo API** | External geocoding and real-time weather forecast data provider |
| **IAM Role** | Grants EC2 temporary, least-privilege AWS credentials without hardcoded access keys |
| **Amazon S3** | Private backup storage for project archives (not used for hosting the web app) |

### Production Deployment Summary

1. **Launch EC2 instance** (Ubuntu Server) and configure a Security Group allowing SSH (`22`, restricted to your IP), HTTP (`80`), and HTTPS (`443`). Port `8000` remains private to `localhost`.
2. **Install system packages**: `python3`, `python3-venv`, `python3-pip`, `nginx`, and `git`.
3. **Clone the repository** into `/var/www/skycast` and install dependencies inside a virtual environment (`venv`).
4. **Run Gunicorn via `systemd`** (`/etc/systemd/system/skycast.service`) bound to `127.0.0.1:8000` with `FLASK_DEBUG=0` and automatic restart:
   ```ini
   ExecStart=/var/www/skycast/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:8000 app:app
   ```
5. **Configure Nginx** (`/etc/nginx/sites-available/skycast`) to reverse proxy public traffic to `http://127.0.0.1:8000` with standard forwarded headers (`Host`, `X-Real-IP`, `X-Forwarded-For`, `X-Forwarded-Proto`) and `proxy_read_timeout 30;`.
6. **Verify services**:
   ```bash
   sudo nginx -t
   sudo systemctl enable --now skycast
   sudo systemctl restart nginx
   curl http://127.0.0.1:8000/health
   ```

---

## AWS EC2 Instance Configuration

The application runs on an **Amazon EC2 `t3.micro`** instance in the Asia Pacific (Mumbai) region (`ap-south-1b`) running Ubuntu Server.

- **Instance Type:** `t3.micro`
- **Availability Zone:** `ap-south-1b`
- **Status Checks:** `3/3 checks passed`
- **Attached IAM Role:** `SkyCast-EC2-S3-Backup-Role`
- **Note:** Instance ID and public IPv4 DNS are redacted from the screenshot below.

![AWS EC2 Instance Running SkyCAst](docs/screenshots/04-ec2-instance.png)

### Recommended Security Group Inbound Rules

| Type | Port | Source | Purpose |
| :--- | ---: | :--- | :--- |
| SSH | `22` | My IP | Restricted remote administration |
| HTTP | `80` | `0.0.0.0/0` | Public web traffic / HTTPS redirect |
| HTTPS | `443` | `0.0.0.0/0` | Encrypted public web traffic |

Gunicorn port `8000` is bound strictly to `127.0.0.1` and is **not** exposed in the security group.

---

## IAM Role and Permissions

Instead of storing static AWS access keys or secret keys on the server, the EC2 instance assumes a dedicated IAM role following least-privilege principles:

- **IAM Role Name:** `SkyCast-EC2-S3-Backup-Role`
- **Attached Policy:** `SkyCastS3BackupPolicy` (Customer inline)
- **Maximum Session Duration:** `1 hour`
- **Note:** AWS account IDs in the role and instance profile ARNs are redacted from the screenshot.

![AWS IAM Role and Inline Backup Policy](docs/screenshots/05-iam-role-policy.png)

Using an instance profile ensures short-lived, automatically rotated credentials for accessing the private S3 backup bucket.

---

## Amazon S3 Backup Configuration

A private **Amazon S3 General purpose bucket** in the **Asia Pacific (Mumbai) `ap-south-1`** region is used strictly for **private project backups**—it does **not** host or serve the live web application.

Recommended bucket settings:

- General purpose S3 bucket in `ap-south-1`.
- **Block All Public Access** enabled.
- ACLs disabled (bucket owner enforced).
- Server-side encryption enabled.
- Access restricted via `SkyCast-EC2-S3-Backup-Role` and `SkyCastS3BackupPolicy`.
- **Note:** The bucket name is redacted in the screenshot below.

![Amazon S3 Private Backup Bucket](docs/screenshots/06-s3-backup-bucket.png)

---

## Domain Configuration and HTTPS Deployment

To serve SkyCAst over a memorable hostname with encrypted traffic:

1. **DuckDNS:** The subdomain [`skycast-sky.duckdns.org`](https://skycast-sky.duckdns.org/) is configured via [DuckDNS](https://www.duckdns.org/) to resolve to the EC2 instance's public IPv4 address.
2. **Nginx Virtual Host:** Nginx listens for requests to `skycast-sky.duckdns.org` and proxies them to Gunicorn on `127.0.0.1:8000`.
3. **SSL/TLS (HTTPS):** TLS certificates terminate at Nginx on port `443`, encrypting communication between end users' browsers and the EC2 instance. Standard HTTP traffic on port `80` redirects to HTTPS.

The live screenshot at the top of this README ([`03-weather-result-https.png`](docs/screenshots/03-weather-result-https.png)) confirms the application serving weather results over HTTPS at `skycast-sky.duckdns.org`.

---

## Security Best Practices

- **No hardcoded secrets:** Never commit AWS credentials, access keys, passwords, `.env` files, or `.pem`/`.key` SSH keys to GitHub.
- **IAM instance profiles:** Use EC2 IAM roles with least-privilege inline policies instead of static credentials.
- **Restricted SSH:** Limit port `22` inbound rules to your own IP address.
- **Internal app binding:** Keep Gunicorn bound to `127.0.0.1:8000` behind Nginx; never expose Flask's development server publicly.
- **Production debug off:** Keep `FLASK_DEBUG=0` in production environments.
- **HTTPS enabled:** Serve all public traffic through TLS on port `443`.
- **Input validation and safe errors:** Validate city names with regex and length checks before querying external APIs, and avoid leaking stack traces to users.
- **Private backups:** Keep Amazon S3 backup buckets private with public access blocked.
- **Keep packages updated:** Apply Ubuntu security updates and keep Python dependencies current.

---

## Troubleshooting

| Issue | Possible Cause / Resolution |
| :--- | :--- |
| Application does not start locally | Verify the virtual environment is active and dependencies are installed via `python -m pip install -r requirements.txt`. |
| City not found (`404`) | Check spelling or include a nearby recognized city name. |
| Weather data unavailable (`502` / `504`) | Check internet connectivity and Open-Meteo service status. |
| Site unreachable on EC2 | Check EC2 instance state, security group rules (`80`/`443`), DuckDNS IP record, and Nginx status. |
| Gunicorn service fails | Inspect logs with `sudo journalctl -u skycast -n 50 --no-pager`. |
| Nginx configuration error | Validate syntax with `sudo nginx -t` before restarting Nginx. |

Useful diagnostic commands on the EC2 server:

```bash
sudo systemctl status skycast
sudo systemctl status nginx
sudo journalctl -u skycast -f
sudo nginx -t
curl http://127.0.0.1:8000/health
```

---

## Future Improvements

- Extended hourly and 7-day weather forecasts.
- Interactive temperature and precipitation trend charts.
- Optional browser geolocation with user consent.
- Temperature unit toggle (`°C` / `°F`).
- Weather alerts and severe-weather indicators.
- Enhanced accessibility and multi-language support.
- Automated CI/CD deployment pipeline using GitHub Actions.

---

## Attribution

Weather forecast and geocoding data are provided by [Open-Meteo](https://open-meteo.com/).

Open-Meteo weather data is licensed under **CC BY 4.0**. See the official [Open-Meteo Terms](https://open-meteo.com/en/terms) for usage and attribution requirements.

---

## Author and Repository

- **Author:** Andhony Saviyar
- **Project:** SkyCAst – Weather Forecast Application
- **Live Website:** [https://skycast-sky.duckdns.org/](https://skycast-sky.duckdns.org/)
- **GitHub Repository:** [https://github.com/andhony07/SkyCast-Weather-Forecast](https://github.com/andhony07/SkyCast-Weather-Forecast)
