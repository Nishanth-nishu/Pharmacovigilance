import requests
import json
import pandas as pd
import time
from tqdm import tqdm
import os

def check_openfda_api():
    """Download real adverse event reports from OpenFDA APIs."""
    base_url = "https://api.fda.gov/drug/event.json"
    
    # We will fetch 10000 records. (API limit per call is 1000, so we paginate).
    limit = 1000
    skip = 0
    total_records = 5000  # Let's get 5000 real recent records
    
    reports = []
    
    print(f"Fetching {total_records} real patient adverse event reports from FDA FAERS database...")
    for skip in tqdm(range(0, total_records, limit)):
        # Getting recent data
        url = f"{base_url}?search=receivedate:[20230101+TO+20241231]&limit={limit}&skip={skip}"
        for attempt in range(5):
            try:
                response = requests.get(url, timeout=15)
                if response.status_code == 200:
                    data = response.json()
                    reports.extend(data['results'])
                    break
                elif response.status_code == 429:
                    print("Rate limited, sleeping for 5s...")
                    time.sleep(5)
                else:
                    print(f"Error {response.status_code}: {response.text}")
                    break
            except Exception as e:
                print(f"Request failed: {e}")
                time.sleep(2)
        time.sleep(1) # Be nice to the API
        
    print(f"Successfully downloaded {len(reports)} real reports.")
    
    # Now, let's normalize this JSON into a relational setup mirroring the physical FAERS schema.
    
    # 1. Demographics (DEMO)
    demos = []
    # 2. Drugs (DRUG)
    drugs = []
    # 3. Reactions (REAC)
    reactions = []
    # 4. Outcomes (OUTC)
    outcomes = []
    
    for r in reports:
        report_id = r.get('safetyreportid', 'UNKNOWN')
        
        patient = r.get('patient', {})
        
        # Parse demographics
        demos.append({
            'report_id': report_id,
            'receive_date': r.get('receivedate', ''),
            'reporter_country': r.get('reportercountry', 'UNKNOWN'),
            'patient_sex': patient.get('patientsex', '0'),  # 1=Male, 2=Female, 0=Unknown
            'patient_age': patient.get('patientonsetage', ''),
            'patient_weight': patient.get('patientweight', '')
        })
        
        # Parse drugs
        for d in patient.get('drug', []):
            drug_name = d.get('medicinalproduct', 'UNKNOWN').upper()
            role = d.get('drugcharacterization', '0') # 1=Suspect, 2=Concomitant, 3=Interacting
            indication = d.get('drugindication', '')
            drugs.append({
                'report_id': report_id,
                'drug_name': drug_name,
                'drug_role': role,
                'indication': indication
            })
            
        # Parse reactions
        for re in patient.get('reaction', []):
            reactions.append({
                'report_id': report_id,
                'reaction_meddra_pt': re.get('reactionmeddrapt', '').upper(),
                'reaction_outcome': re.get('reactionoutcome', '')
            })
            
        # Parse serious outcomes
        # 1=Serious, 2=Non-Serious. Specifics: death, life-threatening, hospitalization, etc.
        outcomes.append({
            'report_id': report_id,
            'serious': r.get('serious', '2'),
            'seriousnessdeath': r.get('seriousnessdeath', '2'),
            'seriousnesshospitalization': r.get('seriousnesshospitalization', '2'),
            'seriousnesslifethreatening': r.get('seriousnesslifethreatening', '2')
        })

    # Save to CSV
    os.makedirs('data', exist_ok=True)
    pd.DataFrame(demos).to_csv('data/faers_demographics.csv', index=False)
    pd.DataFrame(drugs).to_csv('data/faers_drugs.csv', index=False)
    pd.DataFrame(reactions).to_csv('data/faers_reactions.csv', index=False)
    pd.DataFrame(outcomes).to_csv('data/faers_outcomes.csv', index=False)
    
    print("Files saved to 'data/' directory.")

if __name__ == '__main__':
    check_openfda_api()
