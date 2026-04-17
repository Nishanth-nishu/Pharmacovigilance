# Project 4: Pharmacovigilance & Adverse Drug Event (ADE) Analytics

## Overview
This project focuses on post-market drug surveillance (Pharmacovigilance), sitting at the intersection of healthcare data analytics and drug discovery. The goal is to ingest real-world patient reports from the FDA's FAERS (Adverse Event Reporting System) database to detect hidden signals of adverse drug events (ADEs).

## Business Value & Outcomes
*   **Risk Mitigation:** Pharmaceutical companies can identify post-market drug-adverse event signals months earlier than traditional spontaneous reporting.
*   **Financial Impact:** Early signal detection mitigates multi-million dollar liabilities and regulatory black-box warnings.
*   **Outcome:** An automated pipeline for calculating the Reporting Odds Ratio (ROR) and predicting severe hospitalization outcomes using machine learning.

## Key Performance Indicators (KPIs)
*   **Reporting Odds Ratio (ROR):** A statistical disproportionality measure to signify risk exposure.
*   **Model Precision / Recall:** Validation metrics for the XGBoost severity predictor.

## Methodology & Tools Used
*   **Data Pipeline:** Python (Requests, Pandas), DuckDB for robust high-performance SQL analytics.
*   **Analytics:** SQL Window Functions, Joins, CTEs for fast ROR calculation on millions of records.
*   **Machine Learning:** Scikit-Learn and XGBoost for predictive modeling of severe outcomes.
*   **Experiments Conducted:**
    1.  *Traditional Disproportionality vs Apriori Mining:* Evaluating single-drug risk vs multi-drug interactions.
    2.  *Predictive Feature Engineering:* Integrating indication and patient demographics into XGBoost to heavily improve AUC-ROC.

## Data Source
[OpenFDA (FDA FAERS API)](https://open.fda.gov/) — containing real patient demographics, drugs taken, and adverse reactions.
