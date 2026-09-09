import os
import sys
import traci

from analytics.traffic_analytics import get_traffic_data
from control.signal_controller import adaptive_control


SUMO_BINARY = "sumo-gui"

SUMO_CONFIG = "simulation/simulation.sumocfg"


def main():

    sumo_cmd = [
        SUMO_BINARY,
        "-c",
        SUMO_CONFIG,
        "--start"
    ]

    print("Starting SUMO...")

    traci.start(sumo_cmd)

    step = 0

    signal_ids = traci.trafficlight.getIDList()

    print("Traffic lights:", signal_ids)

    try:

        while step < 1000:

            traci.simulationStep()

            # -------------------------
            # TRAFFIC ANALYTICS
            # -------------------------

            data = get_traffic_data()

            # -------------------------
            # ADAPTIVE CONTROL
            # -------------------------

            for signal_id in signal_ids:

                adaptive_control(signal_id)

            # -------------------------
            # DISPLAY DATA
            # -------------------------

            if step % 10 == 0:

                print(
                    f"\nTime: {step}s"
                )

                print(
                    f"Vehicles: "
                    f"{data['vehicle_count']}"
                )

                print(
                    f"Average speed: "
                    f"{data['average_speed']:.2f} m/s"
                )

                print(
                    f"Waiting time: "
                    f"{data['waiting_time']:.2f}s"
                )

            step += 1

    finally:

        traci.close()

        print("\nSimulation finished.")


if __name__ == "__main__":
    main()
    