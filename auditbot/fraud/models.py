from django.db import models

# Create your models here.
from documents.models import Document

class FraudReport(models.Model):
    document = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='fraud_report')
    
    # Analysis Results
    risk_score = models.IntegerField(default=0)  # 0 to 100 (100 = High Fraud Risk)
    findings = models.TextField(default="No anomalies found.")  # Description of what went wrong
    
    # Metadata
    analyzed_at = models.DateTimeField(auto_now_add=True)
    is_suspicious = models.BooleanField(default=False)

    def __str__(self):
        return f"Report for {self.document.title} (Risk: {self.risk_score})"
