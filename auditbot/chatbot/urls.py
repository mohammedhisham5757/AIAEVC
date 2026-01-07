from django.urls import path
from . import views

app_name = 'chatbot'

urlpatterns = [
    # This path matches the fetch() call: /chatbot/ask/<document_id>/
    path('ask/<int:document_id>/', views.chat_with_document, name='chat_with_document'),
]