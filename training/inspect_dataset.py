
import pandas as pd

# Load Pakistan house price dataset
file_path = "dataset/house_prices.csv"

df = pd.read_csv(file_path)

print("\n========== DATASET INFORMATION ==========")

# Total rows and columns
print("\nDataset Shape:")
print(df.shape)

# Column names
print("\nDataset Columns:")
print(df.columns.tolist())

# First five records
print("\nFirst 5 Records:")
print(df.head().to_string())

# Data types
print("\nColumn Data Types:")
print(df.dtypes)

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Dataset information
print("\nDataset Information:")
df.info()

print("\n========== COMPLETE COLUMN LIST ==========")
print(df.columns.tolist())

print("\n========== FIRST 10 RECORDS ==========")
print(df.head(10).to_string())

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== DUPLICATE RECORDS ==========")
print(df.duplicated().sum())

print("\n========== PRICE STATISTICS ==========")
print(df["price"].describe())