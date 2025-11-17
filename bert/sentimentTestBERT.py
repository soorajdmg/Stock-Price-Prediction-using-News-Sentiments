import csv
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
import math

input_file = "news/mcMarketNews.csv"
output_file = "sentiments/mcSentimentBERT.csv"

# Load FinBERT model and tokenizer
model_name = "ProsusAI/finbert"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name)

# Set device
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)
model.eval()

def calculate_enhanced_compound_score(negative, neutral, positive):
    """
    Calculate a more sophisticated compound score that considers:
    1. Confidence (how far from neutral)
    2. Certainty (how concentrated the probability mass is)
    3. Financial sentiment nuances
    
    Returns: float between -1 and 1
    """
    # Method 1: Confidence-weighted approach
    # Higher confidence when probabilities are further from uniform distribution
    max_prob = max(negative, neutral, positive)
    confidence = (max_prob - 1/3) / (2/3)  # Scale to 0-1
    
    # Base sentiment direction
    if positive > negative:
        base_sentiment = positive - negative
    else:
        base_sentiment = negative - positive
        base_sentiment = -base_sentiment
    
    # Apply confidence weighting
    compound_v1 = base_sentiment * confidence
    
    # Method 2: Entropy-based certainty
    # Lower entropy = more certain prediction
    probs = [negative, neutral, positive]
    # Add small epsilon to avoid log(0)
    epsilon = 1e-8
    probs = [p + epsilon for p in probs]
    entropy = -sum(p * math.log(p) for p in probs)
    max_entropy = math.log(3)  # Maximum entropy for 3 classes
    certainty = 1 - (entropy / max_entropy)  # 0 = uncertain, 1 = certain
    
    # Method 3: Financial-specific compound score
    # In finance, neutral often means "hold" which is less decisive
    # Weight positive/negative more heavily when neutral is low
    neutral_penalty = 1 - (neutral * 0.5)  # Reduce impact when neutral is high
    directional_strength = abs(positive - negative) * neutral_penalty
    
    if positive > negative:
        compound_v2 = directional_strength * certainty
    else:
        compound_v2 = -directional_strength * certainty
    
    # Method 4: Hybrid approach - combine different methods
    # Weight the methods based on what works best for financial sentiment
    alpha, beta = 0.4, 0.6  # You can tune these weights
    final_compound = alpha * compound_v1 + beta * compound_v2
    
    # Ensure bounds [-1, 1]
    final_compound = max(-1.0, min(1.0, final_compound))
    
    return {
        'compound': final_compound,
        'compound_simple': positive - negative,  # Original simple method
        'confidence': confidence,
        'certainty': certainty,
        'directional_strength': directional_strength
    }

def get_finbert_sentiment(text):
    """
    Get sentiment scores using FinBERT model with enhanced compound scoring
    Returns: dict with sentiment label and scores
    """
    # Tokenize and encode the text
    inputs = tokenizer(text, return_tensors="pt", truncation=True, 
                      padding=True, max_length=512)
    inputs = {k: v.to(device) for k, v in inputs.items()}
    
    # Get model predictions
    with torch.no_grad():
        outputs = model(**inputs)
        predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
    
    # Convert to numpy for easier handling
    scores = predictions.cpu().numpy()[0]
    
    # FinBERT labels: ['negative', 'neutral', 'positive']
    labels = ['negative', 'neutral', 'positive']
    
    # Get the predicted label
    predicted_label = labels[np.argmax(scores)]
    
    # Calculate enhanced compound scores
    compound_data = calculate_enhanced_compound_score(
        float(scores[0]), float(scores[1]), float(scores[2])
    )
    
    return {
        'label': predicted_label,
        'negative': float(scores[0]),
        'neutral': float(scores[1]),
        'positive': float(scores[2]),
        'compound': compound_data['compound'],
        'compound_simple': compound_data['compound_simple'],
        'confidence': compound_data['confidence'],
        'certainty': compound_data['certainty']
    }

# Process the CSV file
with open(input_file, "r", encoding="utf-8") as infile, open(output_file, "w", newline='', encoding="utf-8") as outfile:
    reader = csv.DictReader(infile)
    writer = csv.writer(outfile)

    # Write header with enhanced metrics
    writer.writerow(["Published Date", "Headline", "Sentiment_Label", 
                    "Compound", "Compound_Simple", "Confidence", "Certainty",
                    "Positive", "Negative", "Neutral"])

    for idx, row in enumerate(reader, start=1):
        headline = row.get("Headline", "").strip()
        date = row.get("Published Date", "").strip()

        if not headline:
            continue

        try:
            # Get FinBERT sentiment analysis
            sentiment_result = get_finbert_sentiment(headline)
            
            writer.writerow([
                date,
                headline,
                sentiment_result['label'],
                sentiment_result['compound'],
                sentiment_result['compound_simple'],
                sentiment_result['confidence'],
                sentiment_result['certainty'],
                sentiment_result['positive'],
                sentiment_result['negative'],
                sentiment_result['neutral']
            ])
            
            # Print progress every 100 rows
            if idx % 100 == 0:
                print(f"Processed {idx} headlines...")
                print(f"Sample - Label: {sentiment_result['label']}, "
                      f"Compound: {sentiment_result['compound']:.3f}, "
                      f"Confidence: {sentiment_result['confidence']:.3f}")
                
        except Exception as e:
            print(f"Error processing row {idx}: {e}")
            # Write row with empty sentiment values if error occurs
            writer.writerow([date, headline, "error", 0, 0, 0, 0, 0, 0, 0])
            continue
    
print(f"Enhanced sentiment analysis completed. Results saved to {output_file} successfully.")
print("New features added:")
print("- Enhanced compound score considering confidence and certainty")
print("- Confidence metric (how decisive the prediction is)")
print("- Certainty metric (based on probability distribution entropy)")
print("- Financial-specific adjustments for neutral sentiment handling")