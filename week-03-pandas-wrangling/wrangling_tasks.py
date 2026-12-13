"""
wrangling_tasks.py — Production Data Wrangling with Pandas at Scale
Data Science Club (DSC KLE) — Sprint Challenge Week 3

Instructions for Recruits:
1. Update STUDENT_USN with your KLE USN.
2. Complete the functions marked with # TODO:
   - optimize_memory(df)
   - clean_and_impute(df)
   - build_device_pivot(df)
3. Verify your solution locally:
   python verify_submission.py
   or
   pytest test_wrangling.py -v
"""

from typing import Tuple
import pandas as pd
import numpy as np

# ==============================================================================
# RECRUIT IDENTIFIER
# ==============================================================================
STUDENT_USN = "01FE26BCS029"  # e.g., "01FE25BCS122"



def optimize_memory(df: pd.DataFrame) -> Tuple[pd.DataFrame, float]:
    optimized_df = df.copy()

    initial_memory = optimized_df.memory_usage(deep=True).sum()

    optimized_df["temperature"] = optimized_df["temperature"].astype("float32")
    optimized_df["voltage"] = optimized_df["voltage"].astype("float32")
    optimized_df["error_code"] = optimized_df["error_code"].astype("int16")

    optimized_df["status"] = optimized_df["status"].astype("category")
    optimized_df["operating_mode"] = optimized_df["operating_mode"].astype("category")

    optimized_memory = optimized_df.memory_usage(deep=True).sum()

    percentage_reduction = (
        (initial_memory - optimized_memory) / initial_memory
    ) * 100

    return optimized_df, percentage_reduction



def clean_and_impute(df: pd.DataFrame) -> pd.DataFrame:
    cleaned_df = df.copy()

    # Convert timestamp to datetime
    cleaned_df["timestamp"] = pd.to_datetime(
        cleaned_df["timestamp"], format="mixed"
    )

    # Convert status to uppercase
    cleaned_df["status"] = cleaned_df["status"].astype(str).str.upper()

    # Remove duplicate rows
    cleaned_df = cleaned_df.drop_duplicates().copy()

    # Fill temperature within each device group
    cleaned_df["temperature"] = (
        cleaned_df.groupby("device_id")["temperature"].ffill()
    )

    # Fill remaining missing temperatures with overall median
    overall_median = cleaned_df["temperature"].median()
    cleaned_df["temperature"] = cleaned_df["temperature"].fillna(
        overall_median
    )

    # Fill missing voltage using each device's median
    device_voltage_median = cleaned_df.groupby("device_id")["voltage"].transform(
        "median"
    )
    cleaned_df["voltage"] = cleaned_df["voltage"].fillna(
        device_voltage_median
    )

    return cleaned_df



def build_device_pivot(df: pd.DataFrame) -> pd.DataFrame:
    pivot = pd.pivot_table(
        df,
        index="operating_mode",
        columns="status",
        values="temperature",
        aggfunc="mean",
        fill_value=0.0
    )

    return pivot.round(2)
