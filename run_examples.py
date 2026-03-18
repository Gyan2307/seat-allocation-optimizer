"""
Demonstration script showing 3 iterations with varied lock types and acceptance patterns.

This script:
1. Runs iteration 1 with basic allocation
2. Simulates user decisions with varied locks and acceptance
3. Runs iteration 2 with increased capacity
4. Simulates more decisions
5. Runs iteration 3 with further increased capacity
6. Shows complete statistics and upgrade tracking
"""

import csv
import subprocess
import random


def run_iteration(csv1_path, csv2_path, iteration_num):
    """Run the processor for a single iteration."""
    print(f"\n{'='*60}")
    print(f"RUNNING ITERATION {iteration_num}")
    print('='*60)
    
    result = subprocess.run(
        ['python', 'allotment_processor.py', csv1_path, csv2_path, str(iteration_num)],
        capture_output=True,
        text=True
    )
    
    print(result.stdout)
    if result.returncode != 0:
        print(f"Error: {result.stderr}")
        raise RuntimeError(f"Iteration {iteration_num} failed")
    
    csv2_output = csv2_path.replace('.csv', f'_after_iter{iteration_num}.csv')
    return csv2_output


def simulate_iteration_1_decisions(csv_path):
    """
    Simulate user decisions after iteration 1.
    
    Pattern:
    - 50% accept with no lock
    - 20% accept with campus lock
    - 15% accept with branch lock
    - 15% reject/withdrawn
    """
    print(f"\nSimulating user decisions after Iteration 1...")
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        candidates = list(reader)
    
    total = len(candidates)
    
    # Shuffle to randomize pattern
    random.seed(42)  # For reproducibility
    indices = list(range(total))
    random.shuffle(indices)
    
    no_lock_count = int(total * 0.50)
    campus_lock_count = int(total * 0.20)
    branch_lock_count = int(total * 0.15)
    reject_count = total - no_lock_count - campus_lock_count - branch_lock_count
    
    for i, idx in enumerate(indices):
        if i < no_lock_count:
            candidates[idx]['Iter1 Accepted'] = 'Yes'
            candidates[idx]['Iter1 Lock'] = 'None'
        elif i < no_lock_count + campus_lock_count:
            candidates[idx]['Iter1 Accepted'] = 'Yes'
            candidates[idx]['Iter1 Lock'] = 'Campus'
        elif i < no_lock_count + campus_lock_count + branch_lock_count:
            candidates[idx]['Iter1 Accepted'] = 'Yes'
            candidates[idx]['Iter1 Lock'] = 'Branch'
        else:
            candidates[idx]['Iter1 Accepted'] = 'No'
            candidates[idx]['Iter1 Lock'] = 'None'
    
    with open(csv_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(candidates)
    
    accepted_no_lock = sum(1 for c in candidates if c['Iter1 Accepted'] == 'Yes' and c['Iter1 Lock'] == 'None')
    accepted_campus = sum(1 for c in candidates if c['Iter1 Accepted'] == 'Yes' and c['Iter1 Lock'] == 'Campus')
    accepted_branch = sum(1 for c in candidates if c['Iter1 Accepted'] == 'Yes' and c['Iter1 Lock'] == 'Branch')
    rejected = sum(1 for c in candidates if c['Iter1 Accepted'] == 'No')
    
    print(f"  Accepted (No Lock): {accepted_no_lock}")
    print(f"  Accepted (Campus Lock): {accepted_campus}")
    print(f"  Accepted (Branch Lock): {accepted_branch}")
    print(f"  Rejected: {rejected}")


def simulate_iteration_2_decisions(csv_path):
    """
    Simulate user decisions after iteration 2.
    
    Pattern:
    - 60% accept with no lock
    - 15% accept with campus lock
    - 10% accept with branch lock
    - 15% reject/withdrawn
    
    Carries forward Iter1 Accepted/Withdrawn values.
    """
    print(f"\nSimulating user decisions after Iteration 2...")
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        candidates = list(reader)
    
    total = len(candidates)
    random.seed(43)
    indices = list(range(total))
    random.shuffle(indices)
    
    no_lock_count = int(total * 0.60)
    campus_lock_count = int(total * 0.15)
    branch_lock_count = int(total * 0.10)
    reject_count = total - no_lock_count - campus_lock_count - branch_lock_count
    
    for i, idx in enumerate(indices):
        if i < no_lock_count:
            candidates[idx]['Iter2 Accepted'] = 'Yes'
            candidates[idx]['Iter2 Lock'] = 'None'
        elif i < no_lock_count + campus_lock_count:
            candidates[idx]['Iter2 Accepted'] = 'Yes'
            candidates[idx]['Iter2 Lock'] = 'Campus'
        elif i < no_lock_count + campus_lock_count + branch_lock_count:
            candidates[idx]['Iter2 Accepted'] = 'Yes'
            candidates[idx]['Iter2 Lock'] = 'Branch'
        else:
            candidates[idx]['Iter2 Accepted'] = 'No'
            candidates[idx]['Iter2 Lock'] = 'None'
    
    with open(csv_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(candidates)
    
    accepted_no_lock = sum(1 for c in candidates if c['Iter2 Accepted'] == 'Yes' and c['Iter2 Lock'] == 'None')
    accepted_campus = sum(1 for c in candidates if c['Iter2 Accepted'] == 'Yes' and c['Iter2 Lock'] == 'Campus')
    accepted_branch = sum(1 for c in candidates if c['Iter2 Accepted'] == 'Yes' and c['Iter2 Lock'] == 'Branch')
    rejected = sum(1 for c in candidates if c['Iter2 Accepted'] == 'No')
    
    print(f"  Accepted (No Lock): {accepted_no_lock}")
    print(f"  Accepted (Campus Lock): {accepted_campus}")
    print(f"  Accepted (Branch Lock): {accepted_branch}")
    print(f"  Rejected: {rejected}")


def show_statistics(csv_path, iteration_num):
    """Show detailed statistics for an iteration."""
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        candidates = list(reader)
    
    iter_col = f'Iter{iteration_num} Allot'
    
    branch_counts = {}
    waitlisted = 0
    
    for candidate in candidates:
        allot = candidate.get(iter_col, '').strip()
        if allot == 'Waitlisted' or allot == '':
            waitlisted += 1
        else:
            branch_counts[allot] = branch_counts.get(allot, 0) + 1
    
    print(f"\n{'='*60}")
    print(f"ITERATION {iteration_num} STATISTICS")
    print('='*60)
    print(f"Total candidates: {len(candidates)}")
    print(f"Allocated: {len(candidates) - waitlisted}")
    print(f"Waitlisted: {waitlisted}")
    print(f"\nAllocation by branch:")
    for branch in sorted(branch_counts.keys()):
        print(f"  {branch}: {branch_counts[branch]}")


def show_upgrades(csv_before, csv_after, iter_num):
    """Show which candidates got upgrades."""
    with open(csv_before, 'r', encoding='utf-8') as f:
        before = {row['ID']: row for row in csv.DictReader(f)}
    
    with open(csv_after, 'r', encoding='utf-8') as f:
        after = {row['ID']: row for row in csv.DictReader(f)}
    
    prev_col = f'Iter{iter_num - 1} Allot'
    curr_col = f'Iter{iter_num} Allot'
    lock_col = f'Iter{iter_num - 1} Lock'
    
    upgrades_by_lock = {
        'None': [],
        'Campus': [],
        'Branch': []
    }
    
    for cid, candidate in after.items():
        prev_allot = before[cid].get(prev_col, '').strip()
        curr_allot = candidate.get(curr_col, '').strip()
        lock_type = before[cid].get(lock_col, '').strip() or 'None'
        
        if prev_allot != curr_allot and curr_allot != 'Waitlisted':
            upgrades_by_lock[lock_type].append({
                'id': cid,
                'merit': candidate['Merit Number'],
                'from': prev_allot,
                'to': curr_allot
            })
    
    total_upgrades = sum(len(v) for v in upgrades_by_lock.values())
    
    print(f"\n{'='*60}")
    print(f"UPGRADES IN ITERATION {iter_num}: {total_upgrades}")
    print('='*60)
    
    for lock_type, upgrades in upgrades_by_lock.items():
        print(f"\n{lock_type} Lock Upgrades: {len(upgrades)}")
        if upgrades:
            print("  First 5:")
            for upgrade in upgrades[:5]:
                print(f"    {upgrade['id']} (Merit {upgrade['merit']}): {upgrade['from']} → {upgrade['to']}")


def main():
    """Run the 3-iteration demonstration."""
    print("="*60)
    print("3-ITERATION SEAT ALLOTMENT DEMONSTRATION")
    print("="*60)
    print("\nFeatures demonstrated:")
    print("- Branch Lock, Campus Lock, No Lock")
    print("- Accept and Reject decisions")
    print("- Increasing seat capacity each iteration")
    print("- Upgrade tracking")
    
    # Iteration 1
    csv2_iter1 = run_iteration(
        'examples/iter1_seats.csv',
        'examples/candidates_initial.csv',
        1
    )
    show_statistics(csv2_iter1, 1)
    simulate_iteration_1_decisions(csv2_iter1)
    
    # Iteration 2
    print("\n\n" + "="*60)
    print("ITERATION 2: Increased capacity + varied locks")
    print("="*60)
    csv2_iter2 = run_iteration(
        'examples/iter2_seats.csv',
        csv2_iter1,
        2
    )
    show_statistics(csv2_iter2, 2)
    show_upgrades(csv2_iter1, csv2_iter2, 2)
    simulate_iteration_2_decisions(csv2_iter2)
    
    # Iteration 3
    print("\n\n" + "="*60)
    print("ITERATION 3: Further increased capacity + new branch")
    print("="*60)
    csv2_iter3 = run_iteration(
        'examples/iter3_seats.csv',
        csv2_iter2,
        3
    )
    show_statistics(csv2_iter3, 3)
    show_upgrades(csv2_iter2, csv2_iter3, 3)
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print("\nOutput files:")
    print(f"  After Iteration 1: {csv2_iter1}")
    print(f"  After Iteration 2: {csv2_iter2}")
    print(f"  After Iteration 3: {csv2_iter3}")
    print("\nSeat capacity progression:")
    print("  Iteration 1: 165 total seats (5 branches)")
    print("  Iteration 2: 190 total seats (+25)")
    print("  Iteration 3: 215 total seats (+25, +1 new branch)")


if __name__ == '__main__':
    main()
