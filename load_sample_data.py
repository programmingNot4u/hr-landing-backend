#!/usr/bin/env python
"""
Script to load sample data for development and testing
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_xen_landing_backend.settings')
django.setup()

from django.contrib.auth.models import User
from pricing.models import PricingPlan, PlanFeature, AddOn, FAQ
from support.models import KnowledgeBaseArticle
from blog.models import Category, Tag, BlogPost
from django.utils import timezone


def create_sample_data():
    """Create sample data for all apps"""
    
    # Create superuser if not exists
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            email='admin@hr-xen.com',
            password='admin123',
            first_name='Admin',
            last_name='User'
        )
        print("Created admin user (username: admin, password: admin123)")
    
    # Create pricing data
    create_pricing_data()
    
    # Create support data
    create_support_data()
    
    # Create blog data
    create_blog_data()
    
    print("Sample data created successfully!")


def create_pricing_data():
    """Create sample pricing plans"""
    
    # Sapphire Series
    sapphire = PricingPlan.objects.create(
        name="Sapphire Series",
        description="Perfect for small teams getting started",
        monthly_price=2000,
        annual_price=21600,
        user_range="1-50",
        is_popular=False,
        is_active=True,
        cta_text="Start Free Trial"
    )
    
    sapphire_features = [
        "Up to 50 employees",
        "Basic payroll processing",
        "Employee self-service portal",
        "Time & attendance tracking",
        "Basic reporting",
        "Email support",
        "Mobile app access",
    ]
    
    for i, feature in enumerate(sapphire_features):
        PlanFeature.objects.create(
            plan=sapphire,
            title=feature,
            is_included=True,
            order=i
        )
    
    # Ruby Series (Popular)
    ruby = PricingPlan.objects.create(
        name="Ruby Series",
        description="Ideal for growing companies",
        monthly_price=2500,
        annual_price=27000,
        user_range="51-100",
        is_popular=True,
        is_active=True,
        cta_text="Start Free Trial"
    )
    
    ruby_features = [
        "Up to 100 employees",
        "Advanced payroll & tax compliance",
        "Performance management",
        "Leave management",
        "Advanced reporting & analytics",
        "Priority support",
        "API access",
        "Custom workflows",
        "Integration marketplace",
    ]
    
    for i, feature in enumerate(ruby_features):
        PlanFeature.objects.create(
            plan=ruby,
            title=feature,
            is_included=True,
            order=i
        )
    
    # Emerald Series
    emerald = PricingPlan.objects.create(
        name="Emerald Series",
        description="For medium-sized organizations",
        monthly_price=3500,
        annual_price=37800,
        user_range="101-300",
        is_popular=False,
        is_active=True,
        cta_text="Contact Sales"
    )
    
    emerald_features = [
        "Up to 300 employees",
        "Full payroll suite",
        "Advanced analytics & BI",
        "Custom integrations",
        "Dedicated account manager",
        "24/7 phone support",
        "Custom training",
        "Advanced security features",
        "Multi-location support",
        "Custom reporting",
    ]
    
    for i, feature in enumerate(emerald_features):
        PlanFeature.objects.create(
            plan=emerald,
            title=feature,
            is_included=True,
            order=i
        )
    
    # Add-ons
    addons = [
        ("Advanced Analytics", "Deep insights and custom dashboards", "On Discussion", "month", True),
        ("Custom Integrations", "Connect with your existing tools", "On Discussion", "month", True),
        ("Priority Support", "Onsite Support", 2000, "👤", False),
        ("Additional Storage", "Extra document storage space", 1200, "month", False),
    ]
    
    for name, description, price, unit, is_discussion in addons:
        AddOn.objects.create(
            name=name,
            description=description,
            price=price if not is_discussion else 0,
            price_unit=unit,
            is_discussion=is_discussion,
            is_active=True
        )
    
    # FAQs
    faqs = [
        ("Can I change plans at any time?", "Yes, you can upgrade or downgrade your plan at any time. Changes take effect immediately, and we'll prorate any billing differences."),
        ("What happens after my free trial?", "After your 14-day free trial, you can choose to continue with a paid plan or your account will be paused. No charges until you decide to upgrade."),
        ("Do you offer discounts for annual billing?", "Yes! Annual billing saves you 10% compared to monthly billing. This discount is automatically applied when you choose annual billing."),
        ("Is there a setup fee?", "No setup fees, no hidden costs. You only pay for your chosen plan. We also provide free data migration and onboarding support."),
    ]
    
    for i, (question, answer) in enumerate(faqs):
        FAQ.objects.create(
            question=question,
            answer=answer,
            order=i,
            is_active=True
        )


def create_support_data():
    """Create sample support data"""
    
    # Knowledge Base Articles
    articles = [
        ("Getting Started with HR-Xen", "Learn how to set up your HR-Xen account and get started with basic features.", "Getting Started", "This comprehensive guide will walk you through setting up your HR-Xen account, configuring your organization settings, and importing your employee data. We'll cover everything from initial setup to advanced configuration options."),
        ("Payroll Processing Guide", "Complete guide to processing payroll in HR-Xen.", "Payroll", "This detailed guide covers all aspects of payroll processing, from setting up pay periods to generating reports. Learn about tax calculations, direct deposits, and compliance requirements."),
        ("Employee Management Best Practices", "Tips and best practices for managing your employees effectively.", "Employee Management", "Discover proven strategies for employee management, from onboarding to performance tracking. This guide includes templates, workflows, and automation tips to streamline your HR processes."),
        ("Troubleshooting Common Issues", "Solutions to frequently encountered problems.", "Technical Support", "Find quick solutions to common technical issues, error messages, and system problems. This troubleshooting guide is regularly updated with the latest solutions."),
    ]
    
    admin_user = User.objects.get(username='admin')
    
    for title, excerpt, category, content in articles:
        KnowledgeBaseArticle.objects.create(
            title=title,
            slug=title.lower().replace(' ', '-').replace(':', ''),
            excerpt=excerpt,
            content=content,
            category=category,
            is_published=True,
            is_featured=title.startswith("Getting Started"),
            author=admin_user
        )


def create_blog_data():
    """Create sample blog data"""
    
    # Categories
    categories = [
        ("HR Technology", "Latest trends and innovations in HR technology", "#3B82F6"),
        ("Best Practices", "Proven strategies and best practices for HR professionals", "#10B981"),
        ("Company News", "Updates and announcements from HR-Xen", "#F59E0B"),
        ("Industry Insights", "Analysis and insights into the HR industry", "#8B5CF6"),
    ]
    
    created_categories = {}
    for name, description, color in categories:
        cat = Category.objects.create(
            name=name,
            description=description,
            color=color,
            is_active=True
        )
        created_categories[name] = cat
    
    # Tags
    tags = [
        "Payroll", "Employee Management", "HR Software", "Automation",
        "Compliance", "Analytics", "Productivity", "Remote Work",
        "Recruitment", "Performance Management", "Benefits", "Training"
    ]
    
    created_tags = {}
    for tag_name in tags:
        tag = Tag.objects.create(
            name=tag_name,
            is_active=True
        )
        created_tags[tag_name] = tag
    
    # Blog Posts
    admin_user = User.objects.get(username='admin')
    
    posts = [
        {
            "title": "The Future of HR: How AI is Transforming Human Resources",
            "excerpt": "Discover how artificial intelligence is revolutionizing HR processes and what it means for the future of human resources.",
            "content": "Artificial intelligence is rapidly transforming the human resources landscape, offering unprecedented opportunities to streamline processes, enhance decision-making, and improve employee experiences. In this comprehensive guide, we explore the key AI technologies reshaping HR and their practical applications...",
            "category": "HR Technology",
            "tags": ["HR Software", "Automation", "Analytics"],
            "is_featured": True
        },
        {
            "title": "5 Essential HR Metrics Every Manager Should Track",
            "excerpt": "Learn about the most important HR metrics that can help you make data-driven decisions and improve your organization's performance.",
            "content": "Effective HR management requires more than intuition—it demands data-driven insights. By tracking the right metrics, HR professionals can identify trends, predict challenges, and make informed decisions that drive organizational success...",
            "category": "Best Practices",
            "tags": ["Analytics", "Performance Management", "Productivity"],
            "is_featured": False
        },
        {
            "title": "HR-Xen 2.0: Major Updates and New Features",
            "excerpt": "We're excited to announce the release of HR-Xen 2.0 with groundbreaking new features and improvements.",
            "content": "Today marks a significant milestone in our journey to revolutionize HR management. HR-Xen 2.0 introduces a suite of powerful new features designed to make HR processes more efficient, intuitive, and effective than ever before...",
            "category": "Company News",
            "tags": ["HR Software", "Productivity"],
            "is_featured": True
        },
        {
            "title": "Remote Work Best Practices: Lessons from 2024",
            "excerpt": "As remote work becomes the new norm, discover the best practices that successful companies are implementing.",
            "content": "The remote work revolution has fundamentally changed how we think about work, collaboration, and employee management. After years of experimentation and adaptation, we've identified key best practices that separate successful remote organizations from those that struggle...",
            "category": "Industry Insights",
            "tags": ["Remote Work", "Employee Management"],
            "is_featured": False
        }
    ]
    
    for post_data in posts:
        post = BlogPost.objects.create(
            title=post_data["title"],
            slug=post_data["title"].lower().replace(' ', '-').replace(':', '').replace(',', ''),
            excerpt=post_data["excerpt"],
            content=post_data["content"],
            category=created_categories[post_data["category"]],
            author=admin_user,
            status="published",
            is_featured=post_data["is_featured"],
            published_at=timezone.now()
        )
        
        # Add tags
        for tag_name in post_data["tags"]:
            if tag_name in created_tags:
                post.tags.add(created_tags[tag_name])


if __name__ == "__main__":
    create_sample_data()
