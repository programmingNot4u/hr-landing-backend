from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CategoryViewSet, TagViewSet, BlogPostViewSet, 
    BlogCommentViewSet, NewsletterSubscriptionViewSet
)

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'tags', TagViewSet)
router.register(r'posts', BlogPostViewSet)
router.register(r'comments', BlogCommentViewSet)
router.register(r'subscriptions', NewsletterSubscriptionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]



