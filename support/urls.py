from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SupportTicketViewSet, KnowledgeBaseArticleViewSet, ContactMessageViewSet

router = DefaultRouter()
router.register(r'tickets', SupportTicketViewSet)
router.register(r'articles', KnowledgeBaseArticleViewSet)
router.register(r'messages', ContactMessageViewSet)

urlpatterns = [
    path('', include(router.urls)),
]



