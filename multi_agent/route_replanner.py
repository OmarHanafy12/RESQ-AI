# route_replanner.py
# Re-plans a robot route when the environment changes (fire, smoke, obstacles).

import math

from csp.models import Coord
from environment.environment import Environment
from multi_agent.robot import Robot
from pathfinding.search import find_path_env, is_path_valid


def route_cost(env: Environment, route: list[Coord]) -> float:
    total_cost = 0
    for x, y in route[1:]:
        total_cost += env.move_cost(x, y)
    return total_cost


def replan(
    env: Environment,
    robot: Robot,
    current_route: list[Coord],
    goal: Coord,
    algorithm: str = "astar",
) -> list[Coord] | None:

    if not _valid_coord(env, robot.pos) or not _valid_coord(env, goal):
        return None

    remaining_route = _remaining_route(current_route, robot.pos)

    if (
        remaining_route
        and remaining_route[-1] == goal
        and check_new_route(env, remaining_route)
        and route_cost(env, remaining_route) <= robot.battery
    ):
        return remaining_route

    new_route, new_cost, _ = find_path_env(
        env,
        robot.pos,
        goal,
        algorithm
    )

    if (
        new_route is not None
        and new_route
        and new_route[0] == robot.pos
        and new_route[-1] == goal
        and check_new_route(env, new_route)
        and new_cost <= robot.battery
    ):
        return new_route

    return None


def replan_to_nearest_exit(
    env: Environment,
    robot: Robot,
    algorithm: str = "astar",
) -> tuple[list[Coord] | None, Coord | None]:
    # Try every exit and keep the cheapest route the robot can still afford.
    # Returns (route, exit), or (None, None) when no exit can be reached.
    if not _valid_coord(env, robot.pos):
        return None, None

    best_route = None
    best_exit = None
    best_cost = math.inf

    for exit_pos in env.get_exits():
        route, cost, _ = find_path_env(env, robot.pos, exit_pos, algorithm)

        if (
            route
            and route[0] == robot.pos
            and route[-1] == exit_pos
            and check_new_route(env, route)
            and cost <= robot.battery
            and cost < best_cost
        ):
            best_route = route
            best_exit = exit_pos
            best_cost = cost

    return best_route, best_exit


def _remaining_route(
    route: list[Coord],
    current_pos: Coord
) -> list[Coord] | None:
    if not route:
        return None

    try:
        current_index = route.index(current_pos)
    except ValueError:
        return None

    return route[current_index:]


def _valid_coord(env: Environment, coord: object) -> bool:
    return (
        isinstance(coord, tuple)
        and len(coord) == 2
        and all(
            isinstance(value, int) and not isinstance(value, bool)
            for value in coord
        )
        and env.in_bounds(*coord)
    )


def check_new_route(env: Environment, new_route: list[Coord]) -> bool:
    return len(new_route) < 2 or is_path_valid(env, new_route[1:])
