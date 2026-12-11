from environment.environment import Environment
from environment.building_layout import build_sample_hospital


def build_normal_environment():
    env = Environment(20, 12, seed=1)
    build_sample_hospital(env.grid)

    env.add_exit(0, 8)
    env.add_exit(19, 8)

    for x, y, priority in [
        (3, 2, 2),
        (9, 3, 3),
        (16, 2, 1),
        (4, 9, 1),
        (15, 10, 2)
    ]:
        env.add_person(x, y, priority)

    env.add_robot_base(1, 8)
    env.add_robot_base(18, 8)

    return env