import pandas as pd
import xml.etree.ElementTree as ET
from xml.dom import minidom

# Define image frame dimensions (e.g., 1920x1080)
FRAME_WIDTH = 1920
FRAME_HEIGHT = 1080

def determine_sumo_route(start_x, start_y, end_x, end_y):
    """
    Translates pixel positions at entry and exit into SUMO Edge IDs.
    Modify edge names (e.g., 'A2B') to match your network.net.xml file.
    """
    # 1. Determine Entry Edge based on starting pixel position
    if start_y < FRAME_HEIGHT * 0.25:
        from_edge = "Edge_North_To_Center"
    elif start_y > FRAME_HEIGHT * 0.75:
        from_edge = "Edge_South_To_Center"
    elif start_x < FRAME_WIDTH * 0.25:
        from_edge = "Edge_West_To_Center"
    else:
        from_edge = "Edge_East_To_Center"

    # 2. Determine Exit Edge based on ending pixel position
    if end_y > FRAME_HEIGHT * 0.75:
        to_edge = "Edge_Center_To_South"
    elif end_y < FRAME_HEIGHT * 0.25:
        to_edge = "Edge_Center_To_North"
    elif end_x > FRAME_WIDTH * 0.75:
        to_edge = "Edge_Center_To_East"
    else:
        to_edge = "Edge_Center_To_West"

    return f"{from_edge} {to_edge}"

def normalize_vtype(simjam_type):
    """Maps SimJam string labels to defined SUMO vehicle classes."""
    simjam_type = str(simjam_type).lower()
    if 'truck' in simjam_type or 'bus' in simjam_type:
        return 'truck'
    elif 'emergency' in simjam_type or 'ambulance' in simjam_type:
        return 'emergency'
    return 'car'

def convert_simjam_csv_to_sumo(csv_filepath, output_xml_filepath):
    # Load SimJam CSV
    df = pd.read_csv(csv_filepath)

    # Filter out detections outside Region of Interest if needed
    if 'in_roi' in df.columns:
        df = df[df['in_roi'] == True]

    # Create Root XML
    routes_node = ET.Element("routes")

    # Define standard vTypes
    ET.SubElement(routes_node, "vType", {"id": "car", "vClass": "passenger", "length": "4.5", "color": "255,255,0"})
    ET.SubElement(routes_node, "vType", {"id": "truck", "vClass": "truck", "length": "7.5", "color": "0,0,255"})
    ET.SubElement(routes_node, "vType", {"id": "emergency", "vClass": "emergency", "length": "6.0", "color": "255,0,0", "guiShape": "emergency"})

    # Group by track_id to aggregate vehicle trajectories
    grouped = df.groupby('track_id')

    vehicles_data = []

    for track_id, group in grouped:
        # Sort trajectory by frame sequence
        group = group.sort_values(by='frame')
        
        # Extract vehicle metrics
        depart_time = round(group['time_sec'].iloc[0], 2)
        vehicle_type = normalize_vtype(group['vehicle_type'].iloc[0])
        
        # Get start (entry) and end (exit) coordinates
        start_x, start_y = group['center_x'].iloc[0], group['center_y'].iloc[0]
        end_x, end_y = group['center_x'].iloc[-1], group['center_y'].iloc[-1]
        
        # Deduce SUMO edges from pixel trajectory
        route_edges = determine_sumo_route(start_x, start_y, end_x, end_y)

        vehicles_data.append({
            'id': f"veh_{track_id}",
            'type': vehicle_type,
            'depart': depart_time,
            'route': route_edges
        })

    # Sort all aggregated vehicles chronologically by departure time
    vehicles_data = sorted(vehicles_data, key=lambda k: k['depart'])

    # Build XML Nodes
    for veh in vehicles_data:
        veh_node = ET.SubElement(routes_node, "vehicle", {
            "id": veh['id'],
            "type": veh['type'],
            "depart": str(veh['depart'])
        })
        ET.SubElement(veh_node, "route", {"edges": veh['route']})

    # Save cleanly formatted XML
    rough_string = ET.tostring(routes_node, 'utf-8')
    reparsed = minidom.parseString(rough_string)
    
    with open(output_xml_filepath, "w") as xml_file:
        xml_file.write(reparsed.toprettyxml(indent="    "))

    print(f"[SUCCESS] Processed {len(vehicles_data)} unique tracks into '{output_xml_filepath}'.")

if __name__ == "__main__":
    convert_simjam_csv_to_sumo("simjam_output.csv", "simulation/routes.rou.xml")