"""
Uninformed search algorithms for the AI Pathfinder.
Each algorithm is a generator that yields step info for GUI animation.

Yields: dict with keys:
    'frontier'  : set of (row, col) currently in the queue/stack
    'explored'  : set of (row, col) already visited
    'current'   : (row, col) node being expanded
    'path'      : list of (row, col) if final path found, else None
    'done'      : bool
    'no_path'   : bool (True if no path exists)
    'cost'      : float total path cost (for UCS)
    'nodes_explored': int
"""

from collections import deque
import heapq


# ---------------------------------------------------------------------------
# Helper: reconstruct path from parent dict
# ---------------------------------------------------------------------------
def _reconstruct_path(parents, start, target):
    path = []
    node = target
    while node is not None:
        path.append(node)
        node = parents.get(node)
    path.reverse()
    if path and path[0] == start:
        return path
    return []


def _path_cost(path, cost_map):
    """Sum the cost along a path using the cost_map dict."""
    total = 0.0
    for node in path[1:]:
        total += cost_map.get(node, 0)
    return total


# ---------------------------------------------------------------------------
# 1. Breadth-First Search (BFS)
# ---------------------------------------------------------------------------
def bfs(grid):
    if not grid.start or not grid.target:
        return

    start, target = grid.start, grid.target
    queue = deque([start])
    explored = set()
    parents = {start: None}
    frontier_set = {start}

    while queue:
        current = queue.popleft()
        frontier_set.discard(current)

        if current in explored:
            continue
        explored.add(current)

        if current == target:
            path = _reconstruct_path(parents, start, target)
            yield {
                'frontier': set(frontier_set),
                'explored': set(explored),
                'current': current,
                'path': path,
                'done': True,
                'no_path': False,
                'cost': len(path) - 1,
                'nodes_explored': len(explored),
            }
            return

        for (nr, nc), cost in grid.get_neighbors(*current):
            neighbor = (nr, nc)
            if neighbor not in explored and neighbor not in frontier_set:
                parents[neighbor] = current
                queue.append(neighbor)
                frontier_set.add(neighbor)

        yield {
            'frontier': set(frontier_set),
            'explored': set(explored),
            'current': current,
            'path': None,
            'done': False,
            'no_path': False,
            'cost': 0,
            'nodes_explored': len(explored),
        }

    yield {
        'frontier': set(),
        'explored': set(explored),
        'current': None,
        'path': None,
        'done': True,
        'no_path': True,
        'cost': 0,
        'nodes_explored': len(explored),
    }


# ---------------------------------------------------------------------------
# 2. Depth-First Search (DFS)
# ---------------------------------------------------------------------------
def dfs(grid):
    if not grid.start or not grid.target:
        return

    start, target = grid.start, grid.target
    stack = [start]
    explored = set()
    parents = {start: None}
    frontier_set = {start}

    while stack:
        current = stack.pop()
        frontier_set.discard(current)

        if current in explored:
            continue
        explored.add(current)

        if current == target:
            path = _reconstruct_path(parents, start, target)
            yield {
                'frontier': set(frontier_set),
                'explored': set(explored),
                'current': current,
                'path': path,
                'done': True,
                'no_path': False,
                'cost': len(path) - 1,
                'nodes_explored': len(explored),
            }
            return

        # Reverse neighbor order so first neighbor is popped first from stack
        neighbors = grid.get_neighbors(*current)
        for (nr, nc), cost in reversed(neighbors):
            neighbor = (nr, nc)
            if neighbor not in explored and neighbor not in frontier_set:
                parents[neighbor] = current
                stack.append(neighbor)
                frontier_set.add(neighbor)

        yield {
            'frontier': set(frontier_set),
            'explored': set(explored),
            'current': current,
            'path': None,
            'done': False,
            'no_path': False,
            'cost': 0,
            'nodes_explored': len(explored),
        }

    yield {
        'frontier': set(),
        'explored': set(explored),
        'current': None,
        'path': None,
        'done': True,
        'no_path': True,
        'cost': 0,
        'nodes_explored': len(explored),
    }


# ---------------------------------------------------------------------------
# 3. Uniform-Cost Search (UCS)
# ---------------------------------------------------------------------------
def ucs(grid):
    if not grid.start or not grid.target:
        return

    start, target = grid.start, grid.target
    counter = 0
    heap = [(0.0, counter, start)]
    explored = set()
    parents = {start: None}
    cost_so_far = {start: 0.0}
    frontier_set = {start}

    while heap:
        current_cost, _, current = heapq.heappop(heap)
        frontier_set.discard(current)

        if current in explored:
            continue
        explored.add(current)

        if current == target:
            path = _reconstruct_path(parents, start, target)
            yield {
                'frontier': set(frontier_set),
                'explored': set(explored),
                'current': current,
                'path': path,
                'done': True,
                'no_path': False,
                'cost': current_cost,
                'nodes_explored': len(explored),
            }
            return

        for (nr, nc), move_cost in grid.get_neighbors(*current):
            neighbor = (nr, nc)
            new_cost = current_cost + move_cost
            if neighbor not in explored and (
                    neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]):
                cost_so_far[neighbor] = new_cost
                parents[neighbor] = current
                counter += 1
                heapq.heappush(heap, (new_cost, counter, neighbor))
                frontier_set.add(neighbor)

        yield {
            'frontier': set(frontier_set),
            'explored': set(explored),
            'current': current,
            'path': None,
            'done': False,
            'no_path': False,
            'cost': current_cost,
            'nodes_explored': len(explored),
        }

    yield {
        'frontier': set(),
        'explored': set(explored),
        'current': None,
        'path': None,
        'done': True,
        'no_path': True,
        'cost': 0,
        'nodes_explored': len(explored),
    }


# ---------------------------------------------------------------------------
# 4. Depth-Limited Search (DLS)
# ---------------------------------------------------------------------------
def dls(grid, depth_limit=50):
    if not grid.start or not grid.target:
        return

    start, target = grid.start, grid.target
    # Stack stores (node, depth)
    stack = [(start, 0)]
    explored = set()
    parents = {start: None}
    depth_map = {start: 0}
    frontier_set = {start}

    while stack:
        current, depth = stack.pop()
        frontier_set.discard(current)

        if current in explored:
            continue
        explored.add(current)

        if current == target:
            path = _reconstruct_path(parents, start, target)
            yield {
                'frontier': set(frontier_set),
                'explored': set(explored),
                'current': current,
                'path': path,
                'done': True,
                'no_path': False,
                'cost': len(path) - 1,
                'nodes_explored': len(explored),
            }
            return

        if depth < depth_limit:
            neighbors = grid.get_neighbors(*current)
            for (nr, nc), cost in reversed(neighbors):
                neighbor = (nr, nc)
                if neighbor not in explored and neighbor not in frontier_set:
                    parents[neighbor] = current
                    depth_map[neighbor] = depth + 1
                    stack.append((neighbor, depth + 1))
                    frontier_set.add(neighbor)

        yield {
            'frontier': set(frontier_set),
            'explored': set(explored),
            'current': current,
            'path': None,
            'done': False,
            'no_path': False,
            'cost': 0,
            'nodes_explored': len(explored),
        }

    yield {
        'frontier': set(),
        'explored': set(explored),
        'current': None,
        'path': None,
        'done': True,
        'no_path': True,
        'cost': 0,
        'nodes_explored': len(explored),
    }


# ---------------------------------------------------------------------------
# 5. Iterative Deepening DFS (IDDFS)
# ---------------------------------------------------------------------------
def iddfs(grid, max_depth=200):
    """IDDFS: run DLS with increasing depth limits."""
    if not grid.start or not grid.target:
        return

    start, target = grid.start, grid.target
    total_explored_count = 0

    for limit in range(max_depth + 1):
        # Run a DLS iteration at this depth limit
        stack = [(start, 0)]
        explored = set()
        parents = {start: None}
        frontier_set = {start}
        found = False

        while stack:
            current, depth = stack.pop()
            frontier_set.discard(current)

            if current in explored:
                continue
            explored.add(current)

            if current == target:
                path = _reconstruct_path(parents, start, target)
                yield {
                    'frontier': set(frontier_set),
                    'explored': set(explored),
                    'current': current,
                    'path': path,
                    'done': True,
                    'no_path': False,
                    'cost': len(path) - 1,
                    'nodes_explored': total_explored_count + len(explored),
                    'depth_limit': limit,
                }
                return

            if depth < limit:
                neighbors = grid.get_neighbors(*current)
                for (nr, nc), cost in reversed(neighbors):
                    neighbor = (nr, nc)
                    if neighbor not in explored and neighbor not in frontier_set:
                        parents[neighbor] = current
                        stack.append((neighbor, depth + 1))
                        frontier_set.add(neighbor)

            yield {
                'frontier': set(frontier_set),
                'explored': set(explored),
                'current': current,
                'path': None,
                'done': False,
                'no_path': False,
                'cost': 0,
                'nodes_explored': total_explored_count + len(explored),
                'depth_limit': limit,
            }

        total_explored_count += len(explored)

    yield {
        'frontier': set(),
        'explored': set(),
        'current': None,
        'path': None,
        'done': True,
        'no_path': True,
        'cost': 0,
        'nodes_explored': total_explored_count,
        'depth_limit': max_depth,
    }


# ---------------------------------------------------------------------------
# 6. Bidirectional Search (two BFS fronts)
# ---------------------------------------------------------------------------
def bidirectional(grid):
    if not grid.start or not grid.target:
        return

    start, target = grid.start, grid.target

    # Forward BFS
    fwd_queue = deque([start])
    fwd_explored = set()
    fwd_parents = {start: None}
    fwd_frontier = {start}

    # Backward BFS
    bwd_queue = deque([target])
    bwd_explored = set()
    bwd_parents = {target: None}
    bwd_frontier = {target}

    meeting_node = None

    while fwd_queue or bwd_queue:
        # --- Forward step ---
        if fwd_queue:
            current = fwd_queue.popleft()
            fwd_frontier.discard(current)

            if current not in fwd_explored:
                fwd_explored.add(current)

                if current in bwd_explored:
                    meeting_node = current
                    # Build path
                    path_fwd = []
                    n = current
                    while n is not None:
                        path_fwd.append(n)
                        n = fwd_parents.get(n)
                    path_fwd.reverse()

                    path_bwd = []
                    n = bwd_parents.get(current)
                    while n is not None:
                        path_bwd.append(n)
                        n = bwd_parents.get(n)

                    path = path_fwd + path_bwd
                    yield {
                        'frontier': fwd_frontier | bwd_frontier,
                        'explored': fwd_explored | bwd_explored,
                        'current': current,
                        'path': path,
                        'done': True,
                        'no_path': False,
                        'cost': len(path) - 1,
                        'nodes_explored': len(fwd_explored) + len(bwd_explored),
                    }
                    return

                for (nr, nc), cost in grid.get_neighbors(*current):
                    neighbor = (nr, nc)
                    if neighbor not in fwd_explored and neighbor not in fwd_frontier:
                        fwd_parents[neighbor] = current
                        fwd_queue.append(neighbor)
                        fwd_frontier.add(neighbor)

        # --- Backward step ---
        if bwd_queue:
            current = bwd_queue.popleft()
            bwd_frontier.discard(current)

            if current not in bwd_explored:
                bwd_explored.add(current)

                if current in fwd_explored:
                    meeting_node = current
                    path_fwd = []
                    n = current
                    while n is not None:
                        path_fwd.append(n)
                        n = fwd_parents.get(n)
                    path_fwd.reverse()

                    path_bwd = []
                    n = bwd_parents.get(current)
                    while n is not None:
                        path_bwd.append(n)
                        n = bwd_parents.get(n)

                    path = path_fwd + path_bwd
                    yield {
                        'frontier': fwd_frontier | bwd_frontier,
                        'explored': fwd_explored | bwd_explored,
                        'current': current,
                        'path': path,
                        'done': True,
                        'no_path': False,
                        'cost': len(path) - 1,
                        'nodes_explored': len(fwd_explored) + len(bwd_explored),
                    }
                    return

                for (nr, nc), cost in grid.get_neighbors(*current):
                    neighbor = (nr, nc)
                    if neighbor not in bwd_explored and neighbor not in bwd_frontier:
                        bwd_parents[neighbor] = current
                        bwd_queue.append(neighbor)
                        bwd_frontier.add(neighbor)

        yield {
            'frontier': fwd_frontier | bwd_frontier,
            'explored': fwd_explored | bwd_explored,
            'current': current,
            'path': None,
            'done': False,
            'no_path': False,
            'cost': 0,
            'nodes_explored': len(fwd_explored) + len(bwd_explored),
        }

    yield {
        'frontier': set(),
        'explored': fwd_explored | bwd_explored,
        'current': None,
        'path': None,
        'done': True,
        'no_path': True,
        'cost': 0,
        'nodes_explored': len(fwd_explored) + len(bwd_explored),
    }


# ---------------------------------------------------------------------------
# Algorithm registry
# ---------------------------------------------------------------------------
ALGORITHMS = {
    'BFS': bfs,
    'DFS': dfs,
    'UCS': ucs,
    'DLS': dls,
    'IDDFS': iddfs,
    'Bidirectional': bidirectional,
}
