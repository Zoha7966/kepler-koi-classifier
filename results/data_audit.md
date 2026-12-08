# Data Audit Report

## Dataset Overview
- **Source**: NASA Exoplanet Archive - Kepler Objects of Interest (KOI) Cumulative Table
- **Total Rows**: 9564
- **Total Columns**: 153
- **Total Missing Cell Values**: 285293
- **Duplicate Rows**: 0
- **Unique Stars (`kepid`)**: 8214
- **Rows per Star**: Min = 1, Mean = 1.16, Max = 7
- **Filtered set: 7587 rows, 6641 unique stars**

## Target Variable Breakdown (`koi_disposition`)

### Full Dataset (9564 rows)
| Disposition | Count (k/n) | Percentage |
| :--- | :--- | :--- |
| **FALSE POSITIVE** | 4839/9564 | 50.60% |
| **CONFIRMED** | 2748/9564 | 28.73% |
| **CANDIDATE** | 1977/9564 | 20.67% |

### Filtered Dataset (7587 rows: CONFIRMED vs FALSE POSITIVE)
| Disposition | Count (k/n) | Percentage |
| :--- | :--- | :--- |
| **FALSE POSITIVE** | 4839/7587 | 63.78% |
| **CONFIRMED** | 2748/7587 | 36.22% |

## Missing Values per MAIN Feature (46 features)
| Feature | Missing Count | Missing Percentage |
| :--- | :--- | :--- |
| koi_gmag | 41 | 0.43% |
| koi_rmag | 9 | 0.09% |
| koi_imag | 154 | 1.61% |
| koi_zmag | 613 | 6.41% |
| koi_jmag | 25 | 0.26% |
| koi_hmag | 25 | 0.26% |
| koi_kmag | 25 | 0.26% |
| koi_kepmag | 1 | 0.01% |
| koi_count | 0 | 0.00% |
| koi_num_transits | 1142 | 11.94% |
| koi_max_sngle_ev | 1142 | 11.94% |
| koi_max_mult_ev | 1142 | 11.94% |
| koi_bin_oedp_sig | 1510 | 15.79% |
| koi_ldm_coeff2 | 363 | 3.80% |
| koi_ldm_coeff1 | 363 | 3.80% |
| koi_model_snr | 363 | 3.80% |
| koi_prad | 363 | 3.80% |
| koi_sma | 363 | 3.80% |
| koi_impact | 363 | 3.80% |
| koi_duration | 0 | 0.00% |
| koi_depth | 363 | 3.80% |
| koi_period | 0 | 0.00% |
| koi_ror | 363 | 3.80% |
| koi_dor | 363 | 3.80% |
| koi_incl | 364 | 3.81% |
| koi_teq | 363 | 3.80% |
| koi_steff | 363 | 3.80% |
| koi_slogg | 363 | 3.80% |
| koi_smet | 386 | 4.04% |
| koi_srad | 363 | 3.80% |
| koi_smass | 363 | 3.80% |
| koi_fwm_stat_sig | 1076 | 11.25% |
| koi_fwm_sra | 506 | 5.29% |
| koi_fwm_sdec | 506 | 5.29% |
| koi_fwm_srao | 455 | 4.76% |
| koi_fwm_sdeco | 455 | 4.76% |
| koi_fwm_prao | 830 | 8.68% |
| koi_fwm_pdeco | 817 | 8.54% |
| koi_dicco_mra | 599 | 6.26% |
| koi_dicco_mdec | 599 | 6.26% |
| koi_dicco_msky | 599 | 6.26% |
| koi_dikco_mra | 570 | 5.96% |
| koi_dikco_mdec | 570 | 5.96% |
| koi_dikco_msky | 570 | 5.96% |
| koi_insol | 321 | 3.36% |
| koi_srho | 321 | 3.36% |

## Column Inventory (153 columns)
```
kepid, kepoi_name, kepler_name, ra, ra_err, ra_str, dec, dec_err, dec_str, koi_gmag, koi_gmag_err, koi_rmag, koi_rmag_err, koi_imag, koi_imag_err, koi_zmag, koi_zmag_err, koi_jmag, koi_jmag_err, koi_hmag, koi_hmag_err, koi_kmag, koi_kmag_err, koi_kepmag, koi_kepmag_err, koi_delivname, koi_vet_stat, koi_quarters, koi_disposition, koi_pdisposition, koi_count, koi_num_transits, koi_max_sngle_ev, koi_max_mult_ev, koi_bin_oedp_sig, koi_limbdark_mod, koi_ldm_coeff4, koi_ldm_coeff3, koi_ldm_coeff2, koi_ldm_coeff1, koi_trans_mod, koi_model_snr, koi_model_dof, koi_model_chisq, koi_time0bk, koi_time0bk_err1, koi_time0bk_err2, koi_eccen, koi_eccen_err1, koi_eccen_err2, koi_longp, koi_longp_err1, koi_longp_err2, koi_prad, koi_prad_err1, koi_prad_err2, koi_sma, koi_sma_err1, koi_sma_err2, koi_impact, koi_impact_err1, koi_impact_err2, koi_duration, koi_duration_err1, koi_duration_err2, koi_ingress, koi_ingress_err1, koi_ingress_err2, koi_depth, koi_depth_err1, koi_depth_err2, koi_period, koi_period_err1, koi_period_err2, koi_ror, koi_ror_err1, koi_ror_err2, koi_dor, koi_dor_err1, koi_dor_err2, koi_incl, koi_incl_err1, koi_incl_err2, koi_teq, koi_teq_err1, koi_teq_err2, koi_steff, koi_steff_err1, koi_steff_err2, koi_slogg, koi_slogg_err1, koi_slogg_err2, koi_smet, koi_smet_err1, koi_smet_err2, koi_srad, koi_srad_err1, koi_srad_err2, koi_smass, koi_smass_err1, koi_smass_err2, koi_sage, koi_sage_err1, koi_sage_err2, koi_sparprov, koi_fwm_stat_sig, koi_fwm_sra, koi_fwm_sra_err, koi_fwm_sdec, koi_fwm_sdec_err, koi_fwm_srao, koi_fwm_srao_err, koi_fwm_sdeco, koi_fwm_sdeco_err, koi_fwm_prao, koi_fwm_prao_err, koi_fwm_pdeco, koi_fwm_pdeco_err, koi_dicco_mra, koi_dicco_mra_err, koi_dicco_mdec, koi_dicco_mdec_err, koi_dicco_msky, koi_dicco_msky_err, koi_dikco_mra, koi_dikco_mra_err, koi_dikco_mdec, koi_dikco_mdec_err, koi_dikco_msky, koi_dikco_msky_err, koi_comment, koi_vet_date, koi_tce_plnt_num, koi_tce_delivname, koi_datalink_dvs, koi_disp_prov, koi_parm_prov, koi_time0, koi_time0_err1, koi_time0_err2, koi_datalink_dvr, koi_fpflag_nt, koi_fpflag_ss, koi_fpflag_co, koi_fpflag_ec, koi_insol, koi_insol_err1, koi_insol_err2, koi_srho, koi_srho_err1, koi_srho_err2, koi_fittype, koi_score
```
