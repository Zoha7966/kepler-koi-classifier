# Leakage Audit Report

## Documented Decision: Uncertainty Columns
- **Decision**: DROP all `*_err*` columns (all columns containing "_err").
- **Reason**: To avoid overfit to redundant error magnitudes and measurement noise. These columns represent measurement error magnitudes that are redundant when the main feature column is already included, introducing multicollinearity and overfitting risk.

## Documented Decision: Non-Physical Epochs and Coordinates
- **Decision**: DROP `ra`, `dec`, `koi_time0bk`, `koi_time0`.
- **Reason**: Coordinates (`ra`, `dec`) are position identifiers rather than physical planetary/stellar characteristics. Epochs (`koi_time0bk`, `koi_time0`) are arbitrary time reference points for the light curve, not physical parameters of the candidate itself.

## Gray Zone: Centroid and Vetting Diagnostics
| Column | Group | Status | Reason |
|---|---|---|---|
| koi_count | feature | Kept in MAIN | Number of candidates in the system. Physical architecture property. |
| koi_num_transits | feature | Kept in MAIN | Number of observed transits. Signal confidence property. |
| koi_max_sngle_ev | feature | Kept in MAIN | Vetting diagnostic: SNR of the strongest single event. |
| koi_max_mult_ev | feature | Kept in MAIN | Vetting diagnostic: Combined SNR of all events. |
| koi_bin_oedp_sig | feature | Kept in MAIN | Odd-even depth statistical significance. |
| koi_fwm_stat_sig | feature | Kept in MAIN | Statistical significance of centroid offset. |
| koi_fwm_* | feature | Kept in MAIN | Centroid fit diagnostics (positional shift during transit). |
| koi_dicco_* | feature | Kept in MAIN | Difference Image Centroid offset diagnostics. |
| koi_dikco_* | feature | Kept in MAIN | Pixel Centroid offset diagnostics. |

## Missing Fraction Check (New MAIN Features)
Check: Difference in missing fraction between CONFIRMED and FALSE POSITIVE groups. Threshold for dropping: > 50 percentage points.

| Feature | CONFIRMED (k/n) | CONF % | FALSE POSITIVE (k/n) | FP % | Diff (pp) |
|---|---|---|---|---|---|
| koi_bin_oedp_sig | 17/2748 | 0.62% | 893/4839 | 18.45% | 17.84% |
| koi_num_transits | 12/2748 | 0.44% | 669/4839 | 13.83% | 13.39% |
| koi_max_sngle_ev | 12/2748 | 0.44% | 669/4839 | 13.83% | 13.39% |
| koi_max_mult_ev | 12/2748 | 0.44% | 669/4839 | 13.83% | 13.39% |
| koi_fwm_stat_sig | 135/2748 | 4.91% | 828/4839 | 17.11% | 12.20% |
| koi_fwm_prao | 79/2748 | 2.87% | 667/4839 | 13.78% | 10.91% |
| koi_fwm_pdeco | 80/2748 | 2.91% | 639/4839 | 13.21% | 10.29% |
| koi_dicco_mra | 13/2748 | 0.47% | 495/4839 | 10.23% | 9.76% |
| koi_dicco_mdec | 13/2748 | 0.47% | 495/4839 | 10.23% | 9.76% |
| koi_dicco_msky | 13/2748 | 0.47% | 495/4839 | 10.23% | 9.76% |

**Result**: All 46 MAIN features pass. Max difference is 17.84 percentage points (no column above 50 points).

## Final Feature Lists
- **MAIN Features Count**: 46
- **LEAKY Features Count**: 50
