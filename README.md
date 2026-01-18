# Route Optimization in Swiggy/Zomato Delivery Using Dijkstra 

A web-based application that computes optimal delivery routes between restaurants and customers using Dijkstra's algorithm. The system supports multiple optimization modes: shortest distance, fastest time, and a novel balanced approach.

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Technologies](#technologies)
- [Installation](#installation)
- [Usage](#usage)
- [How It Works](#how-it-works)
- [API Endpoints](#api-endpoints)
- [Configuration](#configuration)

---

## Features

**Multi-Mode Route Optimization**
- **Shortest Distance**: Minimizes total distance traveled
- **Fastest Time**: Minimizes travel time considering road speeds
- **Balanced Mode**: Novel optimization combining distance (40%) and time (60%)

**Interactive Map Interface**
- Geospatial search using Nominatim OpenStreetMap
- Click-based marker placement for restaurant and customer locations
- Real-time map visualization with Leaflet

**Route Visualization**
- Visual representation of computed routes on OSM maps
- Marked start point (restaurant - green) and end point (customer - red)
- High-resolution PNG output (200 DPI)

**Route Analytics**
- Automatic run tracking with unique IDs
- Cost calculation for selected optimization mode
- Summary file generation for each route

**Road Network Coverage**
- Uses OpenStreetMap data via OSMnx
- Adaptive radius search (3km, 5km, 8km) for guaranteed coverage
- Focuses on driveable roads (primary network)
- Maintains largest connected component of the graph

---

## Project Structure

```
Route_Optimization/
├── app.py                          # Flask web application
├── src/
│   ├── routing.py                  # Core routing and pathfinding algorithms
│   ├── visualize.py                # Route visualization and mapping
│   └── __pycache__/               # Python cache files
├── templates/
│   ├── base.html                   # Base HTML template with styling
│   ├── index.html                  # Route input form and map interface
│   └── result.html                 # Route results and visualization display
├── static/
│   └── style.css                   # Application styling and layout
├── cache/                          # OSM graph cache files (hash-named JSON)
├── output/
│   └── runs/                       # Historical route computation results
│       ├── YYYYMMDD_HHMMSS/       # Timestamped run folders
│       │   ├── route.png           # Visualized route image
│       │   └── summary.txt         # Route computation summary
│       ├── 20251225_192304/
│       ├── 20251225_193913/
│       ├── 20251225_203442/
│       └── 20251225_203812/
├── venv/                           # Python virtual environment
└── README.md                       # This file
```

---

## Technologies

### Backend
- **Flask** - Web framework for Python
- **OSMnx** - OpenStreetMap network data retrieval
- **NetworkX** - Graph data structures and algorithms
- **Matplotlib** - Route visualization
- **Python 3.x** - Core language

### Frontend
- **HTML5** - Page structure
- **CSS3** - Styling and responsive design
- **Leaflet.js** - Interactive mapping library
- **Nominatim API** - Geospatial search service
- **JavaScript** - Client-side interactivity

### External APIs
- **OpenStreetMap (OSM)** - Map data and road network
- **Nominatim** - Location geocoding

---

## Installation

### Prerequisites
- Python 3.8+
- pip package manager
- Virtual environment support

### Setup Steps

1. **Clone or navigate to the project directory:**
   ```bash
   cd Route_Optimization
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\Activate.ps1
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install flask osmnx networkx matplotlib
   ```

4. **Verify installation:**
   ```bash
   python -c "import flask, osmnx, networkx; print('All dependencies installed!')"
   ```

---

## Usage

### Running the Application

1. **Activate virtual environment:**
   ```bash
   .\venv\Scripts\Activate.ps1  # Windows
   ```

2. **Start the Flask server:**
   ```bash
   python app.py
   ```

3. **Open in browser:**
   ```
   http://127.0.0.1:5000/
   ```

### Using the Web Interface

1. **Enter Delivery Region**: Type a location name (e.g., "HSR Layout, Bangalore")

2. **Load Map**: Click "Load Map" to display the region on the interactive map

3. **Place Markers**:
   - First click on map = Restaurant location (green marker will appear)
   - Second click on map = Customer location (red marker will appear)

4. **Select Optimization Mode**:
   - `Shortest Distance` - Minimizes kilometers traveled
   - `Fastest Time` - Minimizes travel time
   - `Balanced` - Novel approach balancing both factors

5. **Compute Route**: Click "Compute Route" button

6. **View Results**: 
   - Visualized route on the map
   - Total cost (distance in meters or time in seconds)
   - Route coordinates displayed

---

## How It Works

### 1. Map Loading (`load_map_around_points`)
- Calculates midpoint between restaurant and customer coordinates
- Queries OpenStreetMap via OSMnx with adaptive radius (3km → 5km → 8km)
- Extracts only driveable road network
- Filters to largest connected component

### 2. Nearest Node Resolution (`get_nearest_node`)
- Converts provided lat/lon coordinates to nearest road network node
- Uses OSMnx's built-in spatial indexing

### 3. Graph Projection and Enhancement (`compute_shortest_path`)
- Projects geographic graph to local projection for accurate metric distances
- Adds road speed data from OSM tags
- Calculates travel time based on road speeds and segment lengths

### 4. Route Computation (Dijkstra's Algorithm)
**Implementation Details:**
- Custom Dijkstra implementation using heap queue (heapq)
- Three cost computation modes:
  - **Distance**: Uses road segment length in meters
  - **Time**: Uses travel_time attribute (length / speed)
  - **Balanced**: 0.6 × time + 0.4 × distance

**Algorithm Flow:**
```
1. Initialize distances to infinity, source distance to 0
2. Use priority queue to explore nodes by lowest cost
3. For each node, update neighbor distances if a shorter path is found
4. Reconstruct path by backtracking parent pointers
5. Return path (sequence of node IDs) and total cost
```

### 5. Visualization (`visualize_route`)
- Renders road network and computed route
- Marks start point (green) and end point (red)
- Saves high-resolution PNG (200 DPI) for display
- Includes legend

### 6. Result Storage
- Creates timestamped output directory (YYYYMMDD_HHMMSS)
- Saves route visualization as PNG
- Generates summary.txt with metadata:
  - Run ID
  - Location/Place
  - Optimization mode
  - Total cost value

---

## API Endpoints

### `GET /`
**Description**: Main application interface
- **Returns**: HTML form with map interface
- **Status**: 200 OK

### `POST /route`
**Description**: Compute optimal route between two points
- **Parameters** (form data):
  - `place` (string): Delivery region name
  - `r_lat` (float): Restaurant latitude
  - `r_lon` (float): Restaurant longitude
  - `c_lat` (float): Customer latitude
  - `c_lon` (float): Customer longitude
  - `mode` (string): Optimization mode (`distance`, `time`, or `balanced`)

- **Returns**: 
  - Success (200): Result HTML with visualization and cost
  - Error (400): "No valid route found." message

- **Response Data**:
  - `run_id`: Unique timestamp identifier
  - `place`: Location name
  - `cost`: Computed cost (distance in meters or time in seconds)
  - `img`: Path to route visualization PNG
  - `route_coords`: Array of [latitude, longitude] pairs for the route

---

## Configuration

### Map Settings (in `index.html`)
- **Default Map Center**: Bangalore (12.9716° N, 77.5946° E)
- **Default Zoom Level**: 13
- **Map Provider**: OpenStreetMap (via Leaflet)

### OSMnx Settings (in `routing.py`)
- **Network Type**: "drive" (driveable roads only)
- **Search Radii**: [3000m, 5000m, 8000m]

### Optimization Mode Weights (in `routing.py`)
- **Distance**: 1.0 × distance
- **Time**: 1.0 × travel_time
- **Balanced**: 0.6 × travel_time + 0.4 × distance

### Visualization Settings (in `visualize.py`)
- **DPI**: 200 (high resolution)
- **Route Color**: Blue
- **Route Width**: 3 pixels
- **Start Marker**: Green circle (size: 80)
- **End Marker**: Red circle (size: 80)

### Output Directory Structure
```
output/
└── runs/
    └── YYYYMMDD_HHMMSS/
        ├── route.png
        └── summary.txt
```

---

## Performance Considerations

- **Graph Caching**: OSMnx caches downloaded graphs to avoid redundant API calls
- **Connected Component**: Algorithm filters to largest connected component for efficiency
- **Dijkstra Complexity**: O((V + E) log V) with binary heap
- **Adaptive Search Radii**: Ensures coverage even in sparse road networks

---

## Error Handling

- **No Map Found**: Retries with larger radius up to 8km
- **Disconnected Nodes**: Returns "No valid route found" if start/end in different components
- **Invalid Coordinates**: Validates lat/lon ranges during form submission

---

## Future Enhancements

- Multiple transportation modes (cycling, walking, public transit)
- Multi-stop route optimization (Traveling Salesman Problem)
- Mobile-responsive improvements
- Route history and comparison
- Bulk route processing
- Cost analytics dashboard
- Support for multiple countries/regions

---

## License

This project is provided as-is for educational and commercial use.

---

## Author

Created as a demonstration of route optimization using Dijkstra's algorithm and OpenStreetMap data.

---

## Support

For issues or questions:
1. Check application logs in the terminal
2. Verify internet connectivity (required for OSM/Nominatim APIs)
3. Ensure valid latitude/longitude coordinates
4. Check that the region has adequate road network coverage

---

## Acknowledgments

- **OSMnx**: Easy Python access to OpenStreetMap data
- **OpenStreetMap**: Free, open-source map data
- **Leaflet.js**: Interactive mapping library
- **NetworkX**: Graph algorithms and analysis
- **Flask**: Lightweight web framework

