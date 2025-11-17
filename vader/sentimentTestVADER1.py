import csv
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

financial_lexicon = {
    # positive
    'bullish': 2.5,
    'rally': 2.0,
    'surge': 2.5,
    'outperform': 2.0,
    'beat': 1.5,
    'exceed': 1.5,
    'strong': 1.5,
    'growth': 1.8,
    'profit': 2.0,
    'gains': 2.0,
    'upbeat': 2.0,
    'optimistic': 2.0,
    'upgrade': 1.8,
    'buy': 1.5,
    'momentum': 1.5,
    'breakthrough': 2.2,
    'milestone': 1.8,
    'expansion': 1.5,
    'dividend': 1.2,
    'earnings beat': 2.5,
    'rises': 2.0,
    'gainers': 2.2,
    'shine': 1.8,
    'higher': 1.5,
    'zooms': 2.5,
    'focus': 1.2,
    'lead': 1.5,
    'highs': 2.0,
    'raises': 1.8,
    'surges': 2.5,
    'jumps': 2.3,
    'gain': 1.8,
    'raise': 1.5,
    'inflows': 1.5,
    'trending': 1.0,
    'acquisition': 0.5,
    'potential': 1.2,
    'target': 1.5,
    'upside': 2.0,
    'rising': 1.8,
    'invest': 1.0,
    'hopes': 1.5,
    'recommends': 1.8,
    'extend': 1.0,
    'gets': 0.5,
    'lifts': 1.8,
-
    # negative
    'bearish': -2.5,
    'crash': -3.0,
    'plunge': -2.8,
    'tumble': -2.5,
    'underperform': -2.0,
    'miss': -1.8,
    'weak': -1.5,
    'decline': -1.8,
    'loss': -2.0,
    'losses': -2.0,
    'pessimistic': -2.0,
    'downgrade': -2.0,
    'sell': -1.5,
    'correction': -1.8,
    'volatility': -1.2,
    'uncertainty': -1.5,
    'concern': -1.5,
    'risk': -1.3,
    'bankruptcy': -3.5,
    'default': -3.0,
    'recession': -2.8,
    'inflation': -1.5,
    'debt': -1.2,
    'cut': -1.5,
    'layoffs': -2.5,
    'earnings miss': -2.5,
    'falls': -2.0,
    'drag': -1.8,
    'losers': -2.2,
    'drop': -2.0,
    'flat': -0.5,
    'probe': -1.5,
    'exit': -1.5,
    'violation': -2.5,
    'cut': -1.5,
    'lows': -2.0,
    'tensions': -1.8,
    'scrutiny': -1.8,
    'lower': -1.2,
    'tanks': -2.5,
    'drops': -2.0,
    'trigger': -1.0,
    'crash': -3.0,
    'debt': -1.2,
    'crashes': -3.0,
    'slump': -2.0,
    'tumbles': -2.5,
    'losses': -2.0,
    'drags': -1.8,
    'suspected': -1.5,
    'complaints': -1.8,
    'conflict': -2.0,
    'hits': -1.0,

    # neutral
    'merger': 0.5,
    'acquisition': 0.5,
    'ipo': 0.3,
    'revenue': 0.0,
    'forecast': 0.0,
    'guidance': 0.0,
    'analyst': 0.0,
    'stock': 0.0,
    'market': 0.0,
    'trading': 0.0,
    'announcement': 0.5,
    'net': 0.0,
    'funds': 0.5,
    'stake': 0.0,
    'mixed': -0.2,
    'capex': 0.2,
    'deal': 0.5,
    'release': 0.2,
    'earnings': 0.2,
    'services': 0.0,
    'realty': 0.0,
    'majors': 0.0,
    'energies': 0.0,
    'discharges': 0.0,
    'asian': 0.0,
    'paints': 0.0,
    'rbi': 0.0,
    'analysts': 0.0,
    'bse': 0.0,
    'rate': 0.0,
    'cash': 0.1,
    'officials': 0.0,
    'consolidated': 0.0,
    'standalone': 0.0,
    'revenue': 0.0,
    'investors': 0.0,
    'metals': 0.0,
    'projects': 0.2,
    'trillion': 0.0,
    'indian': 0.0,
    'project': 0.2,
    'yoy': 0.0,
    'back': 0.0,
    'corporate': 0.0,
    'groups': 0.0,
    'details': 0.0,
    'press': 0.0,
    'media': 0.0,
    'traded': 0.0,
    'imports': -0.2,
    'response': 0.0,
    'article': 0.0,
    'annual': 0.0,
    'compliance': 0.0,
    'clean': 0.3,
    'calls': 0.0,
    'motivated': 0.0,
    'aims': 0.2,
    'driven': 0.1,
    'truce': 0.5,
    'sentiment': 0.0,
    'banking': 0.0,

    'tcs': 0.0,
    'wipro': 0.0,
    'hero': 0.0,
    'motocorp': 0.0,
    'parserlabs': 0.0,
    'kei': 0.0,
    'rajesh': 0.0,
    'sail': 0.0,
    'ola': 0.0,
    'electric': 0.0,
    'ahmedabad': 0.0,
    'lic': 0.0,
    'madhabi': 0.0,
    'buch': 0.0,
    'rpower': 0.0,
    'swiggy': 0.0,
    'rapido': 0.0,
    'itc': 0.0,
    'grasim': 0.0,
    'ntpc': 0.0,
    'jio': 0.0,
    'suzlon': 0.0,
    'bombay': 0.0,
    'maruti': 0.0,
    'suzuki': 0.0,
    'airports': 0.0,
    'wilmar': 0.0,
    'newgen': 0.0,
    'kaynes': 0.0,
    'celebi': 0.0,
    'hindalco': 0.0,
    'trent': 0.0,
    'airtel': 0.0,
    'shriram': 0.0,
    'birla': 0.0,
    'reliance': 0.0,
    'mahindra': 0.0,
    'railtel': 0.0,
    'zomato': 0.0,
}


def create_enhanced_analyzer():
    analyzer = SentimentIntensityAnalyzer()

    analyzer.lexicon.update(financial_lexicon)

    return analyzer


def analyze_with_context(text, analyzer):
    scores = analyzer.polarity_scores(text)

    text_lower = text.lower()

    if any(phrase in text_lower for phrase in ['beats expectations', 'above estimates', 'record high']):
        scores['compound'] = min(1.0, scores['compound'] + 0.2)
        scores['pos'] = min(1.0, scores['pos'] + 0.1)

    elif any(phrase in text_lower for phrase in ['below expectations', 'misses estimates', 'record low']):
        scores['compound'] = max(-1.0, scores['compound'] - 0.2)
        scores['neg'] = min(1.0, scores['neg'] + 0.1)

    if '%' in text:

        import re
        percentages = re.findall(r'(\d+(?:\.\d+)?)\s*%', text)
        if percentages:
            pct = float(percentages[0])
            if 'up' in text_lower or 'gain' in text_lower or 'rise' in text_lower:
                if pct > 5:
                    scores['compound'] = min(1.0, scores['compound'] + 0.15)
            elif 'down' in text_lower or 'fall' in text_lower or 'drop' in text_lower:
                if pct > 5:
                    scores['compound'] = max(-1.0, scores['compound'] - 0.15)

    return scores


input_file = "news/mcMarketNews.csv"
output_file = "sentiments/mcSentimentVADER.csv"


enhanced_analyzer = create_enhanced_analyzer()

with open(input_file, "r", encoding="utf-8") as infile, open(output_file, "w", newline='', encoding="utf-8") as outfile:
    reader = csv.DictReader(infile)
    writer = csv.writer(outfile)

    writer.writerow(["Published Date", "Headline", "Compound",
                    "Positive", "Negative", "Neutral"])

    for idx, row in enumerate(reader, start=1):
        headline = row.get("Headline", "").strip()
        date = row.get("Published Date", "").strip()

        if not headline:
            continue

        original_scores = SentimentIntensityAnalyzer().polarity_scores(headline)

        enhanced_scores = analyze_with_context(headline, enhanced_analyzer)

        writer.writerow([
            date,
            headline,
            enhanced_scores['compound'],
            # original_scores['compound'],
            original_scores['pos'],
            original_scores['neg'],
            original_scores['neu'],

        ])

    print(f"Enhanced sentiment analysis saved to {output_file} successfully.")
    print("Added financial lexicon and context-aware adjustments.")
