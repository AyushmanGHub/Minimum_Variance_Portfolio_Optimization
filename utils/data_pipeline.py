import yfinance as yf
import pandas as pd
import os
from datetime import timedelta


def download_and_update_stock_data(
    resource_folder,
    ticker,
    common_name,
    start="2000-01-01",
    end=None,
    interval="1d",
    overlap_days=10
):
    """
    Download/update stock data from Yahoo Finance.

    Features:
    - If file does NOT exist:
        -> downloads full data

    - If file EXISTS:
        -> reads existing CSV
        -> downloads only recent data
        -> overlaps few previous days for validation
        -> removes duplicates
        -> updates CSV
        -> prints number of new rows added
    """

    # Create resource folder
    os.makedirs(resource_folder, exist_ok=True)

    # File path
    file_name = f"{common_name}_data.csv"
    file_path = os.path.join(resource_folder, file_name)

    # CASE 1: FILE EXISTS
    if os.path.exists(file_path):

        print(f"\nExisting file found: {file_path}")
        old_df = pd.read_csv(file_path) # Load old data
        old_df["Date"] = pd.to_datetime(old_df["Date"]) # Convert Date column
        old_row_count = len(old_df) # Old row count
        last_date = old_df["Date"].max() 

        # Start downloading a few days before
        download_start = (
            last_date - timedelta(days=overlap_days)
        ).strftime("%Y-%m-%d")

        print(f"Updating from: {download_start}")

        # Download latest data
        new_df = yf.download(
            ticker,
            start=download_start,
            end=end,
            interval=interval,
            auto_adjust=False,
            progress=False
        )

        # Clean columns
        if isinstance(new_df.columns, pd.MultiIndex):
            new_df.columns = new_df.columns.get_level_values(0)

        new_df.columns.name = None
        new_df.reset_index(inplace=True) # Reset index
        new_df["Date"] = pd.to_datetime(new_df["Date"]) # Convert Date

        combined_df = pd.concat([old_df, new_df], ignore_index=True) # Merge dataframes
        combined_df.drop_duplicates(subset=["Date"], keep="last", inplace=True) # Remove duplicate dates
        combined_df.sort_values(by="Date", inplace=True) # Sort by date
        combined_df.reset_index(drop=True, inplace=True)  # Reset index
        new_row_count = len(combined_df) # New row count
        rows_added = new_row_count - old_row_count # How many rows added
        combined_df.to_csv(file_path, index=False) # Save updated file
        start_date = combined_df["Date"].min() # Date range
        end_date = combined_df["Date"].max()

        print(f"Updated successfully: {file_path}")
        print(f"Previous Rows : {old_row_count}")
        print(f"Current Rows  : {new_row_count}")
        print(f"New Rows Added: {rows_added}")
        print(f"Shape         : {combined_df.shape}")
        print(f"Data Range    : {start_date} --> {end_date}")

        return combined_df

    # CASE 2: FILE DOES NOT EXIST
    else:

        print(f"\nNo existing file found.")
        print(f"Downloading full data for {ticker}")

        # Download full data
        df = yf.download(
            ticker,
            start=start,
            end=end,
            interval=interval,
            auto_adjust=False,
            progress=False
        )

        # Clean columns
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df.columns.name = None
        df.reset_index(inplace=True)  # Reset index
        df.to_csv(file_path, index=False) # Save CSV

        # Date range
        start_date = df["Date"].min()
        end_date = df["Date"].max()

        print(f"Saved successfully: {file_path}")
        print(f"Rows Downloaded: {len(df)}")
        print(f"Shape          : {df.shape}")
        print(f"Data Range     : {start_date} --> {end_date}")
        return df


# # Example
# df = download_and_update_stock_data(
#     resource_folder="resources",
#     ticker="GC=F",
#     common_name="gold",
#     start="2000-01-01"
# )
# df.tail()


############################################################################

def create_price_matrix(
    raw_data_path,
    final_data_path,
    output_file_name="price_matrix.csv",
    price_column="Close"
):
    """
    Create a master price matrix from all stock CSV files.
    ---------------------- Parameters ----------------------
    raw_data_path : str - Folder containing individual stock CSV files
    final_data_path : str - Folder where final merged CSV will be saved
    output_file_name : str - Final output CSV name
    price_column : str - Column to use (Close / Adj Close)

    ------ Output ------
    Date | stock1 | stock2 | stock3 ...
    """

    os.makedirs(final_data_path, exist_ok=True)
    all_dataframes = []

    # Read all csv files
    for file in os.listdir(raw_data_path):

        if file.endswith(".csv"):
            file_path = os.path.join(raw_data_path, file)

            try:
                df = pd.read_csv(file_path) # Read CSV
                if df.empty:   # Skip empty files
                    print(f"Skipped Empty File: {file}")
                    continue

                df["Date"] = pd.to_datetime(df["Date"]) # Convert Date column
                stock_name = file.replace("_data.csv", "") # Stock name from filename
                df = df[["Date", price_column]] # Keep only Date + price column                
                df.rename( # Rename column
                    columns={price_column: stock_name},
                    inplace=True
                )
                all_dataframes.append(df)
                print(f"Loaded: {stock_name}")

            except Exception as e:
                print(f"Failed: {file}")
                print(e)

    # Check if files loaded
    if len(all_dataframes) == 0:
        raise ValueError("No valid CSV files found.")
    
    master_df = all_dataframes[0] # Merge all dataframes
    for df in all_dataframes[1:]:
        master_df = pd.merge(
            master_df,
            df,
            on="Date",
            how="outer"
        )

    master_df.sort_values(by="Date", inplace=True) # Sort by Date
    master_df.reset_index(drop=True, inplace=True) # Reset index

    output_path = os.path.join(   
        final_data_path,
        output_file_name
    )

    master_df.to_csv(output_path, index=False) # Save final CSV

    # Print summary
    print("\n===================================")
    print("Full Price Data for all 120 Assets")
    print("===================================")
    print(f"Saved File : {output_path}")
    print(f"Shape      : {master_df.shape}")
    print(f"Start Date : {master_df['Date'].min()}")
    print(f"End Date   : {master_df['Date'].max()}")
    return master_df


# # Example Usage
# master_df = create_price_matrix(
#     raw_data_path="resources/RawData",
#     final_data_path="resources",
#     output_file_name="AssetPrices.csv",
#     price_column="Close"
# )