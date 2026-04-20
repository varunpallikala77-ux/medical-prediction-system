"""
Medical Disease Prediction System - Backend
============================================
This Flask application implements a symptom-based disease prediction system
with Fail-Safe Intelligence Mode and Symptom Discriminativeness Scoring.

Features:
- Natural language symptom processing
- Confidence-based prediction (only predicts when confidence is sufficient)
- Fail-safe mode (refuses to predict on low confidence)
- Discriminativeness score (evaluates quality of input symptoms)
- Disease descriptions and precautions
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import numpy as np
from collections import Counter
import re
import os

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# ============================================================================
# DATA LOADING
# ============================================================================

# Get the base directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')

# Load all datasets
dataset_df = pd.read_csv(os.path.join(DATA_DIR, 'dataset.csv'))
description_df = pd.read_csv(os.path.join(DATA_DIR, 'symptom_Description.csv'))
precaution_df = pd.read_csv(os.path.join(DATA_DIR, 'symptom_precaution.csv'))
severity_df = pd.read_csv(os.path.join(DATA_DIR, 'Symptom-severity.csv'))

# ============================================================================
# DATA PREPROCESSING
# ============================================================================

# Clean symptom names (remove spaces and underscores for matching)
def clean_symptom(symptom):
    """Normalize symptom names for matching"""
    if pd.isna(symptom):
        return None
    return str(symptom).strip().lower().replace('_', ' ').replace('  ', ' ')

# Build disease-symptom database
disease_symptom_db = {}
all_symptoms_set = set()

for _, row in dataset_df.iterrows():
    disease = row['Disease']
    symptoms = []
    
    for col in dataset_df.columns[1:]:
        symptom = clean_symptom(row[col])
        if symptom:
            symptoms.append(symptom)
            all_symptoms_set.add(symptom)
    
    if disease not in disease_symptom_db:
        disease_symptom_db[disease] = set()
    disease_symptom_db[disease].update(symptoms)

# Convert sets to lists for easier processing
for disease in disease_symptom_db:
    disease_symptom_db[disease] = list(disease_symptom_db[disease])

all_symptoms_list = sorted(list(all_symptoms_set))

# Build severity mapping
severity_map = {}
for _, row in severity_df.iterrows():
    symptom = clean_symptom(row['Symptom'])
    severity_map[symptom] = row['weight']

# Build description mapping
description_map = {}
for _, row in description_df.iterrows():
    description_map[row['Disease']] = row['Description']

# Build precaution mapping
precaution_map = {}
for _, row in precaution_df.iterrows():
    disease = row['Disease']
    precautions = []
    for col in ['Precaution_1', 'Precaution_2', 'Precaution_3', 'Precaution_4']:
        if pd.notna(row[col]) and row[col].strip():
            precautions.append(row[col])
    precaution_map[disease] = precautions

# ============================================================================
# SYMPTOM EXTRACTION FROM NATURAL LANGUAGE
# ============================================================================

def extract_symptoms_from_text(text):
    """
    Extract symptoms from natural language input.
    Uses fuzzy matching to find symptom keywords.
    """
    text = text.lower().strip()
    detected_symptoms = []
    
    # Split by common separators
    text = re.sub(r'[,;.]', ' ', text)
    text = re.sub(r'\band\b', ' ', text)
    
    words = text.split()
    
    # Check for multi-word symptoms first
    for symptom in all_symptoms_list:
        symptom_words = symptom.split()
        if len(symptom_words) > 1:
            # Check if all words of the symptom appear in the text
            if all(word in text for word in symptom_words):
                if symptom not in detected_symptoms:
                    detected_symptoms.append(symptom)
    
    # Check for single-word symptoms
    for word in words:
        for symptom in all_symptoms_list:
            if len(symptom.split()) == 1:
                # Exact match or substring match
                if word == symptom or symptom in word or word in symptom:
                    if symptom not in detected_symptoms:
                        detected_symptoms.append(symptom)
                        break
    
    return detected_symptoms

# ============================================================================
# DISCRIMINATIVENESS SCORE CALCULATION
# ============================================================================

def calculate_discriminativeness(symptoms):
    """
    Calculate how discriminative the given symptoms are.
    
    Returns:
        score: float (0-1 range)
        label: str ('Low', 'Moderate', 'High')
        explanation: str
    """
    if not symptoms:
        return 0.0, "Low Discriminative Power", "No symptoms provided"
    
    # Count how many diseases share these symptoms
    diseases_with_symptoms = []
    
    for disease, disease_symptoms in disease_symptom_db.items():
        match_count = sum(1 for s in symptoms if s in disease_symptoms)
        if match_count > 0:
            diseases_with_symptoms.append((disease, match_count))
    
    num_diseases = len(diseases_with_symptoms)
    total_diseases = len(disease_symptom_db)
    
    # Calculate average symptom severity
    avg_severity = 0
    if symptoms:
        severities = [severity_map.get(s, 3) for s in symptoms]
        avg_severity = np.mean(severities)
    
    # Calculate specificity score
    # Lower number of diseases = more specific = higher score
    specificity = 1 - (num_diseases / total_diseases) if total_diseases > 0 else 0
    
    # Calculate coverage (how many symptoms match)
    coverage = len(symptoms) / 5.0  # Normalize assuming 5 symptoms is good
    coverage = min(coverage, 1.0)
    
    # Weighted score
    score = (specificity * 0.6 + coverage * 0.3 + (avg_severity / 10) * 0.1)
    
    # Determine label
    if score >= 0.6:
        label = "High Discriminative Power"
        explanation = "Symptoms are specific and help narrow down potential diseases effectively"
    elif score >= 0.35:
        label = "Moderate Discriminative Power"
        explanation = "Symptoms provide some diagnostic value but may be common across multiple diseases"
    else:
        label = "Low Discriminative Power"
        explanation = "Symptoms are very common and appear in many diseases, making confident diagnosis difficult"
    
    return round(score, 2), label, explanation

# ============================================================================
# DISEASE PREDICTION WITH CONFIDENCE CALCULATION
# ============================================================================

def predict_disease(symptoms):
    """
    Predict disease based on symptoms with confidence calculation.
    
    Returns:
        predictions: list of (disease, confidence, match_count) tuples
        disease_overlap: dict mapping symptoms to list of diseases
    """
    if not symptoms:
        return [], {}
    
    # Calculate matches for each disease
    disease_scores = []
    
    for disease, disease_symptoms in disease_symptom_db.items():
        # Count matching symptoms
        match_count = sum(1 for s in symptoms if s in disease_symptoms)
        
        if match_count > 0:
            # Calculate weighted score based on severity
            weighted_score = 0
            for symptom in symptoms:
                if symptom in disease_symptoms:
                    weighted_score += severity_map.get(symptom, 3)
            
            # Normalize by disease symptom count
            total_disease_symptoms = len(disease_symptoms)
            confidence = (match_count / total_disease_symptoms) * 100
            
            disease_scores.append((disease, confidence, match_count, weighted_score))
    
    # Sort by confidence and weighted score
    disease_scores.sort(key=lambda x: (x[1], x[3]), reverse=True)
    
    # Calculate disease overlap for each symptom
    disease_overlap = {}
    for symptom in symptoms:
        diseases = [d for d, ds in disease_symptom_db.items() if symptom in ds]
        disease_overlap[symptom] = diseases
    
    return disease_scores, disease_overlap

# ============================================================================
# FAIL-SAFE INTELLIGENCE MODE
# ============================================================================

def check_fail_safe_conditions(symptoms, predictions, disease_overlap):
    """
    Determine if the system should refuse to make a prediction.
    
    Fail-safe triggers when:
    1. Too few symptoms provided (< 2)
    2. Symptoms overlap with too many diseases (high ambiguity)
    3. Top predictions have very similar confidence (low confidence gap)
    
    Returns:
        fail_safe: bool
        reason: str
    """
    # Condition 1: Insufficient symptoms
    if len(symptoms) < 2:
        return True, "Insufficient symptoms provided (minimum 2 required for reliable prediction)"
    
    # Condition 2: High symptom overlap (symptoms are too common)
    avg_overlap = np.mean([len(diseases) for diseases in disease_overlap.values()])
    if avg_overlap > 10:  # If symptoms appear in more than 10 diseases on average
        return True, "Provided symptoms are too common and appear in many diseases"
    
    # Condition 3: Low confidence gap between top predictions
    if len(predictions) >= 2:
        top_confidence = predictions[0][1]
        second_confidence = predictions[1][1]
        confidence_gap = top_confidence - second_confidence
        
        if confidence_gap < 15:  # Less than 15% difference
            return True, "Multiple diseases have similar likelihood - unable to confidently distinguish"
        
        # Also check if top confidence is too low
        if top_confidence < 30:
            return True, "Prediction confidence is too low for reliable diagnosis"
    elif len(predictions) == 1:
        if predictions[0][1] < 40:
            return True, "Single prediction with insufficient confidence"
    else:
        return True, "No matching diseases found for provided symptoms"
    
    return False, ""

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/')
def serve_frontend():
    """Serve the main frontend page"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/about')
def serve_about():
    """Serve the about page"""
    return send_from_directory(app.static_folder, 'about.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Main prediction endpoint.
    
    Request body:
        {
            "symptoms": "fever, headache, cough"
        }
    
    Response:
        {
            "fail_safe": bool,
            "fail_safe_reason": str (if fail_safe is true),
            "discriminative_score": float,
            "discriminative_label": str,
            "discriminative_explanation": str,
            "extracted_symptoms": list,
            "prediction": {
                "disease": str,
                "confidence": float,
                "description": str,
                "matched_symptoms": list,
                "all_symptoms": list,
                "precautions": list
            } (if fail_safe is false)
        }
    """
    try:
        data = request.get_json()
        user_input = data.get('symptoms', '').strip()
        
        if not user_input:
            return jsonify({
                "error": "No symptoms provided"
            }), 400
        
        # Step 1: Extract symptoms from natural language
        extracted_symptoms = extract_symptoms_from_text(user_input)
        
        # Step 2: Calculate discriminativeness score
        disc_score, disc_label, disc_explanation = calculate_discriminativeness(extracted_symptoms)
        
        # Step 3: Predict diseases
        predictions, disease_overlap = predict_disease(extracted_symptoms)
        
        # Step 4: Check fail-safe conditions
        fail_safe, fail_safe_reason = check_fail_safe_conditions(
            extracted_symptoms, predictions, disease_overlap
        )
        
        response = {
            "fail_safe": fail_safe,
            "discriminative_score": disc_score,
            "discriminative_label": disc_label,
            "discriminative_explanation": disc_explanation,
            "extracted_symptoms": extracted_symptoms
        }
        
        if fail_safe:
            response["fail_safe_reason"] = fail_safe_reason
            response["suggestions"] = [
                "Add more specific symptoms",
                "Include symptom duration or severity",
                "Mention any recent changes in health",
                "Consider consulting a healthcare professional"
            ]
        else:
            # Return the top prediction
            top_disease = predictions[0][0]
            confidence = predictions[0][1]
            
            response["prediction"] = {
                "disease": top_disease,
                "confidence": round(confidence, 2),
                "description": description_map.get(top_disease, "No description available"),
                "matched_symptoms": [s for s in extracted_symptoms if s in disease_symptom_db[top_disease]],
                "all_symptoms": disease_symptom_db[top_disease],
                "precautions": precaution_map.get(top_disease, [])
            }
            
            # Add alternative predictions
            if len(predictions) > 1:
                response["alternatives"] = [
                    {
                        "disease": pred[0],
                        "confidence": round(pred[1], 2)
                    }
                    for pred in predictions[1:4]  # Top 3 alternatives
                ]
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

@app.route('/api/symptoms', methods=['GET'])
def get_symptoms():
    """Get list of all available symptoms"""
    return jsonify({
        "symptoms": all_symptoms_list
    })

@app.route('/api/diseases', methods=['GET'])
def get_diseases():
    """Get list of all diseases"""
    return jsonify({
        "diseases": list(disease_symptom_db.keys())
    })

# ============================================================================
# RUN APPLICATION
# ============================================================================

if __name__ == '__main__':
    print("=" * 70)
    print("Medical Disease Prediction System - Backend Server")
    print("=" * 70)
    print(f"Loaded {len(disease_symptom_db)} diseases")
    print(f"Loaded {len(all_symptoms_list)} unique symptoms")
    print("\nServer starting on http://localhost:5000")
    print("=" * 70)
    app.run(debug=True, port=5000, host='0.0.0.0')
