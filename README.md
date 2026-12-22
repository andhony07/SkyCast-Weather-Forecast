SkyCast – Weather Forecast Application

🌐 Live demo: https://skycast-sky.duckdns.org

A responsive, real-time weather forecast web application built with Python Flask, JavaScript, and the Open-Meteo API. SkyCast lets users search for cities worldwide and view current conditions in a clean, responsive dashboard.

The application is deployed on AWS EC2 (Ubuntu) using Gunicorn and Nginx, with a DuckDNS hostname and a Let's Encrypt HTTPS certificate.

Screenshots
Home & city search	Loading state
Home page with city search	Fetching live weather data
Live weather result over HTTPS
Weather result on the live HTTPS site
AWS EC2 instance	IAM role and S3 policy
EC2 instance running with IAM role	IAM role and inline S3 backup policy
Private S3 backup bucket
S3 backup bucket in ap-south-1
Table of Contents
Project Overview
Features
Technology Stack
Application Architecture
Project Structure
Weather API Integration
Local Installation
Running the Application
API Endpoints
AWS Deployment (EC2, Nginx, HTTPS)
AWS S3 – Private Project Backup
Security Best Practices
Troubleshooting
Future Improvements
Attribution
Project Overview

SkyCast provides current weather information for cities around the world without requiring an API key.

The application follows a simple client-server architecture:

The user enters a city name in the web interface.
JavaScript sends a request to the Flask backend.
Flask validates the input and queries the Open-Meteo Geocoding API.
The coordinates are used to request current conditions from the Open-Meteo Forecast API.
The backend maps WMO weather codes to readable descriptions.
The frontend displays the results in an interactive dashboard.

The application includes input validation, request timeouts, error handling, and a health-check endpoint.

Features
Weather Information
Search for cities worldwide.
Current temperature in Celsius.
Feels-like temperature.
Relative humidity.
Wind speed in km/h.
Weather conditions from WMO weather codes.
City, region, and country information.
Geographical coordinates and local observation time.
User Interface
Responsive design for desktop, tablet, and mobile.
Sky-blue, navy, and white visual theme.
Matching day and night SVG weather icons.
Quick-search shortcuts for selected Tamil Nadu cities.
Loading indicators and user-friendly error messages.
Clean initial state before the first search.
Reliability
Input validation and sanitization.
API request timeout handling.
Graceful handling of unknown cities and API failures.
Dedicated health-check endpoint.
Production deployment with Gunicorn and Nginx over HTTPS.
Technology Stack
Component	Technology
Backend	Python 3, Flask
Frontend	HTML5, CSS3, JavaScript
Weather Data	Open-Meteo Forecast API
Geocoding	Open-Meteo Geocoding API
HTTP Requests	Python Requests
Production Server	Gunicorn
Web Server	Nginx (reverse proxy)
HTTPS	Let's Encrypt via Certbot
Hostname	DuckDNS (skycast-sky.duckdns.org)
Cloud Platform	Amazon Web Services (AWS)
Cloud Compute	Amazon EC2 (Ubuntu, t3.micro)
Cloud Storage	Amazon S3 (private backup)
Version Control	Git and GitHub

No database or frontend framework is required.

Application Architecture
text
             USER
               |
               v
       Web Browser (HTTPS)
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
Production Deployment Architecture
text
          Internet
              |
              v
   DuckDNS hostname + Let's Encrypt TLS
   skycast-sky.duckdns.org
              |
              v
     AWS EC2 Instance (Ubuntu)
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

   Separate path:  EC2 ──IAM role──▶ Private S3 bucket (ZIP backup)
Project Structure
text
SkyCast/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
└── docs/
    └── screenshots/
File	Description
app.py	Flask application, API integration, validation, and backend routes
requirements.txt	Python dependencies
README.md	Project documentation and deployment instructions
.gitignore	Excludes virtual environments, caches, and sensitive files
templates/index.html	Main application interface
static/style.css	Responsive styling and visual design
static/script.js	Frontend interactions, API requests, and weather icons
docs/screenshots/	Screenshots used in this README
Weather API Integration

SkyCast uses two Open-Meteo services.

1. Geocoding API

Endpoint:

text
https://geocoding-api.open-meteo.com/v1/search

Example parameters:

text
?name=London&count=1&language=en&format=json

Purpose: converts a city name into latitude, longitude, region, and country.

2. Forecast API

Endpoint:

text
https://api.open-meteo.com/v1/forecast

Example parameters:

text
?latitude=51.5072
&longitude=-0.1276
&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m
&wind_speed_unit=kmh
&timezone=auto

Purpose: returns current temperature, humidity, apparent temperature, wind speed, weather codes, and the local observation time for the selected location.

API key: Open-Meteo does not require an API key for its standard non-commercial usage. Its terms and usage limits still apply.

Official documentation: Open-Meteo API Documentation

Local Installation
Prerequisites
Python 3
Git
A modern web browser
Internet connection
Windows (PowerShell)
powershell
# 1. Navigate to the project directory
cd path\to\SkyCast

# 2. Create a virtual environment
python -m venv venv

# 3. Install dependencies
.\venv\Scripts\python.exe -m pip install -r requirements.txt

If Windows Application Control blocks direct execution of pip.exe, use python -m pip as shown above. Do not disable Windows security policies.

Linux / macOS
bash
cd SkyCast

python3 -m venv venv
source venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt

Note: Gunicorn is a Unix-based production server. It is installed only on non-Windows platforms through the platform marker in requirements.txt.

Running the Application
Windows
powershell
.\venv\Scripts\python.exe app.py
Linux / macOS
bash
source venv/bin/activate
python app.py

Then open:

text
http://127.0.0.1:5000
Optional Environment Variables
Variable	Default	Description
PORT	5000	Local application port
FLASK_DEBUG	0	Enables or disables Flask debug mode

Keep debug mode disabled in production.

API Endpoints
Method	Endpoint	Description
GET	/	Loads the weather application
GET	/api/weather	Retrieves weather information for a requested city
GET	/health	Checks application availability
Health Check
http
GET /health

Expected response (HTTP 200):

json
{
  "status": "ok",
  "service": "SkyCast"
}

Live check:

bash
curl -I https://skycast-sky.duckdns.org
AWS Deployment (EC2, Nginx, HTTPS)

SkyCast runs on an Ubuntu EC2 instance behind Nginx, with Gunicorn serving the Flask app locally and Let's Encrypt providing HTTPS for the DuckDNS hostname.

Step 1: Launch an EC2 Instance
Open the AWS EC2 Console (Mumbai, ap-south-1).
Select Launch Instance.
Choose Ubuntu Server.
Select an instance type (this project uses t3.micro).
Create or select an SSH key pair.
Configure the security group (Step 2).
Launch the instance.

Keep the private .pem key outside the project directory and never commit it to GitHub.

Step 2: Configure the Security Group
Type	Port	Source	Purpose
SSH	22	My IP	Secure remote administration
HTTP	80	0.0.0.0/0	Public access and redirects
HTTPS	443	0.0.0.0/0	Secure public access

Do not expose Gunicorn's port 8000 publicly.

Step 3: Connect to the EC2 Instance
bash
chmod 400 your-key.pem
ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP
Step 4: Install Required Packages
bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx git
Step 5: Clone the Repository
bash
cd /var/www
sudo git clone https://github.com/andhony07/SkyCast-Weather-Forecast.git skycast
sudo chown -R ubuntu:www-data /var/www/skycast
cd /var/www/skycast
Step 6: Install Python Dependencies
bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Step 7: Test Gunicorn
bash
gunicorn --workers 2 --bind 127.0.0.1:8000 app:app

In another SSH session:

bash
curl http://127.0.0.1:8000/health

Stop the foreground process with Ctrl+C after testing.

Step 8: Run Gunicorn with systemd
bash
sudo nano /etc/systemd/system/skycast.service
ini
[Unit]
Description=SkyCast Weather Forecast Application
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
bash
sudo systemctl daemon-reload
sudo systemctl enable --now skycast
sudo systemctl status skycast
Step 9: Point a Hostname at the Instance (DuckDNS)
Register a subdomain at DuckDNS, for example skycast-sky.
Set its IP to your EC2 public IPv4 address.

The hostname used by this project is skycast-sky.duckdns.org.

Step 10: Configure Nginx
bash
sudo nano /etc/nginx/sites-available/skycast
nginx
server {
    listen 80;
    server_name skycast-sky.duckdns.org;

    location / {
        proxy_pass http://127.0.0.1:8000;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        proxy_read_timeout 30;
    }
}

Important: server_name must match your real hostname. A generic value such as _ prevents Certbot from automatically installing the certificate (see Troubleshooting).

Enable the site and reload:

bash
sudo ln -s /etc/nginx/sites-available/skycast /etc/nginx/sites-enabled/skycast
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx

Verify over HTTP first: http://skycast-sky.duckdns.org

Step 11: Enable HTTPS with Let's Encrypt
bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d skycast-sky.duckdns.org

Choose the redirect option when prompted so HTTP traffic is sent to HTTPS.

Test renewal (dry run, does not renew the live certificate):

bash
sudo certbot renew --dry-run

Verify HTTPS:

bash
curl -I https://skycast-sky.duckdns.org
# HTTP/1.1 200 OK

Live site: https://skycast-sky.duckdns.org

AWS S3 – Private Project Backup

Amazon S3 stores a private backup of the project files, separate from the EC2 server. S3 does not host the live website.

Recommended configuration:

General Purpose bucket in ap-south-1 (Mumbai).
Block Public Access enabled.
ACLs disabled (bucket-owner-enforced ownership).
Server-side encryption enabled (SSE-S3 or SSE-KMS).
Access granted to the EC2 instance through an IAM role with least-privilege permissions.
No AWS access keys stored in application code or on the server.

Upload a backup from the EC2 instance (uses the attached IAM role):

bash
aws s3 cp skycast-backup.zip s3://YOUR_BUCKET_NAME/backups/ --sse AES256

Verify the object:

bash
aws s3api head-object --bucket YOUR_BUCKET_NAME --key backups/skycast-backup.zip

The IAM policy used for this project is shown in the screenshots above. It allows listing the bucket and reading or writing objects in the backup bucket only.

AWS S3 Console: Open Amazon S3

Security Best Practices
Never commit AWS credentials, access keys, passwords, or private SSH keys to GitHub.
Keep .env, *.pem, *.key, and credential files out of version control.
Use IAM roles instead of hardcoded AWS credentials.
Apply least-privilege IAM permissions.
Restrict SSH access to your own IP address.
Do not expose Flask's development server or Gunicorn directly to the internet.
Keep Flask debug mode disabled in production.
Use Nginx as a reverse proxy and HTTPS for all public traffic.
Validate user input before sending requests to external APIs.
Handle API failures and timeouts without exposing stack traces.
Keep Python packages and Ubuntu security updates current.
Review the repository for secrets before every push. Filename-based exclusion is not a complete secret scan.
Troubleshooting
Problem	Possible Solution
Application does not start	Verify Python dependencies and the virtual environment
City not found	Check the spelling or try a nearby recognised location
Weather data unavailable	Check internet connectivity and Open-Meteo service status
Site not reachable	Check the instance state, public IP, DuckDNS record, Nginx status, security group
Certbot cannot install cert	Set server_name in the active Nginx block to your hostname, then rerun Certbot
Gunicorn service fails	Run sudo journalctl -u skycast -n 50 --no-pager
Nginx configuration error	Run sudo nginx -t
Port 80/443 inaccessible	Verify the EC2 security group's HTTP and HTTPS inbound rules
S3 head-object access denied	Check the IAM policy includes s3:GetObject for the backup bucket

Useful commands:

bash
sudo systemctl status skycast
sudo systemctl status nginx
sudo journalctl -u skycast -f
sudo nginx -t
sudo certbot certificates
Future Improvements
Extended hourly and seven-day forecasts.
Weather charts and historical trends.
Automatic location detection with user permission.
Celsius / Fahrenheit switching.
Weather alerts and severe-weather notifications.
Improved accessibility and localisation.
Automated backups to S3 on a schedule, with a tested restore procedure.
Application logging, monitoring, and alerts for service failures.
Automated deployment using GitHub Actions.
Automated tests for routes and weather-data handling.
Attribution

Weather information is provided by Open-Meteo.

Open-Meteo weather data is licensed under CC BY 4.0. See the official Open-Meteo Terms for applicable usage conditions and attribution requirements.

Author and Repository

Project: SkyCast – Weather Forecast Application
Live demo: https://skycast-sky.duckdns.org
GitHub repository: https://github.com/andhony07/SkyCast-Weather-Forecast
Built with: Python, Flask, JavaScript, Open-Meteo, and AWS.
