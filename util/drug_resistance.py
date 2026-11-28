import pandas as pd
import numpy as np

DST_COLS_32 = [
    "Initial_mWRD_Offered",
    "Valid_result_for_Rif_available_via_DRT",
    "Rif_Resistance_Detected",
    "Rif_resistance_not_detected",
    "Valid_Test_Result_available_for_Isoniazid_via_DRT",
    "Inh_Resistance_Detected",
    "Inh_resistance_not_detected",
    "Valid_Test_Result_available_for_FQ_susceptiblity",
    "FQ_Resistant",
    "FQ_Sensitive",
    "RR-TB_excluding_Pre-XDR_and_XDR-TB",
    "RR-TB_with_Pre-XDR_orXDR-TB",
    "Rif_resistant_with_Inh_resistance_detected",
    "Rif_resistant_with_Inh_resistance_not_detected",
    "Rif_resistant_not_detected_with_Inh_resistance_not_detected",
    "Rif_resistant_not_detected_with_Inh_resistance_detected",
    "Valid_results_for_Inh_available_among_RR",
    "Valid_results_for_Inh_available_among_RS",
    "Valid_results_for_FQ_available_among_RR",
    "FQ_resistance_detected_among_RR_(Pre-XDR-TB)",
    "Pre-XDR-TB_with_valid_DST_results_for_Lzd_or_Bdq_available",
    "Pre-XDR-TB_with_Lzd_and_Bdq_resistance(XDR-TB)",
    "Rif_Resistant_cases_with_FQ_resistance_and_resistance_for_LZD_or_resistance_for_BDQ",
    "Pre-XDR-TB_with_Lzd_resistance_or_Bdq_sensitive(XDR-TB)",
    "Pre-XDR-TB_with_Lzd_resistance_or_Bdq_unknown(XDR-TB)",
    "Pre-XDR-TB_with_Lzd_sensitive_or_Bdq_resistance(XDR-TB)",
    "Pre-XDR-TB_with_Lzd_sensitive_or_Bdq_sensitive",
    "Pre-XDR-TB_with_Lzd_sensitive_or_Bdq_unknown",
    "Pre-XDR-TB_with_Lzd_unknown_or_Bdq_resistance(XDR-TB)",
    "Pre-XDR-TB_with_Lzd_unknown_or_Bdq_sensitive",
    "Pre-XDR-TB_with_Lzd_unknown_or_Bdq_unknown",
    "DR-TB_cases_without_valid_DST/DRT_results_available",
]


def collapse_dst_32(df: pd.DataFrame, drop_raw: bool = True) -> pd.DataFrame:
    out = df.copy()

    for col in DST_COLS_32:
        if col not in out.columns:
            out[col] = 0

    b = (
        out[DST_COLS_32]
        .replace({"Yes": 1, "YES": 1, "No": 0, "NO": 0})
        .apply(pd.to_numeric, errors="coerce")
        .fillna(0)
        .astype(int)
    )

    # 1. Upfront molecular test offered
    out["initial_mwrd_offered"] = (b["Initial_mWRD_Offered"] == 1).astype(int)

    # 2. Rifampicin status
    rif_r = (
        (b["Rif_Resistance_Detected"] == 1)
        | (b["Rif_resistant_with_Inh_resistance_detected"] == 1)
        | (b["Rif_resistant_with_Inh_resistance_not_detected"] == 1)
        | (b["RR-TB_excluding_Pre-XDR_and_XDR-TB"] == 1)
        | (b["RR-TB_with_Pre-XDR_orXDR-TB"] == 1)
        | (b["Valid_results_for_Inh_available_among_RR"] == 1)
        | (b["Valid_results_for_FQ_available_among_RR"] == 1)
        | (b["FQ_resistance_detected_among_RR_(Pre-XDR-TB)"] == 1)
    )
    rif_s = (
        (b["Rif_resistance_not_detected"] == 1)
        | (b["Rif_resistant_not_detected_with_Inh_resistance_detected"] == 1)
        | (b["Rif_resistant_not_detected_with_Inh_resistance_not_detected"] == 1)
        | (b["Valid_results_for_Inh_available_among_RS"] == 1)
    )
    rif_tested = b["Valid_result_for_Rif_available_via_DRT"] == 1
    rif_conflict = rif_r & rif_s
    out["rif_status"] = np.select(
        [rif_conflict, rif_r, rif_s, rif_tested],
        ["Tested_No_RS", "Resistant", "Sensitive", "Tested_No_RS"],
        default="Unknown",
    )

    # 3. Isoniazid status
    inh_r = (
        (b["Inh_Resistance_Detected"] == 1)
        | (b["Rif_resistant_with_Inh_resistance_detected"] == 1)
        | (b["Rif_resistant_not_detected_with_Inh_resistance_detected"] == 1)
    )
    inh_s = (
        (b["Inh_resistance_not_detected"] == 1)
        | (b["Rif_resistant_with_Inh_resistance_not_detected"] == 1)
        | (b["Rif_resistant_not_detected_with_Inh_resistance_not_detected"] == 1)
    )
    inh_tested = (
        (b["Valid_Test_Result_available_for_Isoniazid_via_DRT"] == 1)
        | (b["Valid_results_for_Inh_available_among_RR"] == 1)
        | (b["Valid_results_for_Inh_available_among_RS"] == 1)
    )
    inh_conflict = inh_r & inh_s
    out["inh_status"] = np.select(
        [inh_conflict, inh_r, inh_s, inh_tested],
        ["Tested_No_RS", "Resistant", "Sensitive", "Tested_No_RS"],
        default="Unknown",
    )

    # 4. Fluoroquinolone status
    fq_r = (
        (b["FQ_Resistant"] == 1)
        | (b["FQ_resistance_detected_among_RR_(Pre-XDR-TB)"] == 1)
        | (b["RR-TB_with_Pre-XDR_orXDR-TB"] == 1)
    )
    fq_s = b["FQ_Sensitive"] == 1
    fq_tested = (
        (b["Valid_Test_Result_available_for_FQ_susceptiblity"] == 1)
        | (b["Valid_results_for_FQ_available_among_RR"] == 1)
    )
    fq_conflict = fq_r & fq_s
    out["fq_status"] = np.select(
        [fq_conflict, fq_r, fq_s, fq_tested],
        ["Tested_No_RS", "Resistant", "Sensitive", "Tested_No_RS"],
        default="Unknown",
    )

    # 5. Linezolid status (3x3 Pre-XDR grid)
    lzd_r = (
        (b["Pre-XDR-TB_with_Lzd_and_Bdq_resistance(XDR-TB)"] == 1)
        | (b["Pre-XDR-TB_with_Lzd_resistance_or_Bdq_sensitive(XDR-TB)"] == 1)
        | (b["Pre-XDR-TB_with_Lzd_resistance_or_Bdq_unknown(XDR-TB)"] == 1)
    )
    lzd_s = (
        (b["Pre-XDR-TB_with_Lzd_sensitive_or_Bdq_resistance(XDR-TB)"] == 1)
        | (b["Pre-XDR-TB_with_Lzd_sensitive_or_Bdq_sensitive"] == 1)
        | (b["Pre-XDR-TB_with_Lzd_sensitive_or_Bdq_unknown"] == 1)
    )
    lzd_conflict = lzd_r & lzd_s
    out["lzd_status"] = np.select([lzd_conflict, lzd_r, lzd_s], ["Tested_No_RS", "Resistant", "Sensitive"], default="Unknown")

    # 6. Bedaquiline status (3x3 Pre-XDR grid)
    bdq_r = (
        (b["Pre-XDR-TB_with_Lzd_and_Bdq_resistance(XDR-TB)"] == 1)
        | (b["Pre-XDR-TB_with_Lzd_sensitive_or_Bdq_resistance(XDR-TB)"] == 1)
        | (b["Pre-XDR-TB_with_Lzd_unknown_or_Bdq_resistance(XDR-TB)"] == 1)
    )
    bdq_s = (
        (b["Pre-XDR-TB_with_Lzd_sensitive_or_Bdq_sensitive"] == 1)
        | (b["Pre-XDR-TB_with_Lzd_resistance_or_Bdq_sensitive(XDR-TB)"] == 1)
        | (b["Pre-XDR-TB_with_Lzd_unknown_or_Bdq_sensitive"] == 1)
    )
    bqd_conflict = bdq_r & bdq_s
    out["bdq_status"] = np.select([bqd_conflict, bdq_r, bdq_s], ["Tested_No_RS", "Resistant", "Sensitive"], default="Unknown")

    # 7. Hierarchical Clinical NTEP Resistance Tier
    xdr_cols = [
        "Rif_Resistant_cases_with_FQ_resistance_and_resistance_for_LZD_or_resistance_for_BDQ",
        "Pre-XDR-TB_with_Lzd_and_Bdq_resistance(XDR-TB)",
        "Pre-XDR-TB_with_Lzd_resistance_or_Bdq_sensitive(XDR-TB)",
        "Pre-XDR-TB_with_Lzd_resistance_or_Bdq_unknown(XDR-TB)",
        "Pre-XDR-TB_with_Lzd_sensitive_or_Bdq_resistance(XDR-TB)",
        "Pre-XDR-TB_with_Lzd_unknown_or_Bdq_resistance(XDR-TB)",
    ]
    is_xdr = (b[xdr_cols].sum(axis=1) > 0) | (
        (out["rif_status"] == "Resistant")
        & (out["fq_status"] == "Resistant")
        & ((out["lzd_status"] == "Resistant") | (out["bdq_status"] == "Resistant"))
    )
    is_pre_xdr = (out["rif_status"] == "Resistant") & (out["fq_status"] == "Resistant") & (~is_xdr)
    is_rr_mdr = (out["rif_status"] == "Resistant") & (~is_pre_xdr) & (~is_xdr)
    is_h_mono = (out["rif_status"] != "Resistant") & (out["inh_status"] == "Resistant")
    is_ds = (out["rif_status"] == "Sensitive") & (out["inh_status"] != "Resistant")
    is_unconfirmed_dr = b["DR-TB_cases_without_valid_DST/DRT_results_available"] == 1

    out["ntep_resistance_tier"] = np.select(
        [is_xdr, is_pre_xdr, is_rr_mdr, is_h_mono, is_ds, is_unconfirmed_dr],
        ["XDR-TB", "Pre-XDR-TB", "RR/MDR-TB", "H-Mono/Poly", "DS-TB", "Unconfirmed_DR-TB"],
        default="Unknown",
    )
    out["unconfirmed_dr_tb"] = is_unconfirmed_dr.astype(int)

    if drop_raw:
        out = out.drop(columns=[c for c in DST_COLS_32 if c in out.columns])

    return out
