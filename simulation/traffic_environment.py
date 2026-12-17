
import random


class TrafficEnvironment:

    def __init__(self):
        # Two connected intersections
        self.intersections = {
            "Intersection A": {
                "North": 0,
                "South": 0,
                "East": 0,
                "West": 0
            },
            "Intersection B": {
                "North": 0,
                "South": 0,
                "East": 0,
                "West": 0
            }
        }

        # Connection between two intersections
        self.connections = {
            "Intersection A": {
                "East": "Intersection B - West"
            },
            "Intersection B": {
                "West": "Intersection A - East"
            }
        }

    def generate_traffic(self):
        """
        Generate random vehicles on each road.
        """

        for intersection, roads in self.intersections.items():

            for road in roads:

                # Generate 0 to 5 new vehicles
                new_vehicles = random.randint(0, 5)

                roads[road] += new_vehicles

    def release_vehicles(self, intersection, road, count):
        """
        Remove vehicles when they pass through
        a green traffic signal.
        """

        current_count = self.intersections[intersection][road]

        released = min(current_count, count)

        self.intersections[intersection][road] -= released

        return released

    def get_traffic_data(self):
        """
        Return current traffic information.
        """

        return self.intersections

    def display_traffic(self):
        """
        Display current vehicle counts.
        """

        print("\n========== TRAFFIC CONDITIONS ==========")

        for intersection, roads in self.intersections.items():

            print(f"\n{intersection}")

            for road, vehicles in roads.items():

                print(f"{road}: {vehicles} vehicles")

        print("\n=========================================")
