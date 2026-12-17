
class TrafficMonitoringAgent:

    def __init__(self, environment):
        self.environment = environment

    def monitor_traffic(self):

        # Get traffic data from the environment
        traffic_data = self.environment.get_traffic_data()

        # Create a separate copy of traffic information
        monitored_data = {}

        for intersection, roads in traffic_data.items():

            monitored_data[intersection] = {}

            for road, vehicles in roads.items():

                monitored_data[intersection][road] = vehicles

        return monitored_data

    def display_monitoring_report(self, traffic_data):

        print("\n========== MONITORING AGENT REPORT ==========")

        for intersection, roads in traffic_data.items():

            print(f"\n{intersection}")

            for road, vehicles in roads.items():

                print(f"{road}: {vehicles} vehicles")

        print("\n=============================================")
