import os
import numpy as np
import pandas as pd
import streamlit as st


# =========================================================
# K-MATHS GEOGRAPHY PERFORMANCE DASHBOARD
# Anonymized learner analytics + what-if simulator
# =========================================================

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def logistic(x):
    return 1 / (1 + np.exp(-x))


def generate_anonymized_geo_marks():
    raw_marks = [
        27, 19, 21, 22, 27,
        29, 22, 27, 26, 24,
        28, 26, 22, 23, 27,
        20, 24, 21, 26
    ]

    total_mark = 30

    learner_ids = [
        f"KM-GEO-{i:03d}"
        for i in range(1, len(raw_marks) + 1)
    ]

    data = pd.DataFrame({
        "learner_id": learner_ids,
        "subject": "Geography",
        "test_mark": raw_marks,
        "total_mark": total_mark
    })

    data["current_percentage"] = (
        data["test_mark"] / data["total_mark"]
    ) * 100

    return data


def calculate_risk_level(predicted_mark, pass_probability):
    if predicted_mark < 50 or pass_probability < 0.65:
        return "High"
    elif predicted_mark < 70:
        return "Medium"
    else:
        return "Low"


def recommend_action(risk_level, distinction_probability):
    if risk_level == "High":
        return (
            "Urgent intervention: revise weak Geography topics, write a diagnostic test, "
            "and track progress weekly."
        )

    if risk_level == "Medium":
        return (
            "Focused support: revise test mistakes, practise mapwork and short questions, "
            "and aim for 70%+ in the next assessment."
        )

    if distinction_probability >= 0.70:
        return (
            "Distinction track: give advanced Geography questions, timed practice, "
            "and exam-level paragraph questions."
        )

    return (
        "Maintain progress: continue regular practice and target small improvements "
        "towards distinction level."
    )


def calculate_priority_score(predicted_mark, pass_probability):
    pass_risk = (1 - pass_probability) * 50
    distinction_gap = max(0, 80 - predicted_mark) * 0.7
    mark_gap = max(0, 70 - predicted_mark) * 0.5

    return pass_risk + distinction_gap + mark_gap


def prepare_results():
    data = generate_anonymized_geo_marks()

    data["predicted_final_mark"] = data["current_percentage"]

    data["pass_probability"] = logistic(
        (data["predicted_final_mark"] - 50) / 7
    )

    data["distinction_probability"] = logistic(
        (data["predicted_final_mark"] - 80) / 6
    )

    data["risk_level"] = data.apply(
        lambda row: calculate_risk_level(
            row["predicted_final_mark"],
            row["pass_probability"]
        ),
        axis=1
    )

    data["recommended_action"] = data.apply(
        lambda row: recommend_action(
            row["risk_level"],
            row["distinction_probability"]
        ),
        axis=1
    )

    data["priority_score"] = data.apply(
        lambda row: calculate_priority_score(
            row["predicted_final_mark"],
            row["pass_probability"]
        ),
        axis=1
    )

    data["priority_rank"] = data["priority_score"].rank(
        method="dense",
        ascending=False
    ).astype(int)

    return data.sort_values(by="priority_score", ascending=False)


def simulate_improvement(current_mark, revision_boost, correction_boost, consistency_boost):
    simulated_mark = current_mark + revision_boost + correction_boost + consistency_boost
    return min(simulated_mark, 100)


# =========================================================
# STREAMLIT APP
# =========================================================

st.set_page_config(
    page_title="K-Maths Learner Success Quant Engine",
    page_icon="📊",
    layout="wide"
)

results = prepare_results()

st.title("📊 K-Maths Learner Success Quant Engine")
st.write(
    "An anonymized Geography analytics dashboard for predicting learner risk, "
    "distinction potential, and intervention priority."
)

st.warning(
    "Privacy note: learner names are not used. All learners are represented using fake IDs."
)

tab1, tab2, tab3, tab4 = st.tabs([
    "Class Overview",
    "Learner Search",
    "What-If Simulator",
    "Data Table"
])


# =========================================================
# TAB 1: CLASS OVERVIEW
# =========================================================

with tab1:
    st.header("Class Overview")

    total_learners = len(results)
    class_average = results["current_percentage"].mean()
    highest_mark = results["current_percentage"].max()
    lowest_mark = results["current_percentage"].min()
    distinction_count = (results["current_percentage"] >= 80).sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Learners", total_learners)
    col2.metric("Class Average", f"{class_average:.2f}%")
    col3.metric("Highest Mark", f"{highest_mark:.2f}%")
    col4.metric("Distinctions", distinction_count)

    st.subheader("Risk Level Distribution")
    risk_counts = results["risk_level"].value_counts()
    st.bar_chart(risk_counts)

    st.subheader("Mark Distribution")
    mark_distribution = results[["learner_id", "current_percentage"]].set_index("learner_id")
    st.bar_chart(mark_distribution)

    st.subheader("Key Insight")

    below_average = (results["current_percentage"] < class_average).sum()
    close_to_distinction = (
        (results["current_percentage"] >= 70)
        & (results["current_percentage"] < 80)
    ).sum()

    st.write(
        f"The Geography class average is **{class_average:.2f}%**. "
        f"There are **{distinction_count} learners** already at distinction level, "
        f"**{close_to_distinction} learners** close to distinction, and "
        f"**{below_average} learners** below the class average."
    )


# =========================================================
# TAB 2: LEARNER SEARCH
# =========================================================

with tab2:
    st.header("Learner Search")

    selected_learner = st.selectbox(
        "Select learner ID",
        results["learner_id"].sort_values()
    )

    learner = results[results["learner_id"] == selected_learner].iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric("Current Mark", f"{learner['current_percentage']:.2f}%")
    col2.metric("Pass Probability", f"{learner['pass_probability']:.2%}")
    col3.metric("Distinction Probability", f"{learner['distinction_probability']:.2%}")

    st.subheader("Risk Profile")

    st.write(f"**Risk Level:** {learner['risk_level']}")
    st.write(f"**Priority Score:** {learner['priority_score']:.2f}")
    st.write(f"**Recommended Action:** {learner['recommended_action']}")

    st.subheader("Learner Record")

    st.dataframe(
        learner.to_frame(name="Value"),
        use_container_width=True
    )


# =========================================================
# TAB 3: WHAT-IF SIMULATOR
# =========================================================

with tab3:
    st.header("What-If Improvement Simulator")

    st.write(
        "This simulator estimates how a learner's predicted outcome could change "
        "if they improve through revision, mistake correction, and consistency."
    )

    selected_sim_learner = st.selectbox(
        "Choose learner for simulation",
        results["learner_id"].sort_values(),
        key="simulation_learner"
    )

    sim_learner = results[results["learner_id"] == selected_sim_learner].iloc[0]

    st.write(f"Current mark for **{selected_sim_learner}**: **{sim_learner['current_percentage']:.2f}%**")

    revision_boost = st.slider(
        "Revision improvement boost (%)",
        min_value=0,
        max_value=20,
        value=5
    )

    correction_boost = st.slider(
        "Mistake correction boost (%)",
        min_value=0,
        max_value=10,
        value=3
    )

    consistency_boost = st.slider(
        "Consistency / attendance boost (%)",
        min_value=0,
        max_value=10,
        value=2
    )

    simulated_mark = simulate_improvement(
        sim_learner["current_percentage"],
        revision_boost,
        correction_boost,
        consistency_boost
    )

    simulated_pass_probability = logistic((simulated_mark - 50) / 7)
    simulated_distinction_probability = logistic((simulated_mark - 80) / 6)
    simulated_risk_level = calculate_risk_level(
        simulated_mark,
        simulated_pass_probability
    )

    original_priority = sim_learner["priority_score"]
    simulated_priority = calculate_priority_score(
        simulated_mark,
        simulated_pass_probability
    )

    st.subheader("Simulation Result")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "New Predicted Mark",
        f"{simulated_mark:.2f}%",
        f"{simulated_mark - sim_learner['current_percentage']:.2f}%"
    )

    col2.metric(
        "New Pass Probability",
        f"{simulated_pass_probability:.2%}",
        f"{simulated_pass_probability - sim_learner['pass_probability']:.2%}"
    )

    col3.metric(
        "New Distinction Probability",
        f"{simulated_distinction_probability:.2%}",
        f"{simulated_distinction_probability - sim_learner['distinction_probability']:.2%}"
    )

    col4.metric(
        "New Priority Score",
        f"{simulated_priority:.2f}",
        f"{simulated_priority - original_priority:.2f}"
    )

    st.write(f"**New Risk Level:** {simulated_risk_level}")

    if simulated_mark >= 80:
        st.success("This learner moves into distinction-level performance.")
    elif simulated_mark >= 70:
        st.info("This learner moves into a strong performance range.")
    elif simulated_mark >= 50:
        st.warning("This learner is passing, but still needs support.")
    else:
        st.error("This learner remains high risk and needs urgent support.")


# =========================================================
# TAB 4: DATA TABLE
# =========================================================

with tab4:
    st.header("Anonymized Results Table")

    display_results = results.copy()

    percentage_columns = [
        "current_percentage",
        "predicted_final_mark",
        "pass_probability",
        "distinction_probability"
    ]

    st.dataframe(
        display_results,
        use_container_width=True
    )

    csv = display_results.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Results CSV",
        data=csv,
        file_name="kmaths_geo_dashboard_results.csv",
        mime="text/csv"
    )