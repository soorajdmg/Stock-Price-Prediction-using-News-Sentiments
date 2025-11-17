import yfinance as yf
import pandas as pd

ticker = "ADANIENT.NS"
data = yf.download(ticker, start="2024-12-29", end="2025-06-11", interval="1d")

data.reset_index(inplace=True)
data.to_csv("adaniMarketData.csv", index=False)

file = pd.read_csv("adaniMarketData.csv")
file = file.iloc[3:]
file = file[['Date', 'Close', 'High', 'Low', 'Open', 'Volume']]

file['Date'] = pd.to_datetime(file['Date']).dt.strftime('%d-%m-%Y')

file.to_csv("adaniMarketData.csv", index=False, header=[
            'Date', 'Close', 'High', 'Low', 'Open', 'Volume'])

print("Data saved to adaniMarketData.csv")
