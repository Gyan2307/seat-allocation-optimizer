"""
Generate initial candidates CSV with all 10 iteration columns pre-defined.
This creates example data pre-sorted by Merit Number.
"""

import csv

# Generate 100 candidates
candidates = []

branches = ['CSA', 'EEA', 'MEA', 'CEB', 'ECB']

# Various preference patterns
pref_patterns = [
    ['CSA', 'EEA', 'MEA', 'CEB', 'ECB'],  # Campus A preference
    ['EEA', 'CSA', 'ECB', 'MEA', 'CEB'],  # EE preference
    ['MEA', 'CSA', 'EEA', 'CEB', 'ECB'],  # ME preference
    ['CEB', 'ECB', 'CSA', 'EEA', 'MEA'],  # Campus B preference
    ['CSA', 'CEB', 'EEA', 'ECB', 'MEA'],  # CS preference
    ['ECB', 'CEB', 'MEA', 'EEA', 'CSA'],  # EC preference
    ['CSA', 'MEA', 'CEB'],                # Limited preferences
    ['EEA', 'ECB'],                       # Very limited
]

for i in range(1, 101):
    candidate_id = f'C{i:04d}'
    candidate_name = f'Candidate {i}'
    merit_number = i  # Pre-sorted
    
    # Assign preference pattern
    pref_list = pref_patterns[i % len(pref_patterns)]
    preference = ','.join(pref_list)
    
    # Build row with all columns
    row = {
        'ID': candidate_id,
        'Candidate Name': candidate_name,
        'Preference': preference,
        'Merit Number': merit_number,
    }
    
    # Add Iter1 Allot through Iter10 Allot
    for iter_num in range(1, 11):
        row[f'Iter{iter_num} Allot'] = ''
    
    # Add Iter1 Lock through Iter10 Lock
    for iter_num in range(1, 11):
        row[f'Iter{iter_num} Lock'] = ''
    
    # Add Iter1 Accepted/Withdrawn through Iter10 Accepted/Withdrawn
    for iter_num in range(1, 11):
        row[f'Iter{iter_num} Accepted'] = ''
        row[f'Iter{iter_num} Withdrawn'] = ''
    
    candidates.append(row)

# Define column order
fieldnames = ['ID', 'Candidate Name', 'Preference', 'Merit Number']
# Group each iteration's columns together: Allot, Lock, Accepted, Withdrawn
for i in range(1, 11):
    fieldnames.append(f'Iter{i} Allot')
    fieldnames.append(f'Iter{i} Lock')
    fieldnames.append(f'Iter{i} Accepted')
    fieldnames.append(f'Iter{i} Withdrawn')

# Write CSV
output_path = 'examples/candidates_initial.csv'
with open(output_path, 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(candidates)

print(f"Generated {len(candidates)} candidates in {output_path}")
print(f"Columns: {len(fieldnames)}")
print(f"Total iteration columns: 20 (10 Allot + 10 Lock + 20 Accepted/Withdrawn)")
