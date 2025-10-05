from rest_framework import serializers
from django.contrib.auth.models import User
from .models import SupportTicket, TicketComment, KnowledgeBaseArticle, ContactMessage


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']


class TicketCommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(read_only=True)
    author_email = serializers.CharField(read_only=True)

    class Meta:
        model = TicketComment
        fields = [
            'id', 'ticket', 'author', 'author_name', 'author_email',
            'content', 'is_internal', 'created_at', 'updated_at'
        ]
        read_only_fields = ['ticket', 'author']

    def create(self, validated_data):
        # Set author information from request user
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['author'] = request.user
            validated_data['author_name'] = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username
            validated_data['author_email'] = request.user.email
        return super().create(validated_data)


class SupportTicketSerializer(serializers.ModelSerializer):
    comments = TicketCommentSerializer(many=True, read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = SupportTicket
        fields = [
            'id', 'ticket_id', 'title', 'description', 'category', 'priority',
            'status', 'name', 'email', 'company', 'phone', 'assigned_to',
            'assigned_to_name', 'created_by', 'created_by_name', 'created_at',
            'updated_at', 'resolved_at', 'attachments', 'tags', 'comments'
        ]
        read_only_fields = ['ticket_id', 'created_at', 'updated_at', 'resolved_at']

    def create(self, validated_data):
        # Set created_by from request user if authenticated
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['created_by'] = request.user
        return super().create(validated_data)


class SupportTicketListSerializer(serializers.ModelSerializer):
    """Simplified serializer for ticket lists"""
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    comment_count = serializers.SerializerMethodField()

    class Meta:
        model = SupportTicket
        fields = [
            'id', 'ticket_id', 'title', 'category', 'priority', 'status',
            'name', 'email', 'assigned_to_name', 'created_at', 'updated_at',
            'comment_count'
        ]

    def get_comment_count(self, obj):
        return obj.comments.count()


class KnowledgeBaseArticleSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)

    class Meta:
        model = KnowledgeBaseArticle
        fields = [
            'id', 'title', 'slug', 'content', 'excerpt', 'category',
            'tags', 'is_published', 'is_featured', 'view_count',
            'author_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['slug', 'view_count', 'created_at', 'updated_at']


class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = [
            'id', 'name', 'email', 'company', 'phone', 'subject',
            'message', 'is_read', 'created_at'
        ]
        read_only_fields = ['is_read', 'created_at']



