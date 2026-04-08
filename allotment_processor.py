""" 
Arguments:
    csv1_path: Path to seat matrix CSV (Branch Code, Available)
    csv2_path: Path to candidate CSV (pre-sorted by Merit Number)
    iteration_number: Integer from 1 to 10
    
Output:
    - Updates csv1_path with remaining available seats
    - Updates csv2_path with IterN Allot column filled
"""

import csv
import sys
from pathlib import Path
from typing import Dict, List


def load_seat_matrix(csv1_path: str) -> Dict[str, int]:

    seat_matrix = {}
    
    with open(csv1_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            branch_code = row['Branch Code'].strip()
            available = int(row['Available'])
            seat_matrix[branch_code] = available
    
    return seat_matrix


def load_candidates(csv2_path: str) -> List[Dict[str, str]]:

    candidates = []
    
    with open(csv2_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            candidates.append(dict(row))
    
    return candidates


WAITLISTED_LABEL = 'WL'

def parse_preferences(pref_string: str) -> List[str]:
    
    if not pref_string or pref_string.strip() == '':
        return []
    return [p.strip() for p in pref_string.split(',')]


def validate_seat_capacity(
    candidates: List[Dict[str, str]],
    seat_matrix: Dict[str, int],
    iteration_num: int
) -> tuple[bool, Dict[str, dict]]:
    """
    Validate that iteration N seat matrix has enough capacity for accepted+non-withdrawn candidates from iteration N-1.
    
    Returns:
        (is_valid, validation_details) where validation_details contains branch-wise breakdown
    """
    if iteration_num == 1:
        return True, {}
    
    prev_iter_allot_col = f'Iter{iteration_num - 1} Allot'
    prev_iter_accepted_col = f'Iter{iteration_num - 1} Accepted'
    prev_iter_withdrawn_col = f'Iter{iteration_num - 1} Withdrawn'
    
    # Count candidates by branch who accepted and didn't withdraw
    branch_counts = {}
    for candidate in candidates:
        accepted = candidate.get(prev_iter_accepted_col, '').strip()
        withdrawn = candidate.get(prev_iter_withdrawn_col, '').strip()
        prev_allot = candidate.get(prev_iter_allot_col, '').strip()
        
        # Count if accepted and not withdrawn
        if accepted == 'Yes' and withdrawn != 'Yes' and prev_allot and prev_allot not in {'Waitlisted', 'WL'}:
            branch_counts[prev_allot] = branch_counts.get(prev_allot, 0) + 1
    
    # Validate against available seats
    validation_details = {}
    is_valid = True
    
    for branch, required_seats in branch_counts.items():
        available_seats = seat_matrix.get(branch, 0)
        is_branch_valid = required_seats <= available_seats
        
        validation_details[branch] = {
            'required': required_seats,
            'available': available_seats,
            'valid': is_branch_valid
        }
        
        if not is_branch_valid:
            is_valid = False
    
    return is_valid, validation_details


def compute_available_seats(
    seat_matrix: Dict[str, int],
    candidates: List[Dict[str, str]],
    iteration_num: int
) -> Dict[str, int]:
    
    available_seats = seat_matrix.copy()
    
    if iteration_num == 1:
        return available_seats
    
    prev_iter_col = f'Iter{iteration_num - 1} Allot'
    prev_iter_accepted_col = f'Iter{iteration_num - 1} Accepted'
    prev_iter_withdrawn_col = f'Iter{iteration_num - 1} Withdrawn'
    
    for candidate in candidates:
        accepted = candidate.get(prev_iter_accepted_col, '').strip()
        withdrawn = candidate.get(prev_iter_withdrawn_col, '').strip()
        
        # Only count seat if accepted=Yes AND withdrawn != 'Yes'
        if accepted == 'Yes' and withdrawn != 'Yes':
            prev_allot = candidate.get(prev_iter_col, '').strip()
            
            if prev_allot and prev_allot not in {'Waitlisted', 'WL'}:
                if prev_allot in available_seats:
                    available_seats[prev_allot] -= 1
    return available_seats


def get_lock_type(candidate: Dict[str, str], iteration_num: int) -> str:
    #can return branch, campus or none
    if iteration_num == 1:
        return "None"
    
    prev_lock_col = f'Iter{iteration_num - 1} Lock'
    lock_value = candidate.get(prev_lock_col, '').strip()
    
    if lock_value in ['Branch', 'Campus']:
        return lock_value
    
    return "None"


def get_eligible_preferences(
    preferences: List[str],
    lock_type: str,
    current_branch: str
) -> List[str]:

    if lock_type == "Branch":
        if current_branch and current_branch not in {'Waitlisted', 'WL'}:
            return [current_branch]
        else:
            return preferences
    
    if lock_type == "Campus":
        if current_branch and current_branch not in {'Waitlisted', 'WL'}:
            campus = current_branch[-1]
            return [p for p in preferences if p[-1] == campus]
        else:
            return preferences
    
    return preferences


def can_upgrade(current_branch: str, new_branch: str, preferences: List[str]) -> bool:

    if current_branch in {'Waitlisted', 'WL'}:
        return True
    
    try:
        current_idx = preferences.index(current_branch)
        new_idx = preferences.index(new_branch)
        return new_idx < current_idx  # Lower index = higher preference
    except ValueError:
        return False


def resolve_bracketing(
    merit_number: str,
    branch: str,
    allocations_by_merit: Dict[str, set],
    available_seats: Dict[str, int],
    seat_increase_stats: Dict[str, int]
) -> bool:
    """
    Resolve same-merit bracketing by allowing a second candidate with the same merit
    number to take a branch that has already been allocated within that merit group.

    If the branch is already in the allocations for this merit and no seats are available,
    we conceptually add one extra seat for the branch and count it as a seat increase.
    """
    if branch not in allocations_by_merit.get(merit_number, set()):
        return False

    if branch not in available_seats:
        return False

    if available_seats[branch] > 0:
        return False

    # Track the seat increase while preserving the branch's remaining count at 0.
    available_seats[branch] += 1
    seat_increase_stats[branch] = seat_increase_stats.get(branch, 0) + 1
    available_seats[branch] -= 1
    return True


def process_iteration_1(
    candidates: List[Dict[str, str]],
    available_seats: Dict[str, int]
) -> Dict[str, int]:
    merit_allocations: Dict[str, set] = {}
    seat_increase_stats: Dict[str, int] = {}

    for candidate in candidates:
        merit_number = candidate.get('Merit Number', '').strip()
        merit_allocations.setdefault(merit_number, set())

        pref_string = candidate.get('Preference', '')
        preferences = parse_preferences(pref_string)
        
        allocated = False
        
        for branch in preferences:
            if branch in available_seats and available_seats[branch] > 0:
                candidate['Iter1 Allot'] = branch
                available_seats[branch] -= 1
                merit_allocations[merit_number].add(branch)
                allocated = True
                break

            if resolve_bracketing(merit_number, branch, merit_allocations, available_seats, seat_increase_stats):
                candidate['Iter1 Allot'] = branch
                merit_allocations[merit_number].add(branch)
                allocated = True
                break
        
        if not allocated:
            candidate['Iter1 Allot'] = WAITLISTED_LABEL

    return seat_increase_stats


def process_iteration_n(
    candidates: List[Dict[str, str]],
    available_seats: Dict[str, int],
    iteration_num: int
) -> Dict[str, int]:

    prev_iter_col = f'Iter{iteration_num - 1} Allot'
    curr_iter_col = f'Iter{iteration_num} Allot'
    prev_iter_accepted_col = f'Iter{iteration_num - 1} Accepted'
    prev_iter_withdrawn_col = f'Iter{iteration_num - 1} Withdrawn'

    merit_allocations: Dict[str, set] = {}
    seat_increase_stats: Dict[str, int] = {}

    for candidate in candidates:
        merit_number = candidate.get('Merit Number', '').strip()
        merit_allocations.setdefault(merit_number, set())

        pref_string = candidate.get('Preference', '')
        preferences = parse_preferences(pref_string)
        
        prev_allot = candidate.get(prev_iter_col, '').strip()
        accepted = candidate.get(prev_iter_accepted_col, '').strip()
        withdrawn = candidate.get(prev_iter_withdrawn_col, '').strip()
        lock_type = get_lock_type(candidate, iteration_num)
        
        # Skip if not accepted or if withdrawn in previous iteration
        if accepted == 'No' or withdrawn == 'Yes':
            candidate[curr_iter_col] = ''
            continue

        eligible_prefs = get_eligible_preferences(preferences, lock_type, prev_allot)
        
        upgraded = False
        
        for branch in eligible_prefs:
            if not can_upgrade(prev_allot, branch, preferences):
                continue
            
            if branch in available_seats and available_seats[branch] > 0:
                if prev_allot not in {'Waitlisted', 'WL'}:
                    available_seats[prev_allot] += 1
                
                available_seats[branch] -= 1
                candidate[curr_iter_col] = branch
                merit_allocations[merit_number].add(branch)
                upgraded = True
                break

            if resolve_bracketing(merit_number, branch, merit_allocations, available_seats, seat_increase_stats):
                if prev_allot not in {'Waitlisted', 'WL'}:
                    available_seats[prev_allot] += 1

                candidate[curr_iter_col] = branch
                merit_allocations[merit_number].add(branch)
                upgraded = True
                break
        
        if not upgraded:
            candidate[curr_iter_col] = 'WL' if prev_allot in {'Waitlisted', 'WL'} else prev_allot

    return seat_increase_stats


def write_csv1(
    seat_matrix: Dict[str, int],
    available_seats: Dict[str, int],
    output_path: str
) -> None:
    """
    Write updated seat matrix to CSV1.
    
    Time Complexity: O(B)
    """
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Branch Code', 'Available'])
        
        for branch_code in sorted(seat_matrix.keys()):
            available = available_seats.get(branch_code, 0)
            writer.writerow([branch_code, available])


def write_csv2(
    candidates: List[Dict[str, str]],
    output_path: str,
    fieldnames: List[str],
    iteration_num: int
) -> None:
    """
    Write updated candidates to CSV2.
    
    Carries forward Accepted/Withdrawn values from previous iterations.
    
    Time Complexity: O(N)
    """
    # Ensure new iteration columns exist
    for candidate in candidates:
        accepted_col = f'Iter{iteration_num} Accepted'
        withdrawn_col = f'Iter{iteration_num} Withdrawn'
        
        # Initialize with empty values if not already set
        if accepted_col not in candidate:
            candidate[accepted_col] = ''
        if withdrawn_col not in candidate:
            candidate[withdrawn_col] = ''
    
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(candidates)


def process_iteration(
    csv1_path: str,
    csv2_path: str,
    iteration_number: int
) -> tuple[str, str]:

    if not (1 <= iteration_number <= 10):
        raise ValueError("Iteration number must be between 1 and 10")
    
    print(f"Processing Iteration {iteration_number}...")
    
    print("Loading seat matrix...")
    seat_matrix = load_seat_matrix(csv1_path)
    
    print("Loading candidates...")
    candidates = load_candidates(csv2_path)
    
    # Validate seat capacity for iteration > 1
    if iteration_number > 1:
        print("\nValidating seat capacity...")
        is_valid, validation_details = validate_seat_capacity(candidates, seat_matrix, iteration_number)
        
        print(f"\nSeat Capacity Validation (Iteration {iteration_number}):")
        print("="*60)
        print(f"{'Branch':<15} {'Required':<12} {'Available':<12} {'Status':<15}")
        print("-"*60)
        
        for branch in sorted(validation_details.keys()):
            details = validation_details[branch]
            status = "[OK]" if details['valid'] else "[INSUFFICIENT]"
            print(f"{branch:<15} {details['required']:<12} {details['available']:<12} {status:<15}")
        
        print("-"*60)
        if not is_valid:
            print("\nWARNING: Insufficient seat capacity detected!")
            print("Some branches do not have enough seats for accepted candidates.")
            print("This may result in unexpected behavior.\n")
        else:
            print("All branches have sufficient capacity.\n")
    
    with open(csv2_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames)
    
    # Reorganize fieldnames to group each iteration's columns together
    # Extract base columns
    base_cols = [col for col in fieldnames if col in ['ID', 'Candidate Name', 'Preference', 'Merit Number']]
    
    # Restructure with grouped iteration columns
    new_fieldnames = base_cols.copy()
    for iter_num in range(1, 11):
        allot_col = f'Iter{iter_num} Allot'
        lock_col = f'Iter{iter_num} Lock'
        accepted_col = f'Iter{iter_num} Accepted'
        withdrawn_col = f'Iter{iter_num} Withdrawn'
        
        if allot_col in fieldnames or iter_num == iteration_number:
            new_fieldnames.append(allot_col)
        if lock_col in fieldnames:
            new_fieldnames.append(lock_col)
        if accepted_col not in fieldnames:
            new_fieldnames.append(accepted_col)
        elif accepted_col in fieldnames:
            new_fieldnames.append(accepted_col)
        if withdrawn_col not in fieldnames:
            new_fieldnames.append(withdrawn_col)
        elif withdrawn_col in fieldnames:
            new_fieldnames.append(withdrawn_col)
    
    fieldnames = new_fieldnames
    
    available_seats = compute_available_seats(seat_matrix, candidates, iteration_number)
    
    seat_increase_stats: Dict[str, int] = {}
    if iteration_number == 1:
        print("Processing Iteration 1 allocations...")
        seat_increase_stats = process_iteration_1(candidates, available_seats)
    else:
        print(f"Processing Iteration {iteration_number} with upgrades...")
        seat_increase_stats = process_iteration_n(candidates, available_seats, iteration_number)
    
    csv1_output = csv1_path.replace('.csv', '_output.csv')
    csv2_output = csv2_path.replace('.csv', f'_after_iter{iteration_number}.csv')
    
    print("Writing updated seat matrix...")
    write_csv1(seat_matrix, available_seats, csv1_output)
    
    print("Writing updated candidates...")
    write_csv2(candidates, csv2_output, fieldnames, iteration_number)
    
    if seat_increase_stats:
        print("\nBracketed same-merit seat increases:")
        for branch, count in sorted(seat_increase_stats.items()):
            print(f"  {branch}: +{count} seat{'s' if count != 1 else ''}")

    total_allocated = sum(
        1 for c in candidates
        if c.get(f'Iter{iteration_number} Allot', '').strip() not in ['', 'WL', 'Waitlisted']
    )
    total_waitlisted = sum(
        1 for c in candidates
        if c.get(f'Iter{iteration_number} Allot', '').strip() in {'WL', 'Waitlisted'}
    )
    
    print(f"\n=== Iteration {iteration_number} Complete ===")
    print(f"Total candidates: {len(candidates)}")
    print(f"Allocated: {total_allocated}")
    print(f"Waitlisted: {total_waitlisted}")
    print(f"\nOutputs:")
    print(f"  Seat matrix: {csv1_output}")
    print(f"  Candidates: {csv2_output}")
    
    return csv1_output, csv2_output


def main():
    if len(sys.argv) != 4:
        print("Usage: python allotment_processor.py <csv1_path> <csv2_path> <iteration_number>")
        print("\nArguments:")
        print("  csv1_path: Path to seat matrix CSV")
        print("  csv2_path: Path to candidate CSV (pre-sorted by merit)")
        print("  iteration_number: Integer from 1 to 10")
        sys.exit(1)
    
    csv1_path = sys.argv[1]
    csv2_path = sys.argv[2]
    try:
        iteration_number = int(sys.argv[3])
    except ValueError:
        print(f"Error: iteration_number must be an integer, got '{sys.argv[3]}'")
        sys.exit(1)
    
    if not Path(csv1_path).exists():
        print(f"Error: CSV1 file not found: {csv1_path}")
        sys.exit(1)
    
    if not Path(csv2_path).exists():
        print(f"Error: CSV2 file not found: {csv2_path}")
        sys.exit(1)
    
    try:
        process_iteration(csv1_path, csv2_path, iteration_number)
    except Exception as e:
        print(f"Error processing iteration: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
