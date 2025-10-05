import django_filters
from .models import BlogPost, Category, Tag


class BlogPostFilter(django_filters.FilterSet):
    """Custom filter for BlogPost to handle slug-based filtering"""
    category = django_filters.CharFilter(field_name='category__slug', lookup_expr='exact')
    tags = django_filters.CharFilter(field_name='tags__slug', lookup_expr='exact')
    author = django_filters.CharFilter(field_name='author__username', lookup_expr='exact')
    is_featured = django_filters.BooleanFilter()
    is_pinned = django_filters.BooleanFilter()
    
    class Meta:
        model = BlogPost
        fields = ['category', 'tags', 'author', 'is_featured', 'is_pinned']
