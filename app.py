import streamlit as st
import pandas as pd
import numpy as np
import os
import re

# ---------------- CORE LOGIC ---------------- #

def project_checker(df):

    df = df.copy()

    df.drop(columns=[
        'MCQ Python\n(out of 20)', 'MCQ EDA\n(out of 20)',
        'MCQ MySQL\n(out of 20)', 'MCQ PowerBI\n(out of 20)',
        'MCQ Adv Stats\n(out of 20)'
    ], errors="ignore", inplace=True)

    df.dropna(inplace=True)

    df.sort_values(by="Total Score", ascending=False, inplace=True, ignore_index=True)
    df["Percentile"] = (len(df) - df.index - 1) / len(df) * 100

    new_df = df.copy()

    def threshold(x):
        if x >= 90:
            return "M"
        elif 50 <= x < 90:
            return "RV"
        else:
            return "RL"

    num_col = ['Python Prog', 'EDA', 'MySQL', 'PowerBI', 'Adv Stats']

    for col in num_col:
        new_df[col] = df[col].rank(pct=True) * 100
        new_df[col] = new_df[col].apply(threshold)

    # ---------------- FOLDERS ---------------- #

    base = "Complete Report"

    marks_base = os.path.join(base, "Marks_Report")
    analysis_base = os.path.join(base, "Analysis_Report")

    marks_all = os.path.join(marks_base, "All_Branches_Report")
    analysis_all = os.path.join(analysis_base, "All_Branches_Analysis_Report")

    os.makedirs(marks_all, exist_ok=True)
    os.makedirs(analysis_all, exist_ok=True)

    # -------- ALL BRANCH CSVs -------- #

    buckets = {
        "greater_90": df["Percentile"] > 90,
        "50_90": (df["Percentile"] >= 50) & (df["Percentile"] < 90),
        "20_50": (df["Percentile"] >= 20) & (df["Percentile"] < 50),
        "less_20": df["Percentile"] <= 20
    }

    for name, cond in buckets.items():
        df[cond].to_csv(f"{marks_all}/all_{name}.csv", index=False)
        new_df[cond].to_csv(f"{analysis_all}/analysis_all_{name}.csv", index=False)

    # -------- BRANCH MAPPING -------- #

    branch_map = {
        'Kothrud, Pune': 'pune',
        'JNTU, Hyderabad': 'jntu',
        'HSR Layout, Bengaluru': 'banglore',
        'Dilsukhnagar, Hyderabad': 'dilshuk'
    }

    for branch, short in branch_map.items():

        marks_branch = os.path.join(marks_base, f"{short}_Branch_Marks_Report")
        analysis_branch = os.path.join(analysis_base, f"{short}_Branch_Analysis_Report")

        os.makedirs(marks_branch, exist_ok=True)
        os.makedirs(analysis_branch, exist_ok=True)

        bdf = df[df["Branch"] == branch]
        adf = new_df[new_df["Branch"] == branch]

        safe = re.sub(r"[^\w]", "_", branch)

        for name in buckets.keys():

            cond = buckets[name]

            bdf[cond].to_csv(
                f"{marks_branch}/{safe}_{name}.csv", index=False)

            adf[cond].to_csv(
                f"{analysis_branch}/analysis_{safe}_{name}.csv", index=False)

    return True


# ---------------- STREAMLIT UI ---------------- #

import streamlit as st

# Page config
st.set_page_config(page_title="Score Analysis", layout="centered")

# ---------- TITLE ----------
st.markdown("<h1 style='text-align: center;'>Score Analysis</h1>", unsafe_allow_html=True)

st.write("")  # spacing
st.write("")

# ---------- CENTERED UPLOAD ----------
left, center, right = st.columns([1, 2, 1])

with center:
    uploaded_file = st.file_uploader(
        "Upload CSV file",
        type=["csv"]
    )

st.write("")
st.write("")

# ---------- BUTTON ----------
left, center, right = st.columns([1, 1, 1])

with center:
    create = st.button("Create analysis")

# ---------- CONFIRM ----------
if uploaded_file is not None:
    st.success("File uploaded successfully")

if create:
    if uploaded_file is None:
        st.warning("Please upload a CSV file first")
    else:
        st.info("Analysis will be generated here")





# ---------------- RUN ---------------- #

if run:
    if uploaded_file is None:
        st.error("Please upload a CSV file")
    else:
        df = pd.read_csv(uploaded_file)
        project_checker(df)
        st.success("✅ Analysis completed successfully!")
        st.info("📁 CSV files saved locally in Complete Report folder")
