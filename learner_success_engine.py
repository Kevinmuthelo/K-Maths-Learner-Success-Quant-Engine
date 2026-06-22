import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# =========================================================
# K-MATHS GEOGRAPHY PERFORMANCE QUANT ENGINE
# Uses real Geography marks, but anonymizes learner identities
# =========================================================

OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def logistic(x):
    """
    Converts a score into a probability between 0 and 1.
    """
    return 1 / (1 + np.exp(-x))


def generate_anonymized_geo_marks():
    """
    Uses real Geography marks but replaces learner names with fake IDs.
    No real learner names are stored in the public project.
    """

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


def predict_final_mark(row):
    """
    Since we only have one Geography assessment, the current percentage is used
    as the base prediction.

    Later, this can be improved by adding:
    - attendance
    - homework completion
    - previous test marks
    - quiz averages
    - topic-level performance
    """

    predicted_mark = row["current_percentage"]

    return np.clip(predicted_mark, 0, 100)


def calculate_risk_level(row):
    """
    Classifies academic risk using predicted mark and pass probability.
    """

    if row["predicted_final_mark"] < 50 or row["pass_probability"] < 0.65:
        return "High"
    elif row["predicted_final_mark"] < 70:
        return "Medium"
    else:
        return "Low"


def recommend_action(row):
    """
    Gives a recommended intervention based on risk and performance.
    """

    if row["risk_level"] == "High":
        return (
            "Urgent intervention: revise weak Geography topics, write a short diagnostic test, "
            "and track progress weekly."
        )

    if row["risk_level"] == "Medium":
        return (
            "Focused support: revise mistakes from the test, practise mapwork and short questions, "
            "and aim for 70%+ in the next assessment."
        )

    if row["distinction_probability"] >= 0.70:
        return (
            "Distinction track: give advanced Geography questions, timed practice, "
            "and exam-level paragraph questions."
        )

    return (
        "Maintain progress: continue regular practice and target small improvements "
        "towards distinction level."
    )


def calculate_priority_score(row):
    """
    Higher score means the learner needs more attention.
    """

    pass_risk = (1 - row["pass_probability"]) * 50
    distinction_gap = max(0, 80 - row["predicted_final_mark"]) * 0.7
    mark_gap = max(0, 70 - row["predicted_final_mark"]) * 0.5

    return pass_risk + distinction_gap + mark_gap


def create_charts(results):
    """
    Creates charts for portfolio presentation.
    """

    # Chart 1: Mark distribution
    plt.figure(figsize=(8, 5))
    plt.hist(results["current_percentage"], bins=8)
    plt.title("K-Maths Geography Mark Distribution")
    plt.xlabel("Percentage")
    plt.ylabel("Number of Learners")
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/geo_mark_distribution.png", dpi=300)
    plt.show()

    # Chart 2: Risk level distribution
    risk_counts = results["risk_level"].value_counts()

    plt.figure(figsize=(8, 5))
    risk_counts.plot(kind="bar")
    plt.title("K-Maths Geography Risk Level Distribution")
    plt.xlabel("Risk Level")
    plt.ylabel("Number of Learners")
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/geo_risk_level_distribution.png", dpi=300)
    plt.show()

    # Chart 3: Top 10 intervention priority learners
    top_10 = results.sort_values(
        by="priority_score",
        ascending=False
    ).head(10)

    plt.figure(figsize=(10, 6))
    plt.bar(top_10["learner_id"], top_10["priority_score"])
    plt.title("Top 10 Geography Learners Needing Intervention")
    plt.xlabel("Learner ID")
    plt.ylabel("Priority Score")
    plt.xticks(rotation=45)
    plt.grid(axis="y")
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/geo_top_10_intervention_priority.png", dpi=300)
    plt.show()


def main():
    print("========== K-MATHS GEOGRAPHY PERFORMANCE QUANT ENGINE ==========")

    data = generate_anonymized_geo_marks()

    data["predicted_final_mark"] = data.apply(predict_final_mark, axis=1)

    data["pass_probability"] = logistic(
        (data["predicted_final_mark"] - 50) / 7
    )

    data["distinction_probability"] = logistic(
        (data["predicted_final_mark"] - 80) / 6
    )

    data["risk_level"] = data.apply(calculate_risk_level, axis=1)

    data["recommended_action"] = data.apply(recommend_action, axis=1)

    data["priority_score"] = data.apply(calculate_priority_score, axis=1)

    data["priority_rank"] = data["priority_score"].rank(
        method="dense",
        ascending=False
    ).astype(int)

    results = data.sort_values(
        by="priority_score",
        ascending=False
    )

    data.to_csv("anonymized_geo_marks.csv", index=False)
    results.to_csv(f"{OUTPUT_DIR}/geo_success_predictions.csv", index=False)

    create_charts(results)

    print("\n========== CLASS SUMMARY ==========")
    print(f"Total learners analysed: {len(results)}")
    print(f"Class average mark: {results['test_mark'].mean():.2f}/30")
    print(f"Class average percentage: {results['current_percentage'].mean():.2f}%")
    print(f"Highest mark: {results['test_mark'].max()}/30")
    print(f"Lowest mark: {results['test_mark'].min()}/30")

    print("\nRisk level counts:")
    print(results["risk_level"].value_counts())

    print("\nAverage pass probability:")
    print(f"{results['pass_probability'].mean():.2%}")

    print("\nAverage distinction probability:")
    print(f"{results['distinction_probability'].mean():.2%}")

    print("\n========== TOP 10 LEARNERS NEEDING INTERVENTION ==========")

    display_columns = [
        "learner_id",
        "subject",
        "test_mark",
        "total_mark",
        "current_percentage",
        "predicted_final_mark",
        "pass_probability",
        "distinction_probability",
        "risk_level",
        "priority_score",
        "recommended_action"
    ]

    top_10 = results[display_columns].head(10).copy()

    top_10["current_percentage"] = top_10["current_percentage"].map(lambda x: f"{x:.2f}%")
    top_10["predicted_final_mark"] = top_10["predicted_final_mark"].map(lambda x: f"{x:.2f}%")
    top_10["pass_probability"] = top_10["pass_probability"].map(lambda x: f"{x:.2%}")
    top_10["distinction_probability"] = top_10["distinction_probability"].map(lambda x: f"{x:.2%}")
    top_10["priority_score"] = top_10["priority_score"].map(lambda x: f"{x:.2f}")

    print(top_10.to_string(index=False))

    print("\nFiles created:")
    print("- anonymized_geo_marks.csv")
    print(f"- {OUTPUT_DIR}/geo_success_predictions.csv")
    print(f"- {OUTPUT_DIR}/geo_mark_distribution.png")
    print(f"- {OUTPUT_DIR}/geo_risk_level_distribution.png")
    print(f"- {OUTPUT_DIR}/geo_top_10_intervention_priority.png")

    print("\nPrivacy note: learner names were removed and replaced with fake IDs.")


if __name__ == "__main__":
    main()