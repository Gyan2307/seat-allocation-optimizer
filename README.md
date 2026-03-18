## Quick Start

### 1. Generate Example Data

```bash
python generate_candidates.py
```

This creates `examples/candidates_initial.csv` with 100 candidates and all iteration columns grouped by iteration.

### 2. Run Iteration 1

```bash
python allotment_processor.py examples/iter1_seats.csv examples/candidates_initial.csv 1
```

Output:
- `examples/iter1_seats_output.csv` - Updated seat availability
- `examples/candidates_initial_after_iter1.csv` - Candidates with Iter1 Allot filled

### 3. Run Full Demonstration

```bash
python run_examples.py
```

This runs iterations 1-3 with simulated user decisions and shows upgrade statistics.

## Usage

### Command Line

```bash
python allotment_processor.py <csv1_path> <csv2_path> <iteration_number>
```

**Arguments:**
- `csv1_path`: Path to seat matrix CSV (Branch Code, Available)
- `csv2_path`: Path to candidate CSV (pre-sorted by Merit Number)
- `iteration_number`: Integer from 1 to 10

**Output:**
- `csv1_path_output.csv`: Updated seat availability
- `csv2_path_after_iter{iteration_number}.csv`: Updated candidates with new allotments

### CSV Structure

#### Seat Matrix (CSV1) (NOTE: campus is identified by the last character)
```csv
Branch Code,Available
CSA,37
EEA,25
MEA,13
CEB,13
ECB,12
```

#### Candidates (CSV2)
```csv
ID,Candidate Name,Preference,Merit Number,Iter1 Allot,Iter1 Lock,Iter1 Accepted,Iter1 Withdrawn,Iter2 Allot,Iter2 Lock,Iter2 Accepted,Iter2 Withdrawn,...
C0001,Candidate 1,"EEA,CSA,ECB,MEA,CEB",1,EEA,Branch,Yes,,EEA,None,Yes,,...
```

**Column Organization:**
- **Base columns**: ID, Candidate Name, Preference, Merit Number
- **Iteration columns** (grouped by iteration): Allot, Lock, Accepted, Withdrawn
- **Accepted/Withdrawn**: Can be blank, "Yes", or "No"

## Execution Guide for New Users

### Prerequisites
- Python 3.11 or higher
- No external dependencies required

### Step-by-Step Execution

1. **Clone/Download the project**
   ```bash
   # Navigate to project directory
   cd Iteration
   ```

2. **Generate initial data**
   ```bash
   python generate_candidates.py
   ```
   - Creates `examples/candidates_initial.csv` with 100 sample candidates
   - All iteration columns are pre-created and grouped by iteration

3. **Prepare seat matrices**
   - Create CSV files with branch capacities for each iteration
   - Format: `Branch Code,Available` (one row per branch)

4. **Run first iteration**
   ```bash
   python allotment_processor.py examples/iter1_seats.csv examples/candidates_initial.csv 1
   ```
   - Processes initial allocations based on merit and preferences
   - Outputs updated seat matrix and candidate allotments

5. **Manual decision entry** (for iterations 2+)
   - Open the output CSV (e.g., `candidates_initial_after_iter1.csv`)
   - Fill in `Iter1 Accepted` and `Iter1 Withdrawn` columns:
     - `Accepted`: "Yes" or "No"
     - `Withdrawn`: "Yes" (if withdrawing), blank otherwise
     - `Lock`: "Branch", "Campus", or "None"

6. **Run subsequent iterations**
   ```bash
   python allotment_processor.py examples/iter2_seats.csv candidates_initial_after_iter1.csv 2
   ```
   - Validates seat capacity for accepted candidates
   - Processes upgrades for eligible candidates
   - Outputs new allotments

7. **Repeat for additional iterations**
   - Continue the pattern for iterations 3-10
   - Each iteration carries forward all previous decisions

### Validation Features

For iterations 2+, the system automatically validates:
- Sufficient seat capacity for accepted+non-withdrawn candidates
- Displays validation report before processing
- Warns if capacity constraints exist

### Example Workflow

```bash
# Generate data
python generate_candidates.py

# Iteration 1
python allotment_processor.py examples/iter1_seats.csv examples/candidates_initial.csv 1
# -> Edit candidates_initial_after_iter1.csv to add Accepted/Withdrawn decisions

# Iteration 2
python allotment_processor.py examples/iter2_seats.csv examples/candidates_initial_after_iter1.csv 2
# -> Edit candidates_initial_after_iter1_after_iter2.csv to add more decisions

# Iteration 3
python allotment_processor.py examples/iter3_seats.csv examples/candidates_initial_after_iter1_after_iter2.csv 3
```

## Algorithm Overview

### Iteration 1
1. Load seat matrix and candidates (pre-sorted by merit)
2. For each candidate in merit order:
   - Parse preference list
   - Allocate to first available preferred branch
   - Decrement seat count

### Iteration N (N > 1)
1. Load seat matrix and candidates
2. **Validate capacity**: Ensure enough seats for accepted+non-withdrawn candidates
3. Compute available seats (subtract held seats)
4. For each candidate:
   - Check if accepted AND not withdrawn in previous iteration
   - Apply lock rules (Branch/Campus/None)
   - Attempt upgrade to higher preference within constraints
   - Release old seat if upgrade succeeds
5. Write updated CSVs

## Lock Types

| Lock Type | Behavior | Use Case |
|-----------|----------|----------|
| **None** | Can upgrade to any higher preference | Default, maximum flexibility |
| **Campus** | Can upgrade only within same campus (last char of branch code) | Prefers to stay at same location |
| **Branch** | No upgrades allowed, keeps same branch | Satisfied with current allocation |

## Performance

### Complexity

- **Time**: O(N × P) where N = candidates, P = avg preferences
- **Space**: O(N + B) where B = branches
- **No sorting overhead** - candidates pre-sorted in CSV

```
- `csv1_path`: Seat matrix CSV (Branch Code, Available)
- `csv2_path`: Candidate CSV (pre-sorted by Merit Number)
- `iteration_number`: Integer from 1 to 10

### Input CSV Formats

#### CSV1 - Seat Matrix

```csv
Branch Code,Available
CSA,50
EEA,40
MEA,30
CEB,25
ECB,20
```
