import urllib.request
import json
import xml.etree.ElementTree as ET

# Search for the Neuron paper
query = "Automated optimization of TMS coil placement for personalized functional network engagement"
url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pmc&term={urllib.parse.quote(query)}&retmode=json"

try:
    response = urllib.request.urlopen(url)
    data = json.loads(response.read())
    pmc_ids = data['esearchresult']['idlist']
    
    if pmc_ids:
        pmcid = pmc_ids[0]
        print(f"Found PMC ID for Neuron paper: {pmcid}")
        
        # Fetch full text XML
        fetch_url = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmcid}&retmode=xml"
        fetch_response = urllib.request.urlopen(fetch_url)
        xml_data = fetch_response.read()
        
        root = ET.fromstring(xml_data)
        
        # Extract text from sections that might contain "prior", "dataset", "HCP", "subjects"
        for p in root.iter('p'):
            text = "".join(p.itertext()).lower()
            if 'prior' in text and ('subject' in text or 'n =' in text or 'hcp' in text or 'sample' in text or 'dataset' in text):
                print("--- Possible match in Neuron paper ---")
                print("".join(p.itertext()))
                
        # Also check STAR protocols
        query2 = "Precision mapping and transcranial magnetic stimulation of individual-specific functional brain networks in humans"
        url2 = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pmc&term={urllib.parse.quote(query2)}&retmode=json"
        resp2 = urllib.request.urlopen(url2)
        data2 = json.loads(resp2.read())
        if data2['esearchresult']['idlist']:
            pmcid2 = data2['esearchresult']['idlist'][0]
            print(f"Found PMC ID for STAR paper: {pmcid2}")
            fetch_url2 = f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmcid2}&retmode=xml"
            fetch_resp2 = urllib.request.urlopen(fetch_url2)
            root2 = ET.fromstring(fetch_resp2.read())
            for p in root2.iter('p'):
                text = "".join(p.itertext()).lower()
                if 'prior' in text and ('subject' in text or 'n =' in text or 'hcp' in text or 'sample' in text or 'dataset' in text):
                    print("--- Possible match in STAR paper ---")
                    print("".join(p.itertext()))
            
except Exception as e:
    print(f"Error: {e}")
