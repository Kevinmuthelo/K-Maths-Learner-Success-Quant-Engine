# K-Maths Learner Success Quant Engine

This project is an education analytics and quantitative risk modelling tool built for K-Maths.

It uses anonymized Geography assessment data to estimate learner performance, pass probability, distinction probability, academic risk level, and intervention priority.

No learner names, phone numbers, parent details, or personal information are used in this project. Learners are represented using fake IDs such as `KM-GEO-001`.

## Project Purpose

The goal of this project is to help K-Maths identify which learners need academic support before it is too late.

Instead of only looking at marks after a test, this system turns learner performance into useful decision-making insights.

It answers questions such as:

* Which learners are already on distinction level?
* Which learners are close to distinction?
* Which learners need intervention?
* Which learners are below the class average?
* How could a learner's predicted performance improve with extra revision and consistency?

## Features

* Anonymized learner IDs
* Geography assessment analysis
* Class average calculation
* Highest and lowest mark calculation
* Pass probability estimation
* Distinction probability estimation
* Academic risk classification
* Intervention priority scoring
* Recommended support actions
* CSV report generation
* Visual charts
* Interactive Streamlit dashboard
* What-if improvement simulator

## Tools Used

* Python
* pandas
* NumPy
* matplotlib
* Streamlit

## Quantitative Methods Used

The project uses a logistic probability model to estimate pass and distinction probabilities.

The logistic function is:

```text
P = 1 / (1 + e^(-x))
```

Pass probability is based on how far the learner's predicted mark is above or below 50%.

Distinction probability is based on how far the learner's predicted mark is above or below 80%.

The project also creates a priority score using:

* pass risk
* distinction gap
* mark gap
* predicted performance

A higher priority score means the learner needs more urgent support.

## Dashboard Sections

The Streamlit dashboard includes:

### Class Overview

Shows class average, highest mark, lowest mark, number of learners, distinction count, risk distribution, and mark distribution.

### Learner Search

Allows the user to select an anonymized learner ID and view their performance profile, risk level, pass probability, distinction probability, and recommended action.

### What-If Simulator

Allows the user to simulate improvement by adjusting:

* revision boost
* mistake correction boost
* consistency boost

The dashboard then estimates the new predicted mark, pass probability, distinction probability, and risk level.

### Data Table

Displays the full anonymized dataset and allows results to be downloaded as a CSV file.

## How to Run

Install the required packages:

```bash
python -m pip install pandas numpy matplotlib streamlit
```

Run the analytics engine:

```bash
python learner_success_engine.py
```

Run the dashboard:

```bash
python -m streamlit run streamlit_app.py
```

## Project Files

```text
K-Maths-Learner-Success-Quant-Engine/
│
├── learner_success_engine.py
├── streamlit_app.py
├── anonymized_geo_marks.csv
├── requirements.txt
├── README.md
├── .gitignore
└── outputs/
```

## Privacy Note

This project does not expose real learner names or personal information.

The original learner names were removed and replaced with anonymized fake IDs before analysis.

## Future Improvements

Possible future improvements include:

* Add attendance data
* Add homework completion data
* Add quiz history
* Add multiple subjects
* Add term-by-term learner tracking
* Add real improvement forecasting
* Add topic-level weakness detection
* Add parent-friendly progress reports
* Deploy the dashboard online
* Connect the model to the K-Maths website admin dashboard

## Disclaimer

This project is for educational analytics and portfolio purposes. It is not a final decision-making system. Human judgement should still be used when supporting learners.
