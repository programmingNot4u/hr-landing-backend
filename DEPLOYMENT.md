# HR-Xen Backend Deployment Guide

## Prerequisites

- Python 3.11+
- PostgreSQL (for production)
- Redis (for Celery)
- AWS S3 (for media files)

## Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Django Settings
SECRET_KEY=your-very-secure-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DATABASE_URL=postgres://user:password@localhost:5432/hr_xen_db

# Email Settings
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@hr-xen.com

# Celery Settings
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Frontend URL
FRONTEND_URL=https://yourdomain.com

# CORS Settings
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# AWS S3 (for media files)
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_STORAGE_BUCKET_NAME=your-bucket-name
AWS_S3_REGION_NAME=us-east-1
```

## Local Development Setup

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd hr_xen_landing_backend
   ```

2. **Create virtual environment**

   ```bash
   python -m venv env
   source env/bin/activate  # On Windows: env\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**

   ```bash
   cp env.example .env
   # Edit .env with your local settings
   ```

5. **Run migrations**

   ```bash
   python manage.py migrate
   ```

6. **Create superuser**

   ```bash
   python manage.py createsuperuser
   ```

7. **Load sample data (optional)**

   ```bash
   python manage.py load_sample_data
   ```

8. **Run development server**
   ```bash
   python manage.py runserver
   ```

## Production Deployment

### 1. AWS EC2 Deployment

1. **Launch EC2 instance** (Ubuntu 20.04+)
2. **Install dependencies**

   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv postgresql postgresql-contrib redis-server nginx
   ```

3. **Set up PostgreSQL**

   ```bash
   sudo -u postgres psql
   CREATE DATABASE hr_xen_db;
   CREATE USER hr_xen_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE hr_xen_db TO hr_xen_user;
   \q
   ```

4. **Deploy application**

   ```bash
   git clone <repository-url>
   cd hr_xen_landing_backend
   python3 -m venv env
   source env/bin/activate
   pip install -r requirements.txt
   ```

5. **Configure environment**

   ```bash
   cp env.example .env
   # Edit .env with production settings
   ```

6. **Run migrations**

   ```bash
   python manage.py migrate --settings=hr_xen_landing_backend.settings_production
   python manage.py collectstatic --settings=hr_xen_landing_backend.settings_production
   ```

7. **Set up Gunicorn**

   ```bash
   pip install gunicorn
   gunicorn --bind 0.0.0.0:8000 hr_xen_landing_backend.wsgi:application
   ```

8. **Configure Nginx**

   ```nginx
   server {
       listen 80;
       server_name yourdomain.com;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }

       location /static/ {
           alias /path/to/your/project/staticfiles/;
       }

       location /media/ {
           alias /path/to/your/project/media/;
       }
   }
   ```

### 2. Heroku Deployment

1. **Install Heroku CLI**
2. **Login to Heroku**

   ```bash
   heroku login
   ```

3. **Create Heroku app**

   ```bash
   heroku create hr-xen-backend
   ```

4. **Add PostgreSQL addon**

   ```bash
   heroku addons:create heroku-postgresql:hobby-dev
   ```

5. **Add Redis addon**

   ```bash
   heroku addons:create heroku-redis:hobby-dev
   ```

6. **Set environment variables**

   ```bash
   heroku config:set SECRET_KEY=your-secret-key
   heroku config:set DEBUG=False
   heroku config:set ALLOWED_HOSTS=hr-xen-backend.herokuapp.com
   # ... set other variables
   ```

7. **Deploy**

   ```bash
   git push heroku main
   ```

8. **Run migrations**
   ```bash
   heroku run python manage.py migrate --settings=hr_xen_landing_backend.settings_production
   heroku run python manage.py collectstatic --settings=hr_xen_landing_backend.settings_production
   ```

## Security Checklist

- [ ] Change SECRET_KEY to a secure random string
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS with your domain
- [ ] Use HTTPS in production
- [ ] Set up proper CORS origins
- [ ] Use environment variables for sensitive data
- [ ] Set up proper database permissions
- [ ] Configure email settings
- [ ] Set up logging
- [ ] Regular security updates

## Monitoring

- Set up error tracking (Sentry)
- Monitor server resources
- Set up log aggregation
- Monitor database performance
- Set up uptime monitoring

## Backup Strategy

- Regular database backups
- Media files backup to S3
- Environment variables backup
- Code repository backup
