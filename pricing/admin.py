from django.contrib import admin
from .models import PricingPlan, PlanFeature, AddOn, FAQ


@admin.register(PricingPlan)
class PricingPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'monthly_price', 'annual_price', 'user_range', 'is_popular', 'is_active']
    list_filter = ['is_popular', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['monthly_price']


@admin.register(PlanFeature)
class PlanFeatureAdmin(admin.ModelAdmin):
    list_display = ['title', 'plan', 'is_included', 'order']
    list_filter = ['is_included', 'plan']
    search_fields = ['title', 'description']
    ordering = ['plan', 'order']


@admin.register(AddOn)
class AddOnAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'price_unit', 'is_discussion', 'is_active']
    list_filter = ['is_discussion', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['name']


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ['question', 'order', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['question', 'answer']
    ordering = ['order', 'question']


