import pandas as pd
import numpy as np

INPUT_FILE = "vehicle_tracks.csv"
OUTPUT_FILE = "rl_dataset.csv"

# Length of each traffic state window
WINDOW_SIZE = 5  # seconds


# ==========================================
# LOAD DATA
# ==========================================

df = pd.read_csv(INPUT_FILE)

df = df[df["track_id"] != -1].copy()

df = df.sort_values("time_sec")


# ==========================================
# CREATE TIME WINDOWS
# ==========================================

df["time_window"] = (
    df["time_sec"] // WINDOW_SIZE
).astype(int)


# ==========================================
# TRAFFIC FEATURES
# ==========================================

states = []

for window, group in df.groupby("time_window"):

    start_time = window * WINDOW_SIZE
    end_time = start_time + WINDOW_SIZE

    # Unique vehicles
    total_vehicles = group["track_id"].nunique()

    # Average speed
    avg_speed = group["speed_kmph"].mean()

    if pd.isna(avg_speed):
        avg_speed = 0

    # Stopped vehicles
    stopped_vehicles = group[
        group["speed_kmph"] < 5
    ]["track_id"].nunique()

    # Direction counts
    east_count = group[
        group["direction_x"] == "E"
    ]["track_id"].nunique()

    west_count = group[
        group["direction_x"] == "W"
    ]["track_id"].nunique()

    north_count = group[
        group["direction_y"] == "N"
    ]["track_id"].nunique()

    south_count = group[
        group["direction_y"] == "S"
    ]["track_id"].nunique()

    states.append({

        "time": start_time,

        "total_vehicles": total_vehicles,

        "avg_speed": avg_speed,

        "stopped_vehicles": stopped_vehicles,

        "east_count": east_count,

        "west_count": west_count,

        "north_count": north_count,

        "south_count": south_count
    })


# ==========================================
# CREATE DATAFRAME
# ==========================================

rl_data = pd.DataFrame(states)


# ==========================================
# THROUGHPUT
# ==========================================

rl_data["throughput"] = (
    rl_data["total_vehicles"]
    .diff()
    .fillna(0)
)

# Don't allow negative throughput
rl_data["throughput"] = (
    rl_data["throughput"].clip(lower=0)
)


# ==========================================
# SAVE
# ==========================================

rl_data.to_csv(
    OUTPUT_FILE,
    index=False
)


print("\nRL dataset created!")

print(
    f"Rows: {len(rl_data)}"
)

print(
    f"Saved to: {OUTPUT_FILE}"
)

print("\nFirst rows:")

print(
    rl_data.head(10)
)