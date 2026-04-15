# -----------------------------
# Not part of program
# -----------------------------

import os
import docx
import pdfplumber

# Input folder (where PDFs/DOCX are stored)
INPUT_FOLDER = "data/raw_resumes/"

# Output folder (TXT resumes will be saved here)
OUTPUT_FOLDER = "data/text_resumes/"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)


# -----------------------------
# Extract Text from DOCX
# -----------------------------
def docx_to_text(file_path):
    doc = docx.Document(file_path)
    return "\n".join([p.text for p in doc.paragraphs])


# -----------------------------
# Extract Text from PDF
# -----------------------------
def pdf_to_text(file_path):
    text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


# -----------------------------
# Convert All Files
# -----------------------------
print("\n🚀 Converting Resumes to TXT...\n")

for file in os.listdir(INPUT_FOLDER):
    file_path = os.path.join(INPUT_FOLDER, file)

    try:
        if file.endswith(".pdf"):
            print("📌 Extracting from PDF:", file)
            text = pdf_to_text(file_path)

        elif file.endswith(".docx"):
            print("📌 Extracting from DOCX:", file)
            text = docx_to_text(file_path)

        else:
            continue

        # Save extracted text as .txt
        txt_name = file.rsplit(".", 1)[0] + ".txt"
        txt_path = os.path.join(OUTPUT_FOLDER, txt_name)

        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(text)

        print("✅ Saved:", txt_name)

    except Exception as e:
        print("❌ Error converting", file, "->", e)

print("\n🎉 Conversion Completed!")
print("TXT files stored in:", OUTPUT_FOLDER)
