import pandas as pd
import glob
import os


def concatenate_sentiment_files():
    file_pattern = os.path.join("./sentiments", "*SentimentBERT.csv")
    csv_files = glob.glob(file_pattern)

    if not csv_files:
        print("No files found matching the pattern given")
        return

    print(f"Found {len(csv_files)} files:")
    for file in csv_files:
        print(f"  - {file}")

    websitenames = {'bs': 'Business Standard', 'et': 'Economic Times', 'mc': 'Moneycontrol',
                    'it': 'India Today', 'nd': 'NDTV', 'ns': 'NSE India', 'ht': 'Hindustan Times', 'mt': 'Mint','hn': 'The Hindu'}
    dataframes = []
    for file in csv_files:
        try:
            website_initials = os.path.basename(
                file).replace("SentimentBERT.csv", "")
            df = pd.read_csv(file)
            df['Source Website'] = websitenames[website_initials]

            dataframes.append(df)
            print(f"Successfully loaded {file}: {len(df)} rows")

        except Exception as e:
            print(f"Error reading {file}: {str(e)}")

    if not dataframes:
        print("No valid CSV files were loaded.")
        return

    combined_df = pd.concat(dataframes, ignore_index=True)

    output_file = "sentimentBERT.csv"
    combined_df.to_csv(output_file, index=False)

    print(f"\nSuccessfully concatenated {len(dataframes)} files!")
    print(f"Combined dataset saved as '{output_file}'")
    print(f"Total rows: {len(combined_df)}")
    print(f"Columns: {list(combined_df.columns)}")

    print(f"\nDataset summary:")
    print(f"Shape: {combined_df.shape}")
    if 'source_website' in combined_df.columns:
        print(f"Sources distribution:")
        print(combined_df['source_website'].value_counts())


if __name__ == "__main__":
    concatenate_sentiment_files()
