
class TrafficSignalControlAgent:
    def __init__(self, environment):
        self.environment = environment

    def calculate_green_time(self, congestion):
        if congestion == "Low":
            return 10
        elif congestion == "Medium":
            return 20
        else:
            return 30

    def control_signals(self, analysis_results):
        signal_decisions = {}

        for intersection, roads in analysis_results.items():
            selected_road = max(
                roads,
                key=lambda road: roads[road]["priority"]
            )

            selected_data = roads[selected_road]

            if selected_data["vehicles"] == 0:
                signal_decisions[intersection] = {
                    "road": None,
                    "green_time": 0,
                    "message": "No traffic"
                }
                continue

            green_time = self.calculate_green_time(
                selected_data["congestion"]
            )

            signal_decisions[intersection] = {
                "road": selected_road,
                "green_time": green_time,
                "vehicles": selected_data["vehicles"],
                "congestion": selected_data["congestion"]
            }

        return signal_decisions

    def execute_signals(self, signal_decisions):
        print("\n========== TRAFFIC SIGNAL CONTROL ==========")

        for intersection, decision in signal_decisions.items():
            road = decision["road"]

            print(f"\n{intersection}")

            if road is None:
                print("No traffic detected.")
                continue

            green_time = decision["green_time"]

            print(f"Selected Road: {road}")
            print(f"Congestion: {decision['congestion']}")
            print(f"Green Light: {green_time} seconds")
            print("Other Roads: RED")

            vehicles_to_release = green_time // 2

            connection = self.environment.connections.get(
                (intersection, road)
            )

            if connection:
                destination_intersection, destination_road = connection

                transferred = self.environment.transfer_vehicles(
                    intersection,
                    road,
                    destination_intersection,
                    destination_road,
                    vehicles_to_release
                )

                print(
                    f"Vehicles Transferred to "
                    f"{destination_intersection} - "
                    f"{destination_road}: {transferred}"
                )
            else:
                released = self.environment.release_vehicles(
                    intersection,
                    road,
                    vehicles_to_release
                )

                print(f"Vehicles Passed: {released}")

        print("\n=============================================")
