import traci


def get_signal_ids():

    return traci.trafficlight.getIDList()


def get_signal_state(signal_id):

    return traci.trafficlight.getRedYellowGreenState(signal_id)


def adaptive_control(signal_id):

    controlled_lanes = traci.trafficlight.getControlledLanes(signal_id)

    lane_vehicles = {}

    for lane in controlled_lanes:

        try:
            vehicle_count = traci.lane.getLastStepVehicleNumber(lane)
        except:
            vehicle_count = 0

        lane_vehicles[lane] = vehicle_count

    if not lane_vehicles:
        return

    busiest_lane = max(
        lane_vehicles,
        key=lane_vehicles.get
    )

    highest_count = lane_vehicles[busiest_lane]

    print(
        f"Most congested lane: {busiest_lane} "
        f"({highest_count} vehicles)"
    )

    # Simple adaptive strategy:
    # extend current green if congestion is high

    if highest_count >= 10:

        current_phase = traci.trafficlight.getPhase(signal_id)

        traci.trafficlight.setPhaseDuration(
            signal_id,
            30
        )

        print("High congestion → green phase extended")

    else:

        traci.trafficlight.setPhaseDuration(
            signal_id,
            10
        )

        print("Low congestion → normal signal duration")
        