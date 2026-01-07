from django.db import models

# Create your models here.
from django.conf import settings
from documents.models import Document

class ChatMessage(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chat_messages')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    message = models.TextField()      # What the user asked
    response = models.TextField()     # What Gemini answered
    
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Chat on {self.document.title} by {self.user.username}"