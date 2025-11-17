import pandas as pd
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from torch.nn.functional import softmax
import re
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')


class FinBERTSentimentAnalyzer:
    def __init__(self):
        self.model_name = "ProsusAI/finbert"
        print("Loading FinBERT model and tokenizer...")

        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(
                self.model_name)
            self.model.eval()
            print("✓ FinBERT model loaded successfully!")
        except Exception as e:
            print(f"Error loading FinBERT model: {e}")
            raise

    def preprocess_text(self, text):
        if pd.isna(text):
            return ""
        text = re.sub(r'\s+', ' ', str(text))
        text = re.sub(r'[^\w\s\-.,!?%$]', '', text)

        if len(text) > 500:
            text = text[:500]

        return text.strip()

    def analyze_sentiment(self, text):
        if not text or pd.isna(text):
            return {"sentiment": "neutral", "confidence": 0.0, "scores": {"positive": 0.0, "negative": 0.0, "neutral": 1.0}}

        try:
            processed_text = self.preprocess_text(text)
            inputs = self.tokenizer(processed_text,
                                    return_tensors="pt",
                                    truncation=True,
                                    padding=True,
                                    max_length=512)

            with torch.no_grad():
                outputs = self.model(**inputs)
                predictions = softmax(outputs.logits, dim=-1)

            probs = predictions.numpy()[0]
            sentiment_scores = {
                "positive": float(probs[0]),
                "negative": float(probs[1]),
                "neutral": float(probs[2])
            }

            max_sentiment = max(sentiment_scores.items(), key=lambda x: x[1])
            sentiment = max_sentiment[0]
            confidence = max_sentiment[1]

            return {
                "sentiment": sentiment,
                "confidence": confidence,
                "scores": sentiment_scores
            }

        except Exception as e:
            print(
                f"Error analyzing sentiment for text: {text[:50]}... Error: {e}")
            return {"sentiment": "neutral", "confidence": 0.0, "scores": {"positive": 0.0, "negative": 0.0, "neutral": 1.0}}

    def analyze_csv(self, csv_file_path, output_file_path="mcSentimentsBERT.csv"):
        try:

            print(f"Reading CSV file: {csv_file_path}")
            df = pd.read_csv(csv_file_path)

            print(f"✓ Loaded {len(df)} records")
            print(f"Columns: {list(df.columns)}")
            print(
                f"Date range: {df['Published Date'].min()} to {df['Published Date'].max()}")

            output_df = pd.DataFrame()
            output_df['Published Date'] = df['Published Date']
            output_df['Headline'] = df['Headline']
            output_df['Sentiment'] = ""
            output_df['Confidence'] = 0.0
            output_df['Positive_Score'] = 0.0
            output_df['Negative_Score'] = 0.0
            output_df['Neutral_Score'] = 0.0

            print("\nAnalyzing sentiments...")
            for idx, row in df.iterrows():
                headline = row['Headline']
                summary = row['Summary'] if 'Summary' in df.columns else ""
                text_to_analyze = f"{headline}. {summary}" if summary else headline
                result = self.analyze_sentiment(text_to_analyze)

                output_df.at[idx, 'Sentiment'] = result['sentiment']
                output_df.at[idx, 'Confidence'] = round(
                    result['confidence'], 4)
                output_df.at[idx, 'Positive_Score'] = round(
                    result['scores']['positive'], 4)
                output_df.at[idx, 'Negative_Score'] = round(
                    result['scores']['negative'], 4)
                output_df.at[idx, 'Neutral_Score'] = round(
                    result['scores']['neutral'], 4)

                if (idx + 1) % 10 == 0:
                    print(f"Processed {idx + 1}/{len(df)} records...")

            output_df.to_csv(output_file_path, index=False)
            print(f"✓ Results saved to: {output_file_path}")

            self.display_summary(output_df)

            return output_df

        except Exception as e:
            print(f"Error processing CSV file: {e}")
            raise

    def display_summary(self, df):
        """Display summary statistics of sentiment analysis"""
        print("\n" + "="*50)
        print("SENTIMENT ANALYSIS SUMMARY")
        print("="*50)

        sentiment_counts = df['Sentiment'].value_counts()
        print("\nSentiment Distribution:")
        for sentiment, count in sentiment_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  {sentiment.capitalize()}: {count} ({percentage:.1f}%)")

        print(f"\nAverage Confidence: {df['Confidence'].mean():.3f}")
        print("\nTop 3 Most Positive Headlines:")
        top_positive = df.nlargest(3, 'Positive_Score')[
            ['Headline', 'Positive_Score']]
        for idx, row in top_positive.iterrows():
            print(
                f"  • {row['Headline'][:80]}... (Score: {row['Positive_Score']:.3f})")

        print("\nTop 3 Most Negative Headlines:")
        top_negative = df.nlargest(3, 'Negative_Score')[
            ['Headline', 'Negative_Score']]
        for idx, row in top_negative.iterrows():
            print(
                f"  • {row['Headline'][:80]}... (Score: {row['Negative_Score']:.3f})")


def main():
    analyzer = FinBERTSentimentAnalyzer()

    try:
        results_df = analyzer.analyze_csv(
            "news/mcMarketNews.csv", "sentiments/mcSentimentBERT.csv")
        print("\n✓ Sentiment analysis completed successfully!")

    except FileNotFoundError:
        print("Error: mcMarketNews.csv file not found. Please ensure the file is in the current directory.")
    except Exception as e:
        print(f"Error during analysis: {e}")


if __name__ == "__main__":
    main()
