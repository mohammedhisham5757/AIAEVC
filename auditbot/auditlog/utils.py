from .models import AuditLog
import json

def log_action(user, action, details, request=None):
    """
    Helper function to create audit logs from anywhere in the project.
    
    Usage:
        from auditlog.utils import log_action
        log_action(request.user, 'UPLOAD', {'filename': 'invoice.pdf'}, request)
    
    Args:
        user: User object (can be None for system actions)
        action: One of the ACTION_CHOICES ('LOGIN', 'UPLOAD', etc.)
        details: Dict or string with action details
        request: Django request object (optional, for IP address)
    """
    # Get IP address from request
    ip = None
    if request:
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')
    
    # Convert details to string if it's a dict
    if isinstance(details, dict):
        details = json.dumps(details)
    
    # Create the audit log
    AuditLog.objects.create(
        user=user,
        action=action,
        details=str(details),
        ip_address=ip
    )