"""Sentiment analysis service using NLTK."""

from nltk.sentiment import SentimentIntensityAnalyzer
import math
from datetime import datetime
import re

# Initialize the sentiment analyzer once at module level
sia = SentimentIntensityAnalyzer()

# Expanded financial vocabulary with phrases and domain-specific terms
STRONG_BULLISH = [
    "surge", "soar", "rally", "record high", "all-time high",
    "beats estimates", "beat expectations", "strong earnings",
    "robust growth", "outperform", "raises guidance",
    "margin expansion", "order book strong", "deal win",
    "contract win", "accretive acquisition"
]

WEAK_BULLISH = [
    "growth", "expansion", "improves", "positive outlook",
    "stable demand", "recovery", "strategic investment",
    "acquire", "partnership", "ai adoption", "innovation"
]

STRONG_BEARISH = [
    "tumble", "crash", "plunge", "fall sharply",
    "misses estimates", "missed expectations",
    "weak earnings", "cuts guidance", "profit warning",
    "downgrade", "demand slowdown", "revenue decline",
    "margin pressure", "loss widens"
]

WEAK_BEARISH = [
    "decline", "drop", "falls", "mixed results",
    "uncertain outlook", "volatility", "headwinds",
    "slower growth", "concerns", "pressure"
]


def analyze_sentiment(text: str) -> dict:
    """Analyze sentiment polarity of given text.
    
    Args:
        text: Input text to analyze
    
    Returns:
        Dictionary with:
            - compound: Normalized compound polarity score (-1 to 1)
            - label: Sentiment label ("positive", "negative", or "neutral")
    
    Label assignment:
        - compound >= 0.05 → "positive"
        - compound <= -0.05 → "negative"
        - otherwise → "neutral"
    """
    # Get sentiment scores
    scores = sia.polarity_scores(text)
    compound = scores["compound"]
    
    # Assign sentiment label based on compound score
    if compound >= 0.05:
        label = "positive"
    elif compound <= -0.05:
        label = "negative"
    else:
        label = "neutral"
    
    return {
        "compound": compound,
        "label": label
    }


def analyze_financial_sentiment(text: str) -> dict:
    base_sentiment = analyze_sentiment(text)
    base_score = base_sentiment["compound"]
    adjusted_score = adjust_score(text, base_score)
    
    if adjusted_score >= 0.1:
        label = "positive"
    elif adjusted_score <= -0.1:
        label = "negative"
    else:
        label = "neutral"
    
    return {
        "compound": adjusted_score,
        "label": label
    }


def adjust_score(text: str, base_score: float, is_recursive: bool = False) -> float:
    """Adjust base sentiment score based on enhanced financial keywords.
    
    Args:
        text: Headline text to analyze
        base_score: Existing sentiment score from NLTK VADER
        is_recursive: Flag to prevent infinite recursion in contrast handling
    
    Returns:
        Adjusted score clamped between -1 and 1
    """
    if not text:
        return base_score
    
    # Preprocess text
    processed_text = text.lower()
    processed_text = re.sub(r'[^\w\s%]', '', processed_text)  # Remove punctuation except %
    processed_text = ' '.join(processed_text.split())  # Normalize spaces
    
    # Handle contrast logic
    if not is_recursive:
        CONTRAST_WORDS = ["but", "however", "although", "though"]
        for word in CONTRAST_WORDS:
            if word in processed_text:
                parts = processed_text.split(word, 1)
                if len(parts) == 2:
                    part1 = parts[0].strip()
                    part2 = parts[1].strip()
                    if part1 and part2:
                        base_score_1 = analyze_sentiment(part1)["compound"]
                        base_score_2 = analyze_sentiment(part2)["compound"]
                        adjusted_1 = adjust_score(part1, base_score_1, is_recursive=True)
                        adjusted_2 = adjust_score(part2, base_score_2, is_recursive=True)
                        weight1 = abs(adjusted_1)
                        weight2 = abs(adjusted_2)
                        total_weight = weight1 + weight2
                        if total_weight == 0:
                            final_score = 0
                        else:
                            final_score = (adjusted_1 * weight1 + adjusted_2 * weight2) / total_weight
                        return max(-1.0, min(1.0, final_score))
    adjusted = base_score
    
    # Quantitative phrases
    pattern_down = re.search(r"(down|falls?|drops?)\s+(by\s+|nearly\s+|over\s+)?(\d+)%", processed_text)
    if pattern_down:
        value = int(pattern_down.group(3))
        if value >= 10:
            adjusted -= 0.4
        elif value >= 5:
            adjusted -= 0.25
        else:
            adjusted -= 0.15
    
    pattern_up = re.search(r"(up|gains?|rises?)\s+(by\s+|nearly\s+|over\s+)?(\d+)%", processed_text)
    if pattern_up:
        value = int(pattern_up.group(3))
        if value >= 10:
            adjusted += 0.4
        elif value >= 5:
            adjusted += 0.25
        else:
            adjusted += 0.15
    
    # Directional phrases
    STRONG_DIRECTIONAL = {
        "opens lower": -0.3,
        "trades lower": -0.25,
        "ends lower": -0.25,
        "closes lower": -0.3,
        "settles lower": -0.25,
        "ends down": -0.25,
        "down in early trading": -0.2,
        "opens higher": +0.3,
        "trades higher": +0.25,
        "ends higher": +0.25,
        "closes higher": +0.3,
        "settles higher": +0.25,
        "up in early trading": +0.2
    }
    for phrase, impact in STRONG_DIRECTIONAL.items():
        if f" {phrase} " in f" {processed_text} ":
            adjusted += impact
    
    # Check for keyword presence (boolean)
    strong_bullish = any(f" {kw} " in f" {processed_text} " for kw in STRONG_BULLISH)
    weak_bullish = any(f" {kw} " in f" {processed_text} " for kw in WEAK_BULLISH)
    strong_bearish = any(f" {kw} " in f" {processed_text} " for kw in STRONG_BEARISH)
    weak_bearish = any(f" {kw} " in f" {processed_text} " for kw in WEAK_BEARISH)
    
    # Apply adjustments
    if strong_bullish:
        adjusted += 0.4
    elif weak_bullish:
        adjusted += 0.15
    
    if strong_bearish:
        adjusted -= 0.4
    elif weak_bearish:
        adjusted -= 0.15
    
    # Uncertainty penalty
    UNCERTAINTY_WORDS = [
        "mixed", "uncertain", "cautious", "volatile", "unclear"
    ]
    if any(f" {word} " in f" {processed_text} " for word in UNCERTAINTY_WORDS):
        adjusted -= 0.1
    
    # Company-aware boosts
    if any(f" {word} " in f" {processed_text} " for word in ["acquire", "merger", "stake", "deal", "contract"]):
        adjusted += 0.1
    if any(f" {word} " in f" {processed_text} " for word in ["lawsuit", "investigation", "penalty", "fraud"]):
        adjusted -= 0.2
    
    # Hard overrides for strong signals
    if strong_bullish:
        adjusted = max(adjusted, 0.5)
    if strong_bearish:
        adjusted = min(adjusted, -0.5)
    
    # Clamp between -1 and 1
    return max(-1.0, min(1.0, adjusted))


def aggregate_news_sentiment(news_list: list) -> dict:
    """Aggregate sentiment from multiple news items with recency weighting.
    
    Args:
        news_list: List of news items with headline, published_time, sentiment_score, sentiment_label
    
    Returns:
        Dictionary with final aggregated sentiment data
    """
    if not news_list:
        return {
            "final_score": 0.0,
            "label": "Neutral",
            "confidence": 0.0,
            "articles_analyzed": 0,
            "breakdown": []
        }
    
    current_time = datetime.now()
    weighted_sum = 0.0
    total_weight = 0.0
    breakdown = []
    
    for item in news_list:
        headline = item["headline"]
        base_score = item["sentiment_score"]
        published_time_str = item["published_time"]
        
        # Preprocess text for keyword matching
        processed_text = (headline or "").lower()
        processed_text = re.sub(r'[^\w\s]', '', processed_text)
        processed_text = ' '.join(processed_text.split())
        
        # Use provided sentiment score
        adjusted_score = base_score
        
        # Determine adjusted label
        if adjusted_score >= 0.1:
            adjusted_label = "positive"
        elif adjusted_score <= -0.1:
            adjusted_label = "negative"
        else:
            adjusted_label = "neutral"
        
        # Find matched keywords
        matched_strong_bullish = [kw for kw in STRONG_BULLISH if f" {kw} " in f" {processed_text} "]
        matched_weak_bullish = [kw for kw in WEAK_BULLISH if f" {kw} " in f" {processed_text} "]
        matched_strong_bearish = [kw for kw in STRONG_BEARISH if f" {kw} " in f" {processed_text} "]
        matched_weak_bearish = [kw for kw in WEAK_BEARISH if f" {kw} " in f" {processed_text} "]
        
        # Compute recency weight
        try:
            published_time = datetime.strptime(published_time_str, "%Y-%m-%d %H:%M:%S")
            hours_since = (current_time - published_time).total_seconds() / 3600
            weight = math.exp(-0.05 * hours_since)
        except (ValueError, TypeError):
            # Invalid time format, assign small default weight
            weight = 0.1
        
        # Accumulate weighted sum
        weighted_sum += adjusted_score * weight
        total_weight += weight
        
        # Add to breakdown
        breakdown.append({
            "headline": headline,
            "base_score": base_score,
            "adjusted_score": adjusted_score,
            "adjusted_label": adjusted_label,
            "weight": weight,
            "matched_keywords": {
                "strong_bullish": matched_strong_bullish,
                "weak_bullish": matched_weak_bullish,
                "strong_bearish": matched_strong_bearish,
                "weak_bearish": matched_weak_bearish
            }
        })
    
    # Compute final score
    if total_weight > 0:
        final_score = weighted_sum / total_weight
    else:
        final_score = 0.0
    
    # Determine label
    if final_score >= 0.1:
        label = "Bullish"
    elif final_score <= -0.1:
        label = "Bearish"
    else:
        label = "Neutral"
    
    # Compute confidence
    confidence = min(1.0, abs(final_score) * 1.5)
    
    return {
        "final_score": final_score,
        "label": label,
        "confidence": confidence,
        "articles_analyzed": len(news_list),
        "breakdown": breakdown
    }
