# coordinator.py
# Coordinates all rescue robots: gives missions to free robots, plans routes,
# resolves move conflicts and updates mission stages at every step.

from dataclasses import replace

from csp.allocator import allocate_tasks
from multi_agent.route_planner import plan_mission_routes
from multi_agent.movement import movement
from multi_agent.route_replanner import replan, replan_to_nearest_exit


class Coordinator:
    def __init__(self, robots, env, algorithm="astar"):
        self.robots = robots
        self.env = env
        self.assignments = {robot.robot_id: None for robot in robots}
        self.routes = {}
        self.algorithm = algorithm
        self.robot_map = {
            robot.robot_id: robot for robot in robots
        }
        # People whose mission could not be planned (never tried again)
        self.failed_people = set()
        # People who reached an exit with a robot
        self.rescued = []

    def _free_robots(self):
        # A robot is free when it has no mission and is available
        return [
            robot for robot in self.robots
            if robot.current_task is None and robot.available
        ]

    def _excluded_people(self):
        # People that must not be given to a free robot
        excluded = set(self.failed_people)

        # People that another robot is already handling
        for robot in self.robots:
            if robot.current_task is not None:
                excluded.add(robot.current_task.person)

        # People standing in fire cannot be rescued any more
        for person in self.env.get_people():
            if self.env.has_fire(*person):
                excluded.add(person)

        return excluded

    def _start_mission(self, robot, task):
        # Give the task to the robot and plan its two routes
        robot.set_mission(task)

        route_plan = plan_mission_routes(
            self.env,
            robot,
            task,
            algorithm=self.algorithm
        )

        if route_plan.success:
            self.assignments[robot.robot_id] = task
            self.routes[robot.robot_id] = route_plan
            robot.current_route = list(route_plan.to_person_route)

        else:
            # Planning failed: free the robot and never retry this person
            self.failed_people.add(task.person)
            robot.current_task = None
            robot.available = True
            robot.current_route = []
            robot.route_stage = None
            robot.carrying = False
            self.routes[robot.robot_id] = None
            self.assignments[robot.robot_id] = None

    def allocate(self):
        # Only free robots take part, so calling this during the simulation
        # never touches robots that are already on a mission.
        # Returns the allocation result, or None if no robot is free.
        free_robots = self._free_robots()

        if not free_robots:
            return None

        results = allocate_tasks(
            self.env,
            robots=[robot.to_spec() for robot in free_robots],
            people=None,
            excluded_people=self._excluded_people(),
            algorithm=self.algorithm
        )

        for robot in free_robots:
            task = results.for_robot(robot.robot_id)

            if task is not None:
                self._start_mission(robot, task)

        return results

    def step(self):
        # One coordinator step: give missions to free robots, then move all robots
        self.allocate()
        return self.move_robots()

    def get_next_move(self, robot):
        current_route = robot.current_route

        if not current_route:
            return None

        if robot.pos not in current_route:
            return None

        current_index = current_route.index(robot.pos)

        if current_index + 1 >= len(current_route):
            return None

        return current_route[current_index + 1]

    def resolve_conflicts(self, proposed_moves):
        approved_moves = {}
        taken_positions = set()

        for robot_id, new_pos in proposed_moves.items():

            if new_pos in taken_positions:
                continue

            occupied = any(
                other.robot_id != robot_id and other.pos == new_pos
                for other in self.robots
            )

            if occupied:
                continue

            approved_moves[robot_id] = new_pos
            taken_positions.add(new_pos)

        return approved_moves

    def move_robots(self):
        self.update_routes()

        proposed_moves = {}

        for robot in self.robots:
            next_pos = self.get_next_move(robot)

            if next_pos is not None:
                proposed_moves[robot.robot_id] = next_pos

        approved_moves = self.resolve_conflicts(proposed_moves)

        for robot_id, new_pos in approved_moves.items():
            robot = self.robot_map[robot_id]

            movement(
                robot,
                self.env,
                robot.pos,
                new_pos
            )

        for robot in self.robots:
            self.update_mission(robot)

        return approved_moves

    def update_mission(self, robot):
        if robot.current_task is None:
            return

        if robot.route_stage == "to_person":

            if robot.pos == robot.current_task.person:
                route_plan = self.routes[robot.robot_id]

                if route_plan is not None:
                    robot.carrying = True
                    robot.route_stage = "to_exit"
                    robot.current_route = list(route_plan.to_exit_route)

                    # The person is with the robot now, not in the building,
                    # so the fire can no longer hit them at the old cell.
                    self.env.remove_person(*robot.current_task.person)

                else:
                    robot.current_route = []
                    robot.route_stage = None
                    robot.carrying = False
                    robot.current_task = None
                    robot.available = True
                    self.routes[robot.robot_id] = None
                    self.assignments[robot.robot_id] = None

        elif robot.route_stage == "to_exit":

            if robot.pos == robot.current_task.exit:
                robot.route_stage = None
                self.rescued.append(robot.current_task.person)
                robot.current_task = None
                robot.carrying = False
                robot.current_route = []
                self.routes[robot.robot_id] = None
                self.assignments[robot.robot_id] = None
                robot.available = True

    def update_routes(self):
        for robot in self.robots:
            if robot.current_task is None:
                continue

            if robot.route_stage == "to_person":
                goal = robot.current_task.person

            elif robot.route_stage == "to_exit":
                goal = robot.current_task.exit

            else:
                continue

            new_route = replan(
                self.env,
                robot,
                robot.current_route,
                goal,
                algorithm=self.algorithm
            )

            if new_route is not None:
                robot.current_route = new_route

            elif robot.route_stage == "to_exit":
                # The assigned exit is blocked: try every other exit
                route, new_exit = replan_to_nearest_exit(
                    self.env,
                    robot,
                    algorithm=self.algorithm
                )

                if route is not None:
                    robot.current_task = replace(
                        robot.current_task,
                        exit=new_exit
                    )
                    robot.current_route = route

                else:
                    # No exit reachable right now, wait and try again next step
                    robot.current_route = []
                    robot.available = False

            else:
                robot.current_task = None
                robot.available = True
                robot.current_route = []
                robot.route_stage = None
                robot.carrying = False
                self.routes[robot.robot_id] = None
                self.assignments[robot.robot_id] = None
