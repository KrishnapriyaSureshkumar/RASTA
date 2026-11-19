from stable_baselines3 import DQN
from r1_environment import TrafficSignalEnv


# -----------------------------------------
# 1. Load RL environment
# -----------------------------------------

env = TrafficSignalEnv("data/rl_dataset.csv")


# -----------------------------------------
# 2. Create DQN model
# -----------------------------------------

model = DQN(
    policy="MlpPolicy",
    env=env,

    learning_rate=0.001,
    buffer_size=5000,
    learning_starts=100,
    batch_size=32,

    gamma=0.95,

    exploration_fraction=0.2,
    exploration_final_eps=0.05,

    verbose=1
)


# -----------------------------------------
# 3. Train
# -----------------------------------------

print("\nStarting DQN training...\n")

model.learn(
    total_timesteps=10000
)


# -----------------------------------------
# 4. Save trained model
# -----------------------------------------

model.save("traffic_dqn")

print("\n==============================")
print("DQN TRAINING COMPLETE")
print("==============================")
print("Model saved as: traffic_dqn.zip")