import pypdf
import re

reader = pypdf.PdfReader('/home/yojiao/FASTANS/FASTANS/2024-Nature-Frontostriatal salience network expansion in individuals in depression.pdf')
text = ""
for page in reader.pages:
    text += page.extract_text() + "\n"

# Split text into sentences or small paragraphs to find context
paragraphs = text.split('\n\n')
if len(paragraphs) < 10:
    # try splitting by single newlines and grouping
    lines = text.split('\n')
    paragraphs = []
    curr_p = ""
    for line in lines:
        if line.strip() == "":
            if curr_p: paragraphs.append(curr_p)
            curr_p = ""
        else:
            curr_p += line + " "
    if curr_p: paragraphs.append(curr_p)

print("--- Searching for the n=45 cohort details ---")
for p in paragraphs:
    if '45' in p and 'Weill Cornell' in p:
        print(f"FOUND 45: {p[:1000]}\n")
        
print("--- Searching for scanning duration (min/echo) ---")
for p in paragraphs:
    p_lower = p.lower()
    if 'weill cornell' in p_lower and ('min ' in p_lower or 'minutes' in p_lower or 'multi-echo' in p_lower or 'tr ' in p_lower or 'rsfmri' in p_lower):
        if 'duration' in p_lower or 'length' in p_lower or 'runs' in p_lower or 'acquired' in p_lower:
            print(f"FOUND SCAN PARAMS: {p[:1000]}\n")
