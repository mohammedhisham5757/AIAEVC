from django.db import models
from django.conf import settings

class Document(models.Model):
    # Link the document to the User who uploaded it
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    # The actual file
    file = models.FileField(upload_to='uploads/%Y/%m/%d/')
    
    # Metadata
    uploaded_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255, blank=True)
    
    # We will use this later to store the text extracted from the PDF
    extracted_text = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Document {self.id} by {self.uploaded_by.username}"