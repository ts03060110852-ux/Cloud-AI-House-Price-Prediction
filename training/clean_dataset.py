
import pandas as pd

# Load original dataset
df = pd.read_csv("dataset/house_prices.csv")

print("Original Dataset Shape:", df.shape)

# Remove duplicate records
df = df.drop_duplicates()

# Remove rows with missing values in important columns
required_columns = [
    "price",
    "location",
    "city",
    "baths",
    "purpose",
    "bedrooms",
    "Area_in_Marla"
]

df = df.dropna(subset=required_columns)

# Convert numeric columns
numeric_columns = ["price", "baths", "bedrooms", "Area_in_Marla"]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Remove invalid numeric values
df = df.dropna(subset=numeric_columns)

# Remove invalid prices and areas
df = df[
    (df["price"] > 0) &
    (df["Area_in_Marla"] > 0) &
    (df["bedrooms"] >= 0) &
    (df["baths"] >= 0)
]

# Normalize text columns
for col in ["location", "city", "purpose"]:
    df[col] = df[col].astype(str).str.strip()

# Save cleaned dataset
df.to_csv("dataset/cleaned_house_prices.csv", index=False)

print("\n========== CLEANING COMPLETE ==========")
print("Cleaned Dataset Shape:", df.shape)
print("\nMissing Values:")
print(df.isnull().sum())
print("\nPurpose Categories:")
print(df["purpose"].value_counts())
print("\nCity Categories:")
print(df["city"].value_counts().head(15))
print("\nCleaned Dataset Saved Successfully!")
