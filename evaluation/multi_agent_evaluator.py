
import time

from scenarios.scenarios import build_random_scenario
from multi_agent.robot import Robot
from multi_agent.coordinator import Coordinator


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


def evaluate_multi_agent(env, algorithm="astar", max_steps=500):

    robots = [
        Robot(i + 1, base)
        for i, base in enumerate(env.get_robot_bases())
    ]

    coordinator = Coordinator(robots, env, algorithm)

    initial_people = len(env.get_people())
    total_movement_cost = 0
    simulation_steps = 0

    start_time = time.perf_counter()

    while simulation_steps < max_steps:

        old_positions = {
            robot.robot_id: robot.pos
            for robot in robots
        }

        approved_moves = coordinator.step()

        for robot in robots:
            if robot.pos != old_positions[robot.robot_id]:
                total_movement_cost += env.move_cost(*robot.pos)

        env.step()
        simulation_steps += 1

        active_missions = any(
            robot.current_task is not None
            for robot in robots
        )

        if not active_missions and not approved_moves:
            break

        if len(coordinator.rescued) == initial_people:
            break
    print("\n--- DEBUG INFORMATION ---")
    print("Failed people:", coordinator.failed_people)

    for robot in robots:
        print(
            f"Robot {robot.robot_id}:",
            "Position:", robot.pos,
            "Task:", robot.current_task,
            "Stage:", robot.route_stage,
            "Available:", robot.available,
            "Carrying:", robot.carrying,
            "Route length:", len(robot.current_route)
        )
    execution_time = (time.perf_counter() - start_time) * 1000

    rescued_people = len(coordinator.rescued)
    remaining_people = len(env.get_people())

    success_rate = (
        rescued_people / initial_people * 100
        if initial_people > 0 else 0
    )

    return {
        "algorithm": algorithm.upper(),
        "total_people": initial_people,
        "rescued_people": rescued_people,
        "remaining_people": remaining_people,
        "success_rate": success_rate,
        "simulation_steps": simulation_steps,
        "execution_time_ms": execution_time,
        "total_movement_cost": total_movement_cost
    }


def main():

    algorithms = ["astar", "ucs"]

    for scenario in SCENARIOS:

        print("\n" + "=" * 55)
        print(scenario["name"])
        print("=" * 55)

        for algorithm in algorithms:

            env = build_random_scenario(
                seed=scenario["seed"],
                n_people=scenario["people"],
                n_fires=scenario["fires"],
                n_obstacles=scenario["obstacles"],
                n_smoke=scenario["smoke"],
                n_robots=2
            )

            results = evaluate_multi_agent(env, algorithm)

            print(f"\nAlgorithm: {results['algorithm']}")
            print(
                f"People Rescued: "
                f"{results['rescued_people']}/{results['total_people']}"
            )
            print(
                f"People Remaining: "
                f"{results['remaining_people']}"
            )
            print(
                f"Rescue Success Rate: "
                f"{results['success_rate']:.2f}%"
            )
            print(
                f"Simulation Steps: "
                f"{results['simulation_steps']}"
            )
            print(
                f"Execution Time: "
                f"{results['execution_time_ms']:.2f} ms"
            )
            print(
                f"Total Movement Cost: "
                f"{results['total_movement_cost']:.2f}"
            )


if __name__ == "__main__":
    main()