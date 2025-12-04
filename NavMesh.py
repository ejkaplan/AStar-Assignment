from functools import cache
from typing import Self
import pygame
import pygame.locals
import sys
import shapely
import numpy as np

RNG = np.random.default_rng()


class NavMeshCell:

    count = 0

    def __init__(self, coord: shapely.Point):
        self._coord = coord
        self._neighbors: set[Self] = set()
        self._id = NavMeshCell.count
        NavMeshCell.count += 1

    def __str__(self) -> str:
        return f"Cell_{self._id}"

    def __repr__(self) -> str:
        return str(self)

    @property
    def neighbors(self) -> set[Self]:
        return self._neighbors

    def _add_neighbor(self, other: Self):
        self.neighbors.add(other)
        other.neighbors.add(self)

    def distance(self, other: Self) -> float:
        return shapely.distance(self.coord, other.coord)

    @property
    def coord(self) -> shapely.Point:
        return self._coord


def _rc_to_index(row: int, col: int, size: tuple[int, int]) -> int:
    return row * size[1] + col


def _grid_neighbors(size: tuple[int, int]) -> np.ndarray:
    rows, cols = size
    neighbors = np.zeros((rows * cols, rows * cols))
    for row in range(rows):
        for col in range(cols):
            idx = _rc_to_index(row, col, size)
            for neighbor in [
                (row - 1, col),
                (row + 1, col),
                (row, col - 1),
                (row, col + 1),
            ]:
                if not (0 <= neighbor[0] < size[0] and 0 <= neighbor[1] < size[1]):
                    continue
                n_idx = _rc_to_index(*neighbor, size)
                neighbors[idx, n_idx] = 1
                neighbors[n_idx, idx] = 1
    return neighbors


def scale_to_fit(
    map_poly: shapely.Polygon, width: float, height: float
) -> shapely.Polygon:
    minx, miny, maxx, maxy = map_poly.bounds
    map_poly = shapely.affinity.translate(map_poly, -minx, -miny)
    map_poly = shapely.affinity.scale(
        map_poly, width / (maxx - minx), height / (maxy - miny), origin=(0, 0)
    )
    return map_poly


def make_maze(
    width: int, height: int, size: tuple[int, int], corridor_width=0.7
) -> tuple[set[NavMeshCell], shapely.Polygon]:
    rows, cols = size
    neighbors = _grid_neighbors(size)
    connections = np.zeros((rows * cols, rows * cols))
    closed = set()
    frontier = [
        _rc_to_index(RNG.integers(rows, dtype=int), RNG.integers(cols, dtype=int), size)
    ]
    while frontier:
        cell = frontier[-1]
        if RNG.uniform(0, 1) < 0.2:
            my_neighbors = [n for n in np.where(neighbors[cell])[0]]
        else:
            my_neighbors = [
                n
                for n in np.where(neighbors[cell])[0]
                if n not in closed and n not in frontier
            ]
        if len(my_neighbors) == 0:
            closed.add(cell)
            frontier.remove(cell)
            continue
        next_cell = RNG.choice(my_neighbors)
        connections[cell, next_cell] = 1
        frontier.append(next_cell)
    points = {
        _rc_to_index(r, c, size): shapely.Point(r, c)
        for r in range(rows)
        for c in range(cols)
    }
    links = list(zip(*np.where(connections)))
    lines = []
    nodes = {i: NavMeshCell(coord) for i, coord in points.items()}
    for a, b in links:
        lines.append(shapely.LineString([points[a], points[b]]))
        nodes[a]._add_neighbor(nodes[b])
    poly = shapely.union_all(lines).buffer(
        0.5 * corridor_width, cap_style="square", quad_segs=1
    )
    poly = shapely.simplify(poly, 0.01)
    poly = scale_to_fit(poly, width, height)
    return set(nodes.values()), poly


@cache
def render_maze(screen: pygame.Surface, polygon: shapely.Polygon) -> pygame.Surface:
    output = pygame.Surface(screen.get_size())
    for poly in shapely.get_parts(polygon):
        pygame.draw.polygon(output, "#ffffff", poly.exterior.coords)
        for hole in poly.interiors:
            pygame.draw.polygon(output, "#000000", hole.coords)
    return output


def main():
    fps = 60
    fps_clock = pygame.time.Clock()
    pygame.init()
    screen = pygame.display.set_mode((800, 800))

    _, maze_poly = make_maze(screen.get_width(), screen.get_height(), (20, 20))
    maze_surface = render_maze(screen, maze_poly)

    while True:
        screen.fill("#000000")

        for event in pygame.event.get():
            if event.type == pygame.locals.QUIT:
                pygame.quit()
                sys.exit()

        screen.blit(maze_surface, (0, 0))

        pygame.display.flip()
        fps_clock.tick(fps)


if __name__ == "__main__":
    main()
