import pandas as pd
import re
import numpy as np
from io import StringIO
from sklearn.ensemble import IsolationForest

def analyze_document_text(extracted_text):
    """
    Robust Analysis Engine:
    1. Attempts to structure data into a DataFrame (Table).
    2. Runs Duplicate & Anomaly checks if structured.
    3. Runs Keyword Risk Analysis if unstructured.
    """
    findings = []
    risk_score = 0
    df = None

    # --- PHASE 1: INTELLIGENT PARSING (The "Sniffer") ---
    # We try multiple ways to turn the text into a table
    try:
        # Strategy A: Standard CSV
        df = pd.read_csv(StringIO(extracted_text))
    except:
        try:
            # Strategy B: Tab-separated (common in some exports)
            df = pd.read_csv(StringIO(extracted_text), sep='\t')
        except:
            pass  # Keep df as None

    # If parsing failed or data is too small/empty, treat as unstructured text
    if df is None or df.empty or len(df.columns) < 2:
        return analyze_unstructured_text(extracted_text)

    # --- PHASE 2: STRUCTURED ANALYSIS (The "Math") ---
    
    # Check 1: Duplicate Rows
    # We convert to string first to ensure comparison works across all types
    duplicates = df[df.astype(str).duplicated()]
    if not duplicates.empty:
        count = len(duplicates)
        risk_score += (count * 10)
        findings.append(f"⚠️  Found {count} exact duplicate rows (Potential double-billing).")

    # Check 2: Find the "Money" Column safely
    amount_col = None
    possible_names = ['amount', 'cost', 'total', 'price', 'value', 'expenses']
    
    # Case-insensitive search for a column name
    for col in df.columns:
        if any(name in str(col).lower() for name in possible_names):
            amount_col = col
            break
    
    if amount_col:
        # --- PHASE 3: ROBUST CLEANING (The "Sanitizer") ---
        # Force column to numeric, turning errors (like '$500' or 'USD 500') into NaN
        # 1. Remove non-numeric chars except dots and minus signs
        clean_series = df[amount_col].astype(str).str.replace(r'[^\d.-]', '', regex=True)
        # 2. Convert to float, turning empty strings to NaN
        clean_series = pd.to_numeric(clean_series, errors='coerce')
        # 3. Drop NaN values so ML model doesn't crash
        clean_series = clean_series.dropna()

        # Check 3: Statistical Anomaly Detection (ML)
        # We need at least 5 rows to run ML effectively
        if len(clean_series) >= 5:
            model = IsolationForest(contamination=0.05, random_state=42)
            # Reshape is required for sklearn
            anomalies = model.fit_predict(clean_series.values.reshape(-1, 1))
            
            # -1 means anomaly
            if -1 in anomalies:
                risk_score += 30
                findings.append(f"🚨 Statistical Anomalies detected in '{amount_col}'. Values deviate significantly from the norm.")
        
        # Check 4: Round Number Fraud (Benford's Law simplification)
        # Fraudsters often invent numbers like 5000.00 instead of 4982.12
        round_numbers = clean_series[clean_series % 100 == 0]
        if len(round_numbers) > 0:
            findings.append(f"⚠️  Found {len(round_numbers)} unusually round numbers (e.g., 100, 5000). Real expenses are rarely perfect integers.")
            risk_score += 10

    # --- PHASE 4: KEYWORD SCAN (The "Safety Net") ---
    # Run text analysis even on structured data to catch suspicious words
    text_score, text_findings = analyze_unstructured_text(extracted_text)
    risk_score += text_score
    findings.extend(text_findings)

    # Cap the score
    risk_score = min(risk_score, 100)
    if risk_score == 0:
        findings.append("✅ No significant anomalies found.")

    return risk_score, findings


def analyze_unstructured_text(text):
    """
    Fallback analysis for raw text or when table parsing fails.
    Looks for risky keywords.
    """
    score = 0
    findings = []
    text_lower = text.lower()

    keywords = {
        "urgent": 10,
        "wire transfer": 15,
        "immediate payment": 10,
        "confidential": 5,
        "override": 20,
        "suspicious": 20,
        "unknown vendor": 25
    }

    for word, risk in keywords.items():
        if word in text_lower:
            score += risk
            findings.append(f"⚠️  Suspicious keyword detected: '{word}'")

    if score == 0 and len(findings) == 0:
        # If this function was called as a fallback
        return 0, ["ℹ️  Data could not be structured as a table. Performed text-only analysis."]
    
    return score, findings