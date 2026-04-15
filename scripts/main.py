import subprocess

print("\n🚀 Starting Full Resume Data Science Pipeline...\n")

# Step 1: Run Parser

print("📌 Step 1: Running Resume Parser...\n")

try:
    subprocess.run(["python", "scripts/parser.py"], check=True)
    print("\n✅ Resume Parsing Completed Successfully!\n")
except subprocess.CalledProcessError:
    print("\n❌ Error occurred while running parser.py")
    exit()

# Run Analysis + ML + Charts

print("📌 Step 2: Running Data Analysis, ML Model & Charts...\n")

try:
    subprocess.run(["python", "scripts/analysis.py"], check=True)
    print("\n✅ Data Analysis & ML Completed Successfully!\n")
except subprocess.CalledProcessError:
    print("\n❌ Error occurred while running analysis.py")
    exit()

# Final Output Summary

print("\n🎉 FULL PIPELINE EXECUTED SUCCESSFULLY!")

print("\n📂 Files Generated:")

print("✅ outputs/parsed_resumes.csv")
print("✅ outputs/final_candidate_profiles.xlsx")
print("✅ outputs/ml_shortlisted_candidates.xlsx")

print("\n📊 Charts Generated (results/charts/):")
print("✅ skills_histogram.png")
print("✅ domain_piechart.png")
print("✅ experience_barchart.png")
print("✅ internship_piechart.png")

print("\n🤖 Machine Learning Model Applied Successfully!")
print("⭐ Candidate Profiling & Shortlisting Completed!\n")