# Free-Tier EC2 + Nginx + Certbot Deployment Guide

This guide deploys **StudyBuddy** at:
- **Root domain (`https://yourdomain.com/`)** → your portfolio static site (`/var/www/portfolio`)
- **Subpath (`https://yourdomain.com/projects/studybuddy/`)** → StudyBuddy (Docker + Gunicorn)

---

## 1. Launch a Free-Tier Ubuntu EC2 Instance
1. AWS Console → **EC2** → **Launch instance**
2. AMI: **Ubuntu Server 24.04 LTS**
3. Instance type: **`t2.micro`** or **`t3.micro`** (Free Tier eligible)
4. Create/download an SSH key pair (`.pem`)
5. Security Group inbound rules:
   - SSH (`22`) — your IP (or `0.0.0.0/0` only if needed for GitHub Actions)
   - HTTP (`80`) — `0.0.0.0/0`
   - HTTPS (`443`) — `0.0.0.0/0`
6. (Recommended) Attach an **Elastic IP** so the server IP doesn't change after reboot.

---

## 2. Install Docker, Nginx, and Certbot on EC2
SSH into your instance:
```bash
ssh -i your-key.pem ubuntu@YOUR_EC2_IP
```

Install packages:
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git nginx certbot python3-certbot-nginx ca-certificates curl

# Install Docker Engine + Compose plugin
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker ubuntu
newgrp docker
```

---

## 3. Clone & Start StudyBuddy
```bash
cd /home/ubuntu
git clone https://github.com/royallearner/STUDYBUD.git STUDYBUDDY  # update URL if you rename the GitHub repo
cd STUDYBUDDY

cp .env.prod.example .env.prod
nano .env.prod
```
Generate a real `SECRET_KEY`:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```
Build and run:
```bash
docker compose up -d --build
curl http://127.0.0.1:8000/health/
# Expected output: ok
```
Create an admin account (optional):
```bash
docker compose exec studybuddy python manage.py createsuperuser
```

---

## 4. Point Namecheap Domain (GitHub Student Pack) to EC2
In Namecheap → **Domain List** → **Manage** → **Advanced DNS**:
- Add **A Record**: Host `@`, Value `YOUR_EC2_IP`, TTL `Automatic`
- Add **A Record**: Host `www`, Value `YOUR_EC2_IP`, TTL `Automatic`

---

## 5. Configure Nginx & Portfolio Root
```bash
sudo mkdir -p /var/www/portfolio
echo "<h1>My Portfolio</h1><a href='/projects/studybuddy/'>StudyBuddy</a>" | sudo tee /var/www/portfolio/index.html

sudo cp /home/ubuntu/STUDYBUDDY/deploy/nginx/portfolio-and-studybuddy.conf /etc/nginx/sites-available/studybuddy
sudo nano /etc/nginx/sites-available/studybuddy   # replace yourdomain.com with your domain
sudo ln -sf /etc/nginx/sites-available/studybuddy /etc/nginx/sites-enabled/studybuddy
sudo rm -f /etc/nginx/sites-enabled/default

sudo nginx -t
sudo systemctl reload nginx
```
Note: check your actual Docker volume directory name if the folder isn't named `STUDYBUDDY`:
```bash
docker volume ls | grep studybuddy
```

---

## 6. Enable Free HTTPS with Certbot
```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```
Certbot automatically configures HTTPS and sets up auto-renewal. Verify:
```bash
sudo certbot renew --dry-run
```
Visit `https://yourdomain.com/projects/studybuddy/`.

---

## 7. Connect GitHub Actions CI/CD
In your GitHub repo → **Settings** → **Secrets and variables** → **Actions**, add:
- `EC2_HOST` → your EC2 Elastic IP (or domain)
- `EC2_USER` → `ubuntu`
- `EC2_SSH_KEY` → contents of your private `.pem` key (or a dedicated deploy SSH key)

Every push to `main` will:
1. Run `ci.yml` (`manage.py check`, `makemigrations --check`, `manage.py test base`)
2. If CI passes, run `deploy-ec2.yml` to pull, rebuild Docker container, run migrations, and verify `/health/`.
