
import time
import math
from pathfinding.search import find_path_env

def evaluate_pathfinding(env, algorithm="astar"):
    start_time = time.perf_counter()
    people = sorted(env.get_people())
    exits = sorted(env.get_exits())
    total_nodes = 0
    reachable_people = 0
    total_path_cost = 0
    total_path_length = 0
    for person in people:
        best_cost = math.inf   #باعتبار ان مفيش مسار لسه 
        best_length = 0
        for exit_pos in exits:
            path, cost, nodes = find_path_env(
                env, person, exit_pos, algorithm
            )
            total_nodes += nodes
            if path is not None and cost < best_cost:
                best_cost = cost
                best_length = len(path) - 1
        if best_cost < math.inf:
            reachable_people += 1
            total_path_cost += best_cost
            total_path_length += best_length
    execution_time = (time.perf_counter() - start_time) * 1000  # بحول الوقت ل ملى ساكند
    if reachable_people > 0:
        avg_path_cost = total_path_cost / reachable_people
        avg_path_length = total_path_length / reachable_people
    else:
        avg_path_cost = 0
        avg_path_length = 0
    success_rate = (
        reachable_people / len(people) * 100 if people else 0
    )
    return {
        "algorithm": algorithm.upper(),
        "total_people": len(people),
        "reachable_people": reachable_people,
        "success_rate": success_rate,
        "avg_path_cost": avg_path_cost,
        "avg_path_length": avg_path_length,
        "nodes_explored": total_nodes,
        "execution_time_ms": execution_time,
    }
