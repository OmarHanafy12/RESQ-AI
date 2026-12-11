# RESQ-AI — Visualization & Evaluation

## Overview

This module is responsible for visualizing the RESQ-AI hospital rescue simulation and evaluating the performance of its algorithms and multi-agent system.

It provides a graphical representation of the hospital environment, displays robot missions and simulation activity, and presents evaluation results through charts and an interactive dashboard.

## 1. Pygame Visualization

The visualization interface was developed using **Pygame** to make the simulation easier to observe and understand.

It includes:

- Hospital layout, rooms, corridors, walls, and exits.
- Rescue robots and their positions.
- Patients and their locations.
- Fire and smoke hazards.
- Robot routes and mission progress.
- Visual indicators for robot and simulation status.

The interface helps demonstrate how the rescue system operates inside the hospital environment.

## 2. Simulation Scenarios

Two simulation entry points are provided:

- **Normal Scenario:** Runs a normal hospital environment to demonstrate the rescue process.
- **Main Simulation:** Runs the main demo environment using the shared multi-agent system.

Both use the visualization components to display the simulation.

## 3. Performance Evaluation

The evaluation module contains experiments and comparison tools for analyzing system performance.

### Evaluation Scripts

| File | Purpose |
|---|---|
| `evaluator.py` | Evaluation utilities and performance measurements |
| `compare_evaluation.py` | Comparison of evaluation results |
| `multi_agent_evaluator.py` | Evaluation of multi-agent rescue performance |
| `visualize_evaluation.py` | Visualization of evaluation metrics |

### Evaluation Metrics

The evaluation results include:

- **Success Rate:** Measures the proportion of successful rescue tasks.
- **Execution Time:** Measures algorithm execution time.
- **Average Path Cost:** Measures the cost of generated paths.
- **Average Path Length:** Measures the number of steps in paths.
- **Nodes Explored:** Measures the number of explored search nodes.

These metrics help analyze the behavior and performance of the implemented algorithms and rescue system.

## 4. Results Dashboard

A dashboard was developed using **Streamlit**, **Pandas**, and **Plotly** to present evaluation results in a visual and accessible format.

It provides charts for comparing performance metrics and reviewing the experimental results.

The dashboard reads its evaluation data from:

`evaluation/results/evaluation_results.csv`

### Evaluation Outputs

The `evaluation/results/` directory contains:

- `evaluation_results.csv`
- `average_path_cost.png`
- `average_path_length.png`
- `execution_time.png`
- `nodes_explored.png`
- `success_rate.png`

## 5. Project Structure

```text
RESQ-AI/
│
├── visualization/
│   ├── README.md
│   ├── main.py
│   ├── normal_case.py
│   ├── harder_case.py
│   ├── dashboard.py
│   └── scenarios/
│       └── normal_environment.py
│
└── evaluation/
    ├── evaluator.py
    ├── compare_evaluation.py
    ├── multi_agent_evaluator.py
    ├── visualize_evaluation.py
    └── results/
        ├── evaluation_results.csv
        ├── average_path_cost.png
        ├── average_path_length.png
        ├── execution_time.png
        ├── nodes_explored.png
        └── success_rate.png
```

## 6. Installation

Make sure the project dependencies are installed in your Python environment.

```bash
pip install pygame streamlit pandas plotly
```

## 7. How to Run

Run the normal scenario:

```bash
python -m visualization.normal_case
```

Run the main simulation:

```bash
python -m visualization.main
```

Run the evaluation dashboard:

```bash
streamlit run visualization/dashboard.py
```

## 8. My Contribution

**Role: Visualization & Evaluation**

My contribution focused on making the rescue simulation observable and evaluating its performance.

- Developed the Pygame visualization interface.
- Implemented visual representations of the hospital environment, robots, patients, routes, and hazards.
- Prepared separate simulation entry points for demonstrating different environments.
- Worked on visualizing robot missions and simulation status.
- Contributed to the evaluation workflow and performance result visualizations.
- Developed the Streamlit performance dashboard to present evaluation metrics and experimental results.
- Prepared the project presentation and visual demonstration.

---

*RESQ-AI — Visualization & Evaluation Module*