import urllib.request
import json

query = "AUTHOR:\"Lynch CJ\" AND TITLE:\"Precision mapping and transcranial magnetic stimulation of individual-specific functional brain networks in humans\""
url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(query)}&format=json&resultType=core"

try:
    response = urllib.request.urlopen(url)
    data = json.loads(response.read())
    results = data.get('resultList', {}).get('result', [])
    if results:
        pmcid = results[0].get('pmcid')
        print(f"STAR Protocols PMC ID: {pmcid}")
        if pmcid:
            fetch_url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
            try:
                xml_data = urllib.request.urlopen(fetch_url).read().decode('utf-8')
                import xml.etree.ElementTree as ET
                root = ET.fromstring(xml_data)
                
                for p in root.iter('p'):
                    text = "".join(p.itertext()).lower()
                    if 'prior' in text or 'template' in text or '1000' in text or 'hcp' in text:
                        if 'subject' in text or 'participant' in text or 'sample' in text:
                            print("--- MATCH ---")
                            print("".join(p.itertext()))
            except Exception as e:
                print(f"Could not fetch/parse XML: {e}")
except Exception as e:
    print(f"Error: {e}")
