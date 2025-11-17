import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Read the CSV files
df = pd.read_csv('sentimentBERT.csv')
adani_df = pd.read_csv('../adaniMarketData.csv')

# Calculate daily averages for sentiment data
daily_sentiment_averages = df.groupby('Published Date').agg({
    'Compound': 'mean',
    'Positive': 'mean',
    'Negative': 'mean',
    'Neutral': 'mean'
}).reset_index()

# Round sentiment values to 4 decimal places
sentiment_columns = ['Compound', 'Positive', 'Negative', 'Neutral']
for col in sentiment_columns:
    daily_sentiment_averages[col] = daily_sentiment_averages[col].round(4)

# Process stock data - keep all original data and add average
stock_data = adani_df.copy()
stock_data['Average_Stock_Price'] = (stock_data['Open'] + stock_data['Close'] + 
                                   stock_data['High'] + stock_data['Low']) / 4
stock_data['Average_Stock_Price'] = stock_data['Average_Stock_Price'].round(2)

# Convert date columns to datetime format
daily_sentiment_averages['Published Date'] = pd.to_datetime(
    daily_sentiment_averages['Published Date'], format='%d-%m-%Y')
stock_data['Date'] = pd.to_datetime(stock_data['Date'], format='%d-%m-%Y')

# Display data summaries
print(f"Sentiment data summary:")
print(f"Total sentiment dates: {len(daily_sentiment_averages)}")
print(f"Date range: {daily_sentiment_averages['Published Date'].min().strftime('%d-%m-%Y')} to {daily_sentiment_averages['Published Date'].max().strftime('%d-%m-%Y')}")
print(f"Average compound sentiment: {daily_sentiment_averages['Compound'].mean():.4f}")
print(f"Average positive sentiment: {daily_sentiment_averages['Positive'].mean():.4f}")
print(f"Average negative sentiment: {daily_sentiment_averages['Negative'].mean():.4f}")

print(f"\nStock data summary:")
print(f"Total stock dates: {len(stock_data)}")
print(f"Date range: {stock_data['Date'].min().strftime('%d-%m-%Y')} to {stock_data['Date'].max().strftime('%d-%m-%Y')}")
print(f"Average stock price: ₹{stock_data['Average_Stock_Price'].mean():.2f}")

# Sort data by date to ensure continuous day-to-day plotting
daily_sentiment_averages = daily_sentiment_averages.sort_values('Published Date').reset_index(drop=True)
stock_data = stock_data.sort_values('Date').reset_index(drop=True)

# Create subplots with 3 rows and 1 column for different sentiment types
fig, axes = plt.subplots(3, 1, figsize=(16, 18))
fig.suptitle('Daily Sentiment Analysis vs Average Stock Price', fontsize=20, fontweight='bold', y=0.98)

# Define colors
color_stock = 'tab:red'
sentiment_colors = {
    'Compound': 'tab:blue',
    'Positive': 'tab:green', 
    'Negative': 'tab:orange'
}

# Plot 1: Compound Sentiment vs Stock Price
ax1 = axes[0]
ax1_twin = ax1.twinx()

# Plot compound sentiment
ax1.plot(daily_sentiment_averages['Published Date'], daily_sentiment_averages['Compound'], 
         marker='o', linestyle='-', linewidth=2, markersize=3, 
         color=sentiment_colors['Compound'], alpha=0.8, label='Average Compound Sentiment')
ax1.axhline(y=0, color=sentiment_colors['Compound'], linestyle='--', alpha=0.3, label='Neutral Line')
ax1.set_xlabel('Date', fontsize=12, fontweight='bold')
ax1.set_ylabel('Compound Sentiment Score', color=sentiment_colors['Compound'], fontsize=12, fontweight='bold')
ax1.tick_params(axis='y', labelcolor=sentiment_colors['Compound'])
ax1.grid(True, alpha=0.3)

# Plot stock price
ax1_twin.plot(stock_data['Date'], stock_data['Average_Stock_Price'], 
              marker='s', linestyle='-', linewidth=2, markersize=3, 
              color=color_stock, alpha=0.8, label='Average Stock Price')
ax1_twin.set_ylabel('Average Stock Price (₹)', color=color_stock, fontsize=12, fontweight='bold')
ax1_twin.tick_params(axis='y', labelcolor=color_stock)

# Combine legends
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax1_twin.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left', bbox_to_anchor=(0.02, 0.98))
ax1.set_title('Compound Sentiment vs Stock Price', fontsize=14, fontweight='bold', pad=15)

# Plot 2: Positive Sentiment vs Stock Price
ax2 = axes[1]
ax2_twin = ax2.twinx()

# Plot positive sentiment
ax2.plot(daily_sentiment_averages['Published Date'], daily_sentiment_averages['Positive'], 
         marker='o', linestyle='-', linewidth=2, markersize=3, 
         color=sentiment_colors['Positive'], alpha=0.8, label='Average Positive Sentiment')
ax2.set_xlabel('Date', fontsize=12, fontweight='bold')
ax2.set_ylabel('Positive Sentiment Score', color=sentiment_colors['Positive'], fontsize=12, fontweight='bold')
ax2.tick_params(axis='y', labelcolor=sentiment_colors['Positive'])
ax2.grid(True, alpha=0.3)

# Plot stock price
ax2_twin.plot(stock_data['Date'], stock_data['Average_Stock_Price'], 
              marker='s', linestyle='-', linewidth=2, markersize=3, 
              color=color_stock, alpha=0.8, label='Average Stock Price')
ax2_twin.set_ylabel('Average Stock Price (₹)', color=color_stock, fontsize=12, fontweight='bold')
ax2_twin.tick_params(axis='y', labelcolor=color_stock)

# Combine legends
lines1, labels1 = ax2.get_legend_handles_labels()
lines2, labels2 = ax2_twin.get_legend_handles_labels()
ax2.legend(lines1 + lines2, labels1 + labels2, loc='upper left', bbox_to_anchor=(0.02, 0.98))
ax2.set_title('Positive Sentiment vs Stock Price', fontsize=14, fontweight='bold', pad=15)

# Plot 3: Negative Sentiment vs Stock Price
ax3 = axes[2]
ax3_twin = ax3.twinx()

# Plot negative sentiment
ax3.plot(daily_sentiment_averages['Published Date'], daily_sentiment_averages['Negative'], 
         marker='o', linestyle='-', linewidth=2, markersize=3, 
         color=sentiment_colors['Negative'], alpha=0.8, label='Average Negative Sentiment')
ax3.set_xlabel('Date', fontsize=12, fontweight='bold')
ax3.set_ylabel('Negative Sentiment Score', color=sentiment_colors['Negative'], fontsize=12, fontweight='bold')
ax3.tick_params(axis='y', labelcolor=sentiment_colors['Negative'])
ax3.grid(True, alpha=0.3)

# Plot stock price
ax3_twin.plot(stock_data['Date'], stock_data['Average_Stock_Price'], 
              marker='s', linestyle='-', linewidth=2, markersize=3, 
              color=color_stock, alpha=0.8, label='Average Stock Price')
ax3_twin.set_ylabel('Average Stock Price (₹)', color=color_stock, fontsize=12, fontweight='bold')
ax3_twin.tick_params(axis='y', labelcolor=color_stock)

# Combine legends
lines1, labels1 = ax3.get_legend_handles_labels()
lines2, labels2 = ax3_twin.get_legend_handles_labels()
ax3.legend(lines1 + lines2, labels1 + labels2, loc='upper left', bbox_to_anchor=(0.02, 0.98))
ax3.set_title('Negative Sentiment vs Stock Price', fontsize=14, fontweight='bold', pad=15)

# Format x-axis dates for all subplots
for ax in axes:
    ax.tick_params(axis='x', rotation=45)

plt.tight_layout()
plt.show()

# Additional plot: All sentiments together vs stock price
fig2, ax_main = plt.subplots(figsize=(16, 10))
ax_stock = ax_main.twinx()

# Plot all sentiment types on the same axis
ax_main.plot(daily_sentiment_averages['Published Date'], daily_sentiment_averages['Compound'], 
             marker='o', linestyle='-', linewidth=2, markersize=3, 
             color=sentiment_colors['Compound'], alpha=0.8, label='Compound Sentiment')
ax_main.plot(daily_sentiment_averages['Published Date'], daily_sentiment_averages['Positive'], 
             marker='^', linestyle='-', linewidth=2, markersize=3, 
             color=sentiment_colors['Positive'], alpha=0.8, label='Positive Sentiment')
ax_main.plot(daily_sentiment_averages['Published Date'], daily_sentiment_averages['Negative'], 
             marker='v', linestyle='-', linewidth=2, markersize=3, 
             color=sentiment_colors['Negative'], alpha=0.8, label='Negative Sentiment')

ax_main.axhline(y=0, color='gray', linestyle='--', alpha=0.3, label='Neutral Line')
ax_main.set_xlabel('Date', fontsize=12, fontweight='bold')
ax_main.set_ylabel('Sentiment Score', fontsize=12, fontweight='bold')
ax_main.grid(True, alpha=0.3)

# Plot stock price on secondary axis
ax_stock.plot(stock_data['Date'], stock_data['Average_Stock_Price'], 
              marker='s', linestyle='-', linewidth=3, markersize=4, 
              color=color_stock, alpha=0.8, label='Average Stock Price')
ax_stock.set_ylabel('Average Stock Price (₹)', color=color_stock, fontsize=12, fontweight='bold')
ax_stock.tick_params(axis='y', labelcolor=color_stock)

# Combine legends
lines1, labels1 = ax_main.get_legend_handles_labels()
lines2, labels2 = ax_stock.get_legend_handles_labels()
ax_main.legend(lines1 + lines2, labels1 + labels2, loc='upper left', bbox_to_anchor=(0.02, 0.98))

plt.title('All Sentiment Types vs Average Stock Price', fontsize=16, fontweight='bold', pad=20)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Merge all data into a single CSV file
# Prepare sentiment data
sentiment_output = daily_sentiment_averages.copy()
sentiment_output['Date'] = sentiment_output['Published Date'].dt.strftime('%d-%m-%Y')
sentiment_output = sentiment_output.drop('Published Date', axis=1)

# Prepare stock data
stock_output = stock_data.copy()
stock_output['Date'] = stock_output['Date'].dt.strftime('%d-%m-%Y')

# Merge both datasets using outer join to keep all dates
combined_data = sentiment_output.merge(stock_output, on='Date', how='outer')

# Sort by date to maintain chronological order
combined_data['Date_temp'] = pd.to_datetime(combined_data['Date'], format='%d-%m-%Y')
combined_data = combined_data.sort_values('Date_temp').reset_index(drop=True)
combined_data = combined_data.drop('Date_temp', axis=1)

# Reorder columns to have Date first, then sentiment columns, then stock columns
sentiment_cols = ['Compound', 'Positive', 'Negative', 'Neutral']
stock_cols = [col for col in combined_data.columns if col not in ['Date'] + sentiment_cols]
column_order = ['Date'] + sentiment_cols + stock_cols
combined_data = combined_data[column_order]

# Save to single CSV file
combined_data.to_csv('sentimentStockDataBERT.csv', index=False)

print(f"\nFiles created successfully!")
print(f"- Average sentiment data: {len(sentiment_output)} rows")
print(f"- Complete stock data: {len(stock_output)} rows")
print(f"- Combined data saved to 'sentimentStockData.csv'")

# Print correlation analysis
print(f"\nCorrelation Analysis:")
print(f"Compound sentiment vs Stock price correlation: {combined_data['Compound'].corr(combined_data['Average_Stock_Price']):.4f}")
print(f"Positive sentiment vs Stock price correlation: {combined_data['Positive'].corr(combined_data['Average_Stock_Price']):.4f}")
print(f"Negative sentiment vs Stock price correlation: {combined_data['Negative'].corr(combined_data['Average_Stock_Price']):.4f}")