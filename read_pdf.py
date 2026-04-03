import urllib.request
import json
import os

# Install pypdf if missing
os.system("pip install pypdf > /dev/null 2>&1")

import pypdf

try:
    reader = pypdf.PdfReader('/home/yojiao/FASTANS/FASTANS/2024-Nature-Frontostriatal salience network expansion in individuals in depression.pdf')
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
        
    lines = text.split('\n')
    
    print("Searching for mentions of priors, 45, or Lynch...")
    for i, line in enumerate(lines):
        lower_line = line.lower()
        if ('lync' in lower_line or '45' in lower_line or 'prior' in lower_line) and ('subject' in lower_line or 'n=' in lower_line or 'n =' in lower_line or 'sample' in lower_line or 'healthy' in lower_line):
            print(f"Match: {line}")
            
except Exception as e:
    print(f"Error: {e}")
