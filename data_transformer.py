import logging

import pandas as pd

logger = logging.getLogger(__name__)

# Channel display order in the output table
CHANNEL_ORDER = ["Direct", "Intuit", "Marketplaces", "Platform Partner", "Total"]

# Rename for display (Platform Partner -> Partners)
CHANNEL_RENAME = {"Platform Partner": "Partners"}


def _compute_roll_rate_table(df, cust_filter):
    """Compute In-Week and 4-Week roll rate summary table for a given customer filter.

    Roll Rate = SUM(OS_DPD_1_7_NEW) / SUM(OS_DPD_0_OLD)

    Rules:
    - Filter to cust_filter (e.g. 'New Customer' or 'Existing Customer')
    - Exclude MCA channel
    - In-Week: latest week only
    - 4-Week: pooled ratio across the 4 most recent weeks (weighted, not simple avg)
    - Total row: sum across all non-MCA channels
    """
    # Filter by customer type and exclude MCA
    filtered = df[
        (df["NEW_CUST_FILTER"] == cust_filter) &
        (df["CHANNEL_1"] != "MCA")
    ].copy()

    latest_date = filtered["WEEK_END_DATE"].max()
    last_4_dates = sorted(filtered["WEEK_END_DATE"].unique())[-4:]

    logger.info(
        "%s | Latest week: %s | 4-week window: %s to %s",
        cust_filter, latest_date, last_4_dates[0], last_4_dates[-1]
    )

    # --- In-Week ---
    in_week_data = filtered[filtered["WEEK_END_DATE"] == latest_date]
    in_week_rows = []
    for channel, grp in in_week_data.groupby("CHANNEL_1"):
        rate = grp["OS_DPD_1_7_NEW"].sum() / grp["OS_DPD_0_OLD"].sum()
        in_week_rows.append({"Channel": channel, "In Week": rate})
    in_week = pd.DataFrame(in_week_rows)

    # In-Week Total
    total_in_week = in_week_data["OS_DPD_1_7_NEW"].sum() / in_week_data["OS_DPD_0_OLD"].sum()

    # --- 4-Week ---
    four_week_data = filtered[filtered["WEEK_END_DATE"].isin(last_4_dates)]
    four_week_rows = []
    for channel, grp in four_week_data.groupby("CHANNEL_1"):
        rate = grp["OS_DPD_1_7_NEW"].sum() / grp["OS_DPD_0_OLD"].sum()
        four_week_rows.append({"Channel": channel, "4 Week": rate})
    four_week = pd.DataFrame(four_week_rows)

    # 4-Week Total
    total_4_week = four_week_data["OS_DPD_1_7_NEW"].sum() / four_week_data["OS_DPD_0_OLD"].sum()

    # --- Merge and build output ---
    result = pd.merge(in_week, four_week, on="Channel")

    # Add Total row
    total_row = pd.DataFrame([{
        "Channel": "Total",
        "In Week": total_in_week,
        "4 Week": total_4_week,
    }])
    result = pd.concat([result, total_row], ignore_index=True)

    # Rename Platform Partner -> Partners
    result["Channel"] = result["Channel"].replace(CHANNEL_RENAME)

    # Sort by defined channel order
    display_order = [CHANNEL_RENAME.get(c, c) for c in CHANNEL_ORDER]
    order_map = {ch: i for i, ch in enumerate(display_order)}
    result["_order"] = result["Channel"].map(order_map)
    result = result.sort_values("_order").drop(columns=["_order"]).reset_index(drop=True)

    # Format as percentages
    result["In Week"] = result["In Week"].apply(lambda x: "{:.2%}".format(x))
    result["4 Week"] = result["4 Week"].apply(lambda x: "{:.2%}".format(x))

    return result


def transform(df):
    """Transform raw RollRate query output into two summary tables:
    - New Customer roll rates (In-Week and 4-Week by channel)
    - Existing Customer roll rates (In-Week and 4-Week by channel)

    Returns a combined DataFrame with both tables stacked.
    """
    logger.info("Transforming data: %d rows input", len(df))

    new_rr = _compute_roll_rate_table(df, "New Customer")
    existing_rr = _compute_roll_rate_table(df, "Existing Customer")

    # Add customer type label
    new_rr.insert(0, "Type", "New")
    existing_rr.insert(0, "Type", "Existing")

    # Combine both tables
    result = pd.concat([new_rr, existing_rr], ignore_index=True)

    logger.info("Transformation complete: %d rows output", len(result))
    return result
