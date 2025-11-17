import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv('sentimentVADER.csv')
adani_df = pd.read_csv('adaniMarketData.csv')
daily_averages = df.groupby('Published Date').agg({
    'Compound': 'mean',
    'Positive': 'mean',
    'Negative': 'mean',
    'Neutral': 'mean'
}).reset_index()

sentiment_columns = ['Compound', 'Positive', 'Negative', 'Neutral']
for col in sentiment_columns:
    daily_averages[col] = daily_averages[col].round(4)

daily_averages['Published Date'] = pd.to_datetime(
    daily_averages['Published Date'], format='%d-%m-%Y')
adani_df['Date'] = pd.to_datetime(adani_df['Date'], format='%d-%m-%Y')

merged_data = daily_averages.merge(
    adani_df,
    left_on='Published Date',
    right_on='Date',
    how='left'
)

merged_data = merged_data.drop('Date', axis=1)
merged_data = merged_data.sort_values('Published Date').reset_index(drop=True)

print(f"Data matching summary:")
print(f"Total daily averaged sentiment dates: {len(daily_averages)}")
print(f"Total Adani market dates: {len(adani_df)}")
print(f"Matched dates with both sentiment and stock data: {len(merged_data)}")

if len(merged_data) > 0:
    sentiment_metrics = ['Positive', 'Negative', 'Neutral', 'Compound']
    stock_metrics = ['Open', 'Close', 'High', 'Low']

    correlation_data = []
    correlation_matrix = pd.DataFrame(
        index=sentiment_metrics, columns=stock_metrics)

    for sentiment in sentiment_metrics:
        for stock in stock_metrics:
            correlation = merged_data[sentiment].corr(merged_data[stock])
            correlation_matrix.loc[sentiment, stock] = correlation

    correlation_matrix = correlation_matrix.astype(float)

    plt.figure(figsize=(10, 8))

    sns.heatmap(correlation_matrix,
                annot=True,
                fmt='.3f',
                cmap='RdBu_r',
                center=0,
                square=True,
                linewidths=0.5,
                cbar_kws={'label': 'Correlation Coefficient'},
                vmin=-1, vmax=1
                )

    plt.title('Correlation Heatmap: Sentiment Metrics vs Stock Price Metrics\n(Adani Enterprise)',
              fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Stock Price Metrics', fontsize=12, fontweight='bold')
    plt.ylabel('Sentiment Metrics', fontsize=12, fontweight='bold')

    plt.tight_layout()
    plt.show()

    print("\nCorrelation Matrix:")
    print("=" * 50)
    print(correlation_matrix.round(3))

    print(f"\nCorrelation Analysis Summary:")
    print("=" * 50)

    correlations_flat = []
    for sentiment in sentiment_metrics:
        for stock in stock_metrics:
            corr_value = correlation_matrix.loc[sentiment, stock]
            correlations_flat.append({
                'Sentiment': sentiment,
                'Stock': stock,
                'Correlation': corr_value,
                'Abs_Correlation': abs(corr_value)
            })

    correlations_df = pd.DataFrame(correlations_flat)
    correlations_df = correlations_df.sort_values(
        'Abs_Correlation', ascending=False)

    print(f"\nStrongest Correlations (Top 5):")
    for i, row in correlations_df.head().iterrows():
        direction = "positive" if row['Correlation'] > 0 else "negative"
        print(
            f"{row['Sentiment']} vs {row['Stock']}: {row['Correlation']:.3f} ({direction})")

    print(f"\nWeakest Correlations (Bottom 5):")
    for i, row in correlations_df.tail().iterrows():
        direction = "positive" if row['Correlation'] > 0 else "negative"
        print(
            f"{row['Sentiment']} vs {row['Stock']}: {row['Correlation']:.3f} ({direction})")

    print(f"\nOverall Correlation Statistics:")
    print(
        f"Mean absolute correlation: {correlations_df['Abs_Correlation'].mean():.3f}")
    print(f"Max correlation: {correlations_df['Correlation'].max():.3f}")
    print(f"Min correlation: {correlations_df['Correlation'].min():.3f}")
    print(f"Standard deviation: {correlations_df['Correlation'].std():.3f}")

else:
    print("No matching data found between sentiment and stock data. Cannot create correlation heatmap.")
    print("Please check if the date formats and data are aligned correctly.")

if len(merged_data) > 0:
    correlation_matrix.to_csv('sentimentStockCorrelationVADER.csv')
    print(f"\nCorrelation matrix saved to 'sentimentStockCorrelationVADER.csv'")
