/**
 * Medical Disease Prediction System - Frontend JavaScript
 * Handles user interactions, API calls, and results display
 */

// Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// DOM Elements
const symptomInput = document.getElementById('symptom-input');
const predictBtn = document.getElementById('predict-btn');
const clearBtn = document.getElementById('clear-btn');
const loading = document.getElementById('loading');
const resultsSection = document.getElementById('results-section');
const extractedSymptomsDiv = document.getElementById('extracted-symptoms');
const scoreBadge = document.getElementById('score-badge');
const scoreLabel = document.getElementById('score-label');
const scoreFill = document.getElementById('score-fill');
const scoreExplanation = document.getElementById('score-explanation');
const failSafeSection = document.getElementById('fail-safe-section');
const failSafeReasonText = document.getElementById('fail-safe-reason-text');
const suggestionsList = document.getElementById('suggestions-list');
const predictionSection = document.getElementById('prediction-section');
const confidenceBadge = document.getElementById('confidence-badge');
const confidenceValue = document.getElementById('confidence-value');
const diseaseName = document.getElementById('disease-name');
const diseaseDescription = document.getElementById('disease-description');
const matchedSymptoms = document.getElementById('matched-symptoms');
const allSymptoms = document.getElementById('all-symptoms');
const precautionsList = document.getElementById('precautions-list');
const alternativesSection = document.getElementById('alternatives-section');
const alternativesList = document.getElementById('alternatives-list');

/**
 * Fill example symptoms into input field
 */
window.fillExample = function(exampleText) {
    symptomInput.value = exampleText;
    symptomInput.focus();
};

/**
 * Clear all inputs and results
 */
function clearAll() {
    symptomInput.value = '';
    resultsSection.classList.add('hidden');
    symptomInput.focus();
}

/**
 * Show loading state
 */
function showLoading() {
    loading.classList.remove('hidden');
    resultsSection.classList.add('hidden');
    predictBtn.disabled = true;
}

/**
 * Hide loading state
 */
function hideLoading() {
    loading.classList.add('hidden');
    predictBtn.disabled = false;
}

/**
 * Display error message
 */
function showError(message) {
    hideLoading();
    alert(`Error: ${message}`);
}

/**
 * Create symptom chips
 */
function createSymptomChips(symptoms, container) {
    container.innerHTML = '';
    
    if (!symptoms || symptoms.length === 0) {
        container.innerHTML = '<p style="color: var(--gray-500); font-style: italic;">No symptoms detected</p>';
        return;
    }
    
    symptoms.forEach(symptom => {
        const chip = document.createElement('span');
        chip.className = 'symptom-chip';
        chip.textContent = symptom;
        container.appendChild(chip);
    });
}

/**
 * Display discriminativeness score
 */
function displayDiscriminativenessScore(score, label, explanation) {
    // Set label
    scoreLabel.textContent = label;
    
    // Set badge color based on label
    scoreBadge.className = 'score-badge';
    if (label.includes('High')) {
        scoreBadge.classList.add('high');
    } else if (label.includes('Moderate')) {
        scoreBadge.classList.add('moderate');
    } else {
        scoreBadge.classList.add('low');
    }
    
    // Set score bar width (score is 0-1, convert to percentage)
    scoreFill.style.width = `${score * 100}%`;
    
    // Set explanation
    scoreExplanation.textContent = explanation;
}

/**
 * Display fail-safe response
 */
function displayFailSafe(reason, suggestions) {
    failSafeSection.classList.remove('hidden');
    predictionSection.classList.add('hidden');
    
    // Set reason
    failSafeReasonText.textContent = reason;
    
    // Set suggestions
    suggestionsList.innerHTML = '';
    suggestions.forEach(suggestion => {
        const li = document.createElement('li');
        li.textContent = suggestion;
        suggestionsList.appendChild(li);
    });
}

/**
 * Display prediction results
 */
function displayPrediction(data) {
    failSafeSection.classList.add('hidden');
    predictionSection.classList.remove('hidden');
    
    const { prediction, alternatives } = data;
    
    // Display confidence
    confidenceValue.textContent = `${prediction.confidence}% Confidence`;
    
    // Set confidence badge color based on level
    if (prediction.confidence >= 70) {
        confidenceBadge.style.background = 'var(--secondary-green)';
    } else if (prediction.confidence >= 50) {
        confidenceBadge.style.background = 'var(--warning-yellow)';
        confidenceBadge.style.color = 'var(--gray-800)';
    } else {
        confidenceBadge.style.background = 'var(--alert-orange)';
    }
    
    // Display disease information
    diseaseName.textContent = prediction.disease;
    diseaseDescription.textContent = prediction.description;
    
    // Display matched symptoms
    createSymptomChips(prediction.matched_symptoms, matchedSymptoms);
    
    // Display all symptoms (filter out matched ones)
    const otherSymptoms = prediction.all_symptoms.filter(
        s => !prediction.matched_symptoms.includes(s)
    );
    createSymptomChips(otherSymptoms, allSymptoms);
    
    // Display precautions
    precautionsList.innerHTML = '';
    prediction.precautions.forEach(precaution => {
        const div = document.createElement('div');
        div.className = 'precaution-item';
        div.innerHTML = `
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="20 6 9 17 4 12"></polyline>
            </svg>
            <span>${precaution}</span>
        `;
        precautionsList.appendChild(div);
    });
    
    // Display alternatives if available
    if (alternatives && alternatives.length > 0) {
        alternativesSection.classList.remove('hidden');
        alternativesList.innerHTML = '';
        
        alternatives.forEach(alt => {
            const div = document.createElement('div');
            div.className = 'alternative-item';
            div.innerHTML = `
                <span class="alternative-name">${alt.disease}</span>
                <span class="alternative-confidence">${alt.confidence}%</span>
            `;
            alternativesList.appendChild(div);
        });
    } else {
        alternativesSection.classList.add('hidden');
    }
}

/**
 * Main prediction function
 */
async function predict() {
    const symptoms = symptomInput.value.trim();
    
    // Validation
    if (!symptoms) {
        alert('Please enter at least one symptom.');
        symptomInput.focus();
        return;
    }
    
    showLoading();
    
    try {
        // Call prediction API
        const response = await fetch(`${API_BASE_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ symptoms })
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Prediction failed');
        }
        
        const data = await response.json();
        
        hideLoading();
        resultsSection.classList.remove('hidden');
        
        // Scroll to results
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        
        // Display extracted symptoms
        createSymptomChips(data.extracted_symptoms, extractedSymptomsDiv);
        
        // Display discriminativeness score
        displayDiscriminativenessScore(
            data.discriminative_score,
            data.discriminative_label,
            data.discriminative_explanation
        );
        
        // Display results based on fail-safe status
        if (data.fail_safe) {
            displayFailSafe(data.fail_safe_reason, data.suggestions);
        } else {
            displayPrediction(data);
        }
        
    } catch (error) {
        console.error('Prediction error:', error);
        showError(error.message || 'An error occurred during prediction. Please try again.');
    }
}

/**
 * Event Listeners
 */

// Predict button
predictBtn.addEventListener('click', predict);

// Clear button
clearBtn.addEventListener('click', clearAll);

// Enter key in textarea
symptomInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.ctrlKey) {
        predict();
    }
});

// Auto-resize textarea
symptomInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = Math.max(100, this.scrollHeight) + 'px';
});

/**
 * Initialize on page load
 */
document.addEventListener('DOMContentLoaded', () => {
    console.log('Medical Disease Prediction System - Frontend Loaded');
    symptomInput.focus();
});
