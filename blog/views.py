from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Q, Count
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import Category, Tag, BlogPost, BlogComment, NewsletterSubscription, BlogPostView
from .serializers import (
    CategorySerializer, TagSerializer, BlogPostSerializer, BlogPostListSerializer,
    BlogPostCreateUpdateSerializer, BlogCommentSerializer, NewsletterSubscriptionSerializer,
    BlogPostViewSerializer
)
from .filters import BlogPostFilter


class CategoryViewSet(viewsets.ModelViewSet):
    """ViewSet for managing blog categories"""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    lookup_field = 'slug'


class TagViewSet(viewsets.ModelViewSet):
    """ViewSet for managing blog tags"""
    queryset = Tag.objects.filter(is_active=True)
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    lookup_field = 'slug'


class BlogPostViewSet(viewsets.ModelViewSet):
    """ViewSet for managing blog posts"""
    queryset = BlogPost.objects.filter(status='published')
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_class = BlogPostFilter
    search_fields = ['title', 'excerpt', 'content', 'tags__name', 'category__name']
    ordering_fields = ['created_at', 'updated_at', 'published_at', 'view_count', 'like_count']
    ordering = ['-is_pinned', '-published_at']
    lookup_field = 'slug'
    pagination_class = PageNumberPagination
    page_size = 12  # Show 12 posts per page

    def get_serializer_class(self):
        if self.action in ['list', 'featured', 'recent', 'popular']:
            return BlogPostListSerializer
        elif self.action in ['create', 'update', 'partial_update']:
            return BlogPostCreateUpdateSerializer
        return BlogPostSerializer

    def get_queryset(self):
        """Filter posts based on user permissions"""
        queryset = super().get_queryset()
        if self.request.user.is_authenticated and self.request.user.is_staff:
            # Staff can see all posts including drafts
            queryset = BlogPost.objects.all()
        else:
            # Public users can only see published posts
            queryset = queryset.filter(status='published')
        return queryset

    def retrieve(self, request, *args, **kwargs):
        """Retrieve a blog post and increment view count"""
        instance = self.get_object()
        
        # Track view
        self.track_view(instance, request)
        
        # Increment view count
        instance.increment_view()
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

    def track_view(self, post, request):
        """Track individual post view for analytics"""
        ip_address = self.get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        referer = request.META.get('HTTP_REFERER', '')
        
        # Check if view already exists for this IP today
        from django.utils import timezone
        today = timezone.now().date()
        existing_view = BlogPostView.objects.filter(
            post=post,
            ip_address=ip_address,
            viewed_at__date=today
        ).first()
        
        if not existing_view:
            # Create new view record
            BlogPostView.objects.create(
                post=post,
                ip_address=ip_address,
                user_agent=user_agent,
                referer=referer,
            )

    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured blog posts"""
        featured_posts = self.get_queryset().filter(is_featured=True)
        serializer = self.get_serializer(featured_posts, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent blog posts"""
        recent_posts = self.get_queryset().order_by('-published_at')[:10]
        serializer = self.get_serializer(recent_posts, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def popular(self, request):
        """Get popular blog posts"""
        popular_posts = self.get_queryset().order_by('-view_count')[:10]
        serializer = self.get_serializer(popular_posts, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def like(self, request, slug=None):
        """Like/unlike a blog post"""
        post = self.get_object()
        # In a real implementation, you might want to track likes per user
        post.like_count += 1
        post.save(update_fields=['like_count'])
        return Response({'like_count': post.like_count})

    @action(detail=False, methods=['get'])
    def archive(self, request):
        """Get posts grouped by month for archive"""
        posts = self.get_queryset().filter(published_at__isnull=False)
        archive_data = {}
        
        for post in posts:
            month_key = post.published_at.strftime('%Y-%m')
            if month_key not in archive_data:
                archive_data[month_key] = {
                    'month': post.published_at.strftime('%B %Y'),
                    'count': 0,
                    'posts': []
                }
            archive_data[month_key]['count'] += 1
            archive_data[month_key]['posts'].append({
                'title': post.title,
                'slug': post.slug,
                'published_at': post.published_at
            })
        
        return Response(archive_data)

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Advanced search for blog posts"""
        query = request.query_params.get('q', '')
        category = request.query_params.get('category')
        tag = request.query_params.get('tag')
        
        queryset = self.get_queryset()
        
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) |
                Q(excerpt__icontains=query) |
                Q(content__icontains=query) |
                Q(tags__name__icontains=query) |
                Q(category__name__icontains=query)
            ).distinct()
        
        if category:
            queryset = queryset.filter(category__slug=category)
        
        if tag:
            queryset = queryset.filter(tags__slug=tag)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class BlogCommentViewSet(viewsets.ModelViewSet):
    """ViewSet for managing blog comments"""
    queryset = BlogComment.objects.filter(is_approved=True)
    serializer_class = BlogCommentSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['post', 'is_approved']
    ordering_fields = ['created_at']
    ordering = ['created_at']

    def get_queryset(self):
        """Filter comments based on post"""
        queryset = super().get_queryset()
        post_slug = self.request.query_params.get('post')
        if post_slug:
            queryset = queryset.filter(post__slug=post_slug)
        return queryset

    def create(self, request, *args, **kwargs):
        """Create a new comment and send notification"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            comment = serializer.save()
            
            # Send email notification to post author
            self.send_comment_notification(comment)
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def send_comment_notification(self, comment):
        """Send email notification for new comment"""
        if settings.EMAIL_HOST_USER and comment.post.author.email:
            subject = f"New comment on your blog post: {comment.post.title}"
            message = f"""
            A new comment has been posted on your blog post "{comment.post.title}".
            
            Comment by: {comment.name} ({comment.email})
            Comment: {comment.content}
            
            You can view the full post at: {settings.FRONTEND_URL}/blog/{comment.post.slug}
            """
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [comment.post.author.email],
                fail_silently=True,
            )


class NewsletterSubscriptionViewSet(viewsets.ModelViewSet):
    """ViewSet for managing newsletter subscriptions"""
    queryset = NewsletterSubscription.objects.filter(is_active=True)
    serializer_class = NewsletterSubscriptionSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def create(self, request, *args, **kwargs):
        """Create a new newsletter subscription"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            subscription = serializer.save()
            
            # Send welcome email
            self.send_welcome_email(subscription)
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def send_welcome_email(self, subscription):
        """Send welcome email to new subscriber"""
        if settings.EMAIL_HOST_USER:
            subject = "Welcome to HR-Xen Newsletter!"
            message = f"""
            Hi {subscription.name or 'there'},
            
            Thank you for subscribing to our newsletter! You'll receive updates about:
            - New blog posts and articles
            - Product updates and features
            - HR industry insights
            - Company news and announcements
            
            Best regards,
            The HR-Xen Team
            """
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [subscription.email],
                fail_silently=True,
            )

    @action(detail=False, methods=['post'])
    def unsubscribe(self, request):
        """Unsubscribe from newsletter"""
        email = request.data.get('email')
        if email:
            try:
                subscription = NewsletterSubscription.objects.get(email=email)
                subscription.is_active = False
                subscription.unsubscribed_at = timezone.now()
                subscription.save()
                return Response({'message': 'Successfully unsubscribed'})
            except NewsletterSubscription.DoesNotExist:
                return Response({'error': 'Email not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response({'error': 'Email is required'}, status=status.HTTP_400_BAD_REQUEST)
