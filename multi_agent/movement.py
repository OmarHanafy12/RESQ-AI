
from csp.models import Coord


def env_check(pos: Coord) -> bool:
    if not (
        isinstance(pos, tuple)
        and len(pos) == 2
        and all(
            isinstance(value, int) and not isinstance(value, bool)
            for value in pos
        )
    ):
        raise ValueError(f"Invalid position: {pos}")

    return True


def movement(robot, env, pos: Coord, new_pos: Coord) -> Coord:
    env_check(pos)
    env_check(new_pos)

    if pos != robot.pos:
        raise ValueError("Starting position does not match robot position.")

    distance = abs(new_pos[0] - pos[0]) + abs(new_pos[1] - pos[1])

    if distance != 1:
        raise ValueError("Robot can move only one cell at a time.")

    if not env.in_bounds(*new_pos):
        raise ValueError(f"Position {new_pos} is outside the environment.")

    if not env.is_walkable(*new_pos):
        raise ValueError(f"Cannot move to {new_pos}: not walkable.")

    move_cost = env.move_cost(*new_pos)

    if robot.battery < move_cost:
        raise ValueError("Battery is low, cannot move.")

    robot.pos = new_pos
    robot.battery -= move_cost

    return new_pos
