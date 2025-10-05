from rest_framework import serializers
from .models import PricingPlan, PlanFeature, AddOn, FAQ


class PlanFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlanFeature
        fields = ['id', 'title', 'description', 'is_included', 'order']


class PricingPlanSerializer(serializers.ModelSerializer):
    features = PlanFeatureSerializer(many=True, read_only=True)
    monthly_discount = serializers.ReadOnlyField()
    annual_savings = serializers.ReadOnlyField()

    class Meta:
        model = PricingPlan
        fields = [
            'id', 'name', 'description', 'monthly_price', 'annual_price',
            'user_range', 'is_popular', 'is_active', 'cta_text',
            'monthly_discount', 'annual_savings', 'features',
            'created_at', 'updated_at'
        ]


class AddOnSerializer(serializers.ModelSerializer):
    class Meta:
        model = AddOn
        fields = [
            'id', 'name', 'description', 'price', 'price_unit',
            'is_discussion', 'is_active', 'created_at', 'updated_at'
        ]


class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = [
            'id', 'question', 'answer', 'order', 'is_active',
            'created_at', 'updated_at'
        ]


