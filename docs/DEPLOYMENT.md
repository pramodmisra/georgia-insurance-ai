# Deployment Guide

## Deployment Options

1. **Docker Compose** - Simplest, good for VPS/single server
2. **Railway/Render** - PaaS, easy deployment
3. **AWS/GCP** - Full control, more complex

---

## Option 1: Docker Compose (Recommended)

### Prerequisites
- Docker & Docker Compose installed
- Domain name with DNS configured
- SSL certificate (Let's Encrypt)

### 1. Prepare Environment

```bash
# Clone repo
git clone <repo-url>
cd georgia-insurance-ai

# Create production env files
cp .env.example backend/.env
cp .env.example frontend/.env

# Edit with production values
nano backend/.env
```

**backend/.env (production)**
```bash
ANTHROPIC_API_KEY=sk-ant-...
DATABASE_URL=postgresql://user:pass@db:5432/insurance
SENDGRID_API_KEY=SG....
AGENT_EMAIL=agents@snellingswalters.com
FRONTEND_URL=https://yourdomain.com
SECRET_KEY=<generate-secure-random-string>

SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=<service-role-key>
SUPABASE_BUCKET=insurance-docs
```

**frontend/.env (production)**
```bash
VITE_API_URL=https://api.yourdomain.com
VITE_APP_NAME=Georgia Insurance Advisor
```

### 2. Create Dockerfiles

**backend/Dockerfile**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**frontend/Dockerfile**
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**frontend/nginx.conf**
```nginx
server {
    listen 80;
    root /usr/share/nginx/html;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### 3. Production Docker Compose

**docker-compose.prod.yml**
```yaml
version: "3.9"

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    restart: always
    env_file:
      - ./backend/.env
    depends_on:
      - db
    networks:
      - app-network

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    restart: always
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - backend
    networks:
      - app-network

  db:
    image: postgres:15-alpine
    restart: always
    environment:
      POSTGRES_USER: insurance
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: insurance
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - app-network

networks:
  app-network:
    driver: bridge

volumes:
  postgres_data:
```

### 4. Deploy

```bash
# Build and start
docker-compose -f docker-compose.prod.yml up -d --build

# Check logs
docker-compose -f docker-compose.prod.yml logs -f

# Check health
curl http://localhost:8000/health
```

---

## Option 2: Railway

### 1. Backend Deployment

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login
railway login

# Create project
railway init

# Add backend service
cd backend
railway up
```

Set environment variables in Railway dashboard.

### 2. Frontend Deployment

```bash
cd frontend
npm run build
# Deploy to Vercel, Netlify, or Railway
```

---

## Option 3: Manual VPS Setup

### 1. Server Setup (Ubuntu 22.04)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y python3.11 python3.11-venv nodejs npm nginx certbot

# Create app user
sudo useradd -m -s /bin/bash insurance
sudo su - insurance
```

### 2. Backend Setup

```bash
# Clone and setup
git clone <repo-url>
cd georgia-insurance-ai/backend

# Virtual environment
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create systemd service
sudo nano /etc/systemd/system/insurance-api.service
```

**/etc/systemd/system/insurance-api.service**
```ini
[Unit]
Description=Georgia Insurance AI API
After=network.target

[Service]
User=insurance
WorkingDirectory=/home/insurance/georgia-insurance-ai/backend
Environment="PATH=/home/insurance/georgia-insurance-ai/backend/venv/bin"
EnvironmentFile=/home/insurance/georgia-insurance-ai/backend/.env
ExecStart=/home/insurance/georgia-insurance-ai/backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start
sudo systemctl enable insurance-api
sudo systemctl start insurance-api
```

### 3. Frontend Build

```bash
cd frontend
npm install
npm run build
sudo cp -r dist/* /var/www/insurance/
```

### 4. Nginx Configuration

```nginx
# /etc/nginx/sites-available/insurance
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    root /var/www/insurance;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_buffering off;
    }
}
```

### 5. SSL Certificate

```bash
sudo certbot --nginx -d yourdomain.com
```

---

## Post-Deployment Checklist

- [ ] Health endpoint responding: `curl https://yourdomain.com/api/health`
- [ ] Frontend loads correctly
- [ ] Chat streaming works
- [ ] File uploads work
- [ ] Email notifications work (test lead capture)
- [ ] CORS configured correctly
- [ ] SSL certificate valid
- [ ] Database backups configured
- [ ] Monitoring/alerting set up
- [ ] Error tracking (Sentry) configured

## Monitoring

### Recommended Tools
- **Uptime**: UptimeRobot, Pingdom
- **Errors**: Sentry
- **Logs**: Papertrail, Logtail
- **Metrics**: Prometheus + Grafana

### Key Metrics to Monitor
- API response times
- Error rates
- Lead conversion rate
- Chat session duration
- File upload success rate
