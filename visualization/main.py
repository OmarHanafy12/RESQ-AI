import pygame
from scenarios.demo_environment import build_demo_environment
from multi_agent.robot import Robot
from multi_agent.coordinator import Coordinator
from visualization.harder_case import EnvironmentRenderer

LEGEND_WIDTH = 240
MARGIN = 20
BG_COLOR = (15, 18, 24)
MAX_STEPS = 60


def main():
    pygame.init()
    environment = build_demo_environment()
    print("Environment created", flush=True)

    robots = [
        Robot(i + 1, base)
        for i, base in enumerate(environment.get_robot_bases())
    ]

    coordinator = Coordinator(robots, environment)
    print("Coordinator created", flush=True)

    cell_size = 40
    map_w = environment.width * cell_size
    map_h = environment.height * cell_size

    screen_width = map_w + LEGEND_WIDTH * 2 + MARGIN * 3
    screen_height = map_h + 220

    screen = pygame.display.set_mode((screen_width, screen_height))
    print("Screen created", flush=True)
    pygame.display.set_caption("RESQ-AI - Hospital Visualization")

    renderer = EnvironmentRenderer(
        screen,
        environment,
        cell_size=cell_size,
        offset_x=LEGEND_WIDTH + MARGIN * 2,
        offset_y=MARGIN,
        coordinator=coordinator
    )
    print("Renderer created", flush=True)

    clock = pygame.time.Clock()
    running = True
    paused = False
    step_interval = 500
    last_step_time = pygame.time.get_ticks()
    simulation_steps = 0
    total_movement_cost = 0

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused

                elif event.key == pygame.K_n and paused:
                    if simulation_steps < MAX_STEPS:
                        old_positions = {
                            robot.robot_id: robot.pos for robot in robots
                        }

                        coordinator.step()

                        for robot in robots:
                            if robot.pos != old_positions[robot.robot_id]:
                                total_movement_cost += environment.move_cost(*robot.pos)

                        environment.step()
                        simulation_steps += 1
                        renderer.simulation_time = simulation_steps * step_interval / 1000
                        renderer.total_movement_cost = total_movement_cost

        current_time = pygame.time.get_ticks()

        if not paused and simulation_steps < MAX_STEPS:
            if current_time - last_step_time >= step_interval:
                old_positions = {
                    robot.robot_id: robot.pos for robot in robots
                }

                coordinator.step()

                for robot in robots:
                    if robot.pos != old_positions[robot.robot_id]:
                        total_movement_cost += environment.move_cost(*robot.pos)

                environment.step()
                simulation_steps += 1
                renderer.simulation_time = simulation_steps * step_interval / 1000
                renderer.total_movement_cost = total_movement_cost
                last_step_time = current_time

        screen.fill(BG_COLOR)
        renderer.render()
        # print("Render completed", flush=True)
        pygame.display.flip()
        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()
