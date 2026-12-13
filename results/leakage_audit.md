# Leakage Audit Report

## Documented decision: uncertainty columns
- **Decision**: DROP every column whose name contains `_err`.
- **Reason**: they are measurement uncertainties of other columns, not separate signals; dropping keeps the feature set simple and avoids columns that are often missing.

## Documented decision: coordinates and epochs
- **Decision**: DROP `ra`, `dec`, `koi_time0bk`, `koi_time0`.
- **Reason**: positions and the epoch of the first transit identify a target; they carry no physical meaning for the label.

## Gray zone: centroid and vetting diagnostics (kept in MAIN)
These are measurements, not label outputs, but they are close to NASA's own vetting. They are reported as their own ablation group.

| Column or prefix | Note |
|---|---|
| koi_count | Number of KOIs in the system (catalog property). |
| koi_num_transits | Number of observed transits. |
| koi_max_sngle_ev | Vetting diagnostic: strongest single event. |
| koi_max_mult_ev | Vetting diagnostic: multiple event statistic. |
| koi_bin_oedp_sig | Odd-even depth significance. |
| koi_fwm_stat_sig | Centroid offset significance. |
| koi_fwm_* | Centroid offset diagnostics. |
| koi_dicco_* | Centroid offset diagnostics. |
| koi_dikco_* | Centroid offset diagnostics. |

## Group counts
| Group | Columns |
|---|---|
| epoch | 2 |
| error | 68 |
| feature | 46 |
| fpflag | 4 |
| identifier | 7 |
| label-related | 3 |
| unclear | 10 |
| vetting_provenance | 13 |

Total columns: 153

## Missing-fraction check (MAIN candidates, CONFIRMED vs FALSE POSITIVE)
Threshold for dropping: difference > 50 percentage points. Top 10 differences:

| Feature | CONFIRMED missing (k/n) | FALSE POSITIVE missing (k/n) | Diff (pp) |
|---|---|---|---|
| koi_bin_oedp_sig | 17/2748 | 893/4839 | 17.84 |
| koi_num_transits | 12/2748 | 669/4839 | 13.39 |
| koi_max_sngle_ev | 12/2748 | 669/4839 | 13.39 |
| koi_max_mult_ev | 12/2748 | 669/4839 | 13.39 |
| koi_fwm_stat_sig | 135/2748 | 828/4839 | 12.20 |
| koi_fwm_prao | 79/2748 | 667/4839 | 10.91 |
| koi_fwm_pdeco | 80/2748 | 639/4839 | 10.29 |
| koi_dicco_mra | 13/2748 | 495/4839 | 9.76 |
| koi_dicco_mdec | 13/2748 | 495/4839 | 9.76 |
| koi_dicco_msky | 13/2748 | 495/4839 | 9.76 |

**Result**: largest difference 17.84 pp (koi_bin_oedp_sig); columns above threshold: 0.

## Every column and its group
| Column | Group | Reason |
|---|---|---|
| kepid | identifier | Identifier or coordinate. |
| kepoi_name | identifier | Identifier or coordinate. |
| kepler_name | identifier | Identifier or coordinate. |
| ra | identifier | Identifier or coordinate. |
| ra_err | error | Measurement uncertainty (dropped, see decision). |
| ra_str | identifier | Identifier or coordinate. |
| dec | identifier | Identifier or coordinate. |
| dec_err | error | Measurement uncertainty (dropped, see decision). |
| dec_str | identifier | Identifier or coordinate. |
| koi_gmag | feature | Measurement. |
| koi_gmag_err | error | Measurement uncertainty (dropped, see decision). |
| koi_rmag | feature | Measurement. |
| koi_rmag_err | error | Measurement uncertainty (dropped, see decision). |
| koi_imag | feature | Measurement. |
| koi_imag_err | error | Measurement uncertainty (dropped, see decision). |
| koi_zmag | feature | Measurement. |
| koi_zmag_err | error | Measurement uncertainty (dropped, see decision). |
| koi_jmag | feature | Measurement. |
| koi_jmag_err | error | Measurement uncertainty (dropped, see decision). |
| koi_hmag | feature | Measurement. |
| koi_hmag_err | error | Measurement uncertainty (dropped, see decision). |
| koi_kmag | feature | Measurement. |
| koi_kmag_err | error | Measurement uncertainty (dropped, see decision). |
| koi_kepmag | feature | Measurement. |
| koi_kepmag_err | error | Measurement uncertainty (dropped, see decision). |
| koi_delivname | vetting_provenance | Vetting or provenance metadata. |
| koi_vet_stat | vetting_provenance | Vetting or provenance metadata. |
| koi_quarters | vetting_provenance | Vetting or provenance metadata. |
| koi_disposition | label-related | NASA pipeline label output. |
| koi_pdisposition | label-related | NASA pipeline label output. |
| koi_count | feature | Measurement. |
| koi_num_transits | feature | Measurement. |
| koi_max_sngle_ev | feature | Measurement. |
| koi_max_mult_ev | feature | Measurement. |
| koi_bin_oedp_sig | feature | Measurement. |
| koi_limbdark_mod | unclear | Constant or all-NaN in the full table. |
| koi_ldm_coeff4 | unclear | Constant or all-NaN in the full table. |
| koi_ldm_coeff3 | unclear | Constant or all-NaN in the full table. |
| koi_ldm_coeff2 | feature | Measurement. |
| koi_ldm_coeff1 | feature | Measurement. |
| koi_trans_mod | unclear | Constant or all-NaN in the full table. |
| koi_model_snr | feature | Measurement. |
| koi_model_dof | unclear | Constant or all-NaN in the full table. |
| koi_model_chisq | unclear | Constant or all-NaN in the full table. |
| koi_time0bk | epoch | Epoch of first transit: no physical meaning for the label. |
| koi_time0bk_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_time0bk_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_eccen | unclear | Constant or all-NaN in the full table. |
| koi_eccen_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_eccen_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_longp | unclear | Constant or all-NaN in the full table. |
| koi_longp_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_longp_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_prad | feature | Measurement. |
| koi_prad_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_prad_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_sma | feature | Measurement. |
| koi_sma_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_sma_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_impact | feature | Measurement. |
| koi_impact_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_impact_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_duration | feature | Measurement. |
| koi_duration_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_duration_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_ingress | unclear | Constant or all-NaN in the full table. |
| koi_ingress_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_ingress_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_depth | feature | Measurement. |
| koi_depth_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_depth_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_period | feature | Measurement. |
| koi_period_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_period_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_ror | feature | Measurement. |
| koi_ror_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_ror_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_dor | feature | Measurement. |
| koi_dor_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_dor_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_incl | feature | Measurement. |
| koi_incl_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_incl_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_teq | feature | Measurement. |
| koi_teq_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_teq_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_steff | feature | Measurement. |
| koi_steff_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_steff_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_slogg | feature | Measurement. |
| koi_slogg_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_slogg_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_smet | feature | Measurement. |
| koi_smet_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_smet_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_srad | feature | Measurement. |
| koi_srad_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_srad_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_smass | feature | Measurement. |
| koi_smass_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_smass_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_sage | unclear | Constant or all-NaN in the full table. |
| koi_sage_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_sage_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_sparprov | vetting_provenance | Vetting or provenance metadata. |
| koi_fwm_stat_sig | feature | Measurement. |
| koi_fwm_sra | feature | Measurement. |
| koi_fwm_sra_err | error | Measurement uncertainty (dropped, see decision). |
| koi_fwm_sdec | feature | Measurement. |
| koi_fwm_sdec_err | error | Measurement uncertainty (dropped, see decision). |
| koi_fwm_srao | feature | Measurement. |
| koi_fwm_srao_err | error | Measurement uncertainty (dropped, see decision). |
| koi_fwm_sdeco | feature | Measurement. |
| koi_fwm_sdeco_err | error | Measurement uncertainty (dropped, see decision). |
| koi_fwm_prao | feature | Measurement. |
| koi_fwm_prao_err | error | Measurement uncertainty (dropped, see decision). |
| koi_fwm_pdeco | feature | Measurement. |
| koi_fwm_pdeco_err | error | Measurement uncertainty (dropped, see decision). |
| koi_dicco_mra | feature | Measurement. |
| koi_dicco_mra_err | error | Measurement uncertainty (dropped, see decision). |
| koi_dicco_mdec | feature | Measurement. |
| koi_dicco_mdec_err | error | Measurement uncertainty (dropped, see decision). |
| koi_dicco_msky | feature | Measurement. |
| koi_dicco_msky_err | error | Measurement uncertainty (dropped, see decision). |
| koi_dikco_mra | feature | Measurement. |
| koi_dikco_mra_err | error | Measurement uncertainty (dropped, see decision). |
| koi_dikco_mdec | feature | Measurement. |
| koi_dikco_mdec_err | error | Measurement uncertainty (dropped, see decision). |
| koi_dikco_msky | feature | Measurement. |
| koi_dikco_msky_err | error | Measurement uncertainty (dropped, see decision). |
| koi_comment | vetting_provenance | Vetting or provenance metadata. |
| koi_vet_date | vetting_provenance | Vetting or provenance metadata. |
| koi_tce_plnt_num | vetting_provenance | Vetting or provenance metadata. |
| koi_tce_delivname | vetting_provenance | Vetting or provenance metadata. |
| koi_datalink_dvs | vetting_provenance | Vetting or provenance metadata. |
| koi_disp_prov | vetting_provenance | Vetting or provenance metadata. |
| koi_parm_prov | vetting_provenance | Vetting or provenance metadata. |
| koi_time0 | epoch | Epoch of first transit: no physical meaning for the label. |
| koi_time0_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_time0_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_datalink_dvr | vetting_provenance | Vetting or provenance metadata. |
| koi_fpflag_nt | fpflag | Vetting flag derived from the decision that sets the label. |
| koi_fpflag_ss | fpflag | Vetting flag derived from the decision that sets the label. |
| koi_fpflag_co | fpflag | Vetting flag derived from the decision that sets the label. |
| koi_fpflag_ec | fpflag | Vetting flag derived from the decision that sets the label. |
| koi_insol | feature | Measurement. |
| koi_insol_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_insol_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_srho | feature | Measurement. |
| koi_srho_err1 | error | Measurement uncertainty (dropped, see decision). |
| koi_srho_err2 | error | Measurement uncertainty (dropped, see decision). |
| koi_fittype | vetting_provenance | Vetting or provenance metadata. |
| koi_score | label-related | NASA pipeline label output. |

## Final feature lists
- MAIN: 46
- LEAKY (MAIN + fpflags): 50
