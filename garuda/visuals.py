"""Draws the simulated radar map and camera pictures. Nothing here is real flight data."""

import base64
import io
import math
import os
import tempfile

# A serverless host only lets us write to the temp folder.
os.environ.setdefault("MPLCONFIGDIR", tempfile.gettempdir())

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Circle

# Degrees anticlockwise from east. The diagonals come first: "south-east" also contains "east".
HEADINGS = [
    (45, ("north-east", "ne", "उत्तर-पूर्व")),
    (315, ("south-east", "se", "दक्षिण-पूर्व")),
    (225, ("south-west", "sw", "दक्षिण-पश्चिम")),
    (135, ("north-west", "nw", "उत्तर-पश्चिम")),
    (0, ("east", "पूर्व")),
    (270, ("south", "दक्षिण")),
    (180, ("west", "पश्चिम")),
    (90, ("north", "उत्तर")),
]


def heading_angle(direction):
    direction = str(direction).lower()
    for angle, names in HEADINGS:
        if any(name in direction for name in names):
            return angle
    return 90


def radar_map(direction, distance_m, action):
    fig, ax = new_figure((5, 5), "#ffffff")
    ax.set_facecolor("#ffffff")
    draw_range_rings(ax)

    distance = distance_m if (distance_m and distance_m > 0) else 1200
    angle = math.radians(heading_angle(direction))
    x, y = distance * math.cos(angle), distance * math.sin(angle)

    ax.plot([0, x], [0, y], color="#f9741c", linestyle="-", lw=2, alpha=0.8)
    ax.arrow(0, 0, x * 0.85, y * 0.85, head_width=80, head_length=100, fc="#f9741c", ec="#f9741c", lw=1.5)
    ax.plot(0, 0, "s", color="#1e2033", markersize=9, label="Base HQ [Origin]")
    ax.plot(x, y, "^", color="#e4572e", markersize=11, label=f"UAV [{action}]")

    limit = max(3000, distance + 600)
    ax.set_xlim(-limit, limit)
    ax.set_ylim(-limit, limit)
    ax.set_title(f"RADAR: {action} ({direction} - {distance}m)",
                 color="#6a88e2", fontsize=10, fontweight="bold", pad=10)
    ax.legend(facecolor="#ffffff", edgecolor="#6a88e2", labelcolor="#1e2033", loc="upper right", fontsize=8)
    ax.axis("off")
    return to_data_url(fig)


def draw_range_rings(ax):
    for r in [500, 1000, 1500, 2000, 2500]:
        ax.add_patch(Circle((0, 0), r, color="#6a88e2", fill=False, linestyle="--", alpha=0.5, lw=1))
        ax.text(0, r + 30, f"{r}m", color="#6a88e2", fontsize=7, ha="center", alpha=0.9)
    ax.axhline(0, color="#6a88e2", alpha=0.15, lw=0.8)
    ax.axvline(0, color="#6a88e2", alpha=0.15, lw=0.8)


def camera_snapshot(sensor, altitude_m, direction, is_before=False):
    fig, ax = new_figure((5, 3.8), "#1e2033")
    ax.set_facecolor("#1e2033")

    is_thermal = "thermal" in str(sensor).lower() or "ir" in str(sensor).lower()
    cmap = "cividis" if is_before else ("inferno" if is_thermal else "terrain")
    ax.imshow(fake_terrain(is_before, is_thermal), cmap=cmap, extent=[-3, 3, -3, 3])

    colour = "#00ffaa" if is_before else ("#ff9900" if is_thermal else "#00ffff")
    altitude = 100 if is_before else (altitude_m if (altitude_m and altitude_m > 0) else 250)
    draw_crosshairs(ax, colour)

    mode = "OPTICAL EO (BASE HOVER)" if is_before else f"MODE: {sensor}"
    ax.text(-2.8, 2.6, f"[{mode}]", color=colour, fontsize=8, fontweight="bold")
    ax.text(2.8, 2.15, f"ALT: {altitude}m | HDG: {direction}", color="white", fontsize=8, ha="right")
    ax.text(-2.8, -2.7, "REC ● STANDBY" if is_before else "REC ● ACTIVE EXECUTION",
            color="#888888" if is_before else "#ff3344", fontsize=8, fontweight="bold")
    ax.set_title("CAMERA: BEFORE COMMAND" if is_before else "CAMERA: AFTER EXECUTION",
                 color=colour, fontsize=9, fontweight="bold", pad=6)
    ax.axis("off")
    return to_data_url(fig)


def fake_terrain(is_before, is_thermal):
    random = np.random.RandomState(42 if is_before else 99)
    x, y = np.meshgrid(np.linspace(-3, 3, 200), np.linspace(-3, 3, 200))
    terrain = np.sin(x * 1.2) * np.cos(y * 1.2) + random.normal(0, 0.08, (200, 200))
    if is_thermal and not is_before:
        terrain[90:115, 90:115] += 2.2  # two warm "targets"
        terrain[140:155, 60:80] += 2.5
    return terrain


def draw_crosshairs(ax, colour):
    ax.plot([0, 0], [-0.4, 0.4], color=colour, lw=1.2)
    ax.plot([-0.4, 0.4], [0, 0], color=colour, lw=1.2)
    ax.plot([0], [0], "o", color=colour, markersize=3)
    for height in [-1.0, 1.0]:
        ax.plot([-0.3, 0.3], [height, height], color=colour, lw=0.8, alpha=0.7)


def new_figure(size, colour):
    # Figure() instead of pyplot: pyplot keeps shared state, and requests can overlap.
    fig = Figure(figsize=size, facecolor=colour)
    return fig, fig.subplots()


def to_data_url(fig):
    """Return the picture as text the page can show, so nothing is written to disk."""
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight", dpi=100, facecolor=fig.get_facecolor())
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()
