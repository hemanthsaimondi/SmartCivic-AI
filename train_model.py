
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report

# Step 1: Load dataset
data = pd.read_csv("complaint_data.csv")

print("Dataset loaded successfully!")
print(data.head())

# Step 2: Separate input and output
X = data["description"]
y = data["category"]

# Step 3: Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Step 4: Create AI model
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", MultinomialNB())
])

# Step 5: Train AI model
model.fit(X_train, y_train)

print("\nAI model training completed!")

# Step 6: Test AI model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("\nModel Accuracy:", accuracy * 100, "%")

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    zero_division=0
))

# Step 7: Save trained model
joblib.dump(model, "complaint_model.pkl")

print("\nAI model saved successfully!")

# Step 8: Try a new complaint
new_complaint = [
    "Street lights are not working in my area"
]

result = model.predict(new_complaint)

print("\nNew Complaint:", new_complaint[0])
print("Predicted Category:", result[0])
