import pandas as pd
import numpy as np
import os

# ============================================================
# CONFIGURATION
# ============================================================

INPUT_FILE = "bytetrack.csv"

OUTPUT_TRACKS = "vehicle_tracks.csv"
OUTPUT_SUMMARY = "traffic_summary.csv"

# ------------------------------------------------------------
# IMPORTANT:
# Set this after calibrating your video.
#
# Example:
# If 250 pixels corresponds to 10 meters:
#
# meters_per_pixel = 10 / 250 = 0.04
#
# For now this is an APPROXIMATE value.
# ------------------------------------------------------------

METERS_PER_PIXEL = 0.04

# Vehicles moving slower than this are considered stopped
STOP_SPEED_KMPH = 5

# Ignore extremely short tracks when calculating speed
MIN_FRAMES_FOR_SPEED = 5




# ============================================================
# LOAD CSV
# ============================================================

print("\nLoading tracking data...")

df = pd.read_csv(INPUT_FILE)

print(f"Total detections: {len(df)}")


# ============================================================
# REMOVE INVALID TRACK IDs
# ============================================================

df = df[df["track_id"] != -1].copy()

print(f"Valid detections: {len(df)}")


# ============================================================
# SORT DATA
# ============================================================

df = df.sort_values(
    ["track_id", "time_sec"]
).reset_index(drop=True)


# ============================================================
# CALCULATE MOVEMENT BETWEEN FRAMES
# ============================================================

df["prev_x"] = df.groupby("track_id")["center_x"].shift(1)
df["prev_y"] = df.groupby("track_id")["center_y"].shift(1)
df["prev_time"] = df.groupby("track_id")["time_sec"].shift(1)


# ============================================================
# PIXEL MOVEMENT
# ============================================================

df["dx"] = df["center_x"] - df["prev_x"]
df["dy"] = df["center_y"] - df["prev_y"]

df["pixel_distance"] = np.sqrt(
    df["dx"] ** 2 +
    df["dy"] ** 2
)


# ============================================================
# TIME DIFFERENCE
# ============================================================

df["dt"] = df["time_sec"] - df["prev_time"]


# Avoid division by zero
df.loc[df["dt"] <= 0, "dt"] = np.nan


# ============================================================
# PIXEL SPEED
# ============================================================

df["pixel_speed"] = (
    df["pixel_distance"] / df["dt"]
)


# ============================================================
# REAL-WORLD SPEED
# ============================================================

df["speed_mps"] = (
    df["pixel_speed"] *
    METERS_PER_PIXEL
)

df["speed_kmph"] = (
    df["speed_mps"] * 3.6
)


# ============================================================
# REMOVE EXTREME / INVALID SPEED VALUES
# ============================================================

# Speeds above 150 km/h are probably tracking/calibration errors
df.loc[
    (df["speed_kmph"] < 0) |
    (df["speed_kmph"] > 150),
    "speed_kmph"
] = np.nan


# ============================================================
# STOPPED VEHICLE DETECTION
# ============================================================

df["stopped"] = (
    df["speed_kmph"] < STOP_SPEED_KMPH
)


# ============================================================
# DIRECTION
# ============================================================

# Direction is determined from movement between detections.

df["direction_x"] = np.where(
    df["dx"] > 0,
    "E",
    np.where(
        df["dx"] < 0,
        "W",
        "SAME"
    )
)

df["direction_y"] = np.where(
    df["dy"] > 0,
    "S",
    np.where(
        df["dy"] < 0,
        "N",
        "SAME"
    )
)


# ============================================================
# SAVE DETAILED TRACK DATA
# ============================================================

df.to_csv(
    OUTPUT_TRACKS,
    index=False
)

print(
    f"\nDetailed vehicle tracks saved to: "
    f"{OUTPUT_TRACKS}"
)


# ============================================================
# CREATE VEHICLE SUMMARY
# ============================================================

summary = df.groupby("track_id").agg(

    vehicle_type=(
        "vehicle_type",
        "first"
    ),

    first_time=(
        "time_sec",
        "min"
    ),

    last_time=(
        "time_sec",
        "max"
    ),

    first_x=(
        "center_x",
        "first"
    ),

    first_y=(
        "center_y",
        "first"
    ),

    last_x=(
        "center_x",
        "last"
    ),

    last_y=(
        "center_y",
        "last"
    ),

    frames_detected=(
        "frame",
        "count"
    ),

    avg_confidence=(
        "confidence",
        "mean"
    ),

    avg_speed_kmph=(
        "speed_kmph",
        "mean"
    ),

    max_speed_kmph=(
        "speed_kmph",
        "max"
    ),

    stopped_frames=(
        "stopped",
        "sum"
    ),

    frames_in_roi=(
        "in_roi",
        "sum"
    )

).reset_index()


# ============================================================
# VEHICLE DURATION
# ============================================================

summary["detection_duration"] = (
    summary["last_time"] -
    summary["first_time"]
)


# ============================================================
# STOPPED TIME
# ============================================================

# Approximate stopped duration using frame timestamps.
summary["stopped_percentage"] = (
    summary["stopped_frames"] /
    summary["frames_detected"]
) * 100


# ============================================================
# OVERALL DIRECTION
# ============================================================

summary["delta_x"] = (
    summary["last_x"] -
    summary["first_x"]
)

summary["delta_y"] = (
    summary["last_y"] -
    summary["first_y"]
)


def get_direction(row):

    dx = abs(row["delta_x"])
    dy = abs(row["delta_y"])

    if dx > dy:

        if row["delta_x"] > 0:
            return "EAST"

        elif row["delta_x"] < 0:
            return "WEST"

    else:

        if row["delta_y"] > 0:
            return "SOUTH"

        elif row["delta_y"] < 0:
            return "NORTH"

    return "UNKNOWN"


summary["direction"] = summary.apply(
    get_direction,
    axis=1
)


# ============================================================
# SAVE SUMMARY
# ============================================================

summary.to_csv(
    OUTPUT_SUMMARY,
    index=False
)


# ============================================================
# PRINT RESULTS
# ============================================================

print(
    f"Vehicle summary saved to: "
    f"{OUTPUT_SUMMARY}"
)

print(
    f"\nUnique vehicles: "
    f"{len(summary)}"
)


print("\nVehicle summary:")
print(
    summary[
        [
            "track_id",
            "vehicle_type",
            "first_time",
            "last_time",
            "frames_detected",
            "avg_speed_kmph",
            "max_speed_kmph",
            "direction"
        ]
    ].head(20)
)


# ============================================================
# TRAFFIC STATISTICS
# ============================================================

print("\n==============================")
print("TRAFFIC STATISTICS")
print("==============================")

print(
    f"Total vehicles: {len(summary)}"
)

print(
    f"Average speed: "
    f"{summary['avg_speed_kmph'].mean():.2f} km/h"
)

print(
    f"Maximum observed speed: "
    f"{summary['max_speed_kmph'].max():.2f} km/h"
)


print("\nVehicle types:")

print(
    summary["vehicle_type"]
    .value_counts()
)


print("\nDirections:")

print(
    summary["direction"]
    .value_counts()
)


print("\n==============================")
print("DONE")
print("==============================")