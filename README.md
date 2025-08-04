# Path Finder - Image-Based Path Finding with BFS

A Python application that analyzes images containing colored dots and finds shortest paths between them using Breadth-First Search (BFS) algorithm.

## Overview

This project processes an input image containing:
- **Yellow dots**: Two yellow markers that need to be connected
- **Orange dots**: Two orange markers that need to be connected
- **Black paths**: Traversable areas in the image

The application converts the image into a binary grid matrix and uses BFS to find the shortest paths between the colored dots.

## Features

- **Image Processing**: Converts images to binary grid matrices
- **Color Detection**: Identifies yellow and orange dots using HSV color space
- **Path Finding**: Implements BFS algorithm for shortest path calculation
- **Visualization**: Generates multiple visualization images showing different paths
- **Path Analysis**: Compares distances between different dot combinations

## Requirements

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Required packages:
- OpenCV (cv2)
- NumPy
- Matplotlib
- Collections (deque)

## Usage

1. Place your input image in the project directory
2. Run the main script:

```bash
python main.py
```

The script will:
- Process the image and detect colored dots
- Create a binary matrix representation
- Find shortest paths between dots
- Generate visualization images
- Display analysis results

## Algorithm: Breadth-First Search (BFS)

### How BFS Works

BFS is a graph traversal algorithm that explores all vertices at the present depth before moving to vertices at the next depth level. In this path-finding context:

1. **Starting Point**: Begin at the source position
2. **Queue Management**: Use a queue to track positions to visit
3. **Neighbor Exploration**: For each position, explore all adjacent cells (up, down, left, right)
4. **Path Tracking**: Maintain a predecessor matrix to reconstruct the path
5. **Goal Detection**: Stop when the target position is reached

### BFS Implementation Details

```python
def find_shortest_path(matrix, start, end):
    rows, cols = matrix.shape
    visited = np.full((rows, cols), False)
    prev = np.full((rows, cols, 2), -1)  # to trace the path
    
    queue = deque()
    queue.append(start)
    visited[start] = True
    
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right
    
    while queue:
        current = queue.popleft()
        if current == end:
            break
        for dx, dy in directions:
            ni, nj = current[0] + dx, current[1] + dy
            if 0 <= ni < rows and 0 <= nj < cols:
                if matrix[ni][nj] == 1 and not visited[ni][nj]:
                    visited[ni][nj] = True
                    prev[ni][nj] = current
                    queue.append((ni, nj))
```

### Key Components:

1. **Queue**: Uses `deque` for efficient FIFO operations
2. **Visited Array**: Tracks which cells have been explored
3. **Predecessor Matrix**: Records the path taken to reach each cell
4. **Direction Vectors**: Defines 4-connectivity (up, down, left, right)
5. **Boundary Checking**: Ensures exploration stays within matrix bounds
6. **Traversable Check**: Only explores cells with value 1 (traversable)

### Why BFS for Shortest Path?

- **Guaranteed Shortest Path**: BFS finds the shortest path in an unweighted graph
- **Optimal for Grid**: Perfect for grid-based pathfinding where all moves have equal cost
- **Complete Search**: Explores all possible paths systematically
- **Memory Efficient**: Only stores necessary information for path reconstruction

## Output Analysis

The application analyzes three types of paths:

1. **Yellow to Yellow**: Shortest path between the two yellow dots
2. **Orange to Orange**: Shortest path between the two orange dots  
3. **Orange to Yellow**: All possible combinations between orange and yellow dots

## Generated Visualizations

The application creates several visualization images:

### Base Matrix
![Base Matrix](base_matrix.png)
*Binary grid representation of the input image*

### Yellow to Yellow Path
![Yellow to Yellow Path](yellow_to_yellow_path.png)
*Shortest path between the two yellow dots*

### Orange to Orange Path
![Orange to Orange Path](orange_to_orange_path.png)
*Shortest path between the two orange dots*

### Largest Orange to Yellow Path
![Largest Orange to Yellow Path](largest_orange_to_yellow_path.png)
*Longest path found between any orange and yellow dot combination*

## Technical Details

### Image Processing Pipeline

1. **Grid Division**: Divides image into configurable grid cells (default: 200x300)
2. **Binary Conversion**: Converts grayscale to binary using threshold
3. **Color Detection**: Uses HSV color space for robust color identification
4. **Centroid Calculation**: Finds center points of detected colored regions
5. **Matrix Generation**: Creates binary matrix where 1 = traversable, 0 = obstacle

### Color Detection Parameters

- **Yellow**: HSV range [20, 100, 100] to [35, 255, 255]
- **Orange**: HSV range [5, 100, 100] to [15, 255, 255]

### Grid Configuration

- **Default Grid Size**: 200x300 cells
- **Cell Size**: Automatically calculated based on image dimensions
- **Traversable Threshold**: 1% of cell area must be traversable

## Performance Considerations

- **Time Complexity**: O(V + E) where V = vertices (cells), E = edges (connections)
- **Space Complexity**: O(V) for visited array and predecessor matrix
- **Grid Resolution**: Higher resolution provides more precise paths but increases computation time

## Customization

You can modify the following parameters in `main.py`:

- `grid_size`: Change the resolution of the binary matrix
- `threshold`: Adjust the binary conversion threshold
- `max_radius`: Modify the search radius for finding nearest traversable cells
- Color ranges: Adjust HSV values for different color detection

## Example Output

```
Matrix shape: (200, 300)
Total traversable cells: 2847
Percentage of traversable cells: 4.75%

=== PATH ANALYSIS ===
Yellow dots: [(45, 89), (156, 234)]
Orange dots: [(23, 45), (178, 267)]

1. YELLOW TO YELLOW PATH:
   From (45, 89) to (156, 234)
   Distance: 342

2. ORANGE TO ORANGE PATH:
   From (23, 45) to (178, 267)
   Distance: 456

3. ORANGE TO YELLOW PATHS:
   Largest: Orange 1 to Yellow 2
   Distance: 523
```

## Dependencies

- `opencv-python`: Image processing and computer vision
- `numpy`: Numerical computing and array operations
- `matplotlib`: Plotting and visualization
- `collections.deque`: Efficient queue implementation for BFS

## License

This project is open source and available under the MIT License. 