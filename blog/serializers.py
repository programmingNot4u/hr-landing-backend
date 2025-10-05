from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Category, Tag, BlogPost, BlogComment, NewsletterSubscription, BlogPostView


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='get_full_name', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'full_name', 'email']


class CategorySerializer(serializers.ModelSerializer):
    post_count = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'color', 'is_active', 'post_count', 'created_at']

    def get_post_count(self, obj):
        return obj.posts.filter(status='published').count()


class TagSerializer(serializers.ModelSerializer):
    post_count = serializers.SerializerMethodField()

    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'description', 'is_active', 'post_count', 'created_at']

    def get_post_count(self, obj):
        return obj.posts.filter(status='published').count()


class BlogCommentSerializer(serializers.ModelSerializer):
    replies = serializers.SerializerMethodField()

    class Meta:
        model = BlogComment
        fields = [
            'id', 'post', 'parent', 'name', 'email', 'website', 'content',
            'is_approved', 'created_at', 'updated_at', 'replies'
        ]
        read_only_fields = ['is_approved', 'created_at', 'updated_at']

    def get_replies(self, obj):
        if obj.replies.exists():
            return BlogCommentSerializer(obj.replies.filter(is_approved=True), many=True).data
        return []


class BlogPostListSerializer(serializers.ModelSerializer):
    """Simplified serializer for blog post lists"""
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    tag_names = serializers.StringRelatedField(source='tags', many=True, read_only=True)
    comment_count = serializers.ReadOnlyField()

    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'slug', 'excerpt', 'featured_image', 'featured_image_alt',
            'author_name', 'category_name', 'tag_names', 'status', 'is_featured',
            'is_pinned', 'view_count', 'like_count', 'comment_count', 'reading_time',
            'created_at', 'updated_at', 'published_at'
        ]


class BlogPostSerializer(serializers.ModelSerializer):
    """Full serializer for blog post details"""
    author = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments = BlogCommentSerializer(many=True, read_only=True)
    comment_count = serializers.ReadOnlyField()

    class Meta:
        model = BlogPost
        fields = [
            'id', 'title', 'slug', 'excerpt', 'content', 'featured_image',
            'featured_image_alt', 'meta_title', 'meta_description', 'author',
            'category', 'tags', 'status', 'is_featured', 'is_pinned',
            'view_count', 'like_count', 'comment_count', 'reading_time',
            'created_at', 'updated_at', 'published_at', 'comments'
        ]
        read_only_fields = [
            'slug', 'view_count', 'like_count', 'comment_count', 'reading_time',
            'created_at', 'updated_at', 'published_at'
        ]


class BlogPostCreateUpdateSerializer(serializers.ModelSerializer):
    """Serializer for creating and updating blog posts"""
    category_id = serializers.IntegerField(write_only=True, required=False)
    tag_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = BlogPost
        fields = [
            'title', 'excerpt', 'content', 'featured_image', 'featured_image_alt',
            'meta_title', 'meta_description', 'category_id', 'tag_ids', 'status',
            'is_featured', 'is_pinned'
        ]

    def create(self, validated_data):
        category_id = validated_data.pop('category_id', None)
        tag_ids = validated_data.pop('tag_ids', [])
        
        # Set author from request user
        validated_data['author'] = self.context['request'].user
        
        post = BlogPost.objects.create(**validated_data)
        
        if category_id:
            try:
                from .models import Category
                post.category = Category.objects.get(id=category_id)
                post.save()
            except Category.DoesNotExist:
                pass
        
        if tag_ids:
            from .models import Tag
            post.tags.set(Tag.objects.filter(id__in=tag_ids))
        
        return post

    def update(self, instance, validated_data):
        category_id = validated_data.pop('category_id', None)
        tag_ids = validated_data.pop('tag_ids', None)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        if category_id is not None:
            try:
                from .models import Category
                instance.category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                instance.category = None
        
        if tag_ids is not None:
            from .models import Tag
            instance.tags.set(Tag.objects.filter(id__in=tag_ids))
        
        instance.save()
        return instance


class NewsletterSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsletterSubscription
        fields = ['id', 'email', 'name', 'is_active', 'subscribed_at', 'source']
        read_only_fields = ['is_active', 'subscribed_at']


class BlogPostViewSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogPostView
        fields = ['id', 'post', 'ip_address', 'user_agent', 'referer', 'viewed_at']
        read_only_fields = ['viewed_at']



