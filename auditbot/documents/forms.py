from django import forms
from .models import Document

class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ['title', 'file']
        
        # SENIOR DEV TIP: This helps the user by only showing relevant files in the upload window
        widgets = {
            'file': forms.ClearableFileInput(attrs={
                'accept': '.pdf, .xlsx, .xls, .csv, .png, .jpg, .jpeg'
            })
        }