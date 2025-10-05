from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PricingPlanViewSet, AddOnViewSet, FAQViewSet

router = DefaultRouter()
router.register(r'plans', PricingPlanViewSet)
router.register(r'addons', AddOnViewSet)
router.register(r'faqs', FAQViewSet)

urlpatterns = [
    path('', include(router.urls)),
]


