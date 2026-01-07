from django.shortcuts import render

# Create your views here.
# ============================================================================
# EXAMPLE: How to add audit logging to fraud analysis
# ============================================================================
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from documents.models import Document
from fraud.models import FraudReport
from auditlog.utils import log_action  # ✅ ADD THIS IMPORT

@login_required
def analyze_document_fraud(request, document_id):
    """
    Perform fraud analysis on a document with audit logging
    """
    document = get_object_or_404(Document, id=document_id, uploaded_by=request.user)
    
    # Your existing fraud detection logic here
    # This is just an example - adapt to your actual fraud detection code
    
    # Example: Calculate risk score
    risk_score = calculate_risk_score(document)  # Your function
    is_suspicious = risk_score >= 70
    findings = generate_fraud_findings(document)  # Your function
    
    # Create or update fraud report
    fraud_report, created = FraudReport.objects.update_or_create(
        document=document,
        defaults={
            'risk_score': risk_score,
            'is_suspicious': is_suspicious,
            'findings': findings
        }
    )
    
    # ✅ ADD AUDIT LOGGING HERE (after fraud report is created/updated)
    log_action(
        user=request.user,
        action='FRAUD_CHECK',
        details={
            'document_id': document_id,
            'document_title': document.title,
            'risk_score': risk_score,
            'is_suspicious': is_suspicious,
            'action': 'created' if created else 'updated'
        },
        request=request
    )
    
    return redirect('document_detail', document_id=document_id)


# ============================================================================
# ALTERNATIVE: If fraud analysis happens automatically on upload
# ============================================================================
# Add this to your upload view after document.save():

def upload_with_auto_fraud_check(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.uploaded_by = request.user
            document.save()
            
            # Log upload
            log_action(request.user, 'UPLOAD', {'document_id': document.id}, request)
            
            # Perform fraud analysis
            risk_score = run_fraud_analysis(document)
            fraud_report = FraudReport.objects.create(
                document=document,
                risk_score=risk_score,
                is_suspicious=(risk_score >= 70)
            )
            
            # ✅ Log fraud check
            log_action(
                user=request.user,
                action='FRAUD_CHECK',
                details={
                    'document_id': document.id,
                    'risk_score': risk_score,
                    'triggered_by': 'auto_upload'
                },
                request=request
            )
            
            return redirect('document_list')