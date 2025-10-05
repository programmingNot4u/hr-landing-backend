from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.core.mail import send_mail
from django.conf import settings
from django.db.models import Q
from .models import SupportTicket, TicketComment, KnowledgeBaseArticle, ContactMessage
from .serializers import (
    SupportTicketSerializer, SupportTicketListSerializer, TicketCommentSerializer,
    KnowledgeBaseArticleSerializer, ContactMessageSerializer
)
from .permissions import SupportTicketPermission, ContactMessagePermission, KnowledgeBasePermission


class SupportTicketViewSet(viewsets.ModelViewSet):
    """ViewSet for managing support tickets"""
    queryset = SupportTicket.objects.all()
    serializer_class = SupportTicketSerializer
    permission_classes = [SupportTicketPermission]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['status', 'priority', 'category', 'assigned_to']
    search_fields = ['title', 'description', 'name', 'email', 'ticket_id']
    ordering_fields = ['created_at', 'updated_at', 'priority']
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'list':
            return SupportTicketListSerializer
        return SupportTicketSerializer

    def get_queryset(self):
        """Filter tickets based on user permissions"""
        queryset = super().get_queryset()
        if self.request.user.is_authenticated:
            # Staff can see all tickets, regular users see only their own
            if not self.request.user.is_staff:
                queryset = queryset.filter(
                    Q(created_by=self.request.user) | Q(assigned_to=self.request.user)
                )
        else:
            # Anonymous users can only see tickets by email
            email = self.request.query_params.get('email')
            if email:
                queryset = queryset.filter(email=email)
            else:
                queryset = queryset.none()
        return queryset

    @action(detail=True, methods=['post'])
    def add_comment(self, request, pk=None):
        """Add a comment to a ticket"""
        ticket = self.get_object()
        serializer = TicketCommentSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save(ticket=ticket)
            
            # Send email notification
            self.send_comment_notification(ticket, serializer.instance)
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Update ticket status"""
        ticket = self.get_object()
        new_status = request.data.get('status')
        
        if new_status in [choice[0] for choice in SupportTicket.STATUS_CHOICES]:
            ticket.status = new_status
            if new_status == 'resolved':
                from django.utils import timezone
                ticket.resolved_at = timezone.now()
            ticket.save()
            
            # Send email notification
            self.send_status_notification(ticket)
            
            return Response({'status': 'Status updated successfully'})
        return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)

    def send_comment_notification(self, ticket, comment):
        """Send email notification for new comment"""
        if settings.EMAIL_HOST_USER:
            subject = f"New comment on ticket {ticket.ticket_id}"
            message = f"""
            A new comment has been added to your support ticket {ticket.ticket_id}.
            
            Comment: {comment.content}
            
            You can view the full ticket at: {settings.FRONTEND_URL}/support/tickets/{ticket.id}
            """
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [ticket.email],
                fail_silently=True,
            )

    def send_status_notification(self, ticket):
        """Send email notification for status change"""
        if settings.EMAIL_HOST_USER:
            subject = f"Ticket {ticket.ticket_id} status updated"
            message = f"""
            Your support ticket {ticket.ticket_id} status has been updated to: {ticket.get_status_display()}
            
            You can view the full ticket at: {settings.FRONTEND_URL}/support/tickets/{ticket.id}
            """
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [ticket.email],
                fail_silently=True,
            )


class KnowledgeBaseArticleViewSet(viewsets.ModelViewSet):
    """ViewSet for managing knowledge base articles"""
    queryset = KnowledgeBaseArticle.objects.filter(is_published=True)
    serializer_class = KnowledgeBaseArticleSerializer
    permission_classes = [KnowledgeBasePermission]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'is_featured', 'author']
    search_fields = ['title', 'content', 'excerpt', 'tags']
    ordering_fields = ['created_at', 'updated_at', 'view_count', 'title']
    ordering = ['-is_featured', '-created_at']
    lookup_field = 'slug'

    @action(detail=True, methods=['post'])
    def increment_view(self, request, slug=None):
        """Increment view count for an article"""
        article = self.get_object()
        article.view_count += 1
        article.save()
        return Response({'view_count': article.view_count})

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured articles"""
        featured_articles = self.queryset.filter(is_featured=True)
        serializer = self.get_serializer(featured_articles, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def categories(self, request):
        """Get all categories"""
        categories = self.queryset.values_list('category', flat=True).distinct()
        return Response(list(categories))


class ContactMessageViewSet(viewsets.ModelViewSet):
    """ViewSet for managing contact messages"""
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    permission_classes = [ContactMessagePermission]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['subject', 'is_read']
    search_fields = ['name', 'email', 'message']
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def create(self, request, *args, **kwargs):
        """Create a new contact message and send email notification"""
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            contact_message = serializer.save()
            
            # Send email notification to admin
            self.send_contact_notification(contact_message)
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def send_contact_notification(self, contact_message):
        """Send email notification for new contact message"""
        if settings.EMAIL_HOST_USER:
            subject = f"New contact message: {contact_message.subject}"
            message = f"""
            New contact message received:
            
            Name: {contact_message.name}
            Email: {contact_message.email}
            Company: {contact_message.company}
            Phone: {contact_message.phone}
            Subject: {contact_message.get_subject_display()}
            
            Message:
            {contact_message.message}
            """
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [settings.EMAIL_HOST_USER],
                fail_silently=True,
            )



