# CarArena – AI Learning Journey
Python-based vehicle simulation project built as part of my AI learning journey.

This project focuses on building a simple driving environment with custom physics and later training AI agents to drive efficiently.

## Current Features
### **Game**: 
- Real-time car driving sandbox with three arena layouts.

### **Physics**: Physics:
- Acceleration and braking
- Steering with gradual turn-in and return
- Friction / coasting behaviour
- Drifting through hard turns at speed
- Arena boundary and obstacle collisions

### **Rendering**: 
- Pygame-based renderer
- Rotating vehicle visualisation
- HUD showing current speed

## How to run
From the project root in PowerShell, create a Python 3.13 environment and install the dependency:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m runners.play_gui
```

You can also run `runners/play_gui.py` directly from your IDE with `.venv` selected as the Python interpreter.

Use **W** to accelerate, **S** to brake or reverse, and **A/D** to steer. **Backspace** resets the car and **Esc** quits.

To start a drift, build up speed, hold **W** and **A** or **D**, and tap **S**. Keep turning after releasing **S** to hold the slide. Ease off the steering to regain grip.
The WASD display shows the car's active controls. The drift indicator shows the slip angle during a slide at speed.

Press **1** for Open Arena, **2** for Training Yard (3 obstacles), or **3** for Obstacle Course (12 obstacles). Switching levels respawns the car in the center.


## Tech Stack
- Python 3.13
- Pygame (rendering + GUI)

## Architecture
- Modular package structure (core, rendering, runners)
- OOP design (Car, environment, physics systems)

## Concepts & Techniques
- Delta time simulation
- Continuous input handling
- Vehicle movement modelling
- Collision handling
- Real-time rendering loop

## Planned Future Additions
### Arena
- Improved collision handling
- Surface behaviour experimentation

### AI
- Genetic Algorithm driver
- NEAT-based driver
- Compare AI driving styles
