# Defect detection: SPC and capability formulas

CONTROL LIMIT CALCULATIONS:
- Verify UCL/LCL formulas:
  - X-bar chart: CL = X-double-bar, UCL/LCL = X-double-bar +/- A2 * R-bar.
  - R chart: CL = R-bar, UCL = D4 * R-bar, LCL = D3 * R-bar.
  - I-MR: CL = X-bar, UCL/LCL = X-bar +/- 2.66 * MR-bar.
  - P chart: CL = p-bar, UCL/LCL = p-bar +/- 3 * sqrt(p-bar*(1-p-bar)/n).
- Check that A2, D3, D4 constants match subgroup size.
- Verify control limits are recalculated when process parameters change.
- Flag control limits that never update (stale limits mask process shifts).

OUT-OF-CONTROL DETECTION RULES:
- Check for Western Electric rules implementation:
  - Rule 1: One point beyond 3-sigma.
  - Rule 2: Nine consecutive points on one side of center line.
  - Rule 3: Six consecutive points steadily increasing or decreasing.
  - Rule 4: Fourteen consecutive points alternating up and down.
  - Rule 5: Two of three consecutive points beyond 2-sigma (same side).
  - Rule 6: Four of five consecutive points beyond 1-sigma (same side).
  - Rule 7: Fifteen consecutive points within 1-sigma (stratification).
  - Rule 8: Eight consecutive points beyond 1-sigma (both sides, mixture).
- Check for Nelson rules or other supplementary detection rules.
- Verify out-of-control signals trigger appropriate actions (stop, alert, investigate).
- Flag systems that only check Rule 1 (miss trends, shifts, and patterns).

PROCESS CAPABILITY INDICES:
- Locate all capability index calculations and verify formulas:
  - Cp = (USL - LSL) / (6 * sigma).
  - Cpk = min((USL - mean) / (3 * sigma), (mean - LSL) / (3 * sigma)).
  - Pp = (USL - LSL) / (6 * sigma_overall).
  - Ppk = min((USL - mean) / (3 * sigma_overall), (mean - LSL) / (3 * sigma_overall)).
- Verify the distinction between Cp/Cpk (within-subgroup sigma) and Pp/Ppk (overall sigma).
- Check that sigma estimation method is correct:
  - Within-subgroup: sigma = R-bar / d2 (preferred for Cp/Cpk).
  - Overall: sigma = standard deviation of all individual values (for Pp/Ppk).
- Flag Cp/Cpk calculations using overall standard deviation (common error).
- Flag capability studies on non-normal data without transformation or alternative methods.
