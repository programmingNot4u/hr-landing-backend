from django.contrib import admin
from .models import SupportTicket, TicketComment, KnowledgeBaseArticle, ContactMessage


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ['ticket_id', 'title', 'status', 'priority', 'category', 'name', 'email', 'created_at']
    list_filter = ['status', 'priority', 'category', 'created_at', 'assigned_to']
    search_fields = ['ticket_id', 'title', 'name', 'email', 'description']
    ordering = ['-created_at']
    readonly_fields = ['ticket_id', 'created_at', 'updated_at']


@admin.register(TicketComment)
class TicketCommentAdmin(admin.ModelAdmin):
    list_display = ['ticket', 'author_name', 'is_internal', 'created_at']
    list_filter = ['is_internal', 'created_at', 'ticket__status']
    search_fields = ['content', 'author_name', 'ticket__ticket_id']
    ordering = ['-created_at']


@admin.register(KnowledgeBaseArticle)
class KnowledgeBaseArticleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'is_published', 'is_featured', 'view_count', 'created_at']
    list_filter = ['is_published', 'is_featured', 'category', 'created_at']
    search_fields = ['title', 'content', 'tags']
    ordering = ['-created_at']
    prepopulated_fields = {'slug': ('title',)}


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'created_at']
    list_filter = ['subject', 'is_read', 'created_at']
    search_fields = ['name', 'email', 'message']
    ordering = ['-created_at']
    readonly_fields = ['created_at']



