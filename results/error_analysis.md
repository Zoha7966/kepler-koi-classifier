counts as k/n (FP 19/969, FN 18/550)

### Probability summary
- **FN**: Median 0.095237, Range 0.003410 - 0.453780
- **FP**: Median 0.924000, Range 0.587491 - 0.997208
- **Errors with prob 0.3-0.7**: 6/37

### Group Medians
Feature | FN | FP | Correct TP | Correct TN
--- | --- | --- | --- | ---
koi_model_snr | 25.0000 (18/18) | 59.5000 (17/19) | 28.7000 (532/532) | 32.6000 (900/950)
koi_prad | 1.9850 (18/18) | 4.1900 (17/19) | 2.1750 (532/532) | 10.5000 (900/950)
koi_depth | 367.3000 (18/18) | 933.5000 (17/19) | 458.5500 (532/532) | 509.4000 (900/950)
koi_period | 9.6734 (18/18) | 8.8085 (19/19) | 10.6724 (532/532) | 4.3274 (950/950)
koi_max_mult_ev | 22.4794 (15/18) | 48.4520 (19/19) | 25.2814 (532/532) | 21.5700 (805/950)
koi_dikco_msky | 0.4430 (15/18) | 0.2375 (18/19) | 0.3300 (532/532) | 1.7200 (841/950)
koi_count | 1.0000 (18/18) | 1.0000 (19/19) | 2.0000 (532/532) | 1.0000 (950/950)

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
