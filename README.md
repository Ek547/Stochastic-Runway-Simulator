# Airport Simulation System

Group project for cs261, an airport simulator which is able to configure multiple runways

## Features

## Installation

### Prerequisites

- Python 3.12 or higher

### Setup

1. Clone the repository

2. Create and activate a virtual environment (optional but recommended):
```bash
python3 -m venv env
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running the Simulation

Start the simulation with:

```bash
python3 main.py
```

The application will open an interactive dashboard showing:
- Real-time aircraft positions and states
- Runway availability and status
- Queue statistics for landing and takeoff
- Flight information panels

### Keyboard Controls

- Can use p to pause and unpause the simulation

## Dependencies

The project uses the following Python packages:

- **numpy** for numerical computations
- **pillow** image processing for visualization
- **tkinter**: for the gui, built into python

## Architecture

### Core Components

**Airport Class**
- Manages multiple runways and flight queues
- Maintains holding patterns and takeoff queues
- Generates statistical reports

**Aircraft/Flight Model**
- Tracks aircraft state
- Stores flight information (altitude, destination, origin)

**Runway Management**
- Configurable runway modes and statuses
- Availability checking based on mode and status
- Dynamic mode switching during simulation

**Statistics Engine**
- Collects metrics throughout simulation
- Generates comprehensive reports at simulation end
- Compares actual vs. expected performance

## Output

After the 24-hour simulation completes, the system generates:

- Terminal output with minute-by-minute simulation status
- Aircraft state transitions and events
- Final statistics report with performance metrics
- Comparison report (if available)
