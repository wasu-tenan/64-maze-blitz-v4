"""64-Maze Blitz solver: bidirectional bitboard BFS on padded big integers.

Each maze is packed one bit per cell into a Python int, keeping the newline
at the end of every row as a zero (wall) bit, so the row stride is C + 1 and
a step left from column 0 or right from column C - 1 lands on that wall bit
instead of wrapping into the neighbouring row.  One BFS layer from a
frontier is four big-int shifts (left, right, up, down) masked by the set
of cells that side has not visited yet, which runs in C over the whole grid
at once.  The search runs from both S and E, alternating one layer at a
time; the first layer that touches the other side's frontier gives the
exact distance, because the two depths then sum to the path length.

Long one-cell-wide corridors are the bitboard's weak case: the frontier
stays at a cell or two while the layer count runs into the thousands, and
every layer still shifts an int the size of the whole maze.  When the
frontiers are still that small after 128 layers on a large maze (or 512
layers later on), the maze is handed to a flat queue BFS over the raw
bytes, whose cost follows the corridor cells instead of the layer count.
"""

import os

# Translate tables, built once at import.
# _BITS: open cells ('.', 'S', 'E') become the character '1', everything
# else (walls and row newlines) becomes '0', so int(text, 2) packs the maze.
_BITS = bytearray(b"0" * 256)
for _c in b".SE":
    _BITS[_c] = 49  # ord('1')
_BITS = bytes(_BITS)
# _WALL: 1 for walls and row newlines, 0 for open cells (flat BFS marks).
_WALL = bytearray(256)
_WALL[35] = 1  # '#'
_WALL[10] = 1  # '\n'
_WALL = bytes(_WALL)


def flat_solve(rows, cols, grid):
    """Plain layer-by-layer BFS over the grid bytes, for corridor mazes.

    The grid keeps its newline column (marked as wall) and gains a wall row
    above and below, so neighbour indices i-1, i+1, i-W, i+W are always in
    range and never wrap.  The queue holds a -1 sentinel between layers.
    """
    width = cols + 1
    start = grid.find(83) + width  # 'S', shifted past the top wall row
    exit_cell = grid.find(69) + width  # 'E'
    seen = bytearray(b"\x01" * width + grid.translate(_WALL) + b"\x01" * width)
    seen[start] = 1
    queue = [start, -1]
    append = queue.append
    depth = 0
    for cell in queue:
        if cell < 0:
            if queue[-1] < 0:  # nothing was added in the last layer
                break
            depth += 1
            append(-1)
            continue
        nxt = cell - 1
        if not seen[nxt]:
            if nxt == exit_cell:
                return depth + 1
            seen[nxt] = 1
            append(nxt)
        nxt = cell + 1
        if not seen[nxt]:
            if nxt == exit_cell:
                return depth + 1
            seen[nxt] = 1
            append(nxt)
        nxt = cell - width
        if not seen[nxt]:
            if nxt == exit_cell:
                return depth + 1
            seen[nxt] = 1
            append(nxt)
        nxt = cell + width
        if not seen[nxt]:
            if nxt == exit_cell:
                return depth + 1
            seen[nxt] = 1
            append(nxt)
    return -1


def solve(rows, cols, grid):
    """Fewest steps from S to E in one maze, or -1 when unreachable."""
    width = cols + 1
    # Bit i of the packed int (from the left of the bit string) is grid
    # byte i, so byte index k sits at bit position len(grid) - 1 - k and a
    # step to a neighbouring byte is a shift by 1 or by width.
    open_cells = int(grid.translate(_BITS), 2)
    last = len(grid) - 1
    front_a = 1 << (last - grid.find(83))  # frontier from S
    front_b = 1 << (last - grid.find(69))  # frontier from E
    free_a = open_cells ^ front_a  # open cells the S side has not visited
    free_b = open_cells ^ front_b
    cells = rows * cols
    # The sides expand in lockstep, S first, so one counter suffices:
    # after the S side moves it is one layer ahead of the E side (meet
    # distance 2 * depth + 1), and after the E side moves the depths
    # are equal again (meet distance 2 * depth).
    depth = 0
    # Phases of 64, then 192 alternating layer pairs, with a corridor
    # check between phases; the last phase runs to the end.
    for phase in (64, 192, 1 << 30):
        for _ in range(phase):
            front_a = (
                (front_a << 1) | (front_a >> 1)
                | (front_a << width) | (front_a >> width)
            ) & free_a
            free_a ^= front_a
            if front_a & front_b:
                return depth * 2 + 1
            if not front_a:
                return -1
            front_b = (
                (front_b << 1) | (front_b >> 1)
                | (front_b << width) | (front_b >> width)
            ) & free_b
            free_b ^= front_b
            depth += 1
            if front_b & front_a:
                return depth * 2
            if not front_b:
                return -1
        if phase == 64:
            frontier = front_a.bit_count() + front_b.bit_count()
            if frontier <= 2 or (frontier <= 5 and cells >= 9000):
                return flat_solve(rows, cols, grid)
        elif phase == 192:
            if cells >= 9000 and (
                front_a.bit_count() + front_b.bit_count() <= 6
            ):
                return flat_solve(rows, cols, grid)
    return -1


def main():
    try:
        name = os.listdir("/input")[0]
    except Exception:
        name = None
    if name is not None:
        with open("/input/" + name, "rb") as handle:
            data = handle.read()
    else:
        # Local sample runs only; grading always provides /input/<id>.in.
        import sys

        data = sys.stdin.buffer.read()

    answers = []
    newline = data.find(b"\n")
    pos = newline + 1
    for _ in range(int(data[:newline])):
        space = data.find(b" ", pos)
        newline = data.find(b"\n", space)
        rows = int(data[pos:space])
        cols = int(data[space + 1:newline])
        pos = newline + 1
        size = rows * (cols + 1)
        answers.append(str(solve(rows, cols, data[pos:pos + size])))
        pos += size
    text = "\n".join(answers) + "\n"

    if name is not None:
        out_name = name.rsplit(".", 1)[0] + ".out"
        with open("/output/" + out_name, "w") as handle:
            handle.write(text)
    else:
        import sys

        sys.stdout.write(text)


if __name__ == "__main__":
    main()
