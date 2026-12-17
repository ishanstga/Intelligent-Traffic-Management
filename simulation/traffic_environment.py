
import random


class TrafficEnvironment:

    def __init__(self):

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

        # Connected roads between intersections
        self.connections = {
            ("Intersection A", "East"):
                ("Intersection B", "West")
        }

    def generate_traffic(self):

        for intersection, roads in self.intersections.items():

            for road in roads:

                new_vehicles = random.randint(0, 5)

                roads[road] += new_vehicles

    def release_vehicles(self, intersection, road, count):

        current_count = self.intersections[intersection][road]

        released = min(current_count, count)

        self.intersections[intersection][road] -= released

        return released

    def transfer_vehicles(
        self,
        source_intersection,
        source_road,
        destination_intersection,
        destination_road,
        count
    ):

        # Remove vehicles from source road
        transferred = self.release_vehicles(
            source_intersection,
            source_road,
            count
        )

        # Add vehicles to destination road
        self.intersections[destination_intersection][destination_road] += transferred

        return transferred

    def get_traffic_data(self):

        return self.intersections

    def display_traffic(self):

        print("\n========== TRAFFIC CONDITIONS ==========")

        for intersection, roads in self.intersections.items():

            print(f"\n{intersection}")

            for road, vehicles in roads.items():

                print(f"{road}: {vehicles} vehicles")

        print("\n=========================================")
