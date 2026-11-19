import pandas as pd


# -----------------------------------------
# Load traffic data
# -----------------------------------------

data = pd.read_csv("data/rl_dataset.csv")


# -----------------------------------------
# Fixed-time controller
# -----------------------------------------
# The signal changes every 2 time windows.
# Your dataset uses 5-second windows,
# so this represents a 10-second fixed phase.

PHASE_DURATION = 2

current_phase = 0

total_reward = 0
total_steps = 0

action_counts = {
    0: 0,   # Keep phase
    1: 0    # Switch phase
}


# -----------------------------------------
# Run fixed-time controller
# -----------------------------------------

for step in range(len(data) - 1):

    row = data.iloc[step]

    # Fixed-time decision
    if step % PHASE_DURATION == 0 and step != 0:
        current_phase = 1 - current_phase
        action = 1
        action_counts[1] += 1
    else:
        action = 0
        action_counts[0] += 1

    # Same reward definition as RL environment
    stopped = row["stopped_vehicles"]
    speed = row["avg_speed"]
    throughput = row["throughput"]

    reward = (
        -2.0 * stopped
        + 0.5 * speed
        + 2.0 * throughput
    )

    total_reward += reward
    total_steps += 1


# -----------------------------------------
# Results
# -----------------------------------------

print("\n==============================")
print("FIXED-TIME EVALUATION")
print("==============================")

print("Total steps:", total_steps)
print("Total reward:", round(total_reward, 2))

print("\nActions:")
print("Keep phase:   ", action_counts[0])
print("Switch phase: ", action_counts[1])

print("\n==============================")
print("DONE")
print("==============================")