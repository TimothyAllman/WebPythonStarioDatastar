# Laserbikes

A multiplayer 2D light-cycle arena built with Python and Stario.

## Run

```powershell
.\.venv\Scripts\python.exe app\main.py
```

Open `http://127.0.0.1:8000` in multiple browser tabs. Enter a callsign and use the arrow keys or WASD to turn.

## Rules

- A rider leaves a permanent trail while moving.
- Hitting a trail or the arena boundary crashes the rider.
- The owner of the trail that ends another rider earns 100 points.
- Crashed riders return to the grid after a short respawn delay.

## Stack

- Stario for HTTP, Server-Sent Events, and the shared server tick
- Canvas for the arena renderer
- Vanilla JavaScript for keyboard and touch controls