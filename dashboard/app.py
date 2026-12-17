
import streamlit as st
import pandas as pd
import sys
import os

# Add project root directory to Python path
PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from simulation.traffic_environment import TrafficEnvironment
from agents.monitoring_agent import TrafficMonitoringAgent
from agents.analysis_agent import TrafficAnalysisAgent
from agents.signal_control_agent import TrafficSignalControlAgent



# Page configuration
st.set_page_config(
    page_title="Intelligent Traffic Management System",
    page_icon="🚦",
    layout="wide"
)

st.title("Intelligent Traffic Management System")
st.caption("Multi-Agent Traffic Monitoring and Signal Coordination")


# Initialize simulation
if "environment" not in st.session_state:
    st.session_state.environment = TrafficEnvironment()

    st.session_state.monitoring_agent = TrafficMonitoringAgent(
        st.session_state.environment
    )

    st.session_state.analysis_agent = TrafficAnalysisAgent()

    st.session_state.signal_agent = TrafficSignalControlAgent(
        st.session_state.environment
    )

    st.session_state.round_number = 0
    st.session_state.traffic_data = {}
    st.session_state.analysis_results = {}
    st.session_state.signal_decisions = {}


# Simulation functions
def run_simulation():

    environment = st.session_state.environment

    # Generate new traffic
    environment.generate_traffic()

    # Monitoring Agent
    traffic_data = st.session_state.monitoring_agent.monitor_traffic()

    # Analysis Agent
    analysis_results = st.session_state.analysis_agent.analyze_traffic(
        traffic_data
    )

    # Signal Control Agent
    signal_decisions = st.session_state.signal_agent.control_signals(
        analysis_results
    )

    # Execute traffic signals
    st.session_state.signal_agent.execute_signals(signal_decisions)

    # Store results
    st.session_state.round_number += 1
    st.session_state.traffic_data = {
        intersection: roads.copy()
        for intersection, roads in traffic_data.items()
    }
    st.session_state.analysis_results = analysis_results
    st.session_state.signal_decisions = signal_decisions


def reset_simulation():

    st.session_state.environment = TrafficEnvironment()

    st.session_state.monitoring_agent = TrafficMonitoringAgent(
        st.session_state.environment
    )

    st.session_state.analysis_agent = TrafficAnalysisAgent()

    st.session_state.signal_agent = TrafficSignalControlAgent(
        st.session_state.environment
    )

    st.session_state.round_number = 0
    st.session_state.traffic_data = {}
    st.session_state.analysis_results = {}
    st.session_state.signal_decisions = {}


# Simulation controls
st.subheader("Simulation Controls")

col1, col2 = st.columns(2)

with col1:
    if st.button("Run Next Round", use_container_width=True):
        run_simulation()

with col2:
    if st.button("Reset Simulation", use_container_width=True):
        reset_simulation()


st.divider()

# Current round
st.subheader(f"Simulation Round: {st.session_state.round_number}")


if st.session_state.round_number == 0:

    st.info("Click 'Run Next Round' to start the traffic simulation.")

else:

    traffic_data = st.session_state.traffic_data
    analysis_results = st.session_state.analysis_results
    signal_decisions = st.session_state.signal_decisions

    # Traffic overview
    st.subheader("Traffic Overview")

    col1, col2 = st.columns(2)

    for index, intersection in enumerate(traffic_data):

        total_vehicles = sum(traffic_data[intersection].values())

        with [col1, col2][index]:
            st.metric(
                label=f"{intersection} - Total Vehicles",
                value=total_vehicles
            )

    st.divider()

    # Traffic details
    st.subheader("Traffic Monitoring")

    for intersection, roads in traffic_data.items():

        st.write(f"**{intersection}**")

        df = pd.DataFrame(
            list(roads.items()),
            columns=["Road", "Vehicles"]
        )

        st.dataframe(df, use_container_width=True, hide_index=True)

    st.divider()

    # Congestion analysis
    st.subheader("Congestion Analysis")

    for intersection, roads in analysis_results.items():

        st.write(f"**{intersection}**")

        analysis_rows = []

        for road, details in roads.items():
            analysis_rows.append({
                "Road": road,
                "Vehicles": details["vehicles"],
                "Congestion": details["congestion"],
                "Priority": details["priority"]
            })

        df = pd.DataFrame(analysis_rows)

        st.dataframe(df, use_container_width=True, hide_index=True)

    st.divider()

    # Traffic chart
    st.subheader("Traffic Comparison")

    chart_data = pd.DataFrame(traffic_data).T

    st.bar_chart(chart_data)

    st.divider()

    # Signal decisions
    st.subheader("Traffic Signal Status")

    col1, col2 = st.columns(2)

    for index, (intersection, decision) in enumerate(
        signal_decisions.items()
    ):

        with [col1, col2][index]:

            st.write(f"**{intersection}**")

            if decision["road"] is None:
                st.warning("No traffic detected.")
            else:
                st.success(f"Green Light: {decision['road']}")

                st.metric(
                    label="Green Light Duration",
                    value=f"{decision['green_time']} seconds"
                )

                st.write(
                    f"Congestion: {decision['congestion']}"
                )
