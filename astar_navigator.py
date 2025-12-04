import random
from typing import Callable

import pygame
import pygame.locals
import sys
from NavMesh import NavMeshCell, make_maze, render_maze


def astar(start_cell: NavMeshCell, end_cell: NavMeshCell) -> list[NavMeshCell] | None:
    """
    Find the shortest path between two cells using the A* pathfinding algorithm
    Do not access any variable that starts with an underscore, use the properties instead.
    You can access a cell's coordinates with cell.coord and its neighbors with cell.neighbors.
    If you need to get the distance between two cells, use cell.distance(other_cell)

    Args:
        start_cell (NavMeshCell): The starting location
        end_cell (NavMeshCell): The ending location

    Returns:
        list[NavMeshCell] | None: A list of NavMeshCells (representing the shortest path) or None
            if there is no valid path between the two locations.
    """
    # TODO: Replace this dummy return with the correct code!
    return None


# Don't modify anything below here.


def render_line(
    screen: pygame.Surface,
    path: list[NavMeshCell],
    c_func: Callable[[float, float], tuple[float, float]],
) -> pygame.Surface:
    points = [c_func(p.coord.x, p.coord.y) for p in path]
    output = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    pygame.draw.lines(output, "#ff0000", False, points, 5)
    return output


def main():
    fps = 60
    fps_clock = pygame.time.Clock()
    pygame.init()
    screen = pygame.display.set_mode((800, 800))

    rows, cols = 20, 20
    cells, maze_poly = make_maze(screen.get_width(), screen.get_height(), (rows, cols))
    cell_width, cell_height = screen.get_width() / cols, screen.get_height() / rows

    def mesh_coord_to_screen_coord(x: float, y: float) -> tuple[float, float]:
        return (cell_width * (x + 0.5), cell_height * (y + 0.5))

    start, end = random.choice(list(cells)), random.choice(list(cells))
    path = astar(start, end)
    if path:
        line = render_line(screen, path, mesh_coord_to_screen_coord)
    else:
        line = None
    maze_surface = render_maze(screen, maze_poly)

    while True:
        screen.fill("#000000")

        for event in pygame.event.get():
            if event.type == pygame.locals.QUIT:
                pygame.quit()
                sys.exit()

        screen.blit(maze_surface, (0, 0))
        if line:
            screen.blit(line, (0, 0))
        pygame.draw.circle(
            screen,
            "#4787ff",
            mesh_coord_to_screen_coord(start.coord.x, start.coord.y),
            7,
        )
        pygame.draw.circle(
            screen,
            "#0acb00",
            mesh_coord_to_screen_coord(end.coord.x, end.coord.y),
            7,
        )

        pygame.display.flip()
        fps_clock.tick(fps)


if __name__ == "__main__":
    main()
