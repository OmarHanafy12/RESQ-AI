
from scenarios.scenarios import build_random_scenario
from evaluation.evaluator import evaluate_pathfinding


SCENARIOS = [
    {
        "name": "Normal Conditions",
        "seed": 0,
        "people": 6,
        "fires": 0,
        "obstacles": 0,
        "smoke": 0
    },
    {
        "name": "Fire Emergency",
        "seed": 1,
        "people": 6,
        "fires": 2,
        "obstacles": 3,
        "smoke": 0
    },
    {
        "name": "Smoke Emergency",
        "seed": 2,
        "people": 6,
        "fires": 1,
        "obstacles": 2,
        "smoke": 5
    },
    {
        "name": "Multiple Hazards",
        "seed": 3,
        "people": 8,
        "fires": 3,
        "obstacles": 5,
        "smoke": 5
    },
    {
        "name": "Critical Emergency",
        "seed": 4,
        "people": 10,
        "fires": 4,
        "obstacles": 6,
        "smoke": 8
    }
]
def main():
    algorithms = ["ucs", "astar"]
    for scenario in SCENARIOS:
        env = build_random_scenario(
            seed=scenario["seed"],
            n_people=scenario["people"],
            n_fires=scenario["fires"],
            n_obstacles=scenario["obstacles"],
            n_smoke=scenario["smoke"],
            n_robots=2
        )
        print(f"\n{'=' * 15} {scenario['name']} {'=' * 15}")
        for algorithm in algorithms:
            results = evaluate_pathfinding(env, algorithm)
            print(f"\nAlgorithm: {results['algorithm']}")
            print(f"Reachable People: {results['reachable_people']}/{results['total_people']}")
            print(f"Success Rate: {results['success_rate']:.2f}%")
            print(f"Average Path Cost: {results['avg_path_cost']:.2f}")
            print(f"Average Path Length: {results['avg_path_length']:.2f}")
            print(f"Nodes Explored: {results['nodes_explored']}")
            print(f"Execution Time: {results['execution_time_ms']:.2f} ms")
if __name__ == "__main__":
    main()
