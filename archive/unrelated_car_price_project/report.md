# Console Output Report

Console output is being saved to: C:\Users\ahmet\Desktop\Solar Radiation - Copy\solar_radiation_framework\output.txt
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 87672 entries, 0 to 87671

**Data columns (total 30 columns):**


| # | Column | Non-Null Count | Dtype |
|---|---|---|---|
| 0 | Year | 87672 non-null | int64 |
| 1 | Month | 87672 non-null | int64 |
| 2 | Day | 87672 non-null | int64 |
| 3 | Hour | 87672 non-null | int64 |
| 4 | Minute | 87672 non-null | int64 |
| 5 | Temper | 87672 non-null | float64 |
| 6 | Alpha | 87672 non-null | float64 |
| 7 | Aeroso | 87672 non-null | float64 |
| 8 | Asymme | 87672 non-null | float64 |
| 9 | Clears | 87672 non-null | int64 |
| 10 | Clears | 87672 non-null | int64 |
| 11 | Clears | 87672 non-null | int64 |
| 12 | Cloud | 87672 non-null | int64 |
| 13 | Cloud | 87672 non-null | int64 |
| 14 | Dew Po | 87672 non-null | float64 |
| 15 | DHI | 87672 non-null | int64 |
| 16 | DNI | 87672 non-null | int64 |
| 17 | Fill F | 87672 non-null | int64 |
| 18 | GHI | 87672 non-null | int64 |
| 19 | Ozone | 87672 non-null | float64 |
| 20 | Relati | 87672 non-null | float64 |
| 21 | Solar | 87672 non-null | float64 |
| 22 | SSA | 87672 non-null | float64 |
| 23 | Surfac | 87672 non-null | float64 |
| 24 | Pressu | 87672 non-null | int64 |
| 25 | Precip | 87672 non-null | float64 |
| 26 | Wind D | 87672 non-null | int64 |
| 27 | Wind S | 87672 non-null | float64 |
| 28 | Global | 87672 non-null | float64 |
| 29 | Global | 87672 non-null | float64 |
| dty | s: flo |  |  |
| mem | y usag |  |  |



| Metric | Value |
|---|---|
| Rows | 87672     (one per hour 365*24 -> 8,760 rows for a full year) |
| Columns | 30     (measured  parameters |




**All column names:**

1. Year
2. Month
3. Day
4. Hour
5. Minute
6. Temperature
7. Alpha
8. Aerosol Optical Depth
9. Asymmetry
10. Clearsky DHI
11. Clearsky DNI
12. Clearsky GHI
13. Cloud Fill Flag
14. Cloud Type
15. Dew Point
16. DHI
17. DNI
18. Fill Flag
19. GHI
20. Ozone
21. Relative Humidity
22. Solar Zenith Angle
23. SSA
24. Surface Albedo
25. Pressure
26. Precipitable Water
27. Wind Direction
28. Wind Speed
29. Global Horizontal UV Irradiance (280-400nm)
30. Global Horizontal UV Irradiance (295-385nm)



**Min-max-mean of the important columns:**

GHI       DNI  Temperature  Relative Humidity  Pressure  Wind Speed  Solar Zenith Angle  Cloud Type

| count | 87672.00 | 87672.00 | 87672.00 | 87672.00 | 87672.00 | 87672.00 | 87672.00 | 87672.00 |
|---|---|---|---|---|---|---|---|---|
| mean | 197.00 | 204.68 | 21.56 | 81.24 | 1016.18 | 3.18 | 89.73 | 2.75 |
| std | 280.13 | 315.41 | 7.04 | 14.13 | 4.99 | 1.51 | 40.95 | 3.19 |
| min | 0.00 | 0.00 | -4.80 | 26.45 | 992.00 | 0.10 | 8.91 | 0.00 |
| 25% | 0.00 | 0.00 | 16.70 | 71.99 | 1013.00 | 2.10 | 55.50 | 0.00 |
| 50% | 6.00 | 0.00 | 22.80 | 83.31 | 1016.00 | 3.00 | 89.23 | 1.00 |
| 75% | 365.00 | 375.00 | 27.20 | 92.69 | 1019.00 | 4.00 | 123.71 | 7.00 |
| max | 1053.00 | 1045.00 | 38.20 | 100.00 | 1041.00 | 18.80 | 171.30 | 9.00 |




**Number of missing values per column:**


| GHI | 0 |
|---|---|
| DNI | 0 |
| Temperature | 0 |
| Relative Humidity | 0 |
| Pressure | 0 |
| Wind Speed | 0 |
| Solar Zenith Angle | 0 |
| Cloud Type | 0 |




**Key column counts:**


| Category | Count |
|---|---|
| Numeric columns | 8 |
| Non-numeric columns | 0 |
| All selected key columns | 8 |




**Night time check on GHI and DNI:**


| Metric | Value |
|---|---|
| Daytime hours (GHI > 0) | 44681 |
| Night-time hours (GHI=0) | 42991 |
| Total hours | 87672 |


## STEP 1 finished


---







**Datetime column formed successfully. Sample values:**


| 0 | 2015-01-01 00:00:00 |
|---|---|
| 1 | 2015-01-01 01:00:00 |
| 2 | 2015-01-01 02:00:00 |


XLS data views are plotted and saved as view_XLS_data.png

## Step 2 is finished. Data preview is plotted


---






| Metric | Value |
|---|---|
| Calculated Delta Values | delta = 23.45 * sin( (360/365) * (284 + n) ) |
| Minimum value | -23.45°  (around Dec 21) |
| Maximum value | 23.45°  (around Jun 21) |
| Value on Jan 1 | -23.01° |



Calculating cos(zenith) and Ho_hourly for each hour of the year...
KT close to 1 means very clear sky or little cloud
KT close to 0 means heavily overcast, most sunlight blocked

cos(zenith) = cos(Solar Zenith Angle)  (angle penalty for low sun)
Ho_hourly   = Gsc * (1 + 0.033 * cos(360 * n / 365)) * cos(zenith)

| GHI_daily_Wh | = (GHI summed over 24 hours) | (Wh/m²) |
|---|---|---|
| Ho_daily_Wh | = (Ho_hourly summed over 24 hours) | (Wh/m²) |
| delta0 | = (first delta value of the day) | (dimensionless) |

Clearness Index (KT) = GHI_daily_kWh / Ho_daily_kWh

Min-Max-Mean (KT) Values

| Metric | Value |
|---|---|
| Number of days | 3653 |
| KT minimum | 0.028  (heavily overcast day) |
| KT maximum | 0.795  (very clear day) |
| KT annual mean | 0.533 |



**Sample of calculated KT values of daily table (first 5 days):**

Year  Month  Day   delta  GHI_daily_kWh  Ho_daily_kWh    KT   delta

| 2015 | 1 | 1 -23.012 | 1.292 | 5.593 0.231 -23.012 |
|---|---|---|---|---|
| 2015 | 1 | 2 -22.931 | 2.516 | 5.608 0.449 -22.931 |
| 2015 | 1 | 3 -22.843 | 2.137 | 5.623 0.380 -22.843 |
| 2015 | 1 | 4 -22.748 | 2.930 | 5.641 0.519 -22.748 |
| 2015 | 1 | 5 -22.647 | 3.895 | 5.660 0.688 -22.647 |



New Feature calculations are done.

| Metric | Value |
|---|---|
| Two new columns added to  df | delta, day_of_year, cos_zenith, Ho_hourly |
| One new dataframe produced | daily  (366 rows, one per day) |
| daily data frameis produced. It contains | GHI_daily_kWh, Ho_daily_kWh, KT, delta |



## STEP 3 is finished. New features are calculated and plotted


---











**All column names in HOURLY data frame (df):**

1. Year
2. Month
3. Day
4. Hour
5. Minute
6. Temperature
7. Alpha
8. Aerosol Optical Depth
9. Asymmetry
10. Clearsky DHI
11. Clearsky DNI
12. Clearsky GHI
13. Cloud Fill Flag
14. Cloud Type
15. Dew Point
16. DHI
17. DNI
18. Fill Flag
19. GHI
20. Ozone
21. Relative Humidity
22. Solar Zenith Angle
23. SSA
24. Surface Albedo
25. Pressure
26. Precipitable Water
27. Wind Direction
28. Wind Speed
29. Global Horizontal UV Irradiance (280-400nm)
30. Global Horizontal UV Irradiance (295-385nm)
31. datetime
32. day_of_year
33. delta
34. cos_zenith
35. Ho_hourly







**All column names in DAILY data frame (daily):**

1. Year
2. Month
3. Day
4. GHI_daily_Wh
5. Ho_daily_Wh
6. delta
7. GHI_daily_kWh
8. Ho_daily_kWh
9. KT
10. date


Hourly Dataset Preparation

| Metric | Value |
|---|---|
| Total hourly rows | 87672 |
| Daytime rows (6-18) | 47489  (night removed) |
| Night rows removed | 40183 |




**Feature columns (10 total):**

1. Temperature

2. Wind Speed

3. delta

4. Solar Zenith Angle

5. Pressure

6. Relative Humidity

7. Ozone

8. Wind Direction

9. Precipitable Water

10. Cloud Type



**Target columns (2 total):**

1. GHI (target for GHI model)
2. DNI (target for DNI model)



**Dataset split (70% train / 30% test):**


| Metric | Value |
|---|---|
| GHI - Training rows | 33242 |
| GHI - Testing rows | 14247 |
| DNI - Training rows | 33242 |
| DNI - Testing rows | 14247 |




**Target variable summary (min-max of daytime only):**


| Metric | Value |
|---|---|
| GHI - min | 0.0  max: 1053.0  mean: 233.0 W/m² |
| DNI - min | 0.0  max: 1045.0  mean: 234.4 W/m² |



Split preparation is done. Ready for model training

**Following new variables produced and filled with %30/70 train/test data:**

X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test
X_dni_train, X_dni_test, y_dni_train, y_dni_test
Feature matrix shape : (47489, 10)



**Dataset summary table:**


| Metric | Value |
|---|---|
| Total hourly rows | 87672 |
| Daytime rows (6-18) | 47489 |
| Night rows removed | 40183 |
| Feature columns | 10 |
| GHI train rows | 33242 |
| GHI test rows | 14247 |
| DNI train rows | 33242 |
| DNI test rows | 14247 |

Feature matrix shape 47489 rows x 10 cols


## STEP 4 is finished. Hourly dataset is prepared


---






**Hourly to Daily Aggregation Procedure:**

GHI & DNI - Summed (total energy)
Temperature & Wind - Averaged

## STEP 5 - Daily Dataset Preparation


Total days in dataset : 3653  (one row per day)


**Daily target variable summary (min-max):**


| Metric | Value |
|---|---|
| GHI_daily_kWh - min | 0.228  max: 8.568  mean: 4.728 kWh/m² |
| DNI_daily_kWh - min | 0.000  max: 10.576  mean: 4.912 kWh/m² |
| KT            - min | 0.028  max: 0.795  mean: 0.533 |



**Feature columns for daily model (6 total):**

1. T_avg
2. W_avg
3. delta
4. P_avg
5. H_avg
6. KT


**Target columns for daily model (2 total):**

1. GHI_daily_kWh (target for GHI model)
2. DNI_daily_kWh (target for DNI model)


**Dataset split (70% train / 30% test):**


| Metric | Value |
|---|---|
| GHI daily - Training days | 2557 |
| GHI daily - Testing days | 1096 |
| DNI daily - Training days | 2557 |
| DNI daily - Testing days | 1096 |



**First 5 rows of the daily feature table:**

T_avg  W_avg   delta    P_avg  H_avg    KT  GHI_daily_kWh  DNI_daily_kWh

| 10.933 | 4.333 -23.012 1024.625 88.735 0.231 | 1.292 | 0.157 |
|---|---|---|---|
| 16.246 | 3.929 -22.931 1020.042 93.648 0.449 | 2.516 | 1.201 |
| 19.446 | 4.254 -22.843 1015.750 98.609 0.380 | 2.137 | 0.795 |
| 15.858 | 4.254 -22.748 1021.333 88.463 0.519 | 2.930 | 2.750 |
| 8.771 | 4.867 -22.647 1032.375 71.889 0.688 | 3.895 | 5.844 |



**Daily dataset summary table:**


| Metric | Value |
|---|---|
| Total daily rows | 3653 |
| Feature columns | 6 |
| GHI train days | 2557 |
| GHI test days | 1096 |
| DNI train days | 2557 |
| DNI test days | 1096 |

Feature matrix shape 3653 rows x 6 cols


## Step 5 done. Ready for model training in Step 6.

New variables (X_ghi_d_train, X_ghi_d_test etc.) added to memory for daily model training and testing:
Feature matrix shape : (3653, 6)

## STEP 5 is finished. Hourly dataset is prepared


---






## STEP 6 - Training all nine models on all four experiments



---


| Metric | Value |
|---|---|
| Experiment | Hourly GHI |
| Train rows | 33242    Test rows : 14247 |


---


| Model | R2 | MAE | MSE | RMSE | MASE |
|---|---|---|---|---|---|
| RF | 0.9640 | 24.8860 | 3317.5975 | 57.5986 | 0.0791 |
| XGBoost | 0.9632 | 26.6160 | 3390.4019 | 58.2272 | 0.0846 |


Best model for Hourly GHI : RF  (R2 = 0.964)


---


| Metric | Value |
|---|---|
| Experiment | Hourly DNI |
| Train rows | 33242    Test rows : 14247 |


---


| Model | R2 | MAE | MSE | RMSE | MASE |
|---|---|---|---|---|---|
| RF | 0.9510 | 36.2518 | 5414.6181 | 73.5841 | 0.1099 |
| XGBoost | 0.9490 | 39.3427 | 5637.1074 | 75.0807 | 0.1193 |


Best model for Hourly DNI : RF  (R2 = 0.951)


---


| Metric | Value |
|---|---|
| Experiment | Daily GHI |
| Train rows | 2557    Test rows : 1096 |


---


| Model | R2 | MAE | MSE | RMSE | MASE |
|---|---|---|---|---|---|
| RF | 0.9994 | 0.0369 | 0.0023 | 0.0483 | 0.0166 |
| XGBoost | 0.9989 | 0.0484 | 0.0042 | 0.0646 | 0.0218 |


Best model for Daily GHI : RF  (R2 = 0.9994)


---


| Metric | Value |
|---|---|
| Experiment | Daily DNI |
| Train rows | 2557    Test rows : 1096 |


---


| Model | R2 | MAE | MSE | RMSE | MASE |
|---|---|---|---|---|---|
| RF | 0.9645 | 0.4142 | 0.3161 | 0.5623 | 0.1238 |
| XGBoost | 0.9613 | 0.4335 | 0.3454 | 0.5877 | 0.1295 |


Best model for Daily DNI : RF  (R2 = 0.9645)
SUMMARY - R2 scores for all models across all experiments

| Model | Hourly GHI | Hourly DNI | Daily GHI | Daily DNI |
|---|---|---|---|---|
| RF | 0.9640 | 0.9510 | 0.9994 | 0.9645 |
| XGBoost | 0.9632 | 0.9490 | 0.9989 | 0.9613 |



## Step 6 done.

'all_results' dictionary holds every metric for every model and experiment

---


## STEP 7 - 10-Fold Cross-Validation Results


---

(Each score is the average across 10 independent folds)


---


| Metric | Value |
|---|---|
| Experiment | Hourly GHI   \|   Total rows : 47489 |
| Each fold | ~4748 rows for testing, ~42741 rows for training |


---


| Model | CV R2 | CV MAE | CV RMSE |
|---|---|---|---|
| RF | 0.9652 | 24.4383 | 56.7580  (±0.0018) |
| XGBoost | 0.9648 | 26.0036 | 57.0549  (±0.0022) |


Best model : RF  (CV R2 = 0.9652  ± 0.0018)


---


| Metric | Value |
|---|---|
| Experiment | Hourly DNI   \|   Total rows : 47489 |
| Each fold | ~4748 rows for testing, ~42741 rows for training |


---


| Model | CV R2 | CV MAE | CV RMSE |
|---|---|---|---|
| RF | 0.9517 | 36.1287 | 73.2682  (±0.0020) |
| XGBoost | 0.9495 | 38.9045 | 74.9318  (±0.0024) |


Best model : RF  (CV R2 = 0.9517  ± 0.002)


---


| Metric | Value |
|---|---|
| Experiment | Daily GHI   \|   Total rows : 3653 |
| Each fold | ~365 rows for testing, ~3288 rows for training |


---


| Model | CV R2 | CV MAE | CV RMSE |
|---|---|---|---|
| RF | 0.9995 | 0.0335 | 0.0444  (±0.0000) |
| XGBoost | 0.9991 | 0.0448 | 0.0595  (±0.0001) |


Best model : RF  (CV R2 = 0.9995  ± 0.0)


---


| Metric | Value |
|---|---|
| Experiment | Daily DNI   \|   Total rows : 3653 |
| Each fold | ~365 rows for testing, ~3288 rows for training |


---


| Model | CV R2 | CV MAE | CV RMSE |
|---|---|---|---|
| RF | 0.9658 | 0.4064 | 0.5526  (±0.0034) |
| XGBoost | 0.9619 | 0.4320 | 0.5826  (±0.0050) |


Best model : RF  (CV R2 = 0.9658  ± 0.0034)


---

COMPARISON - Single split R2 (Step 11) vs CV R2 (Step 12)
A small difference means the model is stable and trustworthy

---


Hourly GHI

| Model | Step 3 R2 | Step 4 CV R2 | Difference |
|---|---|---|---|
| RF | 0.9640 | 0.9652 | 0.0012  cv is ok. |
| XGBoost | 0.9632 | 0.9648 | 0.0016  cv is ok. |


Hourly DNI

| Model | Step 3 R2 | Step 4 CV R2 | Difference |
|---|---|---|---|
| RF | 0.9510 | 0.9517 | 0.0007  cv is ok. |
| XGBoost | 0.9490 | 0.9495 | 0.0005  cv is ok. |


Daily GHI

| Model | Step 3 R2 | Step 4 CV R2 | Difference |
|---|---|---|---|
| RF | 0.9994 | 0.9995 | 0.0001  cv is ok. |
| XGBoost | 0.9989 | 0.9991 | 0.0002  cv is ok. |


Daily DNI

| Model | Step 3 R2 | Step 4 CV R2 | Difference |
|---|---|---|---|
| RF | 0.9645 | 0.9658 | 0.0013  cv is ok. |
| XGBoost | 0.9613 | 0.9619 | 0.0006  cv is ok. |



## Step 7 done.

cv_results dictionary holds all cross-validation scores.
Ready for Step 8 - SHAP feature importance analysis.

Computing SHAP values for all models...


Model: RF

**SHAP tables for each experiment:**




**Hourly GHI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Solar Zenith Angle (z) | 240.2905 |
| Cloud Type (0-9) | 67.9265 |
| Humidity (H) | 14.9013 |
| Precipitable Water (PW) | 10.5253 |
| Temperature (T) | 6.8807 |
| Wind Speed (W) | 2.5589 |
| Declination Angle (delta) | 2.2065 |
| Wind Direction (WD) | 1.5263 |
| Pressure (P) | 1.4545 |
| Ozone (O) | 1.3422 |



**SHAP tables for each experiment:**




**Hourly DNI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Solar Zenith Angle (z) | 209.5281 |
| Cloud Type (0-9) | 143.0296 |
| Precipitable Water (PW) | 23.2606 |
| Humidity (H) | 21.4014 |
| Temperature (T) | 8.8041 |
| Declination Angle (delta) | 8.5525 |
| Wind Speed (W) | 3.8602 |
| Wind Direction (WD) | 2.2832 |
| Ozone (O) | 2.1950 |
| Pressure (P) | 2.0121 |



**SHAP tables for each experiment:**




**Daily GHI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Clearness Index (KT) | 1.3669 |
| Declination Angle (delta) | 0.9496 |
| Avg Temperature | 0.0025 |
| Avg Pressure | 0.0015 |
| Avg Wind Speed | 0.0013 |
| Avg Humidity | 0.0012 |



**SHAP tables for each experiment:**




**Daily DNI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Clearness Index (KT) | 2.5807 |
| Declination Angle (delta) | 0.1464 |
| Avg Temperature | 0.1371 |
| Avg Pressure | 0.0394 |
| Avg Humidity | 0.0298 |
| Avg Wind Speed | 0.0292 |




Model: XGBoost

**SHAP tables for each experiment:**




**Hourly GHI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Solar Zenith Angle (z) | 240.8970 |
| Cloud Type (0-9) | 64.6177 |
| Precipitable Water (PW) | 14.8784 |
| Humidity (H) | 13.1925 |
| Temperature (T) | 12.1343 |
| Declination Angle (delta) | 4.7931 |
| Wind Speed (W) | 3.3388 |
| Pressure (P) | 2.9584 |
| Wind Direction (WD) | 2.6088 |
| Ozone (O) | 2.5961 |



**SHAP tables for each experiment:**




**Hourly DNI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Solar Zenith Angle (z) | 211.2382 |
| Cloud Type (0-9) | 142.4192 |
| Precipitable Water (PW) | 27.9768 |
| Humidity (H) | 18.3297 |
| Temperature (T) | 14.1389 |
| Declination Angle (delta) | 9.5863 |
| Wind Speed (W) | 5.3013 |
| Ozone (O) | 3.8312 |
| Pressure (P) | 3.0225 |
| Wind Direction (WD) | 2.9727 |



**SHAP tables for each experiment:**




**Daily GHI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Clearness Index (KT) | 1.3658 |
| Declination Angle (delta) | 0.9616 |
| Avg Temperature | 0.0094 |
| Avg Pressure | 0.0046 |
| Avg Humidity | 0.0046 |
| Avg Wind Speed | 0.0039 |



**SHAP tables for each experiment:**




**Daily DNI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Clearness Index (KT) | 2.5876 |
| Declination Angle (delta) | 0.1653 |
| Avg Temperature | 0.1485 |
| Avg Humidity | 0.0694 |
| Avg Pressure | 0.0600 |
| Avg Wind Speed | 0.0573 |



SHAP values computed for all models.



## Step 8 done. SHAP plots saved as step8_shap_<model>.png



**Key findings from your SHAP analysis:**



**RF:**


| Metric | Value |
|---|---|
| Hourly GHI   - most important feature | Solar Zenith Angle (z) |
| Hourly DNI   - most important feature | Solar Zenith Angle (z) |
| Daily GHI    - most important feature | Clearness Index (KT) |
| Daily DNI    - most important feature | Clearness Index (KT) |



**XGBoost:**


| Metric | Value |
|---|---|
| Hourly GHI   - most important feature | Solar Zenith Angle (z) |
| Hourly DNI   - most important feature | Solar Zenith Angle (z) |
| Daily GHI    - most important feature | Clearness Index (KT) |
| Daily DNI    - most important feature | Clearness Index (KT) |

