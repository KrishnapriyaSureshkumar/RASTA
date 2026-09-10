import random
import xml.etree.ElementTree as ET

# --------------------------------------------------
# FILE NAMES
# --------------------------------------------------
INPUT_FILE = "vehicles.rou.xml"
OUTPUT_FILE = "vehicles1.rou.xml"

# --------------------------------------------------
# READ EXISTING XML
# --------------------------------------------------
tree = ET.parse(INPUT_FILE)
root = tree.getroot()

# Find all vehicles
vehicles = root.findall("vehicle")

total_vehicles = len(vehicles)

# --------------------------------------------------
# CALCULATE EXACTLY 5% EMERGENCY
# --------------------------------------------------
emergency_count = int(total_vehicles * 0.05)

# Randomly select vehicles
emergency_vehicles = random.sample(
    vehicles,
    emergency_count
)

# --------------------------------------------------
# CHANGE THEIR TYPE
# --------------------------------------------------
for vehicle in vehicles:
    vehicle.set("type", "normal")

for vehicle in emergency_vehicles:
    vehicle.set("type", "emergency")

# --------------------------------------------------
# SAVE AS NEW FILE
# --------------------------------------------------
tree.write(
    OUTPUT_FILE,
    encoding="UTF-8",
    xml_declaration=True
)

# --------------------------------------------------
# RESULT
# --------------------------------------------------
print("Done!")
print("Input file:", INPUT_FILE)
print("Output file:", OUTPUT_FILE)
print("Total vehicles:", total_vehicles)
print("Normal vehicles:", total_vehicles - emergency_count)
print("Emergency vehicles:", emergency_count)