from rest_framework import permissions


class SupportTicketPermission(permissions.BasePermission):
    """
    Custom permission for support tickets:
    - Allow anonymous users to create tickets
    - Allow authenticated users to read their own tickets
    - Allow staff to read all tickets
    - Only allow staff to update/delete tickets
    """
    
    def has_permission(self, request, view):
        # Allow anonymous users to create tickets
        if request.method == 'POST':
            return True
        
        # Allow read operations for everyone
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # For other operations, require authentication
        return request.user and request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        # Allow read access to ticket creators and assigned staff
        if request.method in permissions.SAFE_METHODS:
            if request.user.is_authenticated:
                if request.user.is_staff:
                    return True
                # Users can see their own tickets or tickets assigned to them
                return (obj.created_by == request.user or 
                       obj.assigned_to == request.user)
            else:
                # Anonymous users can only see tickets by email
                email = request.query_params.get('email')
                return email and obj.email == email
        
        # For write operations, only staff can modify
        return request.user and request.user.is_staff


class ContactMessagePermission(permissions.BasePermission):
    """
    Custom permission for contact messages:
    - Allow anonymous users to create messages
    - Only allow staff to read/update/delete messages
    """
    
    def has_permission(self, request, view):
        # Allow anonymous users to create contact messages
        if request.method == 'POST':
            return True
        
        # For other operations, require staff authentication
        return request.user and request.user.is_authenticated and request.user.is_staff
    
    def has_object_permission(self, request, view, obj):
        # Only staff can access contact messages
        return request.user and request.user.is_authenticated and request.user.is_staff


class KnowledgeBasePermission(permissions.BasePermission):
    """
    Custom permission for knowledge base articles:
    - Allow everyone to read published articles
    - Only allow staff to create/update/delete articles
    """
    
    def has_permission(self, request, view):
        # Allow read access to everyone
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # For write operations, require staff authentication
        return request.user and request.user.is_authenticated and request.user.is_staff
    
    def has_object_permission(self, request, view, obj):
        # Allow read access to published articles
        if request.method in permissions.SAFE_METHODS:
            return obj.is_published or (request.user and request.user.is_staff)
        
        # Only staff can modify articles
        return request.user and request.user.is_authenticated and request.user.is_staff
