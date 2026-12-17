
from simulation.traffic_environment import TrafficEnvironment

from agents.monitoring_agent import TrafficMonitoringAgent

from agents.analysis_agent import TrafficAnalysisAgent

from agents.signal_control_agent import TrafficSignalControlAgent


# Create traffic environment
environment = TrafficEnvironment()

# Create three intelligent agents
monitoring_agent = TrafficMonitoringAgent(environment)

analysis_agent = TrafficAnalysisAgent()

signal_agent = TrafficSignalControlAgent(environment)


# Run simulation for 5 rounds
for round_number in range(1, 6):

    print(f"\n\n{'=' * 15} ROUND {round_number} {'=' * 15}")

    # Step 1: Generate traffic
    environment.generate_traffic()

    # Step 2: Monitor traffic
    traffic_data = monitoring_agent.monitor_traffic()

    monitoring_agent.display_monitoring_report(traffic_data)

    # Step 3: Analyze traffic
    analysis_results = analysis_agent.analyze_traffic(traffic_data)

    analysis_agent.display_analysis_report(analysis_results)

    # Step 4: Control traffic signals
    signal_decisions = signal_agent.control_signals(analysis_results)

    signal_agent.execute_signals(signal_decisions)

    # Step 5: Display updated traffic conditions
    print("\nUpdated Traffic Conditions:")
    environment.display_traffic()
