import pandas as pd
import numpy as np
from stable_baselines3 import DQN
from r1_environment import TrafficSignalEnv


# =====================================================
# LOAD DATA
# =====================================================

data = pd.read_csv("data/rl_dataset.csv")


# =====================================================
# DQN EVALUATION
# =====================================================

env = TrafficSignalEnv("data/rl_dataset.csv")
model = DQN.load("traffic_dqn")

state, info = env.reset()

dqn_rewards = []
dqn_stopped = []
dqn_speed = []
dqn_throughput = []

while True:

    action, _ = model.predict(
        state,
        deterministic=True
    )

    action = int(action)

    next_state, reward, terminated, truncated, info = env.step(action)

    dqn_rewards.append(reward)

    # Metrics from the current traffic state
    row = data.iloc[env.current_step]

    dqn_stopped.append(row["stopped_vehicles"])
    dqn_speed.append(row["avg_speed"])
    dqn_throughput.append(row["throughput"])

    state = next_state

    if terminated or truncated:
        break


# =====================================================
# FIXED-TIME EVALUATION
# =====================================================

fixed_rewards = []
fixed_stopped = []
fixed_speed = []
fixed_throughput = []

PHASE_DURATION = 2

for step in range(len(data) - 1):

    row = data.iloc[step]

    stopped = row["stopped_vehicles"]
    speed = row["avg_speed"]
    throughput = row["throughput"]

    reward = (
        -2.0 * stopped
        + 0.5 * speed
        + 2.0 * throughput
    )

    fixed_rewards.append(reward)
    fixed_stopped.append(stopped)
    fixed_speed.append(speed)
    fixed_throughput.append(throughput)


# =====================================================
# CALCULATE RESULTS
# =====================================================

dqn_avg_stopped = np.mean(dqn_stopped)
fixed_avg_stopped = np.mean(fixed_stopped)

dqn_avg_speed = np.mean(dqn_speed)
fixed_avg_speed = np.mean(fixed_speed)

dqn_avg_throughput = np.mean(dqn_throughput)
fixed_avg_throughput = np.mean(fixed_throughput)

dqn_total_reward = np.sum(dqn_rewards)
fixed_total_reward = np.sum(fixed_rewards)


# =====================================================
# IMPROVEMENT CALCULATIONS
# =====================================================

waiting_improvement = (
    (fixed_avg_stopped - dqn_avg_stopped)
    / fixed_avg_stopped
) * 100

speed_improvement = (
    (dqn_avg_speed - fixed_avg_speed)
    / fixed_avg_speed
) * 100

throughput_improvement = (
    (dqn_avg_throughput - fixed_avg_throughput)
    / fixed_avg_throughput
) * 100


# =====================================================
# DISPLAY RESULTS
# =====================================================

print("\n==========================================")
print("DQN vs FIXED-TIME COMPARISON")
print("==========================================")

print("\nMetric                  Fixed-Time      DQN")
print("------------------------------------------")

print(
    f"Avg stopped vehicles   "
    f"{fixed_avg_stopped:10.2f}   "
    f"{dqn_avg_stopped:10.2f}"
)

print(
    f"Avg speed              "
    f"{fixed_avg_speed:10.2f}   "
    f"{dqn_avg_speed:10.2f}"
)

print(
    f"Avg throughput         "
    f"{fixed_avg_throughput:10.2f}   "
    f"{dqn_avg_throughput:10.2f}"
)

print(
    f"Total reward           "
    f"{fixed_total_reward:10.2f}   "
    f"{dqn_total_reward:10.2f}"
)


print("\n==========================================")
print("IMPROVEMENT")
print("==========================================")

print(
    f"Stopped vehicles reduction: "
    f"{waiting_improvement:.2f}%"
)

print(
    f"Average speed improvement:   "
    f"{speed_improvement:.2f}%"
)

print(
    f"Throughput improvement:      "
    f"{throughput_improvement:.2f}%"
)

print("==========================================")