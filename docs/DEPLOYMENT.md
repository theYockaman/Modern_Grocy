# Production Deployment Guide

This guide covers deploying Modern Grocy to a production environment.

## Prerequisites

- Linux server (Ubuntu 20.04+ recommended)
- Docker and Docker Compose installed
- Domain name (optional but recommended)
- SSL certificate (Let's Encrypt recommended)

## Deployment Options

### Option 1: Docker Compose (Recommended for Small Deployments)

#### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo apt install docker-compose -y

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

#### 2. Deploy Application

```bash
# Clone repository
git clone https://github.com/yourusername/Modern_Grocy.git
cd Modern_Grocy

# Create production environment file
cp .env.example .env

# Edit with production values
nano .env
```

**Important production settings:**
```bash
GROCY_URL=http://grocy:80
GROCY_API_KEY=your-production-api-key
SECRET_KEY=generate-a-long-random-string-here
FLASK_ENV=production
DEBUG=False
```

#### 3. Start Services

```bash
# Start in detached mode
docker-compose up -d

# Check logs
docker-compose logs -f
```

### Option 2: Reverse Proxy with SSL (Recommended for Internet-Facing)

Use nginx or Traefik as a reverse proxy with SSL.

#### Nginx Configuration

```bash
# Install nginx
sudo apt install nginx certbot python3-certbot-nginx -y
```

Create `/etc/nginx/sites-available/modern-grocy`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:1050;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

server {
    listen 80;
    server_name grocy.your-domain.com;

    location / {
        proxy_pass http://localhost:9283;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/modern-grocy /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Reload nginx
sudo systemctl reload nginx

# Get SSL certificates
sudo certbot --nginx -d your-domain.com -d grocy.your-domain.com
```

### Option 3: Docker Swarm (For High Availability)

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml modern-grocy

# Check services
docker service ls
```

## Security Hardening

### 1. Firewall Configuration

```bash
# Install UFW
sudo apt install ufw -y

# Allow SSH
sudo ufw allow 22/tcp

# Allow HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Enable firewall
sudo ufw enable
```

### 2. Fail2Ban (Protect against brute force)

```bash
# Install
sudo apt install fail2ban -y

# Configure
sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### 3. Docker Security

Edit `docker-compose.yml` for production:

```yaml
services:
  modern-grocy:
    # ... existing config ...
    security_opt:
      - no-new-privileges:true
    read_only: true
    tmpfs:
      - /tmp
    environment:
      - FLASK_ENV=production
    restart: unless-stopped
```

### 4. Regular Updates

```bash
# Create update script
cat > update.sh << 'EOF'
#!/bin/bash
cd /path/to/Modern_Grocy
git pull
docker-compose pull
docker-compose up -d --build
docker image prune -f
EOF

chmod +x update.sh

# Schedule with cron (weekly updates)
crontab -e
# Add: 0 3 * * 0 /path/to/Modern_Grocy/update.sh >> /var/log/modern-grocy-update.log 2>&1
```

## Backup Strategy

### 1. Automated Backups

Create `/usr/local/bin/backup-modern-grocy.sh`:

```bash
#!/bin/bash
BACKUP_DIR="/backups/modern-grocy"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup Grocy data
docker run --rm \
  -v grocy-data:/data:ro \
  -v $BACKUP_DIR:/backup \
  alpine tar czf /backup/grocy-data-$DATE.tar.gz -C /data .

# Keep only last 30 days
find $BACKUP_DIR -name "grocy-data-*.tar.gz" -mtime +30 -delete

echo "Backup completed: grocy-data-$DATE.tar.gz"
```

```bash
chmod +x /usr/local/bin/backup-modern-grocy.sh

# Schedule daily backups
crontab -e
# Add: 0 2 * * * /usr/local/bin/backup-modern-grocy.sh >> /var/log/grocy-backup.log 2>&1
```

### 2. Restore from Backup

```bash
# Stop services
docker-compose down

# Restore data
docker run --rm \
  -v grocy-data:/data \
  -v /backups/modern-grocy:/backup \
  alpine sh -c "cd /data && tar xzf /backup/grocy-data-YYYYMMDD_HHMMSS.tar.gz"

# Start services
docker-compose up -d
```

## Monitoring

### 1. Health Checks

Modern Grocy includes a `/health` endpoint. Monitor it with:

```bash
# Simple monitoring script
cat > /usr/local/bin/check-modern-grocy.sh << 'EOF'
#!/bin/bash
STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:1050/health)
if [ $STATUS -ne 200 ]; then
    echo "Modern Grocy unhealthy! Status: $STATUS"
    # Send alert (email, Slack, etc.)
    docker-compose restart modern-grocy
fi
EOF

chmod +x /usr/local/bin/check-modern-grocy.sh

# Check every 5 minutes
crontab -e
# Add: */5 * * * * /usr/local/bin/check-modern-grocy.sh
```

### 2. Log Management

```bash
# Configure log rotation
cat > /etc/logrotate.d/modern-grocy << 'EOF'
/var/lib/docker/containers/*/*.log {
    rotate 7
    daily
    compress
    missingok
    delaycompress
    copytruncate
}
EOF
```

### 3. Metrics (Optional)

For advanced monitoring, integrate with:
- Prometheus + Grafana
- ELK Stack (Elasticsearch, Logstash, Kibana)
- Cloud monitoring (AWS CloudWatch, Azure Monitor, etc.)

## Performance Optimization

### 1. Increase Worker Processes

Edit `Dockerfile`:

```dockerfile
# Change the CMD line
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "8", "--timeout", "120", "main:app"]
```

### 2. Add Redis Caching (Optional)

Add to `docker-compose.yml`:

```yaml
services:
  redis:
    image: redis:alpine
    restart: unless-stopped
    
  modern-grocy:
    # ... existing config ...
    depends_on:
      - grocy
      - redis
    environment:
      - REDIS_URL=redis://redis:6379
```

### 3. CDN for Static Assets

For high traffic, serve static files via CDN:
- AWS CloudFront
- Cloudflare
- Azure CDN

## Scaling

### Horizontal Scaling

```yaml
# docker-compose.yml
services:
  modern-grocy:
    # ... existing config ...
    deploy:
      replicas: 3
      
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - modern-grocy
```

## Troubleshooting

### Check Service Status
```bash
docker-compose ps
docker-compose logs modern-grocy
docker-compose logs grocy
```

### Restart Services
```bash
docker-compose restart
```

### Check Resource Usage
```bash
docker stats
```

### View Container Details
```bash
docker inspect modern-grocy
docker inspect grocy
```

## Support

For production issues:
1. Check logs first
2. Verify configuration
3. Test health endpoint
4. Open GitHub issue if bug is found

---

**Production Checklist:**
- [ ] Strong passwords set
- [ ] API keys generated securely
- [ ] SSL/TLS configured
- [ ] Firewall rules in place
- [ ] Backups configured and tested
- [ ] Monitoring set up
- [ ] Log rotation configured
- [ ] Update schedule planned
- [ ] Documentation reviewed
- [ ] Emergency contacts identified
