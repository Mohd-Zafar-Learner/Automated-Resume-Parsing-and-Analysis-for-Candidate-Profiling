import os
import pandas as pd

RESUME_FOLDER = "data/text_resumes/"
OUTPUT_FOLDER = "outputs/"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

resume_data = []

# BASIC FIELD EXTRACTION 
# Example: Name: Rahul Sharma

def extract_field(text, field_name):
    for line in text.split("\n"):
        if line.strip().lower().startswith(field_name.lower()):
            if ":" in line:
                return line.split(":", 1)[1].strip()
    return "Not Found"

# SECTION EXTRACTION (Bullet Skills)
# Example:
# Skills:
# - Python
# - SQL

def extract_skills(text):
    lines = text.split("\n")
    skills = []
    capture = False

    for line in lines:
        if line.strip().lower().startswith("skills"):
            capture = True
            continue

        if capture:
            # Stop when next section begins
            if line.strip().lower().startswith(
                ("experience", "education", "domain", "certifications",
                 "projects", "internship", "location")
            ):
                break

            if line.strip().startswith("-"):
                skills.append(line.replace("-", "").strip())

    return ", ".join(skills) if skills else "Not Found"

# EXPERIENCE EXTRACTION (Next Line)
# Example:
# Experience:
# 2 Years

def extract_experience(text):
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.strip().lower().startswith("experience"):
            if i + 1 < len(lines):
                return lines[i + 1].strip()
    return "0 Years"


def extract_experience_years(exp_text):
    for word in exp_text.split():
        if word.isdigit():
            return int(word)
    return 0

# CERTIFICATIONS EXTRACTION (Next Line)

def extract_certifications(text):
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.strip().lower().startswith("certifications"):
            if i + 1 < len(lines):
                return lines[i + 1].strip()
    return "Not Found"

# MAIN PARSER LOOP

resume_files = os.listdir(RESUME_FOLDER)
resume_id = 1

print("\n🚀 Parsing Resumes...\n")

for file in resume_files:

    if not file.endswith(".txt"):
        continue

    file_path = os.path.join(RESUME_FOLDER, file)

    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Extract Candidate Fields
    name = extract_field(text, "Name")
    education = extract_field(text, "Education")
    domain = extract_field(text, "Domain")

    skills = extract_skills(text)
    experience = extract_experience(text)

    certifications = extract_certifications(text)
    projects = extract_field(text, "Projects Completed")
    internship = extract_field(text, "Internship")
    location = extract_field(text, "Location")

    # Skills Count
    if skills != "Not Found":
        skills_count = len(skills.split(","))
    else:
        skills_count = 0

    # Experience Conversion
    experience_years = extract_experience_years(experience)

    # Experience Level Category
    if experience_years == 0:
        exp_level = "Fresher"
    elif experience_years <= 3:
        exp_level = "1–3 Years"
    else:
        exp_level = "3+ Years"

    # Store Record
    resume_data.append({
        "Resume_ID": f"R{resume_id:04d}",
        "Candidate_Name": name,
        "Education": education,
        "Domain": domain,
        "Skills": skills,
        "Skills_Count": skills_count,
        "Experience_Years": experience_years,
        "Experience_Level": exp_level,
        "Certifications": certifications,
        "Projects_Completed": projects,
        "Internship": internship,
        "Location": location
    })

    resume_id += 1

# SAVE OUTPUT CSV

df = pd.DataFrame(resume_data)

csv_path = os.path.join(OUTPUT_FOLDER, "parsed_resumes.csv")
df.to_csv(csv_path, index=False)

print("\n✅ Parsing Completed Successfully!")
print("📄 Parsed CSV Saved at:", csv_path)
print("\nPreview:\n")
print(df.head())