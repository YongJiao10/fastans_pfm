import urllib.request
import json

# Search Europe PMC for the Lynch 2022 paper
query = "AUTHOR:\"Lynch CJ\" AND TITLE:\"Automated optimization of TMS coil placement for personalized functional network engagement\""
url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(query)}&format=json&resultType=core"

try:
    response = urllib.request.urlopen(url)
    data = json.loads(response.read())
    results = data.get('resultList', {}).get('result', [])
    if results:
        pmcid = results[0].get('pmcid')
        print(f"Lynch 2022 PMC ID: {pmcid}")
        
        if pmcid:
            # Fetch full text
            fetch_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
            try:
                xml_data = urllib.request.urlopen(fetch_url).read().decode('utf-8')
                # simple text extraction
                import xml.etree.ElementTree as ET
                root = ET.fromstring(xml_data)
                
                print("Searching full text for 'prior' and 'HCP' or 'sample'...")
                for p in root.iter('p'):
                    text = "".join(p.itertext()).lower()
                    if 'prior' in text and ('hcp' in text or 'subject' in text or ' n=' in text or 'dataset' in text or 'n =' in text):
                        print("--- MATCH ---")
                        print("".join(p.itertext()))
            except Exception as e:
                print(f"Could not fetch/parse XML: {e}")
    else:
        print("Paper not found in EuropePMC.")

except Exception as e:
    print(f"Error: {e}")
