import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Read the CSV files
df = pd.read_csv('sentimentVADER.csv')
adani_df = pd.read_csv('./adaniMarketData.csv')

# Display raw data info
print("=== RAW DATA SUMMARY ===")
print(f"Total sentiment records: {len(df)}")
print(f"Unique dates in sentiment data: {df['Published Date'].nunique()}")
print(f"Total stock records: {len(adani_df)}")
print(
    f"Date range in sentiment: {df['Published Date'].min()} to {df['Published Date'].max()}")
print(
    f"Date range in stock: {adani_df['Date'].min()} to {adani_df['Date'].max()}")

# Calculate daily averages for sentiment data (using ALL records)
daily_sentiment_averages = df.groupby('Published Date').agg({
    'Compound': 'mean',
    'Positive': 'mean',
    'Negative': 'mean',
    'Neutral': 'mean'
}).reset_index()

# Add count of articles per day for reference
daily_article_counts = df.groupby(
    'Published Date').size().reset_index(name='Article_Count')
daily_sentiment_averages = daily_sentiment_averages.merge(
    daily_article_counts, on='Published Date')

# Round sentiment values to 4 decimal places
sentiment_columns = ['Compound', 'Positive', 'Negative', 'Neutral']
for col in sentiment_columns:
    daily_sentiment_averages[col] = daily_sentiment_averages[col].round(4)

# Process stock data - keep all original data and add average
stock_data = adani_df.copy()
# stock_data['Average_Stock_Price'] = (stock_data['Open'] + stock_data['Close'] +
#                                      stock_data['High'] + stock_data['Low']) / 4
# stock_data['Average_Stock_Price'] = stock_data['Average_Stock_Price'].round(2)

# Calculate daily returns (percentage change)
stock_data['Daily_Return'] = stock_data['Close'].pct_change() * 100

# Convert date columns to datetime format
daily_sentiment_averages['Published Date'] = pd.to_datetime(
    daily_sentiment_averages['Published Date'], format='%d-%m-%Y')
stock_data['Date'] = pd.to_datetime(stock_data['Date'], format='%d-%m-%Y')

# Display processed data summaries
print(f"\n=== PROCESSED DATA SUMMARY ===")
print(f"Daily sentiment averages: {len(daily_sentiment_averages)} days")
print(
    f"Total articles averaged: {daily_sentiment_averages['Article_Count'].sum()}")
print(
    f"Average articles per day: {daily_sentiment_averages['Article_Count'].mean():.1f}")
print(
    f"Date range: {daily_sentiment_averages['Published Date'].min().strftime('%d-%m-%Y')} to {daily_sentiment_averages['Published Date'].max().strftime('%d-%m-%Y')}")
print(
    f"Average compound sentiment: {daily_sentiment_averages['Compound'].mean():.4f}")
print(
    f"Average positive sentiment: {daily_sentiment_averages['Positive'].mean():.4f}")
print(
    f"Average negative sentiment: {daily_sentiment_averages['Negative'].mean():.4f}")
print(
    f"Average neutral sentiment: {daily_sentiment_averages['Neutral'].mean():.4f}")

print(f"\nStock data summary:")
print(f"Total stock dates: {len(stock_data)}")
print(
    f"Date range: {stock_data['Date'].min().strftime('%d-%m-%Y')} to {stock_data['Date'].max().strftime('%d-%m-%Y')}")

# Sort data by date to ensure continuous day-to-day plotting
daily_sentiment_averages = daily_sentiment_averages.sort_values(
    'Published Date').reset_index(drop=True)
stock_data = stock_data.sort_values('Date').reset_index(drop=True)

# Create 4 separate plots for each sentiment type
sentiment_types = ['Compound', 'Positive', 'Negative', 'Neutral']
sentiment_colors = {
    'Compound': 'tab:blue',
    'Positive': 'tab:green',
    'Negative': 'tab:red',
    'Neutral': 'tab:orange'
}

# Individual plots for each sentiment type
for sentiment_type in sentiment_types:
    fig, ax1 = plt.subplots(figsize=(14, 8))
    ax2 = ax1.twinx()

    # Plot sentiment
    ax1.plot(daily_sentiment_averages['Published Date'],
             daily_sentiment_averages[sentiment_type],
             marker='o', linestyle='-', linewidth=2.5, markersize=4,
             color=sentiment_colors[sentiment_type], alpha=0.8,
             label=f'Daily Avg {sentiment_type} Sentiment')

    # Add neutral line for compound sentiment
    if sentiment_type == 'Compound':
        ax1.axhline(y=0, color=sentiment_colors[sentiment_type],
                    linestyle='--', alpha=0.4, label='Neutral Line')

    ax1.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax1.set_ylabel(f'{sentiment_type} Sentiment Score',
                   color=sentiment_colors[sentiment_type], fontsize=12, fontweight='bold')
    ax1.tick_params(axis='y', labelcolor=sentiment_colors[sentiment_type])
    ax1.grid(True, alpha=0.3)

    # Plot stock price on secondary axis
    ax2.plot(stock_data['Date'], stock_data['Daily_Return'],
             marker='s', linestyle='-', linewidth=2.5, markersize=4,
             color='tab:purple', alpha=0.8, label='Average Stock Price')
    ax2.set_ylabel('Daily Stock returns (₹)', color='tab:red',
                   fontsize=12, fontweight='bold')
    ax2.tick_params(axis='y', labelcolor='tab:red')

    # Combine legends
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2,
               loc='upper left', bbox_to_anchor=(0.02, 0.98))

    plt.title(f'Daily Average {sentiment_type} Sentiment vs Stock Price\n'
              f'(Based on {daily_sentiment_averages["Article_Count"].sum()} total articles)',
              fontsize=14, fontweight='bold', pad=20)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

# Single comprehensive plot with all sentiment types
fig, ax_main = plt.subplots(figsize=(16, 10))
ax_stock = ax_main.twinx()

# Plot all sentiment types on the same axis
markers = {'Compound': 'o', 'Positive': '^', 'Negative': 'v', 'Neutral': 's'}
for sentiment_type in sentiment_types:
    ax_main.plot(daily_sentiment_averages['Published Date'],
                 daily_sentiment_averages[sentiment_type],
                 marker=markers[sentiment_type], linestyle='-', linewidth=2, markersize=3,
                 color=sentiment_colors[sentiment_type], alpha=0.8,
                 label=f'{sentiment_type} Sentiment')

ax_main.axhline(y=0, color='gray', linestyle='--',
                alpha=0.4, label='Neutral Line')
ax_main.set_xlabel('Date', fontsize=12, fontweight='bold')
ax_main.set_ylabel('Sentiment Score', fontsize=12, fontweight='bold')
ax_main.grid(True, alpha=0.3)

# Plot stock price on secondary axis
ax_stock.plot(stock_data['Date'], stock_data['Daily_Return'],
              marker='D', linestyle='-', linewidth=3, markersize=4,
              color='tab:purple', alpha=0.8, label='Daily Stock Returns')
ax_stock.set_ylabel('Daily Stock returns (₹)', color='tab:red',
                    fontsize=12, fontweight='bold')
ax_stock.tick_params(axis='y', labelcolor='tab:purple')

# Combine legends
lines1, labels1 = ax_main.get_legend_handles_labels()
lines2, labels2 = ax_stock.get_legend_handles_labels()
ax_main.legend(lines1 + lines2, labels1 + labels2,
               loc='upper left', bbox_to_anchor=(0.02, 0.98))

plt.title(f'All Daily Average Sentiment Types vs Stock Price\n'
          f'(Based on {daily_sentiment_averages["Article_Count"].sum()} total articles across {len(daily_sentiment_averages)} days)',
          fontsize=16, fontweight='bold', pad=20)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Create a summary statistics table
print(f"\n=== DETAILED SENTIMENT STATISTICS ===")
summary_stats = daily_sentiment_averages[sentiment_columns].describe()
print(summary_stats.round(4))

# Merge all data into a single CSV file
sentiment_output = daily_sentiment_averages.copy()
sentiment_output['Date'] = sentiment_output['Published Date'].dt.strftime(
    '%d-%m-%Y')
sentiment_output = sentiment_output.drop('Published Date', axis=1)

# Prepare stock data
stock_output = stock_data.copy()
stock_output['Date'] = stock_output['Date'].dt.strftime('%d-%m-%Y')

# Merge both datasets using outer join to keep all dates
combined_data = sentiment_output.merge(stock_output, on='Date', how='outer')

# Sort by date to maintain chronological order
combined_data['Date_temp'] = pd.to_datetime(
    combined_data['Date'], format='%d-%m-%Y')
combined_data = combined_data.sort_values('Date_temp').reset_index(drop=True)
combined_data = combined_data.drop('Date_temp', axis=1)

# Reorder columns to have Date first, then sentiment columns, then stock columns
stock_cols = [col for col in combined_data.columns if col not in [
    'Date'] + sentiment_columns + ['Article_Count']]
column_order = ['Date'] + sentiment_columns + ['Article_Count'] + stock_cols
combined_data = combined_data[column_order]

# Save to single CSV file
combined_data.to_csv('sentimentStockDataVADER.csv', index=False)

print(f"\n=== FILES CREATED ===")
print(f"- Daily sentiment averages: {len(sentiment_output)} days")
print(f"- Complete stock data: {len(stock_output)} days")
print(f"- Combined data saved to 'sentimentStockDataVADER.csv'")

# Correlation analysis (only for overlapping dates)
overlapping_data = combined_data.dropna()
if len(overlapping_data) > 0:
    print(f"\n=== CORRELATION ANALYSIS ===")
    print(f"Analysis based on {len(overlapping_data)} overlapping dates:")
    for sentiment_type in sentiment_columns:
        correlation = overlapping_data[sentiment_type].corr(
            overlapping_data['Daily_Return'])
        print(
            f"{sentiment_type} sentiment vs Stock price correlation: {correlation:.4f}")

    # Print strongest correlation
    correlations = {st: overlapping_data[st].corr(overlapping_data['Daily_Return'])
                    for st in sentiment_columns}
    strongest = max(correlations.items(), key=lambda x: abs(x[1]))
    print(f"\nStrongest correlation: {strongest[0]} ({strongest[1]:.4f})")
else:
    print("\nNo overlapping dates found for correlation analysis.")

# Display sample of the final combined data
print(f"\n=== SAMPLE OF COMBINED DATA ===")
print(combined_data.head(10).to_string())
print(f"\nShape of final dataset: {combined_data.shape}")
