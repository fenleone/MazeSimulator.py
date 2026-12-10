Video Link: https://drive.google.com/file/d/1Fl3Ml71eX3vBw0Wrbd3YBRg2merlkHlR/view?usp=sharing


## Technical Implementation & References
To build an interactive, non-blocking GUI in Python, this project combines core data structures (`list`, `collections.deque`, `set`, `dict`) with event driven GUI patterns:
- **Object-Oriented Design:** Encapsulated the grid state, UI widgets, and Q-table inside `MazeLearningSimulator` ([Python Classes Documentation](https://docs.python.org/3/tutorial/classes.html)).
- **Frame-by-Frame Animation:** Used Tkinter's event loop and `.after()` scheduling to animate search steps and wall growth without freezing the interface ([Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)).
- **Closure State Management:** Used nested `step()` functions with the `nonlocal` keyword to track step counts across animation frames ([Real Python `nonlocal` Guide](https://realpython.com/ref/keywords/nonlocal/)).

# Interactive Pathfinding & Q-Learning AI Simulator

**Demo Video:** - is provided 

## Project Overview
An interactive Python GUI simulator built with **Tkinter** and styled with a procedural **Minecraft mossy stone brick and hanging vine** theme. It allows users to design custom 2D mazes and visually compare how classic data-structure search algorithms (**BFS** and **DFS**) behave against a **Reinforcement Learning (Q-Learning)** AI agent.

---

## What Everything Shows (Visual Step Guide)

### 1. The Maze Canvas & Color Legend (Left Panel)
* **Mossy Stone Brick Tiles:** Imported textures from minecraft, representing open, walkable floor spaces (`0` in the 2D grid).
* **Crimson Red Blocks (`#993333`):** Represent walls/obstacles (`1` in the 2D grid) that block movement.
* **Green Square (`S`):** The starting position where the search or AI agent begins.
* **Blue Square (`G`):** The target goal position.
* **Yellow Tiles (Frontier):** Cells currently waiting inside the **Queue** (BFS) or **Stack** (DFS) to be checked next.
* **Light Blue Tiles (Visited):** Cells that have already been explored by the search algorithm.
* **Bright Green Path:** The final route found from `S` to `G`.
* **Purple Circle:** The live Q-Learning AI agent moving step-by-step through the maze.
* **Emerald Heatmap & White Arrows (Q-Learning Overlay):**
  * **Green Shading:** Shows how valuable the AI thinks each square is based on its learned Q-values (brighter green = closer to the `+100` goal reward).
  * **Directional Arrows (`↑`, `↓`, `←`, `→`):** Show the AI's **learned policy**—the highest-scoring direction to move from that specific cell.

### 2. The Control & Analytics Panels (Right Panel)
* **1. Interactive Maze Editor:** Controls for drawing/erasing walls, relocating Start/Goal nodes, generating random mazes, or resetting search overlays.
* **2. Data Structure Search (BFS vs. DFS):** Lets you switch between **BFS (Queue - FIFO)** and **DFS (Stack - LIFO)** and adjust the animation speed (`Step Delay`) in milliseconds.
* **3. Machine Learning Agent (Q-Learning):** Controls for setting the number of training episodes, toggling the Q-Value heatmap/arrows, training the AI, and watching the trained agent navigate.
* **4. Algorithm Efficiency Comparison Table:** Automatically logs every run with:
  * **Algorithm:** Which method was used (including episode count for Q-Learning).
  * **Steps/Nodes:** Total cells explored (or steps taken by the AI).
  * **Path Len:** Length of the final path from `S` to `G`.
  * **Shortest?:** `Yes` if the path matches the mathematically shortest possible route, or `No` if it took a longer route or got stuck.

---

## Step-by-Step Instructions: How to Use the Simulator

### Step 1: Customize Your Maze
1. Under **1. Interactive Maze Editor**, keep **Draw/Erase Wall** selected.
2. **Click or click-and-drag** across any mossy brick tiles on the grid to build custom walls (watch the pixel-growth animation expand from the center of each square), or click existing red walls to shrink and erase them.
3. To change the start or end points, select **Move Start** or **Move Goal** and click any open tile.
4. *(Optional)* Click **Random Maze** to generate a brand-new obstacle layout, or **Clear Walls** to start with an empty room.

### Step 2: Compare BFS (Queue) vs. DFS (Stack)
1. Under **2. Data Structure Search**, select **BFS (Queue - FIFO)**.
2. Adjust the **Step Delay (ms)** slider (lower = faster animation; higher = easier to observe step-by-step).
3. Click **Run Search Visualization** and observe how BFS expands outward evenly in ripples until it finds the guaranteed shortest path.
4. Click **Reset Overlay** (to clear the blue/yellow search colors while keeping your walls), select **DFS (Stack - LIFO)**, and click **Run Search Visualization** again to see how DFS dives deep down single corridors and backtracks.
5. Check the **Algorithm Efficiency Comparison** table at the bottom right to compare the total cells explored and final path lengths.

### Step 3: Train and Test the Q-Learning AI Agent
1. Click **Reset Overlay** so you have a clean view of the maze.
2. Under **3. Machine Learning Agent (Q-Learning)**, set **Training Episodes** to a small number first (e.g., `50`) and click **Train AI Agent**.
3. Click **Run Trained AI**—with minimal training, the purple agent may take a winding route or get stuck in a loop because rewards haven't reached the start yet.
4. Increase **Training Episodes** to `300` or `500` and click **Train AI Agent** again. Watch the emerald green heatmap and white policy arrows spread across the maze.
5. Click **Run Trained AI** to watch the agent follow its learned arrows directly to the goal, and compare its step count against BFS in the efficiency table.

---

## Installation & Running Locally
1. Ensure **Python 3.8+** is installed on your machine.

## Lessons Learned
- **Queues vs. Stacks in Visual Action:** Visually watching BFS (`collections.deque` with `.popleft()`) expand outward in even ripples compared to DFS (`list` with `.pop()`) diving down single corridors until hitting dead ends made the difference between FIFO and LIFO data structures much easier to grasp than just reading pseudocode.
- **Exploration vs. Exploitation in Q-Learning:** I learned why a Reinforcement Learning agent can get stuck in loops or hit walls when trained on too few episodes. if the `+100` goal reward hasn't propagated all the way back to the start square yet, the agent follows incomplete Q-values. Increasing episodes and resetting exploration (`epsilon`) allows those rewards to spread across the whole grid.
- **Non-Blocking GUI Animation Loops:** In a graphical interface, using a standard `while` loop freezes the window which I first found very annoying. I learned how to use Tkinter's event loop and `.after()` callbacks to schedule smooth, frame-by-frame animations (both for step-by-step pathfinding and the expanding pixel wall animation) while keeping buttons responsive.

## Opportunities
- **Add A* (A-Star) Search:** Implementing A* using a Priority Queue (`heapq`) and Manhattan distance heuristic would add a great third classical benchmark to compare against BFS and Q-Learning.
- **Weighted Terrain Blocks:** Adding Minecraft-inspired terrain like "Soul Sand" or "Water" tiles that cost extra movement points (e.g., `-5` instead of `-1`) would show how Q-Learning adapts to avoid slow paths while standard BFS treats every tile equally. (Basically unique tiles that would slowdown movement and show how Q-Learning can avoid those)
- **Guaranteed-Solvable Maze Generation:** Adding a Recursive Backtracking maze generator so random mazes are structured corridors with a guaranteed valid path rather than purely random wall placement.
- **Live Episode Training Visualizer:** Adding a toggle to watch the Q-Learning agent explore in real time during early episodes so users can see it transition from random wandering to optimal pathfinding.

## Wins
- **Connecting Course Data Structures to Machine Learning:** Successfully combined core course concepts—2D multidimensional lists, Queues, Stacks, Sets, and Dictionaries—with a working Q-Learning AI agent in a single interactive app.
- **Procedural Pixel-Art Styling Without External Assets:** Built custom Minecraft-style mossy stone brick textures, hanging pixel vines, and smooth center-outward wall-growth animations purely in Python's standard library (`tkinter`), meaning anyone can run the project immediately with zero `pip install` dependencies.
- **Interactive Efficiency Comparison:** Created a live comparison table and Q-value heatmap with policy arrows that visually explain *why* one algorithm outperforms another on the exact same maze.

Enjoy the game!
