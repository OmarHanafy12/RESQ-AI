import math

from csp.models import Coord, RobotId, RobotSpec, TaskAssignment


class Robot:

    def __init__(
        self,
        robot_id: RobotId,
        pos: Coord,
        battery: float = math.inf,
        available: bool = True,
    ) -> None:
        spec = RobotSpec(robot_id, pos, battery, available)
        self.robot_id = spec.robot_id
        self.pos = spec.pos
        self.battery = spec.battery
        self.available = spec.available
        self.current_task: TaskAssignment | None = None
        self.current_route: list[Coord] = []
        self.route_stage: str | None = None
        self.carrying = False

    def to_spec(self) -> RobotSpec:
        return RobotSpec(
            robot_id=self.robot_id,
            pos=self.pos,
            battery=self.battery,
            available=self.available,
        )

    def set_mission(self, task: TaskAssignment) -> None:
        
        if not isinstance(task, TaskAssignment):
            raise TypeError("task must be a TaskAssignment instance")
        if task.robot_id != self.robot_id:
            raise ValueError(
                f"Task belongs to robot {task.robot_id!r}, not {self.robot_id!r}."
            )

        self.current_task = task
        self.current_route = []
        self.route_stage = "to_person"
        self.carrying = False
        self.available = False

