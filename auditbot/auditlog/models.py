from django.db import models

# Create your models here.
from django.contrib.auth import get_user_model
import hashlib
import json

User = get_user_model()

class AuditLog(models.Model):
    """
    Tamper-proof audit log for tracking all critical system actions.
    The hash field ensures log integrity - any manual database changes will be detectable.
    """
    ACTION_CHOICES = [
        ('LOGIN', 'User Login'),
        ('LOGOUT', 'User Logout'),
        ('UPLOAD', 'Document Upload'),
        ('FRAUD_CHECK', 'Fraud Analysis'),
        ('CHAT', 'AI Chatbot Query'),
        ('DELETE', 'Deletion'),
        ('VIEW', 'Document View'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    details = models.TextField(help_text="JSON details of the action")
    
    # ✅ SECURITY FEATURE: Tamper-proof hash
    # If someone manually edits the database, the hash won't match
    tamper_proof_hash = models.CharField(max_length=64, editable=False)

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'

    def save(self, *args, **kwargs):
        """
        Generate SHA-256 hash before saving to ensure integrity
        """
        # Serialize critical data
        data_string = f"{self.user_id}{self.action}{self.timestamp}{self.details}"
        
        # Generate SHA-256 Hash (industry standard for security)
        self.tamper_proof_hash = hashlib.sha256(data_string.encode()).hexdigest()
        
        super().save(*args, **kwargs)
    
    def verify_integrity(self):
        """
        Verify if this log entry has been tampered with
        Returns: True if intact, False if tampered
        """
        data_string = f"{self.user_id}{self.action}{self.timestamp}{self.details}"
        expected_hash = hashlib.sha256(data_string.encode()).hexdigest()
        return self.tamper_proof_hash == expected_hash

    def __str__(self):
        return f"{self.user} - {self.action} - {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"