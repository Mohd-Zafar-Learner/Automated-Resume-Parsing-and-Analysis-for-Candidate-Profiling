import pandas as pd
import statistics
import matplotlib.pyplot as plt
import os

# ML Imports
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# Setup

FILE_NAME = "outputs/parsed_resumes.csv"

os.makedirs("results/charts", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

# Load Dataset

df = pd.read_csv(FILE_NAME)

print("\n✅ Dataset Loaded Successfully!\n")
print(df.head())

# Ensure numeric
df["Projects_Completed"] = pd.to_numeric(
    df["Projects_Completed"], errors="coerce"
).fillna(0)

# 1. Central Tendency

print("\n📌 Measures of Central Tendency\n")

print("Mean Skills:", statistics.mean(df["Skills_Count"]))
print("Median Skills:", statistics.median(df["Skills_Count"]))
print("Mode Domain:", statistics.mode(df["Domain"]))

# 2. Variability

print("\n📌 Measures of Variability\n")

print("Range:", max(df["Skills_Count"]) - min(df["Skills_Count"]))
print("Variance:", statistics.variance(df["Skills_Count"]))
print("Std Dev:", statistics.stdev(df["Skills_Count"]))

# 3. Charts

print("\n📊 Generating Charts...\n")

plt.figure()
plt.hist(df["Skills_Count"])
plt.title("Skills Distribution")
plt.savefig("results/charts/skills_histogram.png")

plt.figure()
df["Domain"].value_counts().plot.pie(autopct="%1.1f%%")
plt.title("Domain Distribution")
plt.savefig("results/charts/domain_piechart.png")

plt.figure()
df["Experience_Level"].value_counts().plot.bar()
plt.title("Experience Level")
plt.savefig("results/charts/experience_barchart.png")

plt.figure()
df["Internship"].value_counts().plot.pie(autopct="%1.1f%%")
plt.title("Internship Distribution")
plt.savefig("results/charts/internship_piechart.png")

print("✅ Charts Done")

# 4. Rule-Based Shortlisting

print("\n⭐ Rule-Based Shortlisting...\n")

shortlisted = df[
    (df["Skills_Count"] >= 6) |
    (df["Experience_Years"] >= 3) |
    (df["Internship"].str.lower() == "yes") |
    (df["Certifications"].str.lower() != "none") |
    (df["Projects_Completed"] >= 3)
]

df["Shortlisted"] = df["Resume_ID"].isin(shortlisted["Resume_ID"]).map(
    {True: "Yes", False: "No"}
)

print("✅ Rule-Based Done")

# 5. ML SECTION (FIXED)

print("\n🤖 ML Model Running...\n")

# Convert categorical
df["Internship"] = df["Internship"].str.lower().map({"yes": 1, "no": 0}).fillna(0)

df["Certifications"] = df["Certifications"].apply(
    lambda x: 0 if str(x).lower() == "none" else 1
)

# Balanced Target (IMPORTANT FIX)
df["Target"] = (
    ((df["Skills_Count"] >= 6) & (df["Projects_Completed"] >= 3)) |
    ((df["Experience_Years"] >= 3) & (df["Internship"] == 1))
).astype(int)

# Check distribution
print("\nTarget Distribution:\n", df["Target"].value_counts())

# Safety check
if df["Target"].nunique() < 2:
    print("\n❌ Not enough class variation. Adjust rules.")
    exit()

# Features
X = df[[
    "Skills_Count",
    "Experience_Years",
    "Projects_Completed",
    "Internship",
    "Certifications"
]]

y = df["Target"]

# Train/Test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Model
model = LogisticRegression()
model.fit(X_train, y_train)

# Accuracy
y_pred = model.predict(X_test)
print("🎯 Accuracy:", accuracy_score(y_test, y_pred))

# Predictions
df["ML_Shortlisted"] = model.predict(X)
df["ML_Shortlisted"] = df["ML_Shortlisted"].map({1: "Yes", 0: "No"})

print("✅ ML Done")

# 6. Export

print("\n📊 Saving Outputs...\n")

df.to_excel("outputs/final_candidate_profiles.xlsx", index=False)

df[df["ML_Shortlisted"] == "Yes"].to_excel(
    "outputs/ml_shortlisted_candidates.xlsx", index=False
)

print("✅ Files Saved")

print("\n🎉 DONE SUCCESSFULLY!")