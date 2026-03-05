"""
Pygame GUI for the AI Pathfinder application.
Window title: GOOD PERFORMANCE TIME APP
"""

import pygame
import sys
from grid import (
    Grid, EMPTY, WALL, START, TARGET, EXPLORED, FRONTIER, PATH, DYNAMIC_WALL
)
from algorithms import ALGORITHMS, dls

# ── Colours ──────────────────────────────────────────────────────────────────
WHITE       = (255, 255, 255)
BLACK       = (30, 30, 30)
DARK_GRAY   = (60, 60, 60)
LIGHT_GRAY  = (200, 200, 210)
MED_GRAY    = (140, 140, 155)

GREEN       = (46, 204, 113)
BLUE        = (52, 152, 219)
RED_WALL    = (231, 76, 60)
ORANGE      = (243, 156, 18)
YELLOW_FR   = (241, 196, 15)
CYAN_EX     = (127, 210, 230)
PURPLE_PATH = (155, 89, 182)

BG_COLOR    = (24, 24, 36)
PANEL_BG    = (34, 34, 50)
BTN_COLOR   = (55, 55, 80)
BTN_HOVER   = (75, 75, 110)
BTN_ACTIVE  = (100, 60, 180)
TEXT_COLOR   = (220, 220, 230)
ACCENT      = (130, 90, 220)
GRID_LINE   = (45, 45, 65)

# ── Cell colours (by state) ──────────────────────────────────────────────────
CELL_COLORS = {
    EMPTY:        (40, 40, 58),
    WALL:         RED_WALL,
    START:        GREEN,
    TARGET:       BLUE,
    EXPLORED:     CYAN_EX,
    FRONTIER:     YELLOW_FR,
    PATH:         PURPLE_PATH,
    DYNAMIC_WALL: ORANGE,
}


class Button:
    """A simple styled button."""

    def __init__(self, x, y, w, h, text, font, callback=None, toggle=False):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.callback = callback
        self.hovered = False
        self.active = False
        self.toggle = toggle

    def draw(self, surface):
        if self.active:
            color = BTN_ACTIVE
        elif self.hovered:
            color = BTN_HOVER
        else:
            color = BTN_COLOR
        pygame.draw.rect(surface, color, self.rect, border_radius=6)
        pygame.draw.rect(surface, ACCENT, self.rect, 1, border_radius=6)
        txt_surf = self.font.render(self.text, True, TEXT_COLOR)
        tx = self.rect.x + (self.rect.w - txt_surf.get_width()) // 2
        ty = self.rect.y + (self.rect.h - txt_surf.get_height()) // 2
        surface.blit(txt_surf, (tx, ty))

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.callback:
                    self.callback()
                return True
        return False


class Slider:
    """A horizontal slider control."""

    def __init__(self, x, y, w, min_val, max_val, val, label, font):
        self.rect = pygame.Rect(x, y, w, 20)
        self.min_val = min_val
        self.max_val = max_val
        self.val = val
        self.label = label
        self.font = font
        self.dragging = False

    @property
    def handle_x(self):
        ratio = (self.val - self.min_val) / max(1, self.max_val - self.min_val)
        return self.rect.x + int(ratio * self.rect.w)

    def draw(self, surface):
        label_surf = self.font.render(
            f"{self.label}: {self.val:.2f}" if isinstance(self.val, float)
            else f"{self.label}: {int(self.val)}", True, TEXT_COLOR)
        surface.blit(label_surf, (self.rect.x, self.rect.y - 18))
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=4)
        filled = pygame.Rect(self.rect.x, self.rect.y,
                             self.handle_x - self.rect.x, self.rect.h)
        pygame.draw.rect(surface, ACCENT, filled, border_radius=4)
        pygame.draw.circle(surface, WHITE, (self.handle_x, self.rect.centery), 8)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            hx = self.handle_x
            handle_rect = pygame.Rect(hx - 10, self.rect.y - 5, 20, 30)
            if handle_rect.collidepoint(event.pos) or self.rect.collidepoint(event.pos):
                self.dragging = True
                self._update_val(event.pos[0])
        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        if event.type == pygame.MOUSEMOTION and self.dragging:
            self._update_val(event.pos[0])

    def _update_val(self, mx):
        ratio = (mx - self.rect.x) / max(1, self.rect.w)
        ratio = max(0, min(1, ratio))
        self.val = self.min_val + ratio * (self.max_val - self.min_val)
        if isinstance(self.min_val, int) and isinstance(self.max_val, int):
            self.val = int(round(self.val))


class GUI:
    """Main GUI controller."""

    PANEL_WIDTH = 260
    GRID_SIZES = [10, 15, 20, 25, 30, 40, 50]

    def __init__(self, width=1100, height=700):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)
        pygame.display.set_caption("GOOD PERFORMANCE TIME APP")
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("Segoe UI", 14)
        self.font_sm = pygame.font.SysFont("Segoe UI", 12)
        self.font_lg = pygame.font.SysFont("Segoe UI", 18, bold=True)
        self.font_title = pygame.font.SysFont("Segoe UI", 22, bold=True)

        # Grid
        self.grid_size_idx = 2  # default 20×20
        gs = self.GRID_SIZES[self.grid_size_idx]
        self.grid = Grid(gs, gs)

        # Place default start & target
        self.grid.set_start(gs - 2, 1)
        self.grid.set_target(gs // 2, gs - 2)

        # Algorithm state
        self.selected_algo = 'BFS'
        self.running = False
        self.paused = False
        self.algo_gen = None
        self.last_step = None
        self.frontier_set = set()
        self.explored_set = set()
        self.path_list = []
        self.step_count = 0

        # Interaction
        self.drawing_mode = None  # 'wall', 'erase', 'move_start', 'move_target'
        self.dynamic_enabled = True
        self.replan_count = 0

        # Create UI controls
        self._build_controls()

    def _build_controls(self):
        """Build buttons and sliders in the side panel."""
        px = self.width - self.PANEL_WIDTH + 15
        py = 60
        bw = self.PANEL_WIDTH - 30
        bh = 32
        gap = 38

        self.algo_buttons = []
        for name in ALGORITHMS:
            def cb(n=name):
                self.selected_algo = n
                for b in self.algo_buttons:
                    b.active = (b.text == n)
            btn = Button(px, py, bw, bh, name, self.font, cb)
            btn.active = (name == self.selected_algo)
            self.algo_buttons.append(btn)
            py += gap

        py += 10
        self.btn_start = Button(px, py, bw, bh, "▶  Start", self.font,
                                self._start_search)
        py += gap
        self.btn_pause = Button(px, py, bw, bh, "⏸  Pause", self.font,
                                self._toggle_pause)
        py += gap
        self.btn_reset = Button(px, py, bw, bh, "↺  Reset Search", self.font,
                                self._reset_search)
        py += gap
        self.btn_clear = Button(px, py, bw, bh, "✕  Clear Grid", self.font,
                                self._clear_grid)
        py += gap

        # Grid size buttons
        py += 10
        self.btn_grid_dec = Button(px, py, 50, bh, "–", self.font,
                                   self._grid_smaller)
        self.btn_grid_inc = Button(px + bw - 50, py, 50, bh, "+", self.font,
                                   self._grid_larger)
        py += gap + 5

        # Speed slider
        self.speed_slider = Slider(px, py + 18, bw, 1, 120, 30,
                                   "Speed (steps/s)", self.font_sm)
        py += 55

        # Depth limit slider (for DLS)
        self.depth_slider = Slider(px, py + 18, bw, 1, 200, 50,
                                   "DLS depth limit", self.font_sm)
        py += 55

        # Obstacle probability slider
        self.obs_slider = Slider(px, py + 18, bw, 0.0, 0.10, 0.02,
                                 "Dyn. obstacle prob", self.font_sm)
        py += 55

        # Dynamic toggle
        self.btn_dyn = Button(px, py, bw, bh,
                              "Dynamic: ON" if self.dynamic_enabled else "Dynamic: OFF",
                              self.font, self._toggle_dynamic)
        self.btn_dyn.active = self.dynamic_enabled

        self.action_buttons = [
            self.btn_start, self.btn_pause, self.btn_reset, self.btn_clear,
            self.btn_grid_dec, self.btn_grid_inc, self.btn_dyn,
        ]
        self.sliders = [self.speed_slider, self.depth_slider, self.obs_slider]

    # ── Button callbacks ─────────────────────────────────────────────────────
    def _start_search(self):
        if self.running:
            return
        self._reset_search()
        self.running = True
        self.paused = False
        algo_fn = ALGORITHMS[self.selected_algo]
        if self.selected_algo == 'DLS':
            self.algo_gen = algo_fn(self.grid, depth_limit=int(self.depth_slider.val))
        else:
            self.algo_gen = algo_fn(self.grid)

    def _toggle_pause(self):
        self.paused = not self.paused
        self.btn_pause.text = "▶  Resume" if self.paused else "⏸  Pause"

    def _reset_search(self):
        self.running = False
        self.paused = False
        self.algo_gen = None
        self.last_step = None
        self.frontier_set = set()
        self.explored_set = set()
        self.path_list = []
        self.step_count = 0
        self.replan_count = 0
        self.grid.reset_search()
        self.grid.clear_dynamic_obstacles()
        self.btn_pause.text = "⏸  Pause"

    def _clear_grid(self):
        self._reset_search()
        gs = self.GRID_SIZES[self.grid_size_idx]
        self.grid = Grid(gs, gs)
        self.grid.set_start(gs - 2, 1)
        self.grid.set_target(gs // 2, gs - 2)

    def _grid_smaller(self):
        if self.grid_size_idx > 0:
            self.grid_size_idx -= 1
            self._clear_grid()

    def _grid_larger(self):
        if self.grid_size_idx < len(self.GRID_SIZES) - 1:
            self.grid_size_idx += 1
            self._clear_grid()

    def _toggle_dynamic(self):
        self.dynamic_enabled = not self.dynamic_enabled
        self.btn_dyn.text = ("Dynamic: ON" if self.dynamic_enabled
                             else "Dynamic: OFF")
        self.btn_dyn.active = self.dynamic_enabled

    # ── Grid drawing helpers ─────────────────────────────────────────────────
    def _grid_area(self):
        """Return the Rect for the grid drawing area."""
        gw = self.width - self.PANEL_WIDTH - 20
        gh = self.height - 20
        size = min(gw, gh)
        x = 10 + (gw - size) // 2
        y = 10 + (gh - size) // 2
        return pygame.Rect(x, y, size, size)

    def _cell_size(self):
        area = self._grid_area()
        return area.w / self.grid.cols

    def _cell_at(self, mx, my):
        area = self._grid_area()
        if not area.collidepoint(mx, my):
            return None
        cs = self._cell_size()
        col = int((mx - area.x) / cs)
        row = int((my - area.y) / cs)
        if 0 <= row < self.grid.rows and 0 <= col < self.grid.cols:
            return (row, col)
        return None

    # ── Main loop ────────────────────────────────────────────────────────────
    def run(self):
        step_timer = 0.0

        while True:
            dt = self.clock.tick(60) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.VIDEORESIZE:
                    self.width, self.height = event.w, event.h
                    self.screen = pygame.display.set_mode(
                        (self.width, self.height), pygame.RESIZABLE)
                    self._build_controls()

                # UI controls
                for btn in self.algo_buttons:
                    btn.handle_event(event)
                for btn in self.action_buttons:
                    btn.handle_event(event)
                for sl in self.sliders:
                    sl.handle_event(event)

                # Grid interaction
                if not self.running:
                    self._handle_grid_interaction(event)

            # Algorithm stepping
            if self.running and not self.paused and self.algo_gen:
                step_timer += dt
                interval = 1.0 / max(1, self.speed_slider.val)
                while step_timer >= interval:
                    step_timer -= interval
                    self._algo_step()
                    if not self.running:
                        break

            self._draw()

    def _handle_grid_interaction(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            cell = self._cell_at(*event.pos)
            if cell:
                r, c = cell
                if event.button == 1:
                    if (r, c) == self.grid.start:
                        self.drawing_mode = 'move_start'
                    elif (r, c) == self.grid.target:
                        self.drawing_mode = 'move_target'
                    else:
                        self.drawing_mode = 'wall'
                        self.grid.set_wall(r, c)
                elif event.button == 3:
                    self.drawing_mode = 'erase'
                    self.grid.erase_wall(r, c)

        elif event.type == pygame.MOUSEMOTION:
            if self.drawing_mode and pygame.mouse.get_pressed()[0]:
                cell = self._cell_at(*event.pos)
                if cell:
                    r, c = cell
                    if self.drawing_mode == 'wall':
                        self.grid.set_wall(r, c)
                    elif self.drawing_mode == 'erase':
                        self.grid.erase_wall(r, c)
                    elif self.drawing_mode == 'move_start':
                        if self.grid.cells[r][c] == EMPTY:
                            self.grid.set_start(r, c)
                    elif self.drawing_mode == 'move_target':
                        if self.grid.cells[r][c] == EMPTY:
                            self.grid.set_target(r, c)
            elif self.drawing_mode and pygame.mouse.get_pressed()[2]:
                cell = self._cell_at(*event.pos)
                if cell:
                    self.grid.erase_wall(*cell)

        elif event.type == pygame.MOUSEBUTTONUP:
            self.drawing_mode = None

    # ── Algorithm stepping ───────────────────────────────────────────────────
    def _algo_step(self):
        # Dynamic obstacle spawning
        if self.dynamic_enabled and self.running:
            spawned = self.grid.spawn_dynamic_obstacle(self.obs_slider.val)
            if spawned and self.path_list:
                # Check if spawned obstacle blocks current path
                if spawned in self.path_list:
                    self.replan_count += 1
                    self.grid.reset_search()
                    self.frontier_set.clear()
                    self.explored_set.clear()
                    self.path_list = []
                    self.step_count = 0
                    # Restart algorithm
                    algo_fn = ALGORITHMS[self.selected_algo]
                    if self.selected_algo == 'DLS':
                        self.algo_gen = algo_fn(
                            self.grid, depth_limit=int(self.depth_slider.val))
                    else:
                        self.algo_gen = algo_fn(self.grid)
                    return

        try:
            step = next(self.algo_gen)
        except StopIteration:
            self.running = False
            return

        self.last_step = step
        self.step_count += 1
        self.frontier_set = step.get('frontier', set())
        self.explored_set = step.get('explored', set())

        if step.get('done'):
            self.running = False
            if step.get('path'):
                self.path_list = step['path']
            elif step.get('no_path'):
                self.path_list = []

    # ── Drawing ──────────────────────────────────────────────────────────────
    def _draw(self):
        self.screen.fill(BG_COLOR)
        self._draw_grid()
        self._draw_panel()
        pygame.display.flip()

    def _draw_grid(self):
        area = self._grid_area()
        cs = self._cell_size()

        for r in range(self.grid.rows):
            for c in range(self.grid.cols):
                x = area.x + c * cs
                y = area.y + r * cs
                rect = pygame.Rect(x, y, cs, cs)

                cell_state = self.grid.cells[r][c]
                pos = (r, c)

                # Determine color with priority
                if pos == self.grid.start:
                    color = GREEN
                elif pos == self.grid.target:
                    color = BLUE
                elif self.path_list and pos in self.path_list:
                    color = PURPLE_PATH
                elif pos in self.frontier_set:
                    color = YELLOW_FR
                elif pos in self.explored_set:
                    color = CYAN_EX
                else:
                    color = CELL_COLORS.get(cell_state, CELL_COLORS[EMPTY])

                pygame.draw.rect(self.screen, color, rect)
                pygame.draw.rect(self.screen, GRID_LINE, rect, 1)

                # Draw labels on start / target
                if pos == self.grid.start:
                    txt = self.font.render("S", True, BLACK)
                    self.screen.blit(
                        txt, (x + cs / 2 - txt.get_width() / 2,
                              y + cs / 2 - txt.get_height() / 2))
                elif pos == self.grid.target:
                    txt = self.font.render("T", True, WHITE)
                    self.screen.blit(
                        txt, (x + cs / 2 - txt.get_width() / 2,
                              y + cs / 2 - txt.get_height() / 2))

    def _draw_panel(self):
        px = self.width - self.PANEL_WIDTH
        panel_rect = pygame.Rect(px, 0, self.PANEL_WIDTH, self.height)
        pygame.draw.rect(self.screen, PANEL_BG, panel_rect)
        pygame.draw.line(self.screen, ACCENT, (px, 0), (px, self.height), 2)

        # Title
        title = self.font_title.render("AI Pathfinder", True, ACCENT)
        self.screen.blit(title, (px + 15, 15))

        # Algorithm buttons
        for btn in self.algo_buttons:
            btn.draw(self.screen)

        # Action buttons
        for btn in self.action_buttons:
            btn.draw(self.screen)

        # Grid size label
        gs = self.GRID_SIZES[self.grid_size_idx]
        gs_label = self.font.render(f"Grid: {gs}×{gs}", True, TEXT_COLOR)
        gx = self.btn_grid_dec.rect.right + 5
        gy = self.btn_grid_dec.rect.y + 6
        self.screen.blit(gs_label, (gx, gy))

        # Sliders
        for sl in self.sliders:
            sl.draw(self.screen)

        # Stats
        self._draw_stats()

    def _draw_stats(self):
        px = self.width - self.PANEL_WIDTH + 15
        py = self.height - 140

        pygame.draw.line(self.screen, ACCENT,
                         (px, py - 10),
                         (px + self.PANEL_WIDTH - 30, py - 10), 1)

        stats_title = self.font_lg.render("Statistics", True, ACCENT)
        self.screen.blit(stats_title, (px, py))
        py += 26

        algo_txt = self.font.render(f"Algorithm: {self.selected_algo}",
                                    True, TEXT_COLOR)
        self.screen.blit(algo_txt, (px, py))
        py += 20

        explored_n = len(self.explored_set)
        exp_txt = self.font.render(f"Nodes explored: {explored_n}",
                                   True, TEXT_COLOR)
        self.screen.blit(exp_txt, (px, py))
        py += 20

        path_len = len(self.path_list) - 1 if self.path_list else 0
        pl_txt = self.font.render(f"Path length: {path_len}", True, TEXT_COLOR)
        self.screen.blit(pl_txt, (px, py))
        py += 20

        if self.last_step:
            cost = self.last_step.get('cost', 0)
            c_txt = self.font.render(f"Path cost: {cost:.2f}", True, TEXT_COLOR)
            self.screen.blit(c_txt, (px, py))
        py += 20

        rp_txt = self.font.render(f"Re-plans: {self.replan_count}",
                                  True, TEXT_COLOR)
        self.screen.blit(rp_txt, (px, py))

        # Status line
        if self.running and not self.paused:
            status = "🔍 Searching..."
            scolor = YELLOW_FR
        elif self.paused:
            status = "⏸ Paused"
            scolor = ORANGE
        elif self.path_list:
            status = "✅ Path found!"
            scolor = GREEN
        elif self.last_step and self.last_step.get('no_path'):
            status = "❌ No path exists"
            scolor = RED_WALL
        else:
            status = "Ready – draw walls & press Start"
            scolor = MED_GRAY

        st_txt = self.font.render(status, True, scolor)
        self.screen.blit(st_txt,
                         (self.width - self.PANEL_WIDTH + 15, self.height - 30))
