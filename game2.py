import pygame as py

py.init()

WIDTH = 800
HEIGHT = 800
ROWS = 25
TILE = WIDTH // ROWS

screen = py.display.set_mode((WIDTH, HEIGHT))
py.display.set_caption("A* Game")

logo = py.image.load("VLSC.png").convert_alpha()

w,h = logo.get_size()
MAX_HEIGHT = 128
scale = MAX_HEIGHT / h
new_w = int(w * scale)
new_h = int(h * scale)
logo = py.transform.smoothscale(logo, (new_w, new_h))
    
font = py.font.SysFont(None, 30)

GRID_COLOR = (100, 100, 100)
BG_COLOR = (160, 160, 160)
BARRIER_COLOR = (0, 0, 0)
START_COLOR = (0, 100, 255)
END_COLOR = (255, 0, 0)
PATH_COLOR = (0, 255, 0)

class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = col * TILE
        self.y = row * TILE

        self.g = float("inf")
        self.h = 0
        self.f = float("inf")

        self.is_barrier = False
        self.is_start = False
        self.is_end = False
        self.is_solution_node = False
        self.is_explored = False

    def draw(self, win):
        if self.is_barrier:
            color = BARRIER_COLOR
        elif self.is_start:
            color = START_COLOR
        elif self.is_end:
            color = END_COLOR
        elif self.is_solution_node:
            color = PATH_COLOR
        elif self.is_explored:
            color = (120, 120, 130)
        else:
            color = BG_COLOR

        py.draw.rect(win, color, (self.x, self.y, TILE, TILE))

    def reset(self):
        self.is_barrier = False
        self.is_start = False
        self.is_end = False
        self.is_explored = False

def manhattan(n1, n2):
    return abs(n1.row - n2.row) + abs(n1.col - n2.col)

def make_grid():
    return [[Node(r, c) for c in range(ROWS)] for r in range(ROWS)]
    
def draw_grid(win):
    for i in range(ROWS):
        py.draw.line(win, GRID_COLOR, (0, i * TILE), (WIDTH, i * TILE))
        py.draw.line(win, GRID_COLOR, (i * TILE, 0), (i * TILE, HEIGHT))

solution_found = False
solution_distance = 0

def draw(win, grid, start, end):
    win.fill(BG_COLOR)
    win.blit(logo, (WIDTH//2 - 64, 10))
    for row in grid:
        for node in row:
            node.draw(win)

    win.blit(logo, (WIDTH//2 - logo.get_width()//2, HEIGHT//2 - logo.get_height()//2))
    draw_grid(win)

    if start and end:
        dist = manhattan(start, end)
        text = font.render(f"Estimated Distance (Manhattan): {dist}", True, (0, 0, 0))
        win.blit(text, (10, 10))

    if solution_found:
        text = font.render(f"Actual Distance (Solution): {solution_distance}", True, (0, 0, 0))
        win.blit(text, (WIDTH - 300, 10))

    py.display.update()

def get_neighbors(node, grid):
    neighbors = []
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    for dr, dc in directions:
        r = node.row + dr
        c = node.col + dc
        if 0 <= r < ROWS and 0 <= c < ROWS:
            neighbor = grid[r][c]
            if not neighbor.is_barrier:
                neighbors.append(neighbor)

    return neighbors

def reconstruct_path(came_from, current, start):
        
    while current in came_from:
        current = came_from[current]
        if current != start:
            current.is_solution_node = True

def run_AStar(grid, start, end):
    global screen, solution_distance, solution_found

    if not start or not end:
        return

    open_set = []
    open_set.append(start)

    came_from = {}

    start.g = 0
    start.h = manhattan(start, end)
    start.f = start.h

    closed_set = set()

    while open_set:
        # Allow window to close during algorithm
        for event in py.event.get():
            if event.type == py.QUIT:
                py.quit()
                return

        # Pick node with lowest f
        current = min(open_set, key=lambda node: node.f)

        if current == end:
            reconstruct_path(came_from, end, start)
            end.is_end = True
            start.is_start = True
            solution_distance = end.g
            solution_found = True
            return

        open_set.remove(current)
        closed_set.add(current)

        for neighbor in get_neighbors(current, grid):
            if neighbor in closed_set:
                neighbor.is_explored = True
                continue

            temp_g = current.g + 1

            if temp_g < neighbor.g:
                came_from[neighbor] = current
                neighbor.g = temp_g
                neighbor.h = manhattan(neighbor, end)
                neighbor.f = neighbor.g + neighbor.h

                if neighbor not in open_set:
                    open_set.append(neighbor)
        py.time.wait(2)
        draw(screen, grid, start, end)


def get_clicked_node(pos, grid):
    x, y = pos
    row = y // TILE
    col = x // TILE
    return grid[row][col]

def main():
    grid = make_grid()

    start = None
    end = None
    placing_state = 0  # 0=start, 1=end, 2=barrier

    run = True
    while run:
        draw(screen, grid, start, end)

        for event in py.event.get():
            if event.type == py.QUIT:
                run = False

            if py.mouse.get_pressed()[0]:  # Left click
                node = get_clicked_node(py.mouse.get_pos(), grid)

                if placing_state == 0 and not node.is_end:
                    if start:
                        start.reset()
                    start = node
                    node.is_start = True
                    placing_state = 1

                elif placing_state == 1 and not node.is_start:
                    if end:
                        end.reset()
                    end = node
                    node.is_end = True
                    placing_state = 2

                elif placing_state == 2 and not (node.is_start or node.is_end):
                    node.is_barrier = True

            if py.mouse.get_pressed()[2]:  # Right click
                node = get_clicked_node(py.mouse.get_pos(), grid)
                node.reset()
                if node == start:
                    start = None
                    placing_state = 0
                elif node == end:
                    end = None
                    placing_state = 1

            if event.type == py.KEYDOWN and event.key == py.K_RETURN:
                run_AStar(grid, start, end)                


    py.quit()

main()
