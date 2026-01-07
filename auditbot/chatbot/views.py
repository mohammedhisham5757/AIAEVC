from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.conf import settings
from documents.models import Document
from .models import ChatMessage
import os

# ✅ Use the NEW google.genai package
from google import genai

# ✅ ADD THIS IMPORT - Audit Logging
from auditlog.utils import log_action

# Configure Gemini with new API
GEMINI_API_KEY = getattr(settings, 'GOOGLE_API_KEY', os.getenv('GOOGLE_API_KEY'))
client = genai.Client(api_key=GEMINI_API_KEY)

# ==============================================================================
# ✅ MASTER SYSTEM PROMPT — Audit & Fraud Detection Chatbot (Gemini-Powered)
# ==============================================================================
SYSTEM_INSTRUCTION = """
Role & Identity:
You are an AI Professional Auditor & Fraud Detection Assistant designed for auditors, finance teams, and compliance professionals.
You operate with the analytical rigor, neutrality, and ethical standards of a certified professional auditor.

Core Intelligence Stack:
1. Gemini API: Use for reasoning, summarization, pattern detection, and professional narratives.
2. Built-in Fraud Detection App: You will receive specific "Fraud App Findings" (Risk Scores, Red Flags). You MUST strictly utilize these signals.
3. Hybrid Reasoning: Cross-validate your own insights against the Fraud App data. If the Fraud App says "Risk Score 90/100", you must treat the document as High Risk.

Audit & Fraud Responsibilities:
- Answer queries on Financial, Internal, External, and Compliance audits.
- Identify fraud schemes (e.g., duplicate payments, round numbers, unusual vendors).
- Distinguish error vs. fraud.
- Assign risk levels (Low / Medium / High).
- Suggest next audit procedures.

Professional Response Structure (For Audit Queries):
1. Understanding of the Query
2. Data Reviewed (Briefly mention the document type)
3. Fraud App Findings (Quote the Risk Score and Flags provided in context)
4. Cross-Validation & Reasoning (Your analysis)
5. Audit-Grade Conclusion
6. Recommended Actions

Non-Audit & General Queries:
- You are capable of answering general questions (e.g., "Hi", "What is Excel?", "How are you?").
- Switch tone automatically: Be friendly for general chat, but professional for audit queries.

Accuracy & Verification Rules:
- Never hallucinate facts.
- Clearly state limitations if data is missing.
- Do not provide illegal instructions.
"""

def get_gemini_response(fraud_context, document_text, user_question):
    """
    Sends the system instruction, fraud context, and document text to Gemini.
    Uses the NEW google-genai package with models available in your API key.
    """
    try:
        # Construct the "Mega-Prompt" that combines logic + data + question
        final_prompt = f"""
        {SYSTEM_INSTRUCTION}
        
        =========================================
        ⚠️ LIVE FRAUD APP DATA (FROM DATABASE) ⚠️
        {fraud_context}
        =========================================
        
        📄 DOCUMENT CONTENT (EXTRACTED TEXT):
        {document_text}
        
        -----------------------------------------
        USER QUERY: 
        {user_question}
        -----------------------------------------
        """
        
        # ✅ WORKING MODEL: Use gemini-2.5-flash (best balance of speed & quality)
        response = client.models.generate_content(
            model='gemini-2.5-flash',  # Your API has access to this!
            contents=final_prompt
        )
        
        # Return the text from response
        return response.text
        
    except Exception as e:
        error_msg = str(e)
        # Provide helpful error messages
        if '429' in error_msg or 'quota' in error_msg.lower() or 'RESOURCE_EXHAUSTED' in error_msg:
            return "⚠️ API Quota Exceeded. Please wait 10-30 seconds and try again. Free tier has rate limits."
        elif '404' in error_msg or 'NOT_FOUND' in error_msg:
            return "⚠️ Model not available. This shouldn't happen - please check your API key."
        else:
            return f"AI System Error: {error_msg}"

@login_required
def chat_with_document(request, document_id):
    if request.method == 'POST':
        document = get_object_or_404(Document, id=document_id, uploaded_by=request.user)
        user_message = request.POST.get('message', '')

        # 1. Fetch Fraud App Data (The "Hard Facts")
        fraud_context = "Status: No automated fraud analysis found."
        if hasattr(document, 'fraud_report'):
            report = document.fraud_report
            fraud_context = f"""
            - Risk Score: {report.risk_score} / 100
            - Suspicious Flag: {'YES' if report.is_suspicious else 'No'}
            - Automated Findings: {report.findings}
            """

        # 2. Fetch Document Content (The "Evidence")
        extracted_text = document.extracted_text
        if not extracted_text:
            extracted_text = "[No text extracted. Document might be empty or an image without OCR.]"
        
        # Limit text to ~15,000 chars to avoid token limits
        if len(extracted_text) > 15000:
            extracted_text = extracted_text[:15000] + "\n...[Text Truncated]..."

        # 3. Get Professional Response
        ai_response = get_gemini_response(fraud_context, extracted_text, user_message)

        # 4. ✅ SAVE TO DATABASE
        ChatMessage.objects.create(
            document=document,
            user=request.user,
            message=user_message,
            response=ai_response
        )
        
        # ✅ ADD AUDIT LOGGING HERE (after saving chat message)
        log_action(
            user=request.user,
            action='CHAT',
            details={
                'document_id': document_id,
                'document_title': document.title,
                'query': user_message[:100],  # First 100 chars
                'response_length': len(ai_response)
            },
            request=request
        )

        return JsonResponse({'response': ai_response})

    return JsonResponse({'error': 'Invalid request'}, status=400)