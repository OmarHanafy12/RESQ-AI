# demo_multi_agent.py
# Console demo of the multi-agent rescue: robots take missions from the CSP,
# plan routes with A*, and move step by step while the fire spreads.
# Free robots automatically take the next person who can still be saved.
# Run from the project root folder: python demo_multi_agent.py

from scenarios.demo_environment import build_demo_environment
from multi_agent.robot import Robot
from multi_agent.coordinator import Coordinator

MAX_STEPS = 60
IDLE_LIMIT = 3  # stop after this many steps with every robot idle or stuck


def describe_robot(robot):
    # Short status of one robot: id, position and mission stage
    stage = robot.route_stage or "idle"
    return f"R{robot.robot_id}@{robot.pos} {stage}"


def is_stuck(robot):
    # Stuck = has a mission but no route to follow
    return robot.current_task is not None and not robot.current_route


def main():
    env = build_demo_environment()

    # One robot per robot base defined by the environment
    robots = [Robot(i + 1, base) for i, base in enumerate(env.get_robot_bases())]
    coordinator = Coordinator(robots, env)

    known_person = {robot.robot_id: None for robot in robots}
    known_exit = {robot.robot_id: None for robot in robots}
    stuck_reported = set()
    waiting_steps = 0

    for step in range(1, MAX_STEPS + 1):
        try:
            coordinator.step()
        except ValueError as error:
            print(f"Step {step:02d} | movement error: {error}")
            break

        # Report every new mission, exit change and stuck robot once
        for robot in robots:
            task = robot.current_task
            person = task.person if task is not None else None
            exit_pos = task.exit if task is not None else None

            if person is not None and person != known_person[robot.robot_id]:
                print(
                    f"Step {step:02d} | robot {robot.robot_id} takes person {person} "
                    f"-> exit {exit_pos} (priority {task.priority}, cost {task.total_cost})"
                )
            elif (
                person is not None
                and exit_pos != known_exit[robot.robot_id]
                and known_exit[robot.robot_id] is not None
            ):
                print(
                    f"Step {step:02d} | robot {robot.robot_id} switches to exit {exit_pos}"
                )

            if is_stuck(robot) and robot.robot_id not in stuck_reported:
                print(
                    f"Step {step:02d} | robot {robot.robot_id} is stuck at {robot.pos}: "
                    f"no route to any exit"
                )
                stuck_reported.add(robot.robot_id)

            known_person[robot.robot_id] = person
            known_exit[robot.robot_id] = exit_pos

        sim = env.step()
        status = " | ".join(describe_robot(robot) for robot in robots)
        print(
            f"Step {step:02d} | {status} | "
            f"new fire={len(sim['new_fire'])} people hit={sim['people_hit']}"
        )

        # Stop when every robot is idle or stuck for a few steps in a row
        if all(robot.current_task is None or is_stuck(robot) for robot in robots):
            waiting_steps += 1
        else:
            waiting_steps = 0

        if waiting_steps >= IDLE_LIMIT:
            print("All robots are idle or stuck, stopping.")
            break

    print()
    carried = [r.current_task.person for r in robots if r.carrying and r.current_task]
    waiting = [p for p in env.get_people() if not env.has_fire(*p)]
    lost = [p for p in env.get_people() if env.has_fire(*p)]
    print("Rescued (reached an exit):", coordinator.rescued)
    print("Still carried by a robot:", carried)
    print("Still waiting for rescue:", waiting)
    print("Lost to the fire:", lost)


if __name__ == "__main__":
    main()
