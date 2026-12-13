# CSP & Task Allocation Module (`csp/`)

Assigns rescue missions (`robot -> person -> nearest exit`) to a fleet of robots using **Constraint Satisfaction (`python-constraint`)** and an exact **branch-and-bound** solver.

## Files in `csp/`

| File | What it does |
|---|---|
| `__init__.py` | Exposes the public API (`allocate_tasks`, `plan_all_waves`, `greedy_allocate_tasks`, `precompute_mission_costs`, and models). |
| `models.py` | Immutable dataclasses (`RobotSpec`, `TaskAssignment`, `AllocationResult`) with input validation and wave metrics (`total_cost`, `makespan`, `total_priority`). |
| `constraints.py` | Hard constraints: `is_task_feasible` (availability, finite path, battery limit), `no_task_conflict`, and global forward-checked `NoTaskConflict`. |
| `allocator.py` | Core solver: cost precomputation, lossless candidate pruning, custom `BranchAndBoundSolver`, single-wave `allocate_tasks`, and multi-wave `plan_all_waves`. |
| `baseline.py` | `greedy_allocate_tasks` — simple nearest-person baseline (no priority weighting or global coordination) for comparison. |
| `compare_allocation.py` | Prints Wave-1 and multi-wave schedules on the demo hospital and benchmarks Greedy vs. CSP across 30 seeded low-battery maps (saves `outputs/csp_comparison.png`). |

## How It Works

1. **Precompute path costs (`precompute_mission_costs`)**
   Uses A* (default) or UCS to compute `robot -> person` and `person -> nearest exit` costs once up front (respecting walls, fire, obstacles, and smoke cost `5`).
2. **Filter & shrink domains (`_prepare`, `_select_candidates`)**
   Keeps only missions each robot can reach within its battery (anyone no robot can take is returned in `unreachable_people`). For `k` active robots, each robot keeps at most the `k` cheapest people per priority tier (lossless by the pigeonhole principle) plus `None` so it can stay idle.
3. **Solve with hard constraints & branch-and-bound (`NoTaskConflict`, `BranchAndBoundSolver`)**
   Enforces no duplicate person assignments using forward checking (`hideValue`), and uses MRV variable ordering, high-priority/low-cost value ordering, and upper/lower bound pruning to find the exact best assignment ranked by:
   1. **Highest priority sum** of rescued victims.
   2. **Best critical triage profile** (sorted priority tuple, e.g. `(3, 1)` beats `(2, 2)`).
   3. **Most people rescued** in the current wave.
   4. **Lowest cost & makespan** (`objective="cost"` minimizes total cost then makespan; `objective="makespan"` minimizes makespan then total cost).
   5. **Highest minimum remaining battery** across available robots (with a deterministic coordinate tie-breaker).
4. **Multi-wave scheduling (`plan_all_waves`)**
   Calls `allocate_tasks` repeatedly, moving robots that worked to their drop-off exits and subtracting mission cost from their battery, until everyone reachable is rescued or batteries run out (`stranded`).

## Quick Use

```python
from csp import RobotSpec, allocate_tasks, plan_all_waves

# 1) Default robots from env.get_robot_bases() (infinite battery)
result = allocate_tasks(env)

# 2) Custom robots with battery and availability limits
robots = [
    RobotSpec("R0", pos=(1, 8), battery=60),
    RobotSpec("R1", pos=(18, 8), battery=60),
]
result = allocate_tasks(env, robots=robots, objective="cost")  # or "makespan"
task_r0 = result.for_robot("R0")  # TaskAssignment(...) or None

# 3) Plan all waves until rescue completes or batteries run out
waves, stranded = plan_all_waves(env, robots=robots)

# 4) Dynamic re-allocation for idle robots (used by multi_agent.coordinator)
idle_specs = [RobotSpec(r.id, pos=r.pos, battery=r.battery) for r in idle_robots]
result = allocate_tasks(env, robots=idle_specs, excluded_people=claimed_people)
```

## Public Interface

| Export | What it does |
|---|---|
| `allocate_tasks(env, robots=None, people=None, excluded_people=None, algorithm="astar", objective="cost")` | Solves one rescue wave and returns the optimal `AllocationResult`. |
| `plan_all_waves(env, ...)` | Runs consecutive waves from drop-off exits; returns `(waves, stranded_people)`. |
| `greedy_allocate_tasks(env, ...)` | Myopic nearest-person baseline for benchmarking. |
| `precompute_mission_costs(env, robots, people, algorithm="astar")` | Returns `(exit_info, to_person_costs, mission_costs)`. |
| `RobotSpec` | Robot state: `robot_id`, `pos`, `battery=inf`, `available=True`. |
| `TaskAssignment` | Single mission: `robot_id`, `robot_pos`, `person`, `exit`, `priority`, `to_person_cost`, `to_exit_cost`, `total_cost`. |
| `AllocationResult` | Wave output: `assignments`, `unassigned_people`, `unreachable_people`, `num_solutions`, plus `tasks`, `total_cost`, `makespan`, `total_priority`, `for_robot()`, `robot_to_person()`, `assigned_people()`. |

## Demo, Benchmark & Tests

```bash
python -m csp.compare_allocation    # or: python csp/compare_allocation.py
pytest tests/test_csp.py            # or: python tests/test_csp.py
```
