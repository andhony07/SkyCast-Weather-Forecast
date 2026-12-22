# SkyCAst – Weather Forecast Application

A responsive, real-time weather forecast web application built with **Python Flask**, **JavaScript**, and the **Open-Meteo API**. SkyCAst allows users to search for cities worldwide and view current weather conditions through a clean, responsive dashboard.

Designed for local development and cloud deployment, the application can be hosted on **AWS EC2 using Ubuntu, Gunicorn, and Nginx**.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Features](#features)
3. [Technology Stack](#technology-stack)
4. [Application Architecture](#application-architecture)
5. [Project Structure](#project-structure)
6. [Weather API Integration](#weather-api-integration)
7. [Local Installation](#local-installation)
8. [Running the Application](#running-the-application)
9. [API Endpoints](#api-endpoints)
10. [AWS EC2 Deployment](#aws-ec2-deployment)
11. [Security Best Practices](#security-best-practices)
12. [Troubleshooting](#troubleshooting)
13. [Future Improvements](#future-improvements)
14. [Attribution](#attribution)

---

## Project Overview

SkyCAst provides users with current weather information for cities around the world without requiring an API key.

The application follows a simple client-server architecture:

1. The user enters a city name in the web interface.
2. JavaScript sends a request to the Flask backend.
3. Flask validates the input and queries the Open-Meteo Geocoding API.
4. The geographical coordinates are used to request weather information from the Open-Meteo Forecast API.
5. The backend processes the response and maps WMO weather codes to readable descriptions.
6. The frontend displays the weather information in an interactive dashboard.

The application includes input validation, request timeouts, error handling, and a health-check endpoint.

## Features

### Weather Information

- Search for cities worldwide.
- Display current temperature in Celsius.
- Display feels-like temperature.
- Show relative humidity.
- Display wind speed in km/h.
- Identify weather conditions using WMO weather codes.
- Display city, region, and country information.
- Show geographical coordinates and local observation time.

### User Interface

- Responsive design for desktop, tablet, and mobile devices.
- Sky-blue, navy, and white visual theme.
- Matching day and night SVG weather icons.
- Interactive city search.
- Quick-search shortcuts for selected Tamil Nadu cities.
- Loading indicators and user-friendly error messages.
- Clean initial state before a weather search.

### Reliability

- Input validation and sanitization.
- API request timeout handling.
- Graceful handling of unavailable cities and API failures.
- Dedicated health-check endpoint.
- Production deployment support through Gunicorn and Nginx.

---

## Technology Stack

| Component         | Technology                          |
| ----------------- | ----------------------------------- |
| Backend           | Python 3, Flask                     |
| Frontend          | HTML5, CSS3, JavaScript             |
| Weather Data      | Open-Meteo API                      |
| Geocoding         | Open-Meteo Geocoding API            |
| HTTP Requests     | Python Requests                     |
| Production Server | Gunicorn                            |
| Web Server        | Nginx                               |
| Cloud Platform    | Amazon Web Services (AWS)           |
| Cloud Compute     | Amazon EC2                          |
| Cloud Storage     | Amazon S3 (optional private backup) |
| Version Control   | Git and GitHub                      |

No database or additional frontend framework is required.

---

## Application Architecture

```text
             USER
               |
               v
       Web Browser
       HTML / CSS / JS
               |
               v
        Flask Backend
               |
       Input Validation
               |
               v
      Open-Meteo Geocoding
               |
        Latitude / Longitude
               |
               v
       Open-Meteo Forecast
               |
               v
       Weather Data Processing
               |
               v
       JSON Response
               |
               v
       Weather Dashboard
```

### Production Deployment Architecture

```text
          Internet
              |
              v
       AWS EC2 Instance
           Ubuntu
              |
              v
           Nginx
        Port 80 / 443
              |
              v
          Gunicorn
        127.0.0.1:8000
              |
              v
        Flask Application
              |
              v
         Open-Meteo API
```

---

## Project Structure

```text
SkyCAst/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   └── index.html
│
└── static/
    ├── style.css
    └── script.js
```

| File                   | Description                                                        |
| ---------------------- | ------------------------------------------------------------------ |
| `app.py`               | Flask application, API integration, validation, and backend routes |
| `requirements.txt`     | Python dependencies                                                |
| `README.md`            | Project documentation and deployment instructions                  |
| `.gitignore`           | Excludes virtual environments, caches, and sensitive files         |
| `templates/index.html` | Main application interface                                         |
| `static/style.css`     | Responsive styling and visual design                               |
| `static/script.js`     | Frontend interactions, API requests, and weather icons             |

---

## Weather API Integration

SkyCAst uses two Open-Meteo services.

### 1. Geocoding API

Endpoint:

```text
https://geocoding-api.open-meteo.com/v1/search
```

Example parameters:

```text
?name=London&count=1&language=en&format=json
```

Purpose:

- Accepts a city name.
- Finds matching geographical locations.
- Returns latitude, longitude, region, and country information.

### 2. Forecast API

Endpoint:

```text
https://api.open-meteo.com/v1/forecast
```

Example parameters:

```text
?latitude=51.5072
&longitude=-0.1276
&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m
&wind_speed_unit=kmh
&timezone=auto
```

Purpose:

- Retrieves current weather conditions.
- Returns temperature, humidity, apparent temperature, wind speed, and weather codes.
- Provides local observation time using the selected location's timezone.

**API key:** Open-Meteo does not require an API key for its standard non-commercial API usage. Its applicable terms and usage limits still apply.

Official documentation: [Open-Meteo API Documentation](https://open-meteo.com/en/docs)

---

## Local Installation

### Prerequisites

Install the following before running the application:

- Python 3
- Git
- A modern web browser
- Internet connection

### Windows (PowerShell)

**Step 1: Navigate to the project directory**

```powershell
cd E:\Projects\SyCast
```

**Step 2: Create a virtual environment**

```powershell
python -m venv venv
```

**Step 3: Install dependencies**

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

If Windows Application Control blocks direct execution of `pip.exe`, use `python -m pip` as shown above. Do not disable Windows security policies.

### Linux / macOS

```bash
cd SkyCAst

python3 -m venv venv

source venv/bin/activate

python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

**Note:** Gunicorn is a Unix-based production server. It is conditionally installed on non-Windows platforms through the platform marker in `requirements.txt`.

---

## Running the Application

### Windows

```powershell
.\venv\Scripts\python.exe app.py
```

### Linux / macOS

```bash
source venv/bin/activate
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

### Optional Environment Variables

| Variable      | Default | Description                          |
| ------------- | ------- | ------------------------------------ |
| `PORT`        | `5000`  | Local application port               |
| `FLASK_DEBUG` | `0`     | Enables or disables Flask debug mode |

Debug mode should remain disabled in production.

---

## API Endpoints

| Method | Endpoint       | Description                                        |
| ------ | -------------- | -------------------------------------------------- |
| GET    | `/`            | Loads the weather application                      |
| GET    | `/api/weather` | Retrieves weather information for a requested city |
| GET    | `/health`      | Checks application availability                    |

### Health Check

Request:

```http
GET /health
```

Expected response:

```json
{
  "status": "ok",
  "service": "SkyCAst"
}
```

A successful health check returns HTTP `200`.

---

## AWS EC2 Deployment

SkyCAst can be deployed on an Ubuntu EC2 instance using Gunicorn and Nginx.

### Step 1: Launch an EC2 Instance

1. Open the [AWS EC2 Console](https://console.aws.amazon.com/ec2/home?region=ap-south-1).
2. Select **Launch Instance**.
3. Choose Ubuntu Server as the operating system.
4. Select an instance type suitable for the application and your budget.
5. Create or select an SSH key pair.
6. Configure the security group.
7. Launch the instance.

Keep the private `.pem` key outside the project directory and never upload it to GitHub.

### Step 2: Configure the Security Group

Configure inbound rules as follows:

| Type  | Port | Source      | Purpose                      |
| ----- | ---: | ----------- | ---------------------------- |
| SSH   |   22 | My IP       | Secure remote administration |
| HTTP  |   80 | `0.0.0.0/0` | Public web access            |
| HTTPS |  443 | `0.0.0.0/0` | Secure web access            |

Do not expose Gunicorn's port `8000` publicly.

### Step 3: Connect to the EC2 Instance

From a terminal with your SSH key:

```bash
chmod 400 your-key.pem

ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP
```

Replace the placeholders with your actual key filename and EC2 public IP.

### Step 4: Install Required Packages

```bash
sudo apt update

sudo apt install -y python3 python3-venv python3-pip nginx git
```

### Step 5: Clone the Repository

```bash
cd /var/www

sudo git clone YOUR_GITHUB_REPOSITORY_URL skycast

sudo chown -R ubuntu:www-data /var/www/skycast

cd /var/www/skycast
```

### Step 6: Install Python Dependencies

```bash
python3 -m venv venv

source venv/bin/activate

python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

### Step 7: Test Gunicorn

```bash
gunicorn --workers 2 --bind 127.0.0.1:8000 app:app
```

In another SSH session, test:

```bash
curl http://127.0.0.1:8000/health
```

Stop the foreground Gunicorn process after testing with `Ctrl+C`.

### Step 8: Configure systemd

Create the service file:

```bash
sudo nano /etc/systemd/system/skycast.service
```

Add:

```ini
[Unit]
Description=SkyCAst Weather Forecast Application
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/var/www/skycast
Environment="PATH=/var/www/skycast/venv/bin"
Environment="FLASK_DEBUG=0"
ExecStart=/var/www/skycast/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:8000 app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Save the file and run:

```bash
sudo systemctl daemon-reload

sudo systemctl enable --now skycast

sudo systemctl status skycast
```

### Step 9: Configure Nginx

Create the configuration:

```bash
sudo nano /etc/nginx/sites-available/skycast
```

Add:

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

Enable the configuration:

```bash
sudo ln -s /etc/nginx/sites-available/skycast /etc/nginx/sites-enabled/skycast

sudo rm -f /etc/nginx/sites-enabled/default

sudo nginx -t

sudo systemctl restart nginx
```

### Step 10: Access the Deployed Application

Open the following URL:

```text
http://YOUR_EC2_PUBLIC_IP
```

Replace the placeholder with the public IPv4 address displayed in your EC2 instance details.

The SkyCAst application should now be accessible through the internet.

For production HTTPS, configure a domain name and TLS certificate using Certbot / Let's Encrypt or an appropriate AWS load-balancing solution.

---

## AWS S3 – Private Project Backup

Amazon S3 can be used to store project backups and deployment files separately from the EC2 hosting environment.

Recommended configuration:

- Use a General Purpose S3 bucket.
- Select the Mumbai region (`ap-south-1`) if appropriate.
- Keep Block All Public Access enabled.
- Disable ACLs and use bucket-owner-enforced ownership.
- Enable server-side encryption.
- Grant access through an EC2 IAM role with least-privilege permissions.
- Avoid storing AWS access keys directly in application code.

AWS S3 Console: [Open Amazon S3](https://s3.console.aws.amazon.com/s3/home?region=ap-south-1)

S3 is used here for private storage and backups, not as the primary application server.

---

## Security Best Practices

Security is important when deploying applications to cloud infrastructure.

- Never commit AWS credentials, access keys, passwords, or private SSH keys to GitHub.
- Keep `.env`, `*.pem`, `*.key`, and local credential directories out of version control.
- Use IAM roles instead of hardcoded AWS credentials.
- Apply least-privilege IAM permissions.
- Restrict SSH access to your own IP address.
- Do not expose Flask's development server or Gunicorn directly to the public internet.
- Keep Flask debug mode disabled in production.
- Use Nginx as a reverse proxy.
- Enable HTTPS for production deployments.
- Validate user input before sending requests to external APIs.
- Handle external API failures and timeouts without exposing internal stack traces.
- Keep Python packages and Ubuntu security updates current.

---

## Troubleshooting

| Problem                    | Possible Solution                                                     |
| -------------------------- | --------------------------------------------------------------------- |
| Application does not start | Verify Python dependencies and the virtual environment                |
| City not found             | Check the city spelling or try a nearby recognized location           |
| Weather data unavailable   | Check internet connectivity and Open-Meteo service availability       |
| EC2 website not accessible | Check the instance state, public IP, Nginx status, and security group |
| Gunicorn service fails     | Run `sudo journalctl -u skycast -n 50 --no-pager`                     |
| Nginx configuration error  | Run `sudo nginx -t`                                                   |
| Port 80 inaccessible       | Verify the EC2 security group's HTTP inbound rule                     |

Useful service commands:

```bash
sudo systemctl status skycast

sudo systemctl status nginx

sudo journalctl -u skycast -f

sudo nginx -t
```

---

## Future Improvements

Potential enhancements include:

- Extended hourly and seven-day weather forecasts.
- Weather charts and historical trends.
- Automatic location detection with user permission.
- Temperature unit switching between Celsius and Fahrenheit.
- Weather alerts and severe-weather notifications.
- Improved accessibility and localization.
- Domain name integration and HTTPS configuration.
- Automated deployment using GitHub Actions.

---

## Attribution

Weather information is provided by [Open-Meteo](https://open-meteo.com/).

Open-Meteo weather data is licensed under **CC BY 4.0**. Refer to the official [Open-Meteo Terms](https://open-meteo.com/en/terms) for applicable usage conditions and attribution requirements.

---

## Author and Repository

**Project:** SkyCAst – Weather Forecast Application

**GitHub Repository:** https://github.com/andhony07/SkyCast-Weather-Forecast

**Developed using:** Python, Flask, JavaScript, Open-Meteo, and AWS.
