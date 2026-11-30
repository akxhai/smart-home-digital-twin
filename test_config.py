
import yaml

# Load the house configuration
with open("config/house.yaml", "r") as file:
    config = yaml.safe_load(file)

# Display house information
house = config["house"]

print("SMART HOME DIGITAL TWIN")
print("-----------------------")

print("House:", house["name"])
print("Type:", house["type"])
print("Area:", house["area_sqft"], "sq.ft")
print("Occupants:", house["occupants"])

print("\nRooms:")
for room in house["rooms"]:
    print("-", room["name"])

print("\nAppliances:")
for appliance in config["appliances"]:
    print("-", appliance["name"],
          "|", appliance["rated_power_w"], "W")

print("\nConfiguration loaded successfully!")
