from django.contrib import admin

# Register your models here.
from .models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """
    Admin interface for viewing audit logs
    """
    list_display = ('user', 'action', 'timestamp', 'ip_address', 'integrity_status')
    list_filter = ('action', 'timestamp')
    search_fields = ('user__username', 'details', 'ip_address')
    readonly_fields = ('user', 'action', 'timestamp', 'ip_address', 'details', 'tamper_proof_hash', 'integrity_check')
    
    def has_add_permission(self, request):
        """Prevent manual creation of logs through admin"""
        return False
    
    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of logs (for compliance)"""
        return False
    
    def integrity_status(self, obj):
        """Show if log has been tampered with"""
        if obj.verify_integrity():
            return "✅ Intact"
        else:
            return "❌ TAMPERED!"
    integrity_status.short_description = 'Integrity'
    
    def integrity_check(self, obj):
        """Detailed integrity information"""
        if obj.verify_integrity():
            return "✅ This log entry is verified and has not been tampered with."
        else:
            return "❌ WARNING: This log entry has been tampered with! Hash mismatch detected."
    integrity_check.short_description = 'Integrity Verification'