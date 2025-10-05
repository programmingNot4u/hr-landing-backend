from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import PricingPlan, PlanFeature, AddOn, FAQ
from .serializers import PricingPlanSerializer, AddOnSerializer, FAQSerializer


class PricingPlanViewSet(viewsets.ModelViewSet):
    """ViewSet for managing pricing plans"""
    queryset = PricingPlan.objects.filter(is_active=True)
    serializer_class = PricingPlanSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_popular', 'user_range']
    search_fields = ['name', 'description']
    ordering_fields = ['monthly_price', 'annual_price', 'created_at']
    ordering = ['monthly_price']

    @action(detail=False, methods=['get'])
    def popular(self, request):
        """Get popular pricing plans"""
        popular_plans = self.queryset.filter(is_popular=True)
        serializer = self.get_serializer(popular_plans, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get pricing summary for frontend"""
        plans = self.queryset.all()
        addons = AddOn.objects.filter(is_active=True)
        faqs = FAQ.objects.filter(is_active=True)
        
        return Response({
            'plans': PricingPlanSerializer(plans, many=True).data,
            'addons': AddOnSerializer(addons, many=True).data,
            'faqs': FAQSerializer(faqs, many=True).data,
        })


class AddOnViewSet(viewsets.ModelViewSet):
    """ViewSet for managing add-ons"""
    queryset = AddOn.objects.filter(is_active=True)
    serializer_class = AddOnSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['is_discussion']
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'price', 'created_at']
    ordering = ['name']


class FAQViewSet(viewsets.ModelViewSet):
    """ViewSet for managing FAQs"""
    queryset = FAQ.objects.filter(is_active=True)
    serializer_class = FAQSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['question', 'answer']
    ordering_fields = ['order', 'question', 'created_at']
    ordering = ['order', 'question']


