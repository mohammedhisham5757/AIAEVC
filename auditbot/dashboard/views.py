from django.shortcuts import render

# Create your views here.

from django.contrib.auth.decorators import login_required
from documents.models import Document
from fraud.models import FraudReport

@login_required
def dashboard_home(request):
    """
    Dashboard homepage showing user's document summary and quick actions
    """
    # Get user's statistics
    user_documents = Document.objects.filter(uploaded_by=request.user)
    total_documents = user_documents.count()
    
    # Count suspicious documents
    suspicious_count = FraudReport.objects.filter(
        document__uploaded_by=request.user,
        is_suspicious=True
    ).count()
    
    # Get recent documents (last 5)
    recent_documents = user_documents.order_by('-uploaded_at')[:5]
    
    context = {
        'total_documents': total_documents,
        'suspicious_documents': suspicious_count,
        'recent_documents': recent_documents,
    }
    
    return render(request, 'dashboard/index.html', context)