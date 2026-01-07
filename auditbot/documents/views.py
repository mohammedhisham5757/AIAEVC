from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Document
from .forms import DocumentUploadForm
# Import the extraction and fraud detection components
from .services.extractor import extract_text_from_file
from fraud.models import FraudReport
from fraud.services.analyzer import analyze_document_text
# ✅ ADD THIS IMPORT - Audit Logging
from auditlog.utils import log_action

@login_required
def upload_document(request):
    """
    Document upload view with extraction, fraud analysis, and audit logging
    """
    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            # 1. Save the file first
            doc = form.save(commit=False)
            doc.uploaded_by = request.user
            doc.save()
            
            # Run extraction and fraud analysis
            try:
                # 2. Trigger the extraction logic
                extracted_data = extract_text_from_file(doc.file.path)
                
                # 3. Save the extracted text back to the database
                doc.extracted_text = extracted_data
                doc.save()
                
                # ✅ ADD AUDIT LOGGING HERE (after document is saved)
                log_action(
                    user=request.user,
                    action='UPLOAD',
                    details={
                        'document_id': doc.id,
                        'filename': doc.file.name,
                        'title': doc.title,
                        'file_size': doc.file.size
                    },
                    request=request
                )
                
                # 4. RUN FRAUD ANALYSIS
                score, findings_list = analyze_document_text(extracted_data)
                
                # 5. Save the Fraud Report
                fraud_report = FraudReport.objects.create(
                    document=doc,
                    risk_score=score,
                    findings="\n".join(findings_list),
                    is_suspicious=(score > 50)
                )
                
                # ✅ ADD FRAUD ANALYSIS LOGGING (after fraud report is created)
                log_action(
                    user=request.user,
                    action='FRAUD_CHECK',
                    details={
                        'document_id': doc.id,
                        'document_title': doc.title,
                        'risk_score': score,
                        'is_suspicious': fraud_report.is_suspicious,
                        'triggered_by': 'auto_upload'
                    },
                    request=request
                )
                
                messages.success(request, 'Document uploaded and analyzed successfully!')
                
            except Exception as e:
                print(f"Error processing: {e}")
                messages.error(request, f'Document uploaded but processing failed: {str(e)}')
            
            return redirect('upload_document')
    else:
        form = DocumentUploadForm()
    
    # Fetch user's documents
    documents = Document.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    
    return render(request, 'documents/upload.html', {
        'form': form,
        'documents': documents
    })

@login_required
def document_list(request):
    """
    View all documents
    """
    documents = Document.objects.filter(uploaded_by=request.user).order_by('-uploaded_at')
    return render(request, 'documents/list.html', {'documents': documents})