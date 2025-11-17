import pandas as pd
import glob
import re
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from collections import Counter
import os
import numpy as np


def find_news_csv_files():
    file_pattern = os.path.join("./news", "*MarketNews.csv")
    csv_files = glob.glob(file_pattern)
    print(f"Found {len(csv_files)} news CSV files: {csv_files}")
    return csv_files


def read_headlines_from_csv(file_path):
    headlines = []
    try:
        df = pd.read_csv(file_path)

        headline_col = None
        for col in df.columns:
            if col.lower() in ['headline', 'headlines']:
                headline_col = col
                break

        if headline_col is None:
            print(f"Warning: No 'Headline' column found in {file_path}")
            print(f"Available columns: {list(df.columns)}")
            return headlines

        headlines = df[headline_col].dropna().tolist()
        print(f"Extracted {len(headlines)} headlines from {file_path}")

    except Exception as e:
        print(f"Error reading {file_path}: {str(e)}")

    return headlines


def preprocess_text(headlines):
    text = ' '.join(headlines)
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    words = text.split()

    stop_words = {
        'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from', 'has', 'he',
        'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the', 'to', 'was', 'were',
        'will', 'with', 'the', 'this', 'but', 'they', 'have', 'had', 'what', 'said',
        'each', 'which', 'she', 'do', 'how', 'their', 'if', 'up', 'out', 'many',
        'then', 'them', 'these', 'so', 'some', 'her', 'would', 'make', 'like',
        'into', 'him', 'time', 'two', 'more', 'go', 'no', 'way', 'could', 'my',
        'than', 'first', 'been', 'call', 'who', 'oil', 'sit', 'now', 'find',
        'long', 'down', 'day', 'did', 'get', 'come', 'made', 'may', 'part',

        'share', 'shares', 'stock', 'stocks', 'price', 'prices', 'market', 'markets',
        'news', 'today', 'tuesday', 'monday', 'wednesday', 'thursday', 'friday',
        'saturday', 'sunday', 'june', 'may', 'april', 'march', 'february', 'january',
        'july', 'august', 'september', 'october', 'november', 'december', 'rs',
        'crore', 'crores', 'lakh', 'lakhs', 'percent', 'per', 'cent', 'trade',
        'trading', 'here', 'why', 'what', 'how', 'when', 'where', 'can', 'should',
        'year', 'years', 'month', 'months', 'week', 'weeks', 'company', 'companies',
        'firm', 'firms', 'corp', 'ltd', 'limited', 'inc', 'co', 'says', 'said',
        'report', 'reports', 'business', 'economic', 'economy', 'growth', 'rise',
        'fall', 'high', 'low', 'new', 'old', 'big', 'small', 'good', 'bad', 'best',
        'worst', 'top', 'bottom', 'up', 'down', 'over', 'under', 'above', 'below'
    }

    filtered_words = [
        word for word in words if word not in stop_words and len(word) > 2]

    return ' '.join(filtered_words)


def generate_wordcloud(text, output_filename='newsWordCloud.png'):
    if not text.strip():
        print("No text available to generate word cloud!")
        return

    wordcloud = WordCloud(
        width=1200,
        height=800,
        background_color='white',
        max_words=200,
        colormap='viridis',
        relative_scaling=0.5,
        min_font_size=10
    ).generate(text)

    plt.figure(figsize=(15, 10))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.title('News Headlines Word Cloud',
              fontsize=20, fontweight='bold', pad=20)
    plt.tight_layout(pad=0)

    plt.savefig(output_filename, dpi=300, bbox_inches='tight')
    print(f"Word cloud saved as {output_filename}")

    plt.show()


def plot_frequency_distribution(text, top_n=50):
    words = text.split()
    word_freq = Counter(words)

    if not word_freq:
        print("No words found for frequency analysis!")
        return

    top_words = word_freq.most_common(top_n)
    words_list = [word for word, freq in top_words]
    freq_list = [freq for word, freq in top_words]

    plt.figure(figsize=(14, 8))

    x_positions = np.arange(len(words_list))
    bars = plt.bar(x_positions, freq_list,
                   color='skyblue', edgecolor='navy', alpha=0.7,
                   label='Frequency')

    plt.plot(x_positions, freq_list,
             color='red', marker='o', linewidth=2, markersize=6,
             label='Frequency Polygon')

    plt.xticks(x_positions, words_list, rotation=45, ha='right')
    plt.xlabel('Words', fontsize=12)
    plt.ylabel('Frequency', fontsize=12)
    plt.title(f'Top {top_n} Word Frequency Distribution - Histogram with Frequency Polygon',
              fontsize=14, fontweight='bold')
    plt.grid(axis='y', alpha=0.3)
    plt.legend()

    for i, bar in enumerate(bars):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, height + 0.5,
                 f'{int(height)}', ha='center', va='bottom', fontsize=9)

    plt.tight_layout()
    plt.show()


def get_word_frequencies(text, top_n=20):
    words = text.split()
    word_freq = Counter(words)

    print(f"\nTop {top_n} most frequent words:")
    print("-" * 40)
    for word, freq in word_freq.most_common(top_n):
        print(f"{word:20} : {freq}")


def main():
    print("News Headlines Word Cloud Generator")
    print("=" * 50)

    csv_files = find_news_csv_files()

    if not csv_files:
        print("No CSV files found matching the pattern '*MarketNews.csv'")
        print("Please ensure your CSV files are named in the format: xyMarketNews.csv")
        return

    all_headlines = []
    for csv_file in csv_files:
        headlines = read_headlines_from_csv(csv_file)
        all_headlines.extend(headlines)

    if not all_headlines:
        print("No headlines found in any CSV files!")
        return

    print(f"\nTotal headlines collected: {len(all_headlines)}")

    print("Preprocessing text...")
    processed_text = preprocess_text(all_headlines)

    if not processed_text.strip():
        print("No meaningful text left after preprocessing!")
        return

    get_word_frequencies(processed_text)

    print("\nGenerating frequency distribution graph...")
    plot_frequency_distribution(processed_text)

    print("\nGenerating word cloud...")
    generate_wordcloud(processed_text)

    print("\nWord cloud generation completed!")


if __name__ == "__main__":
    main()
