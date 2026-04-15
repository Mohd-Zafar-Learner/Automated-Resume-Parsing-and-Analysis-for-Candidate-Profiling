import os
import pandas as pd

import docx
import pdfplumber

RESUME_FOLDER = "data/raw_resumes/"
OUTPUT_FOLDER = "outputs/"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

resume_data = []


# ----------------------------------------
# TEXT EXTRACTION FUNCTIONS
# ----------------------------------------

def extract_text_from_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs])


def extract_text_from_pdf(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text


# ----------------------------------------
# FIELD EXTRACTION
# ----------------------------------------

def extract_field(text, field_name):
    """
    Safely extracts value after 'Field:'.
    Prevents IndexError if ':' is missing.
    """
    for line in text.split("\n"):
        if line.lower().startswith(field_name.lower()):

            # If colon exists, extract safely
            if ":" in line:
                parts = line.split(":", 1)
                if len(parts) > 1:
                    return parts[1].strip()

            # Otherwise return Not Found
            return "Not Found"

    return "Not Found"


def extract_experience_years(exp_text):
    exp_text = exp_text.lower()

    if "fresher" in exp_text:
        return 0

    for word in exp_text.split():
        if word.isdigit():
            return int(word)

    return 0


# ----------------------------------------
# MAIN PARSER LOOP
# ----------------------------------------

resume_files = os.listdir(RESUME_FOLDER)
resume_id = 1

for file in resume_files:
    file_path = os.path.join(RESUME_FOLDER, file)

    # Extract text based on file type
    if file.endswith(".txt"):
        text = extract_text_from_txt(file_path)

    elif file.endswith(".docx"):
        text = extract_text_from_docx(file_path)

    elif file.endswith(".pdf"):
        text = extract_text_from_pdf(file_path)

    else:
        continue  # Skip unsupported files

    # Extract fields
    name = extract_field(text, "Name")
    education = extract_field(text, "Education")
    skills = extract_field(text, "Skills")
    experience = extract_field(text, "Experience")
    domain = extract_field(text, "Domain")

    # Skills count
    skills_list = skills.split(",")
    skills_count = len([s for s in skills_list if s.strip() != ""])

    # Experience conversion
    experience_years = extract_experience_years(experience)

    # Experience Level Category
    if experience_years == 0:
        exp_level = "Fresher"
    elif experience_years <= 3:
        exp_level = "1–3 Years"
    else:
        exp_level = "3+ Years"

    # Store record
    resume_data.append({
        "Resume_ID": f"R{resume_id:03d}",
        "Candidate_Name": name,
        "Education": education,
        "Skills": skills,
        "Skills_Count": skills_count,
        "Experience_Level": exp_level,
        "Experience_Years": experience_years,
        "Domain": domain,
        "Shortlisted": "No"
    })

    resume_id += 1


# ----------------------------------------
# SAVE OUTPUT CSV
# ----------------------------------------

df = pd.DataFrame(resume_data)

csv_path = os.path.join(OUTPUT_FOLDER, "parsed_resumes.csv")
df.to_csv(csv_path, index=False)

print("\n✅ Parsing Completed Successfully!")
print("📄 Parsed CSV Saved at:", csv_path)
print(df.head())



#--------------analyser.py-----------------
import pandas as pd
import statistics
import matplotlib.pyplot as plt

# ----------------------------------------
# Resume Analysis Project
# Automated Candidate Profiling
# ----------------------------------------

# Load the structured dataset
FILE_NAME = "outputs/parsed_resumes.csv"
df = pd.read_csv(FILE_NAME)

print("\n✅ Dataset Loaded Successfully!\n")
print(df.head())

# ----------------------------------------
# 1. Measures of Central Tendency
# ----------------------------------------

print("\n📌 Measures of Central Tendency (Skills Count)\n")

mean_skills = statistics.mean(df["Skills_Count"])
median_skills = statistics.median(df["Skills_Count"])
mode_domain = statistics.mode(df["Domain"])

print("Mean Skills Count   :", mean_skills)
print("Median Skills Count :", median_skills)
print("Most Common Domain  :", mode_domain)

# ----------------------------------------
# 2. Measures of Variability
# ----------------------------------------

print("\n📌 Measures of Variability (Skills Count)\n")

skills_range = max(df["Skills_Count"]) - min(df["Skills_Count"])
variance_skills = statistics.variance(df["Skills_Count"])
std_skills = statistics.stdev(df["Skills_Count"])

print("Range               :", skills_range)
print("Variance            :", variance_skills)
print("Standard Deviation  :", std_skills)

# ----------------------------------------
# 3. Graphical Representations
# ----------------------------------------

print("\n📊 Generating Charts...\n")

# Chart 1: Histogram of Skills Count
plt.figure()
plt.hist(df["Skills_Count"])
plt.title("Histogram of Skills Count")
plt.xlabel("Number of Skills")
plt.ylabel("Number of Candidates")
plt.savefig("results/charts/skills_histogram.png")

plt.show()

# Chart 2: Pie Chart of Domain Distribution
plt.figure()
domain_counts = df["Domain"].value_counts()
plt.pie(domain_counts, labels=domain_counts.index, autopct="%1.1f%%")
plt.title("Domain Distribution of Candidates")
plt.savefig("results/charts/domain_piechart.png")
plt.show()

# Chart 3: Bar Chart of Experience Level
plt.figure()
experience_counts = df["Experience_Level"].value_counts()
experience_counts.plot(kind="bar")
plt.title("Experience Level Distribution")
plt.xlabel("Experience Level")
plt.ylabel("Number of Candidates")
plt.savefig("results/charts/experience_barchart.png")
plt.show()

print("✅ Charts Saved Successfully!")

# ----------------------------------------
# 4. Candidate Shortlisting (Post-Analysis)
# ----------------------------------------

print("\n⭐ Shortlisting Candidates...\n")

# Shortlist Rule: Skills >= 5 OR Experience >= 2 years
shortlisted = df[(df["Skills_Count"] >= 5) | (df["Experience_Years"] >= 2)]

# Mark shortlisted in dataset
df["Shortlisted"] = df["Resume_ID"].isin(shortlisted["Resume_ID"]).map(
    {True: "Yes", False: "No"}
)

# Save updated CSV
df.to_csv("outputs/final_candidate_profiles.csv", index=False)

print("✅ Shortlisting Completed!")
print("\n📌 Shortlisted Candidates:\n")
print(shortlisted[["Candidate_Name", "Skills_Count", "Experience_Level", "Domain"]])

print("\n📄 Final Updated File Saved as: final_candidate_profiles.csv")


#-------------------------
#   CSV to PDF converter
#-------------------------

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet


def csv_to_pdf(csv_file, pdf_file):
    # Load CSV
    df = pd.read_csv(csv_file)

    # Create PDF Document
    doc = SimpleDocTemplate(pdf_file, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph("Final Candidate Profiling Report", styles["Title"]))
    story.append(Spacer(1, 12))

    # Convert DataFrame to Table
    data = [df.columns.tolist()] + df.values.tolist()

    table = Table(data)

    # Table Styling
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))

    story.append(table)

    # Build PDF
    doc.build(story)

    print("✅ PDF Report Generated Successfully:", pdf_file)


# Convert Final CSV into PDF
csv_to_pdf(
    "outputs/final_candidate_profiles.csv",
    "outputs/final_candidate_profiles.pdf"
)

#------------------main.py--------------

import os

print("\n🚀 Starting Full Resume Data Science Pipeline...\n")

# Step 1: Run Parser
print("📌 Step 1: Running Resume Parser...\n")
os.system("python scripts/parser.py")

# Step 2: Run Analysis
print("\n📌 Step 2: Running Data Analysis & Charts...\n")
os.system("python scripts/analysis.py")

print("\n✅ Pipeline Completed Successfully!")
print("📄 Output Files Generated:")
print("   - parsed_resumes.csv")
print("   - final_candidate_profiles.csv")
print("   - skills_histogram.png")
print("   - domain_piechart.png")
print("   - experience_barchart.png")
print("   - final_candidate_profiles.pdf (if enabled)")