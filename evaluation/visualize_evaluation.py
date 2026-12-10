
import matplotlib.pyplot as plt
import csv
from pathlib import Path

from scenarios.scenarios import build_random_scenario
from evaluation.evaluator import evaluate_pathfinding


SCENARIOS = [
    {"name": "Normal", "seed": 0, "people": 6, "fires": 0, "obstacles": 0, "smoke": 0},
    {"name": "Fire Emergency", "seed": 1, "people": 6, "fires": 2, "obstacles": 3, "smoke": 0},
    {"name": "Smoke Emergency", "seed": 2, "people": 6, "fires": 1, "obstacles": 2, "smoke": 5},
    {"name": "Multiple Hazards", "seed": 3, "people": 8, "fires": 3, "obstacles": 5, "smoke": 5},
    {"name": "Critical Emergency", "seed": 4, "people": 10, "fires": 4, "obstacles": 6, "smoke": 8}
]


def collect_results():
    results = {"UCS": [], "ASTAR": []}

    for scenario in SCENARIOS:
        for algorithm in ["ucs", "astar"]:
            env = build_random_scenario(
                seed=scenario["seed"],
                n_people=scenario["people"],
                n_fires=scenario["fires"],
                n_obstacles=scenario["obstacles"],
                n_smoke=scenario["smoke"],
                n_robots=2
            )

            result = evaluate_pathfinding(env, algorithm)
            result["scenario"] = scenario["name"]
            results[result["algorithm"]].append(result)

    return results


def save_results_csv(results, output_folder):
    csv_path = output_folder / "evaluation_results.csv"

    columns = [
        "scenario",
        "algorithm",
        "total_people",
        "reachable_people",
        "success_rate",
        "avg_path_cost",
        "avg_path_length",
        "nodes_explored",
        "execution_time_ms"
    ]

    with open(csv_path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()

        for algorithm in ["UCS", "ASTAR"]:
            for result in results[algorithm]:
                writer.writerow({
                    column: result[column]
                    for column in columns
                })

    print(f"CSV saved: {csv_path}")


def draw_comparison(results, metric, title, ylabel, filename, output_folder):
    names = [scenario["name"] for scenario in SCENARIOS]
    ucs_values = [r[metric] for r in results["UCS"]]
    astar_values = [r[metric] for r in results["ASTAR"]]

    x = range(len(names))
    width = 0.35

    plt.figure(figsize=(11, 6))

    plt.bar(
        [i - width / 2 for i in x],
        ucs_values,
        width,
        label="UCS"
    )

    plt.bar(
        [i + width / 2 for i in x],
        astar_values,
        width,
        label="A*"
    )

    plt.title(title)
    plt.xlabel("Scenarios")
    plt.ylabel(ylabel)
    plt.xticks(list(x), names, rotation=15)
    plt.legend()
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(output_folder / filename, dpi=300)
    plt.show()
    plt.close()


def main():
    output_folder = Path("evaluation/results")
    output_folder.mkdir(parents=True, exist_ok=True)

    results = collect_results()

    save_results_csv(results, output_folder)

    draw_comparison(
        results,
        "execution_time_ms",
        "Execution Time Comparison",
        "Time (ms)",
        "execution_time.png",
        output_folder
    )

    draw_comparison(
        results,
        "nodes_explored",
        "Nodes Explored Comparison",
        "Number of Nodes",
        "nodes_explored.png",
        output_folder
    )

    draw_comparison(
        results,
        "success_rate",
        "Success Rate Comparison",
        "Success Rate (%)",
        "success_rate.png",
        output_folder
    )

    draw_comparison(
        results,
        "avg_path_cost",
        "Average Path Cost Comparison",
        "Average Path Cost",
        "average_path_cost.png",
        output_folder
    )

    draw_comparison(
        results,
        "avg_path_length",
        "Average Path Length Comparison",
        "Average Path Length",
        "average_path_length.png",
        output_folder
    )


    print("\nAll evaluation results were saved in evaluation/results/")


if __name__ == "__main__":
    main()
