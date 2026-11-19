from stable_baselines3 import DQN
from r1_environment import TrafficSignalEnv


# -----------------------------------------
# 1. Load environment
# -----------------------------------------

env = TrafficSignalEnv("data/rl_dataset.csv")


# -----------------------------------------
# 2. Load trained DQN
# -----------------------------------------

model = DQN.load("traffic_dqn")


# -----------------------------------------
# 3. Run the trained agent
# -----------------------------------------

state, info = env.reset()

total_reward = 0
step_count = 0

action_counts = {
    0: 0,   # Keep
    1: 0,   # Switch
    2: 0    # Extend
}

print("\n==============================")
print("DQN EVALUATION")
print("==============================\n")

while True:

    # DQN chooses action
    action, _states = model.predict(
        state,
        deterministic=True
    )

    # Convert numpy value to integer
    action = int(action)

    action_counts[action] += 1

    # Apply action
    next_state, reward, terminated, truncated, info = env.step(action)

    total_reward += reward
    step_count += 1

    state = next_state

    if terminated or truncated:
        break


# -----------------------------------------
# 4. Display results
# -----------------------------------------

print("\n==============================")
print("EVALUATION RESULTS")
print("==============================")

print("Total steps:", step_count)
print("Total reward:", round(total_reward, 2))

print("\nActions selected:")

print("Keep signal:   ", action_counts[0])
print("Switch signal: ", action_counts[1])
print("Extend signal: ", action_counts[2])

print("\n==============================")
print("DONE")
print("==============================")