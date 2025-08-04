import cv2
import numpy as np
from matplotlib import pyplot as plt
from collections import deque

def get_all_dot_centroids(mask, color_name, cell_h, cell_w):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    dots = []
    for cnt in contours:
        M = cv2.moments(cnt)
        if M["m00"] != 0:
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])
            dot = {'color': color_name, 'pos': (cy // cell_h, cx // cell_w)}
            dots.append(dot)
    return dots


def process_image(path, grid_size=(100, 200)):
    image = cv2.imread(path)
    height, width = image.shape[:2]
    cell_h, cell_w = height // grid_size[0], width // grid_size[1]

    # Binary matrix for path
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 50, 1, cv2.THRESH_BINARY_INV)

    # HSV for dot detection
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    dots = []

    # Yellow
    lower_yellow = np.array([20, 100, 100])
    upper_yellow = np.array([35, 255, 255])
    mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)
    dots += get_all_dot_centroids(mask_yellow, 'yellow', cell_h, cell_w)

    # Orange
    lower_orange = np.array([5, 100, 100])
    upper_orange = np.array([15, 255, 255])
    mask_orange = cv2.inRange(hsv, lower_orange, upper_orange)
    dots += get_all_dot_centroids(mask_orange, 'orange', cell_h, cell_w)

    # Matrix grid
    matrix = np.zeros(grid_size, dtype=np.uint8)
    for i in range(grid_size[0]):
        for j in range(grid_size[1]):
            block = binary[i*cell_h:(i+1)*cell_h, j*cell_w:(j+1)*cell_w]
            if np.count_nonzero(block) > (block.size * 0.01):
                matrix[i][j] = 1

    return matrix, dots



matrix, dots = process_image('Path maps image.jpg', grid_size=(200, 300))

print(f"Matrix shape: {matrix.shape}")
print(f"Total traversable cells: {np.sum(matrix)}")
print(f"Percentage of traversable cells: {np.sum(matrix) / matrix.size * 100:.2f}%")
print("Dots found:")
for dot in dots:
    print(dot)

# Visualize
plt.figure(figsize=(15, 7))
plt.imshow(matrix, cmap='gray', interpolation='nearest' , aspect='auto')
for dot in dots:
    y, x = dot['pos']
    plt.plot(x, y, 'ro')
    plt.text(x, y, dot['color'], color='red', fontsize=6)
plt.title("Binary Matrix Grid with Multiple Colored Dots")
plt.show()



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

    # Backtrack from end to start
    path = []
    curr = end
    while curr != (-1, -1) and prev[curr[0]][curr[1]][0] != -1:
        path.append(curr)
        curr = tuple(prev[curr[0]][curr[1]])
    if curr == start:
        path.append(start)
        path.reverse()
        return path
    else:
        return None  # No path found

# If the start or end positions are not traversable (value 0), find nearest traversable cell
def find_nearest_traversable(matrix, pos, max_radius=5):
    rows, cols = matrix.shape
    y, x = pos
    
    # Check if current position is already traversable
    if 0 <= y < rows and 0 <= x < cols and matrix[y][x] == 1:
        return pos
    
    # Search in expanding circles
    for radius in range(1, max_radius + 1):
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                if abs(dy) == radius or abs(dx) == radius:  # Only check perimeter
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < rows and 0 <= nx < cols and matrix[ny][nx] == 1:
                        return (ny, nx)
    return pos  # Return original if no traversable cell found

yellow_positions = [dot['pos'] for dot in dots if dot['color'] == 'yellow']
orange_positions = [dot['pos'] for dot in dots if dot['color'] == 'orange']

if len(yellow_positions) != 2:
    raise ValueError("Exactly two yellow dots are required.")
if len(orange_positions) != 2:
    raise ValueError("Exactly two orange dots are required.")

print("=== PATH ANALYSIS ===")
print(f"Yellow dots: {yellow_positions}")
print(f"Orange dots: {orange_positions}")

# 1. Shortest path between two yellow dots
yellow_start, yellow_end = yellow_positions
yellow_start_adj = find_nearest_traversable(matrix, yellow_start)
yellow_end_adj = find_nearest_traversable(matrix, yellow_end)
yellow_path = find_shortest_path(matrix, yellow_start_adj, yellow_end_adj)

print(f"\n1. YELLOW TO YELLOW PATH:")
print(f"   From {yellow_start} to {yellow_end}")
print(f"   Adjusted: {yellow_start_adj} to {yellow_end_adj}")
print(f"   Distance: {len(yellow_path) if yellow_path else 'No path found'}")

# 2. Shortest path between two orange dots
orange_start, orange_end = orange_positions
orange_start_adj = find_nearest_traversable(matrix, orange_start)
orange_end_adj = find_nearest_traversable(matrix, orange_end)
orange_path = find_shortest_path(matrix, orange_start_adj, orange_end_adj)

print(f"\n2. ORANGE TO ORANGE PATH:")
print(f"   From {orange_start} to {orange_end}")
print(f"   Adjusted: {orange_start_adj} to {orange_end_adj}")
print(f"   Distance: {len(orange_path) if orange_path else 'No path found'}")

# 3. Find largest path between any orange and yellow dot
print(f"\n3. ORANGE TO YELLOW PATHS:")
orange_yellow_paths = []

for i, orange_pos in enumerate(orange_positions):
    for j, yellow_pos in enumerate(yellow_positions):
        orange_adj = find_nearest_traversable(matrix, orange_pos)
        yellow_adj = find_nearest_traversable(matrix, yellow_pos)
        path = find_shortest_path(matrix, orange_adj, yellow_adj)
        path_length = len(path) if path else 0
        
        orange_yellow_paths.append({
            'orange_idx': i,
            'yellow_idx': j,
            'orange_pos': orange_pos,
            'yellow_pos': yellow_pos,
            'orange_adj': orange_adj,
            'yellow_adj': yellow_adj,
            'path': path,
            'length': path_length
        })
        
        print(f"   Orange {i+1} {orange_pos} to Yellow {j+1} {yellow_pos}: {path_length}")

# Find the largest orange-to-yellow path
largest_path_info = max(orange_yellow_paths, key=lambda x: x['length'])
print(f"\n   LARGEST: Orange {largest_path_info['orange_idx']+1} to Yellow {largest_path_info['yellow_idx']+1}")
print(f"   Distance: {largest_path_info['length']}")

# Summary
print(f"\n=== SUMMARY ===")
print(f"Yellow-to-Yellow distance: {len(yellow_path) if yellow_path else 0}")
print(f"Orange-to-Orange distance: {len(orange_path) if orange_path else 0}")
print(f"Largest Orange-to-Yellow distance: {largest_path_info['length']}")

def create_path_visualization(matrix, dots, path, start_pos, end_pos, title, filename, filter_color=None):
    """Create and save a visualization for a specific path"""
    plt.figure(figsize=(15, 7))
    plt.imshow(matrix, cmap='gray', interpolation='nearest', aspect='auto')
    
    # Draw only relevant dots based on filter_color
    if filter_color:
        filtered_dots = [dot for dot in dots if dot['color'] == filter_color]
    else:
        filtered_dots = dots
        
    for dot in filtered_dots:
        y, x = dot['pos']
        color = 'orange' if dot['color'] == 'orange' else 'yellow'
        plt.plot(x, y, 'o', color=color, markersize=8)
        plt.text(x+2, y+2, dot['color'][:1].upper(), color='black', fontsize=10, fontweight='bold')
    
    # Highlight start and end positions
    plt.plot(start_pos[1], start_pos[0], 's', color='red', markersize=12, label=f'Start {start_pos}')
    plt.plot(end_pos[1], end_pos[0], 's', color='blue', markersize=12, label=f'End {end_pos}')
    
    # Draw path
    if path and len(path) > 0:
        for y, x in path:
            plt.plot(x, y, 's', color='lime', markersize=2, alpha=0.8)
        # Highlight path endpoints with larger markers
        plt.plot(path[0][1], path[0][0], 's', color='green', markersize=10, label='Path Start')
        plt.plot(path[-1][1], path[-1][0], 's', color='darkgreen', markersize=10, label='Path End')
    
    plt.title(f"{title}\nPath Length: {len(path) if path else 0}")
    plt.legend()
    plt.axis('off')
    plt.tight_layout()
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    plt.close()  # Close to prevent display and save memory
    print(f"Saved: {filename}")

# Create visualizations with filtered dots
create_path_visualization(matrix, dots, yellow_path, yellow_start_adj, yellow_end_adj, 
                         "Yellow to Yellow Path", "yellow_to_yellow_path.png", filter_color="yellow")

create_path_visualization(matrix, dots, orange_path, orange_start_adj, orange_end_adj,
                         "Orange to Orange Path", "orange_to_orange_path.png", filter_color="orange")

create_path_visualization(matrix, dots, largest_path_info['path'], 
                         largest_path_info['orange_adj'], largest_path_info['yellow_adj'],
                         "Largest Orange to Yellow Path", "largest_orange_to_yellow_path.png", filter_color=None)

# Create base matrix visualization
plt.figure(figsize=(15, 7))
plt.imshow(matrix, cmap='gray', interpolation='nearest', aspect='auto')
plt.title(f"Base Binary Matrix\nGrid Size: {matrix.shape[0]}x{matrix.shape[1]} | " +
          f"Traversable Cells: {np.sum(matrix)} ({np.sum(matrix) / matrix.size * 100:.2f}%)")
plt.axis('off')
plt.tight_layout()
plt.savefig('base_matrix.png', dpi=150, bbox_inches='tight')
plt.close()
print("Saved: base_matrix.png")

print("\n=== ALL VISUALIZATIONS CREATED ===")
print("Files saved:")
print("- base_matrix.png (binary matrix only)")
print("- yellow_to_yellow_path.png (only yellow dots)")
print("- orange_to_orange_path.png (only orange dots)")
print("- largest_orange_to_yellow_path.png (both colors)")
