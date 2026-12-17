
class TrafficAnalysisAgent:

    def analyze_traffic(self, traffic_data):

        analysis_results = {}

        for intersection, roads in traffic_data.items():

            analysis_results[intersection] = {}

            for road, vehicles in roads.items():

                # Determine congestion level
                if vehicles <= 10:
                    congestion = "Low"

                elif vehicles <= 20:
                    congestion = "Medium"

                else:
                    congestion = "High"

                # Calculate road priority
                priority = vehicles

                analysis_results[intersection][road] = {
                    "vehicles": vehicles,
                    "congestion": congestion,
                    "priority": priority
                }

        return analysis_results

    def display_analysis_report(self, analysis_results):

        print("\n========== TRAFFIC ANALYSIS REPORT ==========")

        for intersection, roads in analysis_results.items():

            print(f"\n{intersection}")

            for road, details in roads.items():

                print(
                    f"{road}: "
                    f"{details['vehicles']} vehicles | "
                    f"{details['congestion']} Congestion | "
                    f"Priority: {details['priority']}"
                )

        print("\n=============================================")
