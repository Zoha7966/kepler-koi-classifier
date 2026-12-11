counts as k/n (FP 19/969, FN 18/550)

### Probability summary
- **FN**: Median 0.095237, Range 0.003410 - 0.453780
- **FP**: Median 0.924000, Range 0.587491 - 0.997208
- **Errors with prob 0.3-0.7**: 6

### Group Medians
Feature | FN Median | FP Median | Overall Median
--- | --- | --- | ---
koi_model_snr | 25.0000 | 59.5000 | 46.1000
koi_prad | 1.9850 | 4.1900 | 2.9900
koi_depth | 367.3000 | 933.5000 | 758.9000
koi_period | 9.6734 | 8.8085 | 9.0195
koi_max_mult_ev | 22.4794 | 48.4520 | 40.5925
koi_dikco_msky | 0.4430 | 0.2375 | 0.2800
koi_count | 1.0000 | 1.0000 | 1.0000

## My observations (Zoha)
Descriptive only, from the 37 test errors (19 FP, 18 FN). Not tested causes. Group medians are from results/group_medians_test.csv.
- 6/18 FN have koi_prad >= 10, but the FN median (1.985) is close to correctly classified planets (2.175).
- 18/18 FP with a koi_dikco_msky value have it below 1 (one FP has it missing). FP median 0.2375 vs 0.33 (correct planets) and 1.72 (correct false alarms).
- FP median koi_model_snr is 59.5 vs 28.7 (correct planets) and 32.6 (correct false alarms). 7/19 FP have snr > 100 and 6/19 have it < 20; FN split 6/18 above 100 and 7/18 below 10. Errors are not limited to low signal.
- FN medians for depth (367.3), period (9.67) and koi_max_mult_ev (22.48) are close to correct planets (458.55, 10.67, 25.28). 3/18 FN have koi_max_mult_ev and koi_dikco_msky missing.

## Limitations
- Labels come from NASA's own vetting process
- Kepler data only
- Small sample (37 errors)
- No light-curve modelling
- Single test split