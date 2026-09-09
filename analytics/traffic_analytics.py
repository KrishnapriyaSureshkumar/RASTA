import traci


def get_traffic_data():

    vehicle_ids = traci.vehicle.getIDList()

    vehicle_count = len(vehicle_ids)

    total_speed = 0
    total_waiting = 0

    for vehicle_id in vehicle_ids:

        total_speed += traci.vehicle.getSpeed(vehicle_id)

        total_waiting += traci.vehicle.getWaitingTime(vehicle_id)

    if vehicle_count > 0:
        average_speed = total_speed / vehicle_count
    else:
        average_speed = 0

    return {
        "vehicle_count": vehicle_count,
        "average_speed": average_speed,
        "waiting_time": total_waiting
    }
