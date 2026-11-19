import gymnasium as gym
from gymnasium import spaces

import pandas as pd
import numpy as np


class TrafficSignalEnv(gym.Env):

    def __init__(self, csv_file="data/rl_dataset.csv"):

        super().__init__()

        # ==========================================
        # LOAD TRAFFIC DATA
        # ==========================================

        self.data = pd.read_csv(csv_file)

        self.current_step = 0

        self.max_steps = len(self.data) - 1


        # ==========================================
        # ACTION SPACE
        # ==========================================
        #
        # 0 = Keep current signal phase
        # 1 = Switch signal phase
        # 2 = Extend current phase
        #

        self.action_space = spaces.Discrete(3)


        # ==========================================
        # STATE SPACE
        # ==========================================
        #
        # State:
        #
        # total vehicles
        # average speed
        # stopped vehicles
        # throughput
        # east
        # west
        # north
        # south
        # current signal phase
        #

        self.observation_space = spaces.Box(
            low=0,
            high=np.inf,
            shape=(9,),
            dtype=np.float32
        )


        # ==========================================
        # SIGNAL PHASE
        # ==========================================

        self.signal_phase = 0


    # =================================================
    # GET STATE
    # =================================================

    def _get_state(self):

        row = self.data.iloc[self.current_step]

        state = np.array([

            row["total_vehicles"],

            row["avg_speed"],

            row["stopped_vehicles"],

            row["throughput"],

            row["east_count"],

            row["west_count"],

            row["north_count"],

            row["south_count"],

            self.signal_phase

        ], dtype=np.float32)

        return state


    # =================================================
    # CALCULATE REWARD
    # =================================================

    def _calculate_reward(self):

        row = self.data.iloc[self.current_step]

        stopped = row["stopped_vehicles"]

        speed = row["avg_speed"]

        throughput = row["throughput"]


        # Reward:
        #
        # Fewer stopped vehicles = better
        # Higher speed = better
        # Higher throughput = better
        #

        reward = (

            -2.0 * stopped

            + 0.5 * speed

            + 2.0 * throughput

        )

        return float(reward)


    # =================================================
    # RESET
    # =================================================

    def reset(self, seed=None, options=None):

        super().reset(seed=seed)

        self.current_step = 0

        self.signal_phase = 0

        state = self._get_state()

        return state, {}


    # =================================================
    # STEP
    # =================================================

    def step(self, action):

        # ==========================================
        # APPLY ACTION
        # ==========================================

        if action == 0:

            # Keep phase
            pass

        elif action == 1:

            # Switch phase
            self.signal_phase = 1 - self.signal_phase

        elif action == 2:

            # Extend current phase
            pass


        # ==========================================
        # MOVE TO NEXT TIME STEP
        # ==========================================

        self.current_step += 1


        # ==========================================
        # CHECK END
        # ==========================================

        terminated = (
            self.current_step >= self.max_steps
        )

        truncated = False


        if terminated:

            self.current_step = self.max_steps


        # ==========================================
        # NEW STATE
        # ==========================================

        next_state = self._get_state()


        # ==========================================
        # REWARD
        # ==========================================

        reward = self._calculate_reward()


        return (
            next_state,
            reward,
            terminated,
            truncated,
            {}
        )