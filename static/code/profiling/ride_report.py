"""Summary report for the motorcycle ride log.

Example for profiling with cProfile, lecture 11. The script works, but one
of its functions is slow. Which one? Do not guess, measure:

    python -m cProfile -s cumtime ride_report.py | head -25
"""

import sys

import numpy as np
import pandas as pd

DEFAULT_PATH = "../visdat-course/data/motorcycle_ride.csv"


def load_ride(path):
    """Read the log and drop rows without speed."""
    ride = pd.read_csv(path)
    return ride.dropna(subset=["speed_kmh"]).reset_index(drop=True)


def add_distance(ride):
    """Distance travelled in metres, integrated from speed and time."""
    distance = [0.0]
    for i in range(1, len(ride)):
        dt = ride.loc[i, "timestamp"] - ride.loc[i - 1, "timestamp"]
        v = ride.loc[i, "speed_kmh"] / 3.6
        distance.append(distance[-1] + v * dt)
    ride["distance_m"] = distance
    return ride


def find_brake_events(ride, threshold_bar=5.0):
    """Start and end index of every phase with front brake above threshold."""
    pressure = ride["brake_front_bar"].to_numpy()
    events = []
    start = None
    for i, p in enumerate(pressure):
        if p > threshold_bar and start is None:
            start = i
        elif p <= threshold_bar and start is not None:
            events.append((start, i))
            start = None
    return events


def mode_summary(ride):
    """Mean speed, max lean and time per ride mode."""
    return ride.groupby("ride_mode").agg(
        mean_speed_kmh=("speed_kmh", "mean"),
        max_lean_deg=("lean_deg", lambda s: s.abs().max()),
        samples=("speed_kmh", "size"),
    )


def main(path=DEFAULT_PATH):
    ride = load_ride(path)
    ride = add_distance(ride)
    events = find_brake_events(ride)
    summary = mode_summary(ride)

    print(f"Distance:      {ride['distance_m'].iloc[-1] / 1000:.2f} km")
    print(f"Brake events:  {len(events)}")
    print(summary.round(1))


if __name__ == "__main__":
    main(*sys.argv[1:])
