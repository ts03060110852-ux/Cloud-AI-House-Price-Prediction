
import pandas as pd
import numpy as np
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

print("========================================")
print(" PAKISTAN HOUSE PRICE PREDICTION MODEL")
print("========================================")

# 1. Load cleaned dataset
df = pd.read_csv("dataset/cleaned_house_prices.csv")

print("\nDataset Loaded:", df.shape)

# 2. Define input features and target
features = [
    "location",
    "city",
    "baths",
    "purpose",
    "bedrooms",
    "Area_in_Marla"
]

X = df[features]
y = df["price"]

# 3. Identify categorical and numerical columns
categorical_features = ["location", "city", "purpose"]

numerical_features = [
    "baths",
    "bedrooms",
    "Area_in_Marla"
]

# 4. Preprocessing
preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(
                handle_unknown="infrequent_if_exist",
                min_frequency=10
            ),
            categorical_features
        ),
        (
            "numerical",
            "passthrough",
            numerical_features
        )
    ]
)

# 5. Create Random Forest model
random_forest = RandomForestRegressor(
    n_estimators=200,
    max_depth=20,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

# 6. Create complete ML pipeline
model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("regressor", random_forest)
    ]
)

# 7. Split dataset into training and testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))

# 8. Train model
print("\nTraining Random Forest Model...")
model.fit(X_train, y_train)

print("Model Training Completed!")

# 9. Make predictions
predictions = model.predict(X_test)

# 10. Evaluate model
mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))
r2 = r2_score(y_test, predictions)

print("\n========== MODEL EVALUATION ==========")

print(f"MAE  : PKR {mae:,.2f}")
print(f"RMSE : PKR {rmse:,.2f}")
print(f"R2 Score: {r2:.4f}")
print(f"R2 Percentage: {r2 * 100:.2f}%")

# 11. Save trained model
os.makedirs("model", exist_ok=True)

joblib.dump(model, "model/house_price_model.pkl")

print("\n========================================")
print("MODEL SAVED SUCCESSFULLY!")
print("Location: model/house_price_model.pkl")
print("========================================")
