import os
import sys
import random
import copy

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Make the project root available for imports.
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from simulation.traffic_environment import TrafficEnvironment
from agents.monitoring_agent import TrafficMonitoringAgent
from agents.analysis_agent import TrafficAnalysisAgent
from agents.signal_control_agent import TrafficSignalControlAgent


st.set_page_config(
    page_title="Traffic History Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("Intelligent Traffic Management – History Dashboard")
st.caption(
    "Run the simulation one step at a time. Each step is added to the same "
    "four charts, so previous results remain visible."
)


def copy_traffic_data(traffic_data):
    """Return an independent copy of the intersection/road vehicle counts."""
    return {
        intersection: dict(roads)
        for intersection, roads in traffic_data.items()
    }


def initialize_simulation(seed):
    random.seed(seed)

    environment = TrafficEnvironment()
    monitoring_agent = TrafficMonitoringAgent(environment)
    analysis_agent = TrafficAnalysisAgent()
    signal_agent = TrafficSignalControlAgent(environment)

    st.session_state.simulation = {
        "environment": environment,
        "monitoring_agent": monitoring_agent,
        "analysis_agent": analysis_agent,
        "signal_agent": signal_agent,
        "current_step": 0,
        "monitoring_history": [],
        "analysis_history": [],
        "signal_history": [],
        "updated_history": []
    }


def run_next_step():
    simulation = st.session_state.simulation

    environment = simulation["environment"]
    monitoring_agent = simulation["monitoring_agent"]
    analysis_agent = simulation["analysis_agent"]
    signal_agent = simulation["signal_agent"]

    step_number = simulation["current_step"] + 1

    # 1. Generate new traffic for this simulation step.
    environment.generate_traffic()

    # 2. Monitoring Agent: take a snapshot before signal execution.
    monitoring_data = monitoring_agent.monitor_traffic()
    monitoring_data = copy_traffic_data(monitoring_data)

    # 3. Analysis Agent: calculate congestion and priority.
    analysis_data = analysis_agent.analyze_traffic(monitoring_data)

    # 4. Signal Control Agent: decide and execute traffic signals.
    signal_decisions = signal_agent.control_signals(analysis_data)

    # Preserve the signal decisions before the environment is updated.
    signal_snapshot = copy.deepcopy(signal_decisions)
    signal_agent.execute_signals(signal_decisions)

    # 5. Take a snapshot after vehicles have passed/transferred.
    updated_data = copy_traffic_data(environment.get_traffic_data())

    simulation["monitoring_history"].append({
        "step": step_number,
        "data": monitoring_data
    })
    simulation["analysis_history"].append({
        "step": step_number,
        "data": copy.deepcopy(analysis_data)
    })
    simulation["signal_history"].append({
        "step": step_number,
        "data": signal_snapshot
    })
    simulation["updated_history"].append({
        "step": step_number,
        "data": updated_data
    })

    simulation["current_step"] = step_number


def build_traffic_dataframe(history_key):
    rows = []
    for entry in st.session_state.simulation[history_key]:
        row = {"Step": entry["step"]}
        for intersection, roads in entry["data"].items():
            for road, vehicles in roads.items():
                row[f"{intersection} - {road}"] = vehicles
        rows.append(row)
    return pd.DataFrame(rows)


def plot_traffic_history(history_key, title, y_label):
    df = build_traffic_dataframe(history_key)

    if df.empty:
        st.info("Run the first simulation step to display this chart.")
        return

    fig, ax = plt.subplots(figsize=(12, 4.5))
    x_values = df["Step"]

    for column in df.columns:
        if column != "Step":
            ax.plot(
                x_values,
                df[column],
                marker="o",
                linewidth=1.8,
                label=column
            )

    ax.set_title(title)
    ax.set_xlabel("Simulation Step")
    ax.set_ylabel(y_label)
    ax.set_xticks(x_values)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend(
        loc="upper left",
        bbox_to_anchor=(1.01, 1),
        fontsize=8
    )
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def plot_analysis_history():
    history = st.session_state.simulation["analysis_history"]

    if not history:
        st.info("Run the first simulation step to display this chart.")
        return

    congestion_value = {"Low": 1, "Medium": 2, "High": 3}
    fig, priority_ax = plt.subplots(figsize=(12, 5))
    congestion_ax = priority_ax.twinx()

    colors = plt.cm.tab10.colors
    series_index = 0

    for intersection in ["Intersection A", "Intersection B"]:
        for road in ["North", "South", "East", "West"]:
            steps = []
            priorities = []
            congestion_values = []

            for entry in history:
                details = entry["data"][intersection][road]
                steps.append(entry["step"])
                priorities.append(details["priority"])
                congestion_values.append(
                    congestion_value[details["congestion"]]
                )

            color = colors[series_index % len(colors)]
            label = f"{intersection} - {road}"

            priority_ax.plot(
                steps,
                priorities,
                color=color,
                marker="o",
                linewidth=1.8,
                label=f"{label} Priority"
            )
            congestion_ax.plot(
                steps,
                congestion_values,
                color=color,
                marker="x",
                linestyle=":",
                alpha=0.7,
                label=f"{label} Congestion"
            )
            series_index += 1

    priority_ax.set_title(
        "Traffic Analysis Report – Priority and Congestion History"
    )
    priority_ax.set_xlabel("Simulation Step")
    priority_ax.set_ylabel("Priority (number of vehicles)")
    priority_ax.set_xticks([entry["step"] for entry in history])
    priority_ax.grid(True, linestyle="--", alpha=0.3)

    congestion_ax.set_ylabel("Congestion Level")
    congestion_ax.set_yticks([1, 2, 3])
    congestion_ax.set_yticklabels(["Low", "Medium", "High"])
    congestion_ax.set_ylim(0.7, 3.3)

    handles1, labels1 = priority_ax.get_legend_handles_labels()
    handles2, labels2 = congestion_ax.get_legend_handles_labels()
    priority_ax.legend(
        handles1 + handles2,
        labels1 + labels2,
        loc="upper left",
        bbox_to_anchor=(1.12, 1),
        fontsize=7
    )

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def plot_signal_history():
    history = st.session_state.simulation["signal_history"]

    if not history:
        st.info("Run the first simulation step to display this chart.")
        return

    steps = [entry["step"] for entry in history]
    a_times = []
    b_times = []
    a_roads = []
    b_roads = []

    for entry in history:
        decisions = entry["data"]
        a_decision = decisions["Intersection A"]
        b_decision = decisions["Intersection B"]

        a_times.append(a_decision["green_time"])
        b_times.append(b_decision["green_time"])
        a_roads.append(a_decision["road"] or "No traffic")
        b_roads.append(b_decision["road"] or "No traffic")

    fig, ax = plt.subplots(figsize=(12, 4.5))
    width = 0.36
    x = list(range(len(steps)))

    bars_a = ax.bar(
        [value - width / 2 for value in x],
        a_times,
        width,
        label="Intersection A"
    )
    bars_b = ax.bar(
        [value + width / 2 for value in x],
        b_times,
        width,
        label="Intersection B"
    )

    for index, bar in enumerate(bars_a):
        ax.annotate(
            f"{a_roads[index]}\n{a_times[index]}s",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=7
        )

    for index, bar in enumerate(bars_b):
        ax.annotate(
            f"{b_roads[index]}\n{b_times[index]}s",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=7
        )

    ax.set_title("Traffic Signal Control – Green Time and Selected Road")
    ax.set_xlabel("Simulation Step")
    ax.set_ylabel("Green Light Duration (seconds)")
    ax.set_xticks(x)
    ax.set_xticklabels([f"Step {step}" for step in steps])
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.3)

    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


# Sidebar: simulation controls.
with st.sidebar:
    st.header("Simulation Controls")
    seed = st.number_input(
        "Traffic Scenario Seed",
        min_value=0,
        max_value=999999,
        value=42,
        step=1
    )

    if st.button("Start / Restart Simulation", use_container_width=True):
        initialize_simulation(int(seed))
        st.rerun()

    simulation_exists = "simulation" in st.session_state
    step_available = (
        simulation_exists
        and st.session_state.simulation["current_step"] >= 0
    )

    if st.button(
        "Run Next Step",
        use_container_width=True,
        disabled=not step_available
    ):
        run_next_step()
        st.rerun()

    if st.button("Reset Dashboard", use_container_width=True):
        if "simulation" in st.session_state:
            del st.session_state["simulation"]
        st.rerun()

    if simulation_exists:
        current_step = st.session_state.simulation["current_step"]
        st.metric("Completed Steps", current_step)
        st.caption(
            "Each click on **Run Next Step** executes exactly one step."
        )
    else:
        st.caption("Start the simulation before running a step.")


if "simulation" not in st.session_state:
    st.info("Select **Start / Restart Simulation** in the sidebar to begin.")
else:
    st.subheader(
        f"Simulation History – {st.session_state.simulation['current_step']} "
        "step(s) completed"
    )

    st.markdown("### 1. Monitoring Agent Report")
    plot_traffic_history(
        "monitoring_history",
        "Monitoring Agent – Vehicle Count History",
        "Number of Vehicles"
    )

    st.markdown("### 2. Traffic Analysis Report")
    plot_analysis_history()

    st.markdown("### 3. Traffic Signal Control")
    plot_signal_history()

    st.markdown("### 4. Updated Traffic Conditions")
    plot_traffic_history(
        "updated_history",
        "Updated Traffic Conditions – Remaining Vehicle Count History",
        "Number of Vehicles"
    )
