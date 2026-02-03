import csv

try:
    from thefuzz import fuzz
    FUZZ_AVAILABLE = True
except ImportError:
    FUZZ_AVAILABLE = False
from difflib import SequenceMatcher

# Path to disease mapping CSV
csv_path = r"C:\Users\User\Desktop\tAgriVoice\disease_mapping.csv"

def load_csv(filepath):
    disease_map = []
    with open(filepath, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            desc = row.get('Description')
            disease = row.get('Disease')
            # Skip rows that are empty/incomplete/None
            if not desc or not disease:
                continue
            disease_map.append({
                'description': desc.strip().lower(),
                'disease': disease.strip()
            })
    return disease_map

def find_disease_thefuzz(description, disease_map, threshold=60):
    description = description.lower().strip()
    best_score = 0
    best_disease = "Disease not found in database."
    for entry in disease_map:
        score = fuzz.token_set_ratio(description, entry['description'])
        if score > best_score and score >= threshold:
            best_score = score
            best_disease = entry['disease']
    return best_disease

def find_disease_difflib(description, disease_map, threshold=0.6):
    description = description.lower().strip()
    best_score = 0
    best_disease = "Disease not found in database."
    for entry in disease_map:
        score = SequenceMatcher(None, description, entry['description']).ratio()
        if score > best_score and score >= threshold:
            best_score = score
            best_disease = entry['disease']
    return best_disease

def find_disease(description, disease_map):
    if FUZZ_AVAILABLE:
        return find_disease_thefuzz(description, disease_map)
    else:
        return find_disease_difflib(description, disease_map)

# Load CSV data
disease_map = load_csv(csv_path)

# Ask user for symptom description
user_input = input("Enter the crop symptom description in English: ")

# Find and print diagnosis
result = find_disease(user_input, disease_map)
print("Possible Disease Diagnosis:", result)
