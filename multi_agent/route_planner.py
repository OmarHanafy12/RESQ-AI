from dataclasses import dataclass
import math

from csp.models import Coord, TaskAssignment
from environment.environment import Environment
from multi_agent.robot import Robot
from pathfinding.search import find_path_env


@dataclass(frozen=True)
class RoutePlan:
    to_person_route: list[Coord] | None
    to_exit_route: list[Coord] | None
    to_person_cost: float
    to_exit_cost: float
    failure_reason: str | None = None

    @property
    def success(self) -> bool:
        return self.failure_reason is None

    @property
    def total_cost(self) -> float:
        if self.to_person_route is None or self.to_exit_route is None:
            return math.inf
        return self.to_person_cost + self.to_exit_cost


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


def _route_matches(path: list[Coord] | None, start: Coord, goal: Coord) -> bool:
    return path is not None and bool(path) and path[0] == start and path[-1] == goal


def plan_mission_routes(
    env: Environment,
    robot: Robot,
    task: TaskAssignment,
    algorithm: str = "astar"
) -> RoutePlan:

    if not isinstance(env, Environment):
        raise TypeError("env must be an Environment instance.")

    if not isinstance(robot, Robot):
        raise TypeError("robot must be a Robot instance.")

    if not isinstance(task, TaskAssignment):
        raise TypeError("task must be a TaskAssignment instance.")

    if task.robot_id != robot.robot_id:
        return RoutePlan(
            None, None, math.inf, math.inf,
            "Task belongs to a different robot."
        )

    start = robot.pos

    if not _valid_coord(env, start):
        return RoutePlan(
            None, None, math.inf, math.inf,
            "Robot position is invalid or out of bounds."
        )

    if not _valid_coord(env, task.person):
        return RoutePlan(
            None, None, math.inf, math.inf,
            "Person coordinate is invalid or out of bounds."
        )

    if not _valid_coord(env, task.exit):
        return RoutePlan(
            None, None, math.inf, math.inf,
            "Assigned exit coordinate is invalid or out of bounds."
        )

    first_path, first_cost, _ = find_path_env(
        env, start, task.person, algorithm
    )

    if not _route_matches(first_path, start, task.person):
        return RoutePlan(
            None, None, math.inf, math.inf,
            "Person is unreachable from the robot's current position."
        )

    second_path, second_cost, _ = find_path_env(
        env, task.person, task.exit, algorithm
    )

    if not _route_matches(second_path, task.person, task.exit):
        return RoutePlan(
            first_path, None, first_cost, math.inf,
            "Assigned exit is unreachable from the person."
        )

    if not math.isfinite(first_cost) or not math.isfinite(second_cost):
        return RoutePlan(
            first_path, second_path, first_cost, second_cost,
            "Route cost is not finite."
        )

    total_cost = first_cost + second_cost

    if total_cost > robot.battery:
        return RoutePlan(
            first_path, second_path, first_cost, second_cost,
            f"Mission cost {total_cost} exceeds available battery {robot.battery}."
        )

    return RoutePlan(
        first_path,
        second_path,
        first_cost,
        second_cost
    )

