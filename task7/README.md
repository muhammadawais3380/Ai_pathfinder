# AI Pathfinder – Uninformed Search Visualization

An interactive Python application that visualizes **six uninformed search algorithms** on a grid with dynamic obstacles and real-time re-planning.

> Window title: **GOOD PERFORMANCE TIME APP**

![Screenshot placeholder](screenshots/demo.png)

---

## Features

| Algorithm | Description |
|---|---|
| **BFS** | Breadth-First Search – explores level by level |
| **DFS** | Depth-First Search – dives deep before backtracking |
| **UCS** | Uniform-Cost Search – expands cheapest node first (√2 for diagonals) |
| **DLS** | Depth-Limited Search – DFS with a configurable depth cap |
| **IDDFS** | Iterative Deepening DFS – incrementally deeper DLS rounds |
| **Bidirectional** | Two BFS fronts from Start & Target that meet in the middle |

### Dynamic Obstacles
- Random obstacles spawn during the search with configurable probability
- If a spawned obstacle blocks the current path, the algorithm **re-plans** automatically

### Visualization
- **Yellow** – Frontier (nodes waiting to be explored)
- **Cyan** – Explored (already visited)
- **Purple** – Final path from Start to Target
- **Red** – Static walls
- **Orange** – Dynamic obstacles

---

## Installation

```bash
pip install pygame
```

**Requirements:** Python 3.8+, Pygame 2.x

---

## How to Run

```bash
python main.py
```

---

## Controls

| Action | How |
|---|---|
| Place walls | Left-click & drag on grid |
| Remove walls | Right-click & drag |
| Move Start (S) | Drag the green cell |
| Move Target (T) | Drag the blue cell |
| Select algorithm | Click algorithm button in panel |
| Start search | Click **▶ Start** |
| Pause / resume | Click **⏸ Pause** |
| Reset search | Click **↺ Reset Search** |
| Clear everything | Click **✕ Clear Grid** |
| Adjust grid size | **–** / **+** buttons |
| Speed | Drag the speed slider |
| Depth limit (DLS) | Drag the depth-limit slider |
| Dynamic obstacles | Toggle on/off & adjust probability slider |

---

## Project Structure

```
task7/
├── main.py          # Entry point
├── gui.py           # Pygame GUI & rendering
├── algorithms.py    # 6 uninformed search algorithms (generators)
├── grid.py          # Grid model, cell states, movement
└── README.md        # This file
```

---

## Movement Order

Neighbors are expanded in **clockwise order** with **all diagonals**:

1. Up
2. Up-Right (diagonal)
3. Right
4. Down-Right (diagonal)
5. Down
6. Down-Left (diagonal)
7. Left
8. Up-Left (diagonal)

Cardinal moves cost **1.0**, diagonal moves cost **√2 ≈ 1.414**.
