
import streamlit as st
import pandas as pd
import random
import sys
import os


# ==================================================
# PROJECT PATH
# ==================================================

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ==================================================
# IMPORT AGENTS AND ENVIRONMENT
# ==================================================

from simulation.traffic_environment import TrafficEnvironment
from agents.monitoring_agent import TrafficMonitoringAgent
from agents.analysis_agent import TrafficAnalysisAgent
from agents.signal_control_agent import TrafficSignalControlAgent


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Intelligent Traffic Management",
    page_icon="🚦",
    layout="wide"
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

.main-header {
    background-color: #1e293b;
    padding: 18px;
    text-align: center;
    color: white;
    font-size: 25px;
    font-weight: bold;
    border-radius: 5px;
    margin-bottom: 20px;
}

.section-header {
    font-size: 19px;
    font-weight: bold;
    margin-top: 10px;
    margin-bottom: 12px;
}

.intersection-card {
    background-color: #f8fafc;
    border: 2px solid #cbd5e1;
    border-radius: 8px;
    padding: 18px;
    min-height: 150px;
}

.intersection-title {
    font-size: 17px;
    font-weight: bold;
    color: #1e293b;
}

.queue-number {
    font-size: 27px;
    font-weight: bold;
    color: #2563eb;
}

.status-text {
    font-size: 14px;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# HEADER
# ==================================================

st.markdown("""
<div class="main-header">
    Intelligent Traffic Management & Coordination System
    <br>
    <span style="font-size:16px;">Multi-Agent Simulation Dashboard</span>
</div>
""", unsafe_allow_html=True)


# ==================================================
# SIMULATION INITIALIZATION
# ==================================================

def initialize_simulation(seed):

    random.seed(seed)

    environment = TrafficEnvironment()

    monitoring_agent = TrafficMonitoringAgent(environment)
    analysis_agent = TrafficAnalysisAgent()
    signal_agent = TrafficSignalControlAgent(environment)

    return {
        "environment": environment,
        "monitoring_agent": monitoring_agent,
        "analysis_agent": analysis_agent,
        "signal_agent": signal_agent,

        "current_step": 0,

        "queue_history": [],
        "signal_history": [],
        "activity_history": [],

        "final_traffic": {},
        "final_analysis": {},
        "final_decisions": {}
    }


# ==================================================
# RUN ONE SIMULATION STEP
# ==================================================

def run_next_step():

    sim = st.session_state.simulation

    environment = sim["environment"]

    monitoring_agent = sim["monitoring_agent"]
    analysis_agent = sim["analysis_agent"]
    signal_agent = sim["signal_agent"]

    # ----------------------------------------------
    # 1. Generate Traffic
    # ----------------------------------------------

    environment.generate_traffic()

    # ----------------------------------------------
    # 2. Monitoring Agent
    # ----------------------------------------------

    traffic_data = monitoring_agent.monitor_traffic()

    # ----------------------------------------------
    # 3. Analysis Agent
    # ----------------------------------------------

    analysis_results = analysis_agent.analyze_traffic(
        traffic_data
    )

    # ----------------------------------------------
    # 4. Signal Control Agent
    # ----------------------------------------------

    signal_decisions = signal_agent.control_signals(
        analysis_results
    )

    # ----------------------------------------------
    # 5. Execute Traffic Signals
    # ----------------------------------------------

    signal_agent.execute_signals(signal_decisions)

    # ----------------------------------------------
    # 6. Get Updated Traffic Data
    # ----------------------------------------------

    updated_traffic = environment.get_traffic_data()

    total_a = sum(
        updated_traffic["Intersection A"].values()
    )

    total_b = sum(
        updated_traffic["Intersection B"].values()
    )

    # ----------------------------------------------
    # 7. Update Step Counter
    # ----------------------------------------------

    sim["current_step"] += 1

    step = sim["current_step"]

    # ----------------------------------------------
    # 8. Store Traffic History
    # ----------------------------------------------

    sim["queue_history"].append({
        "Step": f"S{step}",
        "Intersection A": total_a,
        "Intersection B": total_b
    })

    # ----------------------------------------------
    # 9. Store Signal History
    # ----------------------------------------------

    sim["signal_history"].append({
        "Step": f"S{step}",
        "Intersection A": signal_decisions[
            "Intersection A"
        ].get("green_time", 0),

        "Intersection B": signal_decisions[
            "Intersection B"
        ].get("green_time", 0)
    })

    # ----------------------------------------------
    # 10. Store Agent Activity
    # ----------------------------------------------

    sim["activity_history"].append({
        "Step": step,
        "Monitored Intersections": len(traffic_data),

        "Analyzed Roads": sum(
            len(roads)
            for roads in analysis_results.values()
        ),

        "Controlled Intersections": len(signal_decisions)
    })

    # ----------------------------------------------
    # 11. Save Latest Results
    # ----------------------------------------------

    sim["final_traffic"] = updated_traffic
    sim["final_analysis"] = analysis_results
    sim["final_decisions"] = signal_decisions


# ==================================================
# SESSION STATE
# ==================================================

if "simulation" not in st.session_state:
    st.session_state.simulation = None

if "total_steps" not in st.session_state:
    st.session_state.total_steps = 15


# ==================================================
# SIDEBAR - SIMULATION CONTROLS
# ==================================================

with st.sidebar:

    st.header("Simulation Parameters")

    simulation_steps = st.slider(
        "Total Simulation Steps",
        min_value=5,
        max_value=30,
        value=15
    )

    traffic_seed = st.slider(
        "Traffic Scenario Seed",
        min_value=1,
        max_value=100,
        value=42
    )

    st.divider()

    # ----------------------------------------------
    # START SIMULATION
    # ----------------------------------------------

    if st.button(
        "Start Simulation",
        use_container_width=True,
        type="primary"
    ):

        st.session_state.simulation = initialize_simulation(
            traffic_seed
        )

        st.session_state.total_steps = simulation_steps

        st.rerun()

    sim = st.session_state.simulation

    # ----------------------------------------------
    # SIMULATION PROGRESS
    # ----------------------------------------------

    if sim is not None:

        current_step = sim["current_step"]

        total_steps = st.session_state.total_steps

        st.subheader("Simulation Progress")

        st.write(
            f"Step {current_step} / {total_steps}"
        )

        progress = current_step / total_steps

        st.progress(progress)

        st.divider()

        # ------------------------------------------
        # RUN NEXT STEP
        # ------------------------------------------

        if st.button(
            "Run Next Step",
            use_container_width=True,
            disabled=current_step >= total_steps
        ):

            run_next_step()

            st.rerun()

        if current_step >= total_steps:

            st.success("Simulation Completed!")

    else:

        st.info("Start the simulation to begin.")

    st.divider()

    # ----------------------------------------------
    # RESET SIMULATION
    # ----------------------------------------------

    if st.button(
        "Reset Simulation",
        use_container_width=True
    ):

        st.session_state.simulation = None

        st.rerun()


# ==================================================
# DASHBOARD DISPLAY
# ==================================================

sim = st.session_state.simulation


if sim is None or sim["current_step"] == 0:

    st.info(
        "Click 'Start Simulation' to initialize "
        "the Multi-Agent Traffic Simulation."
    )

else:

    # ==============================================
    # GET CURRENT RESULTS
    # ==============================================

    final_traffic = sim["final_traffic"]
    final_analysis = sim["final_analysis"]
    final_decisions = sim["final_decisions"]

    queue_history = sim["queue_history"]
    signal_history = sim["signal_history"]
    activity_history = sim["activity_history"]

    current_step = sim["current_step"]
    total_steps = st.session_state.total_steps

    total_a = sum(
        final_traffic["Intersection A"].values()
    )

    total_b = sum(
        final_traffic["Intersection B"].values()
    )


    # ==============================================
    # CURRENT SIMULATION STATUS
    # ==============================================

    st.subheader(
        f"Simulation Results - Step {current_step}"
    )

    if current_step < total_steps:

        st.info(
            f"Simulation is running. "
            f"{total_steps - current_step} steps remaining."
        )

    else:

        st.success("All simulation steps completed.")


    # ==============================================
    # 1. INTERSECTION OVERVIEW
    # ==============================================

    st.markdown(
        '<div class="section-header">'
        '1. Final State: Interconnected Intersections'
        '</div>',
        unsafe_allow_html=True
    )

    col_a, col_flow, col_b = st.columns([2, 1, 2])

    decision_a = final_decisions["Intersection A"]
    decision_b = final_decisions["Intersection B"]

    green_a = decision_a.get("green_time", 0)
    green_b = decision_b.get("green_time", 0)

    with col_a:

        st.markdown(
            f"""
            <div class="intersection-card">
                <div class="intersection-title">
                    Intersection A (Upstream)
                </div>
                <br>
                <div class="queue-number">
                    {total_a} Vehicles
                </div>
                <div class="status-text">
                    Traffic Queue
                </div>
                <br>
                <div style="color:#2563eb;font-weight:bold;">
                    Assigned Green: {green_a}s
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_flow:

        st.markdown(
            """
            <div style="
                text-align:center;
                color:#2563eb;
                font-weight:bold;
                padding-top:55px;
                font-size:15px;">
                Traffic Flow
                <div style="font-size:35px;">➜</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_b:

        st.markdown(
            f"""
            <div class="intersection-card">
                <div class="intersection-title">
                    Intersection B (Downstream)
                </div>
                <br>
                <div class="queue-number">
                    {total_b} Vehicles
                </div>
                <div class="status-text">
                    Traffic Queue
                </div>
                <br>
                <div style="color:#16a34a;font-weight:bold;">
                    Assigned Green: {green_b}s
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


    # ==============================================
    # 2. TRAFFIC METRICS
    # ==============================================

    st.markdown("<br>", unsafe_allow_html=True)

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Intersection A Queue",
        total_a
    )

    metric2.metric(
        "Intersection B Queue",
        total_b
    )

    metric3.metric(
        "Total Vehicles",
        total_a + total_b
    )


    # ==============================================
    # 3. TRAFFIC QUEUE OVER TIME
    # ==============================================

    st.divider()

    st.markdown(
        '<div class="section-header">'
        '2. Total Traffic Queue Over Time'
        '</div>',
        unsafe_allow_html=True
    )

    queue_df = pd.DataFrame(queue_history)

    queue_chart = queue_df.set_index("Step")[
        ["Intersection A", "Intersection B"]
    ]

    st.line_chart(
        queue_chart,
        height=280,
        use_container_width=True
    )


    # ==============================================
    # 4. GREEN SIGNAL ADJUSTMENTS
    # ==============================================

    st.divider()

    st.markdown(
        '<div class="section-header">'
        '3. Agent Dynamic Green Signal Adjustments'
        '</div>',
        unsafe_allow_html=True
    )

    signal_df = pd.DataFrame(signal_history)

    signal_chart = signal_df.set_index("Step")[
        ["Intersection A", "Intersection B"]
    ]

    st.bar_chart(
        signal_chart,
        height=280,
        use_container_width=True
    )


    # ==============================================
    # 5. TRAFFIC MONITORING DETAILS
    # ==============================================

    st.divider()

    st.markdown(
        '<div class="section-header">'
        '4. Traffic Monitoring Details'
        '</div>',
        unsafe_allow_html=True
    )

    col_a, col_b = st.columns(2)

    with col_a:

        st.subheader("Intersection A")

        df_a = pd.DataFrame([
            {
                "Road": road,
                "Vehicles": vehicles
            }

            for road, vehicles
            in final_traffic["Intersection A"].items()
        ])

        st.dataframe(
            df_a,
            use_container_width=True,
            hide_index=True
        )

    with col_b:

        st.subheader("Intersection B")

        df_b = pd.DataFrame([
            {
                "Road": road,
                "Vehicles": vehicles
            }

            for road, vehicles
            in final_traffic["Intersection B"].items()
        ])

        st.dataframe(
            df_b,
            use_container_width=True,
            hide_index=True
        )


    # ==============================================
    # 6. CONGESTION ANALYSIS
    # ==============================================

    st.divider()

    st.markdown(
        '<div class="section-header">'
        '5. Traffic Congestion Analysis'
        '</div>',
        unsafe_allow_html=True
    )

    col_a, col_b = st.columns(2)

    with col_a:

        st.subheader("Intersection A")

        analysis_a = []

        for road, details in final_analysis[
            "Intersection A"
        ].items():

            analysis_a.append({
                "Road": road,
                "Vehicles": details["vehicles"],
                "Congestion": details["congestion"],
                "Priority": details["priority"]
            })

        st.dataframe(
            pd.DataFrame(analysis_a),
            use_container_width=True,
            hide_index=True
        )

    with col_b:

        st.subheader("Intersection B")

        analysis_b = []

        for road, details in final_analysis[
            "Intersection B"
        ].items():

            analysis_b.append({
                "Road": road,
                "Vehicles": details["vehicles"],
                "Congestion": details["congestion"],
                "Priority": details["priority"]
            })

        st.dataframe(
            pd.DataFrame(analysis_b),
            use_container_width=True,
            hide_index=True
        )


    # ==============================================
    # 7. AGENT ACTIVITY SUMMARY
    # ==============================================

    st.divider()

    st.markdown(
        '<div class="section-header">'
        '6. Multi-Agent Activity Summary'
        '</div>',
        unsafe_allow_html=True
    )

    monitoring_col, analysis_col, signal_col = st.columns(3)

    with monitoring_col:

        st.subheader("Monitoring Agent")

        st.success("Completed")

        st.metric(
            "Intersections Monitored",
            2
        )

        st.metric(
            "Total Roads",
            8
        )

    with analysis_col:

        st.subheader("Analysis Agent")

        st.success("Completed")

        analyzed_roads = sum(
            len(roads)
            for roads in final_analysis.values()
        )

        high_congestion = sum(
            1
            for roads in final_analysis.values()
            for details in roads.values()
            if details["congestion"] == "High"
        )

        st.metric(
            "Roads Analyzed",
            analyzed_roads
        )

        st.metric(
            "High Congestion Roads",
            high_congestion
        )

    with signal_col:

        st.subheader("Signal Control Agent")

        st.success("Completed")

        st.metric(
            "Controlled Intersections",
            len(final_decisions)
        )

        st.metric(
            "Total Green Time",
            f"{green_a + green_b} Seconds"
        )


    # ==============================================
    # 8. SIMULATION SUMMARY
    # ==============================================

    st.divider()

    st.markdown(
        '<div class="section-header">'
        '7. Simulation Summary'
        '</div>',
        unsafe_allow_html=True
    )

    summary_col1, summary_col2, summary_col3 = st.columns(3)

    summary_col1.metric(
        "Current Step",
        f"{current_step}/{total_steps}"
    )

    summary_col2.metric(
        "Total Vehicles",
        total_a + total_b
    )

    summary_col3.metric(
        "Remaining Steps",
        total_steps - current_step
    )
