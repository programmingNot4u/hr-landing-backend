#!/usr/bin/env python
"""
Setup script for HR-Xen Landing Backend
Run this script to set up the Django project with sample data
"""
import os
import sys
import django
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_xen_landing_backend.settings')
django.setup()

from django.core.management import execute_from_command_line
from django.contrib.auth.models import User
from load_sample_data import create_sample_data


def setup_project():
    """Set up the Django project with migrations and sample data"""
    
    print("Setting up HR-Xen Landing Backend...")
    
    # Run migrations
    print("\nRunning database migrations...")
    execute_from_command_line(['manage.py', 'migrate'])
    
    # Create superuser if it doesn't exist
    print("\nCreating superuser...")
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            email='admin@hr-xen.com',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )
        print("Admin user created (username: admin, password: admin123)")
    else:
        print("Admin user already exists")
    
    # Load sample data
    print("\nLoading sample data...")
    try:
        create_sample_data()
    except Exception as e:
        print(f"Note: Some sample data may already exist. Error: {e}")
        print("Continuing with setup...")
    
    print("\nSetup completed successfully!")
    print("\nYour HR-Xen Landing Backend is ready!")
    print("\nNext steps:")
    print("1. Start the development server: python manage.py runserver")
    print("2. Access the admin panel: http://localhost:8000/admin/")
    print("3. View the API: http://localhost:8000/api/v1/")
    print("4. Update your frontend to use the dynamic pages")
    
    print("\nAPI Endpoints:")
    print("- Pricing: http://localhost:8000/api/v1/pricing/")
    print("- Support: http://localhost:8000/api/v1/support/")
    print("- Blog: http://localhost:8000/api/v1/blog/")


if __name__ == "__main__":
    setup_project()
