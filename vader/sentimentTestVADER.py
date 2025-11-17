import csv
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

input_file = "news/mcMarketNews.csv"
output_file = "sentiments/mcSentimentVADER.csv"

analyser = SentimentIntensityAnalyzer()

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

        sentiment_scores = analyser.polarity_scores(headline)

        writer.writerow([
            date,
            headline,
            sentiment_scores['compound'],
            sentiment_scores['pos'],
            sentiment_scores['neg'],
            sentiment_scores['neu']
        ])
    
    print(f"Values saved to {output_file} successfully.")
