# RESQ-AI

**RESQ-AI** is a multi-agent autonomous rescue simulation framework built around a dynamic hospital emergency scenario. Rescue robots collaborate to locate, prioritize, and evacuate victims to emergency exits while navigating spreading fire, smoke penalties, and obstacles using **A\* / UCS pathfinding**, **Constraint Satisfaction (CSP) task allocation**, and **dynamic route replanning**.

---

## Key Features

- **Dynamic Grid Environment (`environment/`)**
  - 2D hospital building layout (`20 × 12` grid with 4-directional movement) supporting walls, emergency exits, obstacles, fire, smoke, victims with triage priorities (`1–3`), and robot start bases.
  - Dynamic hazard propagation via `env.step()` with seeded randomness for reproducible experiments.
  - Differentiated traversal costs: normal floor cells cost `1`, while walkable smoke cells cost `5` to encourage safer routes.
- **Optimal Pathfinding (`pathfinding/`)**
  - Supports **Uniform Cost Search (`ucs`)** and **A\* (`astar`)** using an admissible Manhattan heuristic scaled by `env.min_move_cost`.
  - Includes utilities for nearest exit/target lookup (`nearest_exit`, `nearest_target`), pairwise `cost_matrix` computation, and runtime path validation (`is_path_valid`).
- **CSP Task Allocation (`csp/`)**
  - Uses `python-constraint` and a custom `BranchAndBoundSolver` (`allocate_tasks`, `plan_all_waves`) to assign `robot -> person -> exit` missions.
  - Enforces hard constraints for reachability, remaining robot battery, robot availability, and conflict-free assignment (`NoTaskConflict`).
  - Optimizes victim priority sum, critical triage profile, maximum rescued count, total cost / makespan, and minimum fleet battery reserve—benchmarked against a greedy nearest-person baseline (`greedy_allocate_tasks`).
- **Multi-Agent Coordination & Replanning (`multi_agent/`)**
  - `Coordinator` assigns free robots, executes two-stage rescue missions (`to_person` → `to_exit`), prevents robot-to-robot cell collisions (`resolve_conflicts`), and tracks rescued victims and unreachable targets.
  - Dynamic replanner (`replan`, `replan_to_nearest_exit`) automatically reroutes robots when fire, smoke, or obstacles invalidate a planned path or block an assigned exit.
- **Visualization & Evaluation (`visualization/`, `evaluation/`, `scenarios/`)**
  - **Pygame Simulation Viewer** (`visualization/main.py`) rendering the live hospital grid, sprites, robot routes, and simulation metrics.
  - **Streamlit Performance Dashboard** (`visualization/dashboard.py`) comparing **UCS** vs. **A\*** across 5 benchmark emergency scenarios using Plotly charts.
  - Automated evaluation scripts generating CSV metrics (`evaluation/results/evaluation_results.csv`) and Matplotlib comparison charts.

---

## Project Structure

```text
RESQ-AI/
├── environment/                    # Grid, building layouts, fire & smoke simulation
│   ├── __init__.py
│   ├── building_layout.py          # Sample hospital map builder
│   ├── cell.py                     # Cell walkability & console symbols
│   ├── constants.py                # Directions (UP/DOWN/LEFT/RIGHT) & cell types
│   ├── environment.py              # Main Environment class & simulation step
│   ├── grid.py                     # 2D grid container
│   └── README.md                   # Environment module documentation
│
├── pathfinding/                    # Pathfinding algorithms (UCS & A*) & benchmarks
│   ├── __init__.py                 # Public pathfinding exports
│   ├── search.py                   # UCS, A*, nearest exit/target, cost matrix, validation
│   ├── mock_grids.py               # Standalone grids for unit testing
│   ├── compare_algorithms.py       # UCS vs A* comparison benchmark
│   └── README.md                   # Pathfinding module documentation
│
├── csp/                            # CSP rescue task allocation & resource optimization
│   ├── __init__.py                 # Public CSP exports
│   ├── models.py                   # RobotSpec, TaskAssignment & AllocationResult models
│   ├── constraints.py              # Feasibility & forward-checked NoTaskConflict constraints
│   ├── allocator.py                # Branch-and-bound CSP solver & multi-wave planner
│   ├── baseline.py                 # Greedy nearest-person baseline allocator
│   ├── compare_allocation.py       # Demo hospital schedule & Greedy vs CSP benchmark
│   └── README.md                   # CSP module documentation
│
├── multi_agent/                    # Multi-agent coordination, movement & dynamic replanning
│   ├── __init__.py
│   ├── robot.py                    # Robot state, battery & mission tracking
│   ├── movement.py                 # Step validation & battery deduction
│   ├── route_planner.py            # Two-stage mission route planner (robot -> person -> exit)
│   ├── route_replanner.py          # Dynamic route & nearest-exit replanning
│   └── coordinator.py              # Fleet allocation, conflict resolution & rescue loop
│
├── visualization/                  # Pygame live viewer & Streamlit analytics dashboard
│   ├── main.py                     # Pygame hospital rescue simulation runner
│   ├── renderer.py                 # Custom sprite-based Pygame grid & HUD renderer
│   └── dashboard.py                # Streamlit + Plotly UCS vs A* performance dashboard
│
├── evaluation/                     # Pathfinding & multi-agent evaluation benchmarks
│   ├── __init__.py
│   ├── evaluator.py                # Single-scenario pathfinding evaluator
│   ├── compare_evaluation.py       # Console UCS vs A* benchmark across 5 scenarios
│   ├── multi_agent_evaluator.py    # End-to-end multi-agent rescue evaluation
│   ├── visualize_evaluation.py     # Generates evaluation_results.csv & Matplotlib PNG charts
│   └── results/                    # Saved evaluation CSV & metric comparison charts
│
├── scenarios/                      # Built-in demos & reproducible seeded scenarios
│   ├── __init__.py                 # Exports build_random_scenario
│   ├── demo_environment.py         # Sample hospital scenario & console viewer
│   └── scenarios.py                # Reproducible seeded random scenario generator
│
├── tests/                          # Automated pytest suite
│   ├── test_environment.py         # Environment & scenario tests
│   ├── test_pathfinding.py         # Pathfinding & integration tests
│   └── test_csp.py                 # CSP task allocation & constraint tests
│
├── outputs/                        # Committed benchmark comparison charts
│   ├── comparison.png              # UCS vs A* comparison chart
│   └── csp_comparison.png          # Greedy vs CSP allocation benchmark chart
│
├── demo_multi_agent.py             # Console demo of multi-agent rescue with dynamic fire
├── main.py                         # Core Pygame engine entry point
├── engine.py                       # Base SimulationEngine template
├── events.py                       # Pygame keyboard/quit event handler
├── config.py                       # Window, grid & color constants
├── requirements.txt                # Core Python dependencies
├── pytest.ini                      # Pytest root path & test discovery config
├── .gitignore                      # Python, IDE & OS ignore rules
└── README.md                       # Project documentation
```

---

## Installation

1. **Clone the repository:**

   ```bash
   git clone https://github.com/OmarHanafy12/RESQ-AI.git
   cd RESQ-AI
   ```

2. **Create and activate a virtual environment (recommended):**

   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install core dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

   > **Note:** `requirements.txt` installs `pygame`, `matplotlib`, `python-constraint`, and `pytest`. If you want to launch the interactive Streamlit dashboard (`visualization/dashboard.py`), also install:
   >
   > ```bash
   > pip install streamlit pandas plotly
   > ```

---

## Usage

Run all commands from the project root directory (`RESQ-AI/`).

### 1. Pygame Rescue Simulation (Visual)

Launch the live hospital rescue simulation with multi-agent robots, spreading fire, and smoke:

```bash
python -m visualization.main
```

**Controls:**
- `SPACE` — Pause / resume the simulation
- `N` — Advance one simulation step while paused

### 2. Console Multi-Agent Rescue Demo

Run the text-based multi-agent rescue loop (mission assignment, exit switching, fire spread, and final casualty/rescue summary):

```bash
python demo_multi_agent.py
```

### 3. Console Environment Demo

Inspect the sample hospital grid, cell costs, and a single fire/smoke spread step:

```bash
python -m scenarios.demo_environment
```

### 4. Benchmarks & Evaluation

- **Compare UCS vs. A\* (Pathfinding):**
  ```bash
  python -m pathfinding.compare_algorithms
  python -m evaluation.compare_evaluation
  ```
- **Compare Greedy Baseline vs. CSP Allocator:**
  ```bash
  python -m csp.compare_allocation
  ```
- **Evaluate Full Multi-Agent Rescue (A\* vs. UCS):**
  ```bash
  python -m evaluation.multi_agent_evaluator
  ```
- **Generate Evaluation CSV & Charts (`evaluation/results/`):**
  ```bash
  python -m evaluation.visualize_evaluation
  ```

### 5. Interactive Performance Dashboard

Start the Streamlit dashboard reading `evaluation/results/evaluation_results.csv`:

```bash
streamlit run visualization/dashboard.py
```

---

## Running Tests

`pytest.ini` configures `pythonpath = .` and `testpaths = tests`. Run the full test suite with:

```bash
pytest
```

Or run individual test files:

```bash
pytest tests/test_environment.py
pytest tests/test_pathfinding.py
pytest tests/test_csp.py
```

---

## Benchmark Snapshot (UCS vs. A\*)

From `evaluation/results/evaluation_results.csv` across 5 seeded hospital scenarios (`Normal`, `Fire Emergency`, `Smoke Emergency`, `Multiple Hazards`, `Critical Emergency`), both algorithms achieve the same optimal `avg_path_cost` and `success_rate`, while **A\*** explores significantly fewer nodes and runs faster:

| Scenario | People (Reachable / Total) | UCS Nodes Explored | A\* Nodes Explored | UCS Time (ms) | A\* Time (ms) |
|---|---:|---:|---:|---:|---:|
| Normal | 6 / 6 (100%) | 1,080 | 237 | 32.59 | 6.88 |
| Fire Emergency | 6 / 6 (100%) | 987 | 284 | 27.58 | 7.20 |
| Smoke Emergency | 6 / 6 (100%) | 1,237 | 476 | 36.18 | 18.27 |
| Multiple Hazards | 5 / 8 (62.5%) | 1,009 | 385 | 29.39 | 11.25 |
| Critical Emergency | 10 / 10 (100%) | 1,818 | 693 | 54.18 | 20.16 |

![UCS vs A* Comparison](outputs/comparison.png)
![Greedy vs CSP Comparison](outputs/csp_comparison.png)

---

## Module Documentation

For API details and module-level guides, see:
- [Environment Module](environment/README.md)
- [Pathfinding Module](pathfinding/README.md)
- [CSP & Task Allocation Module](csp/README.md)
