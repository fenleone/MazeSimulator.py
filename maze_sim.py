import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque
import random

# Config colours
ROWS = 16
COLS = 22
CELL_SIZE = 32

COLOR_EMPTY = "#7A7A7A"  # Fallback stone gray
COLOR_WALL = "#993333"
COLOR_START = "#27AE60"
COLOR_GOAL = "#334CB2"
COLOR_VISITED = "#5DADE2"
COLOR_FRONTIER = "#F7DC6F"
COLOR_PATH = "#2ECC71"
COLOR_AGENT = "#8E44AD"
COLOR_GRID_LINE = "#4A4E4D"


class MazeLearningSimulator:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Interactive Pathfinding & Q-Learning AI Simulator")
        self.root.resizable(False, False)

        # Apply dark mossy stone theme to the window background
        self.root.configure(bg="#2E3B32")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#2E3B32")
        style.configure("TLabelframe", background="#2E3B32", foreground="#D5F5E3")
        style.configure("TLabelframe.Label", background="#2E3B32", foreground="#A9DFBF", font=("Segoe UI", 9, "bold"))
        style.configure("TLabel", background="#2E3B32", foreground="#EAFAF1")
        style.configure("TRadiobutton", background="#2E3B32", foreground="#EAFAF1")
        style.configure("TCheckbutton", background="#2E3B32", foreground="#EAFAF1")

        # 2D Multidimensional. ( List: 0 = Empty, 1 = Wall )
        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.start = (1, 1)
        self.goal = (ROWS - 2, COLS - 2)

        # Interaction & Animation State
        self.edit_mode = tk.StringVar(value="wall")
        self.algo_mode = tk.StringVar(value="BFS (Queue)")
        self.speed_ms = tk.IntVar(value=35)
        self.episodes_var = tk.IntVar(value=150)
        self.show_heatmap = tk.BooleanVar(value=True)

        self.is_running = False
        self.after_id = None

        # Track active wall scale animations: {(r, c): current_scale (0.0 to 1.0)}
        self.wall_animations = {}
        self.wall_anim_after_id = None

        # Q-Learning State: Q[(r, c)] = [up, down, left, right]
        self.actions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        self.action_arrows = ["↑", "↓", "←", "→"]
        self.q_table = {}
        self.trained_episodes = 0

        # Generate Minecraft-style pixel-art mossy stone brick tiles (variants for natural look)
        self.mossy_tiles = [
            self._generate_mossy_brick_tile(seed=101),
            self._generate_mossy_brick_tile(seed=202),
            self._generate_mossy_brick_tile(seed=303),
            self._generate_mossy_brick_tile(seed=404),
        ]

        # Precompute hanging pixel vine clusters around the border
        self.vine_segments = self._generate_vine_layout()

        self._build_ui()
        self.generate_random_maze()

    # -----------------------------------------------------------------------
    # Procedural Minecraft Mossy Stone Brick & Vine Generators
    # -----------------------------------------------------------------------
    def _generate_mossy_brick_tile(self, seed: int) -> tk.PhotoImage:
        """Build a 32x32 (16x16 blocky pixels scaled 2x) Minecraft-style mossy stone brick tile."""
        rng = random.Random(seed)
        img = tk.PhotoImage(width=CELL_SIZE, height=CELL_SIZE)

        # Classic Minecraft stone brick & moss palette
        stone_base = ["#7D7D7D", "#858585", "#757575", "#8D8D8D"]
        stone_light = "#9E9E9E"
        mortar_dark = "#525252"
        moss_colors = ["#4E7A34", "#5E8E3E", "#3B6126", "#6EA049"]

        # Work on a 16x16 pixel grid and scale 2x2 for crisp pixel art
        pixels = [[rng.choice(stone_base) for _ in range(16)] for _ in range(16)]

        # Horizontal mortar seams (rows 7 and 15) + top bevel highlights (rows 0 and 8)
        for x in range(16):
            pixels[7][x] = mortar_dark
            pixels[15][x] = mortar_dark
            pixels[0][x] = stone_light
            pixels[8][x] = stone_light

        # Staggered vertical mortar seams (top brick split at x=7, bottom brick split at x=15)
        for y in range(0, 7):
            pixels[y][7] = mortar_dark
            pixels[y][8] = stone_light
        for y in range(8, 15):
            pixels[y][15] = mortar_dark
            pixels[y][0] = stone_light

        # Add organic moss clusters along seams and corners
        moss_anchors = [(rng.randint(0, 15), rng.randint(0, 15)) for _ in range(7)]
        for mx, my in moss_anchors:
            for dy in range(-1, 2):
                for dx in range(-2, 3):
                    nx, ny = (mx + dx) % 16, (my + dy) % 16
                    if rng.random() < 0.62:
                        pixels[ny][nx] = rng.choice(moss_colors)

        # Write 2x2 blocks into PhotoImage
        rows_data = []
        for y in range(16):
            row_colors = []
            for x in range(16):
                c = pixels[y][x]
                row_colors.append(c)
                row_colors.append(c)
            row_str = "{" + " ".join(row_colors) + "}"
            rows_data.append(row_str)
            rows_data.append(row_str)

        img.put(" ".join(rows_data))
        return img

    def _generate_vine_layout(self):
        """Create pixel-art vine segments hanging from top and clinging to left/right borders."""
        rng = random.Random(77)
        vines = []
        width_px = COLS * CELL_SIZE
        height_px = ROWS * CELL_SIZE
        px = 4  # 4x4 pixel blocks for Minecraft vine look

        # Top hanging vines
        for x in range(0, width_px, px):
            if rng.random() < 0.55:
                length = rng.randint(2, 9) * px
                for y in range(0, length, px):
                    shade = rng.choice(["#2E6F24", "#3E8E2E", "#4FA838", "#23541B"])
                    vines.append((x, y, x + px, y + px, shade))

        # Left and right creeping edge vines
        for y in range(0, height_px, px):
            if rng.random() < 0.45:
                reach = rng.randint(1, 5) * px
                for x in range(0, reach, px):
                    shade = rng.choice(["#2E6F24", "#3E8E2E", "#4FA838"])
                    vines.append((x, y, x + px, y + px, shade))
            if rng.random() < 0.45:
                reach = rng.randint(1, 5) * px
                for x in range(width_px - reach, width_px, px):
                    shade = rng.choice(["#2E6F24", "#3E8E2E", "#4FA838"])
                    vines.append((x, y, x + px, y + px, shade))

        return vines

    # -----------------------------------------------------------------------
    # UI Construction
    # -----------------------------------------------------------------------
    def _build_ui(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Left Panel: Maze Canvas framed in dark mossy border
        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=0, column=0, padx=(0, 12), sticky="n")

        canvas_border = tk.Frame(left_frame, bg="#1E3F20", bd=4, relief=tk.RIDGE)
        canvas_border.pack()

        self.canvas = tk.Canvas(
            canvas_border,
            width=COLS * CELL_SIZE,
            height=ROWS * CELL_SIZE,
            bg=COLOR_EMPTY,
            highlightthickness=0,
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        self.canvas.bind("<B1-Motion>", self._on_canvas_drag)

        # Legend under canvas
        legend_frame = ttk.Frame(left_frame)
        legend_frame.pack(fill=tk.X, pady=(6, 0))
        legend_items = [
            ("Start", COLOR_START),
            ("Goal", COLOR_GOAL),
            ("Wall", COLOR_WALL),
            ("Frontier (Queue/Stack)", COLOR_FRONTIER),
            ("Visited", COLOR_VISITED),
            ("Final Path", COLOR_PATH),
        ]
        for label_text, color in legend_items:
            item = ttk.Frame(legend_frame)
            item.pack(side=tk.LEFT, padx=6)
            swatch = tk.Canvas(item, width=14, height=14, bg=color, highlightthickness=1)
            swatch.pack(side=tk.LEFT, padx=(0, 3))
            ttk.Label(item, text=label_text, font=("Segoe UI", 8)).pack(side=tk.LEFT)

        # Right Panel: Controls & Efficiency Table
        right_frame = ttk.Frame(main_frame, width=340)
        right_frame.grid(row=0, column=1, sticky="ns")

        # 1. Map Editor Controls
        map_box = ttk.LabelFrame(right_frame, text="1. Interactive Maze Editor", padding=8)
        map_box.pack(fill=tk.X, pady=(0, 8))

        modes_row = ttk.Frame(map_box)
        modes_row.pack(fill=tk.X)
        ttk.Radiobutton(modes_row, text="Draw/Erase Wall", variable=self.edit_mode, value="wall").pack(side=tk.LEFT, padx=4)
        ttk.Radiobutton(modes_row, text="Move Start", variable=self.edit_mode, value="start").pack(side=tk.LEFT, padx=4)
        ttk.Radiobutton(modes_row, text="Move Goal", variable=self.edit_mode, value="goal").pack(side=tk.LEFT, padx=4)

        btn_row = ttk.Frame(map_box)
        btn_row.pack(fill=tk.X, pady=(6, 0))
        ttk.Button(btn_row, text="Random Maze", command=self.generate_random_maze).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(btn_row, text="Clear Walls", command=self.clear_walls).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(btn_row, text="Reset Overlay", command=self.reset_overlay).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        # 2. Classic Search Algorithms (Queue vs Stack)
        search_box = ttk.LabelFrame(right_frame, text="2. Data Structure Search (BFS vs DFS)", padding=8)
        search_box.pack(fill=tk.X, pady=(0, 8))

        algo_row = ttk.Frame(search_box)
        algo_row.pack(fill=tk.X)
        ttk.Radiobutton(algo_row, text="BFS (Queue - FIFO)", variable=self.algo_mode, value="BFS (Queue)").pack(side=tk.LEFT, padx=4)
        ttk.Radiobutton(algo_row, text="DFS (Stack - LIFO)", variable=self.algo_mode, value="DFS (Stack)").pack(side=tk.LEFT, padx=4)

        speed_row = ttk.Frame(search_box)
        speed_row.pack(fill=tk.X, pady=(6, 4))
        ttk.Label(speed_row, text="Step Delay (ms):").pack(side=tk.LEFT)
        ttk.Scale(speed_row, from_=5, to=150, variable=self.speed_ms, orient=tk.HORIZONTAL).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)

        ttk.Button(search_box, text="Run Search Visualization", command=self.start_search).pack(fill=tk.X)

        # 3. Reinforcement Learning (Q-Learning AI)
        ai_box = ttk.LabelFrame(right_frame, text="3. Machine Learning Agent (Q-Learning)", padding=8)
        ai_box.pack(fill=tk.X, pady=(0, 8))

        ep_row = ttk.Frame(ai_box)
        ep_row.pack(fill=tk.X)
        ttk.Label(ep_row, text="Training Episodes:").pack(side=tk.LEFT)
        ttk.Spinbox(ep_row, from_=10, to=2000, increment=50, textvariable=self.episodes_var, width=8).pack(side=tk.LEFT, padx=6)
        self.trained_label = ttk.Label(ep_row, text="Trained: 0 ep", foreground="#82E0AA")
        self.trained_label.pack(side=tk.RIGHT)

        ttk.Checkbutton(
            ai_box,
            text="Show Q-Value Heatmap & Policy Arrows",
            variable=self.show_heatmap,
            command=self.draw_grid,
        ).pack(anchor="w", pady=(4, 4))

        ai_btns = ttk.Frame(ai_box)
        ai_btns.pack(fill=tk.X)
        ttk.Button(ai_btns, text="Train AI Agent", command=self.train_q_learning).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)
        ttk.Button(ai_btns, text="Run Trained AI", command=self.run_trained_ai).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=2)

        # 4. Live Status & Algorithm Efficiency Comparison Table
        stats_box = ttk.LabelFrame(right_frame, text="4. Algorithm Efficiency Comparison", padding=8)
        stats_box.pack(fill=tk.BOTH, expand=True)

        self.status_label = ttk.Label(stats_box, text="Ready. Edit the maze or choose an algorithm.", wraplength=320, foreground="#D5F5E3")
        self.status_label.pack(anchor="w", pady=(0, 6))

        columns = ("algo", "explored", "path_len", "optimal")
        self.tree = ttk.Treeview(stats_box, columns=columns, show="headings", height=7)
        self.tree.heading("algo", text="Algorithm")
        self.tree.heading("explored", text="Steps/Nodes")
        self.tree.heading("path_len", text="Path Len")
        self.tree.heading("optimal", text="Shortest?")

        self.tree.column("algo", width=115)
        self.tree.column("explored", width=75, anchor="center")
        self.tree.column("path_len", width=65, anchor="center")
        self.tree.column("optimal", width=65, anchor="center")
        self.tree.pack(fill=tk.BOTH, expand=True)

        ttk.Button(stats_box, text="Clear History", command=lambda: self.tree.delete(*self.tree.get_children())).pack(fill=tk.X, pady=(6, 0))

    # -----------------------------------------------------------------------
    # Maze Editing, Wall Growth Animation & Generation
    # -----------------------------------------------------------------------
    def _reset_q_table(self):
        self.q_table = {
            (r, c): [0.0, 0.0, 0.0, 0.0]
            for r in range(ROWS)
            for c in range(COLS)
        }
        self.trained_episodes = 0
        self.trained_label.config(text="Trained: 0 ep")

    def stop_animation(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.is_running = False

    def _clear_wall_animations(self):
        if self.wall_anim_after_id is not None:
            self.root.after_cancel(self.wall_anim_after_id)
            self.wall_anim_after_id = None
        self.wall_animations.clear()

    def reset_overlay(self):
        self.stop_animation()
        self.draw_grid()
        self.status_label.config(text="Overlay cleared.")

    def clear_walls(self):
        self.stop_animation()
        self._clear_wall_animations()
        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self._reset_q_table()
        self.draw_grid()
        self.status_label.config(text="All walls cleared.")

    def generate_random_maze(self):
        self.stop_animation()
        self._clear_wall_animations()
        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        for r in range(ROWS):
            for c in range(COLS):
                if (r, c) != self.start and (r, c) != self.goal:
                    if random.random() < 0.27:
                        self.grid[r][c] = 1
        self._reset_q_table()
        self.draw_grid()
        self.status_label.config(text="Generated new random maze.")

    def _trigger_wall_animation(self, r: int, c: int, placing: bool):
        """Start a smooth grow (placing=True) or shrink (placing=False) animation on cell (r, c)."""
        self.wall_animations[(r, c)] = 0.06 if placing else 0.94
        if self.wall_anim_after_id is None:
            self._step_wall_animations()

    def _step_wall_animations(self):
        """Advance all active wall grow/shrink animations by one frame."""
        if not self.wall_animations:
            self.wall_anim_after_id = None
            return

        completed = []
        step_size = 0.14

        for (r, c), scale in list(self.wall_animations.items()):
            if self.grid[r][c] == 1:
                new_scale = min(1.0, scale + step_size)
                if new_scale >= 1.0:
                    completed.append((r, c))
                else:
                    self.wall_animations[(r, c)] = new_scale
            else:
                new_scale = max(0.0, scale - step_size)
                if new_scale <= 0.0:
                    completed.append((r, c))
                else:
                    self.wall_animations[(r, c)] = new_scale

        for cell in completed:
            del self.wall_animations[cell]

        if not self.is_running:
            self.draw_grid()

        if self.wall_animations:
            self.wall_anim_after_id = self.root.after(16, self._step_wall_animations)
        else:
            self.wall_anim_after_id = None

    def _on_canvas_click(self, event):
        if self.is_running:
            return
        c, r = event.x // CELL_SIZE, event.y // CELL_SIZE
        if not (0 <= r < ROWS and 0 <= c < COLS):
            return

        mode = self.edit_mode.get()
        if mode == "wall" and (r, c) not in (self.start, self.goal):
            self.drag_wall_target = 0 if self.grid[r][c] == 1 else 1
            self.grid[r][c] = self.drag_wall_target
            self._reset_q_table()
            self._trigger_wall_animation(r, c, placing=(self.drag_wall_target == 1))
        elif mode == "start" and (r, c) != self.goal and self.grid[r][c] == 0:
            self.start = (r, c)
            self._reset_q_table()
        elif mode == "goal" and (r, c) != self.start and self.grid[r][c] == 0:
            self.goal = (r, c)
            self._reset_q_table()

        self.draw_grid()

    def _on_canvas_drag(self, event):
        if self.is_running or self.edit_mode.get() != "wall":
            return
        c, r = event.x // CELL_SIZE, event.y // CELL_SIZE
        if 0 <= r < ROWS and 0 <= c < COLS and (r, c) not in (self.start, self.goal):
            if hasattr(self, "drag_wall_target") and self.grid[r][c] != self.drag_wall_target:
                self.grid[r][c] = self.drag_wall_target
                self._reset_q_table()
                self._trigger_wall_animation(r, c, placing=(self.drag_wall_target == 1))

    # -----------------------------------------------------------------------
    # Drawing & Q-Value Heatmap
    # -----------------------------------------------------------------------
    def _get_heatmap_color(self, r: int, c: int) -> str | None:
        if not self.show_heatmap.get() or self.trained_episodes == 0:
            return None
        q_vals = self.q_table.get((r, c), [0.0] * 4)
        max_q = max(q_vals)
        if max_q <= 0:
            return None
        # Map Q-value (0..100) to a translucent-looking emerald tint over stone
        intensity = min(1.0, max_q / 100.0)
        red = int(130 - intensity * 85)
        green = int(155 + intensity * 85)
        blue = int(130 - intensity * 75)
        return f"#{red:02x}{green:02x}{blue:02x}"

    def draw_grid(self, visited=None, frontier=None, path=None, agent_pos=None):
        self.canvas.delete("all")
        visited = visited or set()
        frontier = frontier or set()
        path = set(path) if path else set()

        for r in range(ROWS):
            for c in range(COLS):
                x1, y1 = c * CELL_SIZE, r * CELL_SIZE
                x2, y2 = x1 + CELL_SIZE, y1 + CELL_SIZE

                # 1. Always lay down the Minecraft mossy stone brick background tile
                tile_idx = (r * 7 + c * 13) % len(self.mossy_tiles)
                self.canvas.create_image(x1, y1, image=self.mossy_tiles[tile_idx], anchor="nw")

                is_animating_wall = (r, c) in self.wall_animations

                # 2. Draw cell state overlay on top of the mossy stone brick
                overlay_fill = None
                if (r, c) == self.start:
                    overlay_fill = COLOR_START
                elif (r, c) == self.goal:
                    overlay_fill = COLOR_GOAL
                elif self.grid[r][c] == 1 and not is_animating_wall:
                    overlay_fill = COLOR_WALL
                elif (r, c) in path:
                    overlay_fill = COLOR_PATH
                elif (r, c) in frontier:
                    overlay_fill = COLOR_FRONTIER
                elif (r, c) in visited:
                    overlay_fill = COLOR_VISITED
                else:
                    overlay_fill = self._get_heatmap_color(r, c)

                if overlay_fill:
                    self.canvas.create_rectangle(
                        x1 + 1,
                        y1 + 1,
                        x2 - 1,
                        y2 - 1,
                        fill=overlay_fill,
                        outline=COLOR_GRID_LINE,
                        stipple="gray75" if overlay_fill not in (COLOR_WALL, COLOR_START, COLOR_GOAL, COLOR_PATH) else "",
                    )

                # 3. Draw growing/shrinking inner wall square centered on the cell
                if is_animating_wall:
                    scale = self.wall_animations[(r, c)]
                    half_size = max(1.0, (CELL_SIZE * scale) / 2.0)
                    cx = x1 + CELL_SIZE / 2.0
                    cy = y1 + CELL_SIZE / 2.0
                    self.canvas.create_rectangle(
                        cx - half_size,
                        cy - half_size,
                        cx + half_size,
                        cy + half_size,
                        fill=COLOR_WALL,
                        outline="",
                    )

                # 4. Draw learned policy arrow if heatmap is enabled and cell is empty
                if (
                    self.show_heatmap.get()
                    and self.trained_episodes > 0
                    and self.grid[r][c] == 0
                    and not is_animating_wall
                    and (r, c) not in (self.start, self.goal)
                    and (r, c) not in path
                ):
                    q_vals = self.q_table[(r, c)]
                    if max(q_vals) > 0:
                        best_idx = q_vals.index(max(q_vals))
                        self.canvas.create_text(
                            x1 + CELL_SIZE // 2,
                            y1 + CELL_SIZE // 2,
                            text=self.action_arrows[best_idx],
                            fill="#FFFFFF",
                            font=("Segoe UI", 11, "bold"),
                        )

        # 5. Draw hanging pixel-art vines around the edges of the maze
        for vx1, vy1, vx2, vy2, vcolor in self.vine_segments:
            self.canvas.create_rectangle(vx1, vy1, vx2, vy2, fill=vcolor, outline="")

        # 6. Draw Start/Goal labels & AI Agent circle
        sx, sy = self.start[1] * CELL_SIZE + CELL_SIZE // 2, self.start[0] * CELL_SIZE + CELL_SIZE // 2
        gx, gy = self.goal[1] * CELL_SIZE + CELL_SIZE // 2, self.goal[0] * CELL_SIZE + CELL_SIZE // 2
        self.canvas.create_text(sx, sy, text="S", fill="white", font=("Segoe UI", 11, "bold"))
        self.canvas.create_text(gx, gy, text="G", fill="white", font=("Segoe UI", 11, "bold"))

        if agent_pos:
            ax = agent_pos[1] * CELL_SIZE + 5
            ay = agent_pos[0] * CELL_SIZE + 5
            self.canvas.create_oval(ax, ay, ax + CELL_SIZE - 10, ay + CELL_SIZE - 10, fill=COLOR_AGENT, outline="white", width=2)

    # -----------------------------------------------------------------------
    # BFS (Queue) and DFS (Stack)
    # -----------------------------------------------------------------------
    def _get_shortest_path_length(self) -> int:
        """Reference BFS to check whether any algorithm found the optimal path."""
        queue = deque([(self.start, 0)])
        seen = {self.start}
        while queue:
            (r, c), dist = queue.popleft()
            if (r, c) == self.goal:
                return dist
            for dr, dc in self.actions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < ROWS and 0 <= nc < COLS and self.grid[nr][nc] == 0 and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    queue.append(((nr, nc), dist + 1))
        return -1

    def start_search(self):
        self.stop_animation()
        algo = self.algo_mode.get()
        is_bfs = algo == "BFS (Queue)"

        # Queue (deque) for BFS vs Stack (list) for DFS
        # DFS - Go deep as possible down one path until hitting a wall/dead end and backtrack
        # BFS - Expand outward in ripples while checking all neighbours at distance 1, then 2, and so on

        container = deque([self.start]) if is_bfs else [self.start]
        visited = {self.start}
        parent = {self.start: None}
        nodes_explored = 0

        self.is_running = True
        self.status_label.config(text=f"Running {algo}...")

        def step():
            nonlocal nodes_explored
            if not container:
                self.is_running = False
                self.draw_grid(visited=visited)
                self.status_label.config(text=f"{algo}: No path exists!")
                self.tree.insert("", 0, values=(algo, nodes_explored, "None", "No"))
                return

            # FIFO popleft() for Queue, LIFO pop() for Stack
            current = container.popleft() if is_bfs else container.pop()
            nodes_explored += 1

            if current == self.goal:
                self.is_running = False
                path = []
                while current is not None:
                    path.append(current)
                    current = parent[current]
                path.reverse()
                path_len = len(path) - 1
                optimal_len = self._get_shortest_path_length()
                is_opt = "Yes" if path_len == optimal_len else "No"

                self.draw_grid(visited=visited, path=path)
                self.status_label.config(
                    text=f"{algo} finished! Explored {nodes_explored} cells | Path length: {path_len} steps."
                )
                self.tree.insert("", 0, values=(algo, nodes_explored, path_len, is_opt))
                return

            r, c = current
            for dr, dc in self.actions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < ROWS and 0 <= nc < COLS and self.grid[nr][nc] == 0 and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    parent[(nr, nc)] = current
                    container.append((nr, nc))

            self.draw_grid(visited=visited, frontier=set(container))
            self.after_id = self.root.after(self.speed_ms.get(), step)

        step()

    # Q-Learning Reinforcement Learning Agent
    # trial and error algorithm (+100 points stepping on exit, -10 points hitting a wall, -1 point per step)

    def train_q_learning(self):
        self.stop_animation()
        episodes = self.episodes_var.get()
        alpha = 0.2       # Learning rate
        gamma = 0.95      # Discount factor for future rewards
        epsilon = 1.0     # Exploration rate
        epsilon_decay = 0.99
        min_epsilon = 0.05
        max_steps = ROWS * COLS * 4

        for _ in range(episodes):
            state = self.start
            for _ in range(max_steps):
                # Epsilon-greedy action selection
                if random.random() < epsilon:
                    action_idx = random.randint(0, 3)
                else:
                    q_vals = self.q_table[state]
                    max_q = max(q_vals)
                    best_actions = [i for i, q in enumerate(q_vals) if q == max_q]
                    action_idx = random.choice(best_actions)

                dr, dc = self.actions[action_idx]
                nr, nc = state[0] + dr, state[1] + dc

                # Check wall or boundary collision
                if not (0 <= nr < ROWS and 0 <= nc < COLS) or self.grid[nr][nc] == 1:
                    reward = -10.0
                    next_state = state
                    done = False
                elif (nr, nc) == self.goal:
                    reward = 100.0
                    next_state = (nr, nc)
                    done = True
                else:
                    reward = -1.0
                    next_state = (nr, nc)
                    done = False

                # Bellman Equation Q-Table Update
                old_q = self.q_table[state][action_idx]
                next_max_q = 0.0 if done else max(self.q_table[next_state])
                self.q_table[state][action_idx] = old_q + alpha * (reward + gamma * next_max_q - old_q)

                state = next_state
                if done:
                    break

            epsilon = max(min_epsilon, epsilon * epsilon_decay)

        self.trained_episodes += episodes
        self.trained_label.config(text=f"Trained: {self.trained_episodes} ep")
        self.draw_grid()
        self.status_label.config(
            text=f"AI trained for {episodes} episodes (Total: {self.trained_episodes}). Click 'Run Trained AI' to watch it navigate!"
        )

    def run_trained_ai(self):
        if self.trained_episodes == 0:
            messagebox.showinfo("Train First", "Click 'Train AI Agent' first so the Q-Learning model can learn the maze!")
            return

        self.stop_animation()
        self.is_running = True
        current = self.start
        path = [current]
        visited_in_run = {current}
        max_steps = ROWS * COLS

        self.status_label.config(text="Running trained Q-Learning agent...")

        def step():
            nonlocal current
            if current == self.goal:
                self.is_running = False
                path_len = len(path) - 1
                optimal_len = self._get_shortest_path_length()
                is_opt = "Yes" if path_len == optimal_len else "No"
                self.draw_grid(path=path, agent_pos=current)
                self.status_label.config(
                    text=f"Q-Learning AI reached goal in {path_len} steps (trained {self.trained_episodes} ep)!"
                )
                self.tree.insert(
                    "", 0, values=(f"Q-AI ({self.trained_episodes} ep)", path_len, path_len, is_opt)
                )
                return

            if len(path) > max_steps:
                self.is_running = False
                self.draw_grid(path=path, agent_pos=current)
                self.status_label.config(
                    text="AI got stuck in a loop! Try training for more episodes or clearing blocked paths."
                )
                self.tree.insert("", 0, values=(f"Q-AI ({self.trained_episodes} ep)", len(path), "Stuck", "No"))
                return

            # Pick best learned action from Q-Table
            q_vals = self.q_table[current]
            best_idx = q_vals.index(max(q_vals))
            dr, dc = self.actions[best_idx]
            nr, nc = current[0] + dr, current[1] + dc

            if not (0 <= nr < ROWS and 0 <= nc < COLS) or self.grid[nr][nc] == 1:
                self.is_running = False
                self.status_label.config(text="AI hit a wall—needs more training episodes!")
                return

            current = (nr, nc)
            path.append(current)
            visited_in_run.add(current)
            self.draw_grid(path=path, agent_pos=current)
            self.after_id = self.root.after(self.speed_ms.get() + 25, step)

        step()


if __name__ == "__main__":
    root = tk.Tk()
    app = MazeLearningSimulator(root)
    root.mainloop()