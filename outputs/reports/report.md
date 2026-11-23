# Console Output Report

Console output is being saved to: c:\Users\ahmet\Desktop\solar_radiation_framework_v13\outputs\logs\output.txt


---


## STEP 1 starts


---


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
| See | nummbe |  |  |
| Row | : 8 | rows per year | (365*24) |
| Col | ns   : | features) |  |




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


|  | GHI | DNI | Temperature | Relative Humidity | Pressure | Wind Speed | Solar Zenith Angle | Cloud Type |
|---|---|---|---|---|---|---|---|---|
| count | 87672.00 | 87672.00 | 87672.00 | 87672.00 | 87672.00 | 87672.00 | 87672.00 | 87672.00 |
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




**5 sample datetime values are:**


| 0 | 2015-01-01 00:00:00 |
|---|---|
| 1 | 2015-01-01 01:00:00 |
| 2 | 2015-01-01 02:00:00 |
| 3 | 2015-01-01 03:00:00 |
| 4 | 2015-01-01 04:00:00 |



Time-series plots use a single year only: 2024  (8784 hourly rows)

c:\Users\ahmet\Desktop\solar_radiation_framework_v13\main.py:164: UserWarning: FigureCanvasAgg is non-interactive, and thus cannot be shown
plt.show()


---


## STEP 1 finished.


---




---


## STEP 2 starts. New features are calculated and plotted


---



| Metric | Value |
|---|---|
| Calculate Delta | delta = 23.45 * sin( (360/365) * (284 + n) ) |
| Minimum value | -23.45°  (around Dec 21) |
| Maximum value | 23.45°  (around Jun 21) |
| Value on Jan 1 | -23.01° |



**Calculating cos(zenith) and Ho_hourly for each hour:**


| Metric | Value |
|---|---|
| KT close to 1 means | Very clear sky or little cloud |
| KT close to 0 means | Heavily overcast, most sunlight blocked |




**KT calculation formulas:**


| No | Formula | Expalanation |
|---|---|---|
| Formula 1 | Gsc = 1367 | solar constant in W/m2 |
| Formula 2 | cos(zenith) = cos(Solar Zenith Angle) | angle penalty for low sun |
| Formula 3 | Ho_hourly   = Gsc * (1 + 0.033 * cos(360 * n / 365)) * cos(zenith) | # Hourly extraterrestrial irradiance (W/m2) |
| Formula 4 | GHI_daily_Wh  = sum(GHI) | Hourly GHI summed over 24 hours (Wh/m2) |
| Formula 5 | Ho_daily_Wh   = sum(Ho_hourly) | Hourly Ho summed over 24 hours (Wh/m2) |
| Formula 6 | delta0 = first delta value of the day | Declination angle at the start of the day (degrees) |
| Formula 7 | KT = GHI_daily_kWh / Ho_daily_kWh | Clearness index (dimensionless) |



**Min-Max-Mean (KT) Values:**


| Metric | Value |
|---|---|
| Number of days | 3653 |
| KT minimum | 0.028  (heavily overcast day) |
| KT maximum | 0.795  (very clear day) |
| KT annual mean | 0.533 |


### Min-Max-Mean (KT) Values

| Metric         |    Value | Condition / Context   |
|----------------|----------|-----------------------|

| \| Number of days \| 3653 | \| Total days processed | \| |
|---|---|---|
| \| KT minimum     \|    0 | .028 \| Heavily overcast day | \| |
| \| KT maximum     \|    0 | .795 \| Very clear day | \| |
| \| KT annual mean \|    0 | .533 \| Yearly average | \| |



**Sample of calculated KT values of daily table (first 5 days):**


| Year | Month | Day | delta | GHI_daily_kWh | Ho_daily_kWh | KT | delta |
|---|---|---|---|---|---|---|---|
| 2015 | 1 | 1 | -23.012 | 1.292 | 5.593 | 0.231 | -23.012 |
| 2015 | 1 | 2 | -22.931 | 2.516 | 5.608 | 0.449 | -22.931 |
| 2015 | 1 | 3 | -22.843 | 2.137 | 5.623 | 0.380 | -22.843 |
| 2015 | 1 | 4 | -22.748 | 2.930 | 5.641 | 0.519 | -22.748 |
| 2015 | 1 | 5 | -22.647 | 3.895 | 5.660 | 0.688 | -22.647 |




**New Columns and DataFrames after New Feature calculations:**


| Metric | Value |
|---|---|
| Two new columns added to hourly  df | delta, day_of_year, cos_zenith, Ho_hourly |
| One new dataframe produced | daily0  (3653 rows, one per day across all years) |
| Daily0 data frame is produced. It contains | GHI_daily_kWh, Ho_daily_kWh, KT, delta |


c:\Users\ahmet\Desktop\solar_radiation_framework_v13\main.py:365: UserWarning: FigureCanvasAgg is non-interactive, and thus cannot be shown
plt.show()


---


## STEP 2  finished


---




**All HOURLY columns in (df) df:**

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



**All DAILY columns in (daily0) df:**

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



---


## STEP 3 starts


---



| Metric | Value |
|---|---|
| sunrise | 11 |
| sunset | 23 |


**Hourly Dataset Preparation:**


| Metric | Value |
|---|---|
| Total hourly rows | 87672 |
| Daytime rows (11-23) | 47489 |
| Night rows removed | 40183 |



**## Observe daytime hours for GHI and DNI :**


|  | Year | Month | Day | Hour | GHI | DNI |
|---|---|---|---|---|---|---|
| 11 | 2015 | 1 | 1 | 11 | 0 | 0 |
| 12 | 2015 | 1 | 1 | 12 | 0 | 0 |
| 13 | 2015 | 1 | 1 | 13 | 9 | 0 |
| 14 | 2015 | 1 | 1 | 14 | 61 | 2 |
| 15 | 2015 | 1 | 1 | 15 | 120 | 5 |
| 16 | 2015 | 1 | 1 | 16 | 109 | 1 |
| 17 | 2015 | 1 | 1 | 17 | 216 | 13 |
| 18 | 2015 | 1 | 1 | 18 | 155 | 3 |
| 19 | 2015 | 1 | 1 | 19 | 223 | 24 |
| 20 | 2015 | 1 | 1 | 20 | 203 | 38 |
| 21 | 2015 | 1 | 1 | 21 | 170 | 70 |
| 22 | 2015 | 1 | 1 | 22 | 26 | 1 |
| 23 | 2015 | 1 | 1 | 23 | 0 | 0 |
| 35 | 2015 | 1 | 2 | 11 | 0 | 0 |
| 36 | 2015 | 1 | 2 | 12 | 0 | 0 |
| 37 | 2015 | 1 | 2 | 13 | 24 | 0 |
| 38 | 2015 | 1 | 2 | 14 | 139 | 12 |
| 39 | 2015 | 1 | 2 | 15 | 248 | 43 |
| 40 | 2015 | 1 | 2 | 16 | 384 | 155 |
| 41 | 2015 | 1 | 2 | 17 | 466 | 252 |
| 42 | 2015 | 1 | 2 | 18 | 448 | 358 |
| 43 | 2015 | 1 | 2 | 19 | 372 | 216 |
| 44 | 2015 | 1 | 2 | 20 | 285 | 147 |
| 45 | 2015 | 1 | 2 | 21 | 112 | 16 |
| 46 | 2015 | 1 | 2 | 22 | 38 | 2 |

['CloudType_0', 'CloudType_1', 'CloudType_2', 'CloudType_3', 'CloudType_4', 'CloudType_5', 'CloudType_6', 'CloudType_7', 'CloudType_8', 'CloudType_9']

|  | Year | Month | Day | ... | CloudType_7 | CloudType_8 | CloudType_9 |
|---|---|---|---|---|---|---|---|
| 11 | 2015 | 1 | 1 | ... | 1 | 0 | 0 |
| 12 | 2015 | 1 | 1 | ... | 0 | 0 | 0 |
| 13 | 2015 | 1 | 1 | ... | 1 | 0 | 0 |
| 14 | 2015 | 1 | 1 | ... | 1 | 0 | 0 |
| 15 | 2015 | 1 | 1 | ... | 0 | 0 | 0 |
| ... | ... | ... | ... | ... | ... | ... | ... |
| 87667 | 2024 | 12 | 31 | ... | 0 | 0 | 0 |
| 87668 | 2024 | 12 | 31 | ... | 0 | 0 | 0 |
| 87669 | 2024 | 12 | 31 | ... | 0 | 0 | 0 |
| 87670 | 2024 | 12 | 31 | ... | 0 | 0 | 0 |
| 87671 | 2024 | 12 | 31 | ... | 0 | 0 | 0 |


[47489 rows x 45 columns]

**## All feature columns (16 total):**

1. Temperature

2. Wind Speed

3. delta

4. Solar Zenith Angle

5. Pressure

6. Relative Humidity

7. CloudType_0

8. CloudType_1

9. CloudType_2

10. CloudType_3

11. CloudType_4

12. CloudType_5

13. CloudType_6

14. CloudType_7

15. CloudType_8

16. CloudType_9


**## All target columns (2 total):**

1. GHI (target for GHI model)
2. DNI (target for DNI model)



**Summary statistics for daytime dataframe (min / mean / max):**


|  | T | W | delta | z | P | H | Cloud Type | GHI | DNI |
|---|---|---|---|---|---|---|---|---|---|
| min | -4.8 | 0.1 | -23.4 | 8.9 | 992.0 | 26.4 | 0.0 | 0.0 | 0.0 |
| mean | 22.7 | 3.2 | -0.0 | 58.1 | 1016.3 | 75.6 | 2.8 | 362.9 | 376.3 |
| max | 38.2 | 18.8 | 23.4 | 108.6 | 1041.0 | 100.0 | 9.0 | 1053.0 | 1045.0 |



**Number of sets after split (80% train / 20% test):**


| Metric | Value |
|---|---|
| GHI - Training rows | 37991 |
| GHI - Testing rows | 9498 |
| DNI - Training rows | 37991 |
| DNI - Testing rows | 9498 |


Split preparation is done. Ready for model training


**New variables that are filled with %80/%20 train/test data:**


| Metric | Value |
|---|---|
| GHI variables | X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test |
| DNI variables | X_dni_train, X_dni_test, y_dni_train, y_dni_test |
| Feature X matrix shape | (47489, 16) |




**Dataset summary table:**


| Metric | Value |
|---|---|
| Total hourly rows | 87672 |
| Daytime rows (11-23) | 47489 |
| Night rows removed | 40183 |
| Feature columns | 16 |
| GHI train rows | 37991 |
| GHI test rows | 9498 |
| DNI train rows | 37991 |
| DNI test rows | 9498 |

Feature matrix shape 47489 rows x 16 cols


---

###STEP 3  finished.

---





---


## STEP 4  starts


---



**Hourly to Daily Aggregation Procedure:**

Preview of df (first 50 rows) before daily aggregation - checking night values are present:

|  | Year | Month | Day | Hour | GHI | DNI |
|---|---|---|---|---|---|---|
| 0 | 2015 | 1 | 1 | 0 | 0 | 0 |
| 1 | 2015 | 1 | 1 | 1 | 0 | 0 |
| 2 | 2015 | 1 | 1 | 2 | 0 | 0 |
| 3 | 2015 | 1 | 1 | 3 | 0 | 0 |
| 4 | 2015 | 1 | 1 | 4 | 0 | 0 |
| 5 | 2015 | 1 | 1 | 5 | 0 | 0 |
| 6 | 2015 | 1 | 1 | 6 | 0 | 0 |
| 7 | 2015 | 1 | 1 | 7 | 0 | 0 |
| 8 | 2015 | 1 | 1 | 8 | 0 | 0 |
| 9 | 2015 | 1 | 1 | 9 | 0 | 0 |
| 10 | 2015 | 1 | 1 | 10 | 0 | 0 |
| 11 | 2015 | 1 | 1 | 11 | 0 | 0 |
| 12 | 2015 | 1 | 1 | 12 | 0 | 0 |
| 13 | 2015 | 1 | 1 | 13 | 9 | 0 |
| 14 | 2015 | 1 | 1 | 14 | 61 | 2 |
| 15 | 2015 | 1 | 1 | 15 | 120 | 5 |
| 16 | 2015 | 1 | 1 | 16 | 109 | 1 |
| 17 | 2015 | 1 | 1 | 17 | 216 | 13 |
| 18 | 2015 | 1 | 1 | 18 | 155 | 3 |
| 19 | 2015 | 1 | 1 | 19 | 223 | 24 |
| 20 | 2015 | 1 | 1 | 20 | 203 | 38 |
| 21 | 2015 | 1 | 1 | 21 | 170 | 70 |
| 22 | 2015 | 1 | 1 | 22 | 26 | 1 |
| 23 | 2015 | 1 | 1 | 23 | 0 | 0 |
| 24 | 2015 | 1 | 2 | 0 | 0 | 0 |
| 25 | 2015 | 1 | 2 | 1 | 0 | 0 |
| 26 | 2015 | 1 | 2 | 2 | 0 | 0 |
| 27 | 2015 | 1 | 2 | 3 | 0 | 0 |
| 28 | 2015 | 1 | 2 | 4 | 0 | 0 |
| 29 | 2015 | 1 | 2 | 5 | 0 | 0 |
| 30 | 2015 | 1 | 2 | 6 | 0 | 0 |
| 31 | 2015 | 1 | 2 | 7 | 0 | 0 |
| 32 | 2015 | 1 | 2 | 8 | 0 | 0 |
| 33 | 2015 | 1 | 2 | 9 | 0 | 0 |
| 34 | 2015 | 1 | 2 | 10 | 0 | 0 |
| 35 | 2015 | 1 | 2 | 11 | 0 | 0 |
| 36 | 2015 | 1 | 2 | 12 | 0 | 0 |
| 37 | 2015 | 1 | 2 | 13 | 24 | 0 |
| 38 | 2015 | 1 | 2 | 14 | 139 | 12 |
| 39 | 2015 | 1 | 2 | 15 | 248 | 43 |
| 40 | 2015 | 1 | 2 | 16 | 384 | 155 |
| 41 | 2015 | 1 | 2 | 17 | 466 | 252 |
| 42 | 2015 | 1 | 2 | 18 | 448 | 358 |
| 43 | 2015 | 1 | 2 | 19 | 372 | 216 |
| 44 | 2015 | 1 | 2 | 20 | 285 | 147 |
| 45 | 2015 | 1 | 2 | 21 | 112 | 16 |
| 46 | 2015 | 1 | 2 | 22 | 38 | 2 |
| 47 | 2015 | 1 | 2 | 23 | 0 | 0 |
| 48 | 2015 | 1 | 3 | 0 | 0 | 0 |
| 49 | 2015 | 1 | 3 | 1 | 0 | 0 |



| Metric | Value |
|---|---|
| GHI & DNI | Summed (total energy) |
| Temperature & Wind | Averaged |


**Properties of prepared daily dataset:**

Total days in dataset : 3653     (one row per day)

**All column names in DAILY data frame (daily):**

1. Year
2. Month
3. Day
4. GHI_daily_Wh
5. DNI_daily_Wh
6. Ho_daily_Wh
7. delta
8. T_avg
9. W_avg
10. P_avg
11. H_avg


**List column names for daily model:**

1. T_avg
2. W_avg
3. delta
4. P_avg
5. H_avg
6. KT

**List column names for daily model:**

1. GHI_daily_kWh (target for GHI model)
2. DNI_daily_kWh (target for DNI model)

**Summary statistics for daily dataframe (min / mean / max):**


|  | T_avg | W_avg | delta | P_avg | H_avg | KT | GHI | DNI |
|---|---|---|---|---|---|---|---|---|
| min | -0.99 | 0.72 | -23.45 | 998.04 | 41.72 | 0.03 | 0.23 | 0.00 |
| mean | 21.56 | 3.18 | -0.02 | 1016.18 | 81.24 | 0.53 | 4.73 | 4.91 |
| max | 33.28 | 11.84 | 23.45 | 1038.33 | 99.94 | 0.80 | 8.57 | 10.58 |




**Dataset split (80% train / 20% test):**


| Metric | Value |
|---|---|
| GHI daily - Training days | 2922 |
| GHI daily - Testing days | 731 |
| DNI daily - Training days | 2922 |
| DNI daily - Testing days | 731 |



**First 5 rows of the daily feature table:**


| T_avg | W_avg | delta | P_avg | H_avg | KT | GHI_daily_kWh | DNI_daily_kWh |
|---|---|---|---|---|---|---|---|
| 10.933 | 4.333 | -23.012 | 1024.625 | 88.735 | 0.231 | 1.292 | 0.157 |
| 16.246 | 3.929 | -22.931 | 1020.042 | 93.648 | 0.449 | 2.516 | 1.201 |
| 19.446 | 4.254 | -22.843 | 1015.750 | 98.609 | 0.380 | 2.137 | 0.795 |
| 15.858 | 4.254 | -22.748 | 1021.333 | 88.463 | 0.519 | 2.930 | 2.750 |
| 8.771 | 4.867 | -22.647 | 1032.375 | 71.889 | 0.688 | 3.895 | 5.844 |



**Daily dataset summary table:**


| Metric | Value |
|---|---|
| Total daily rows | 3653 |
| Feature columns | 6 |
| GHI train days | 2922 |
| GHI test days | 731 |
| DNI train days | 2922 |
| DNI test days | 731 |

Feature matrix shape 3653 rows x 6 cols


## Step 4 done. Ready for model training in Step 5.

New variables (X_ghi_d_train, X_ghi_d_test etc.) added to memory for daily model training and testing:
Feature matrix shape : (3653, 6)


---

# STEP 4 finished

---




---


## STEP 5 starts


---



**Training all models on all four experiments:**



---


| Metric | Value |
|---|---|
| Experiment | Hourly GHI |
| Train rows | 37991    Test rows : 9498 |


---


| Model | R2 | MAE | MSE | RMSE | MASE |
|---|---|---|---|---|---|
| LR | 0.8442 | 90.1649 | 13238.0407 | 115.0567 | 0.2735 |
| DT | 0.8763 | 57.3890 | 10516.4943 | 102.5500 | 0.1741 |
| RF | 0.9365 | 42.2765 | 5397.5616 | 73.4681 | 0.1282 |
| GBM | 0.9272 | 50.1327 | 6191.0876 | 78.6835 | 0.1520 |
| XGBoost | 0.9375 | 43.2935 | 5309.9341 | 72.8693 | 0.1313 |
| k-NN | 0.9204 | 53.3352 | 6766.3937 | 82.2581 | 0.1618 |
| Hybrid_1 | 0.9344 | 46.3742 | 5575.9177 | 74.6721 | 0.1406 |
| Hybrid_2 | 0.9384 | 42.5694 | 5234.6946 | 72.3512 | 0.1291 |
| Hybrid_3 | 0.9403 | 41.7589 | 5076.2316 | 71.2477 | 0.1267 |


Best model for Hourly GHI : Hybrid_3  (R2 = 0.9403)


---


| Metric | Value |
|---|---|
| Experiment | Hourly DNI |
| Train rows | 37991    Test rows : 9498 |


---


| Model | R2 | MAE | MSE | RMSE | MASE |
|---|---|---|---|---|---|
| LR | 0.7661 | 136.1303 | 27852.0983 | 166.8895 | 0.3541 |
| DT | 0.8302 | 88.4573 | 20220.1679 | 142.1976 | 0.2301 |
| RF | 0.9145 | 66.7275 | 10178.1168 | 100.8867 | 0.1735 |
| GBM | 0.9045 | 75.7713 | 11378.7427 | 106.6712 | 0.1971 |
| XGBoost | 0.9131 | 68.1268 | 10347.0527 | 101.7205 | 0.1772 |
| k-NN | 0.8944 | 75.0985 | 12582.8111 | 112.1731 | 0.1953 |
| Hybrid_1 | 0.9117 | 70.4598 | 10517.3528 | 102.5541 | 0.1833 |
| Hybrid_2 | 0.9166 | 66.3236 | 9935.3127 | 99.6760 | 0.1725 |
| Hybrid_3 | 0.9175 | 65.6307 | 9820.5799 | 99.0988 | 0.1707 |


Best model for Hourly DNI : Hybrid_3  (R2 = 0.9175)


---


| Metric | Value |
|---|---|
| Experiment | Daily GHI |
| Train rows | 2922    Test rows : 731 |


---


| Model | R2 | MAE | MSE | RMSE | MASE |
|---|---|---|---|---|---|
| LR | 0.9602 | 0.3145 | 0.1596 | 0.3995 | 0.1370 |
| DT | 0.9975 | 0.0749 | 0.0101 | 0.1003 | 0.0326 |
| RF | 0.9994 | 0.0352 | 0.0023 | 0.0476 | 0.0153 |
| GBM | 0.9986 | 0.0555 | 0.0057 | 0.0757 | 0.0242 |
| XGBoost | 0.9989 | 0.0484 | 0.0043 | 0.0654 | 0.0211 |
| k-NN | 0.9753 | 0.2413 | 0.0993 | 0.3152 | 0.1051 |
| Hybrid_1 | 0.9990 | 0.0475 | 0.0041 | 0.0641 | 0.0207 |
| Hybrid_2 | 0.9995 | 0.0333 | 0.0020 | 0.0446 | 0.0145 |
| Hybrid_3 | 0.9995 | 0.0314 | 0.0018 | 0.0426 | 0.0137 |


Best model for Daily GHI : Hybrid_2  (R2 = 0.9995)


---


| Metric | Value |
|---|---|
| Experiment | Daily DNI |
| Train rows | 2922    Test rows : 731 |


---


| Model | R2 | MAE | MSE | RMSE | MASE |
|---|---|---|---|---|---|
| LR | 0.9046 | 0.7431 | 0.8682 | 0.9318 | 0.2128 |
| DT | 0.9396 | 0.5446 | 0.5497 | 0.7414 | 0.1559 |
| RF | 0.9682 | 0.3880 | 0.2891 | 0.5376 | 0.1111 |
| GBM | 0.9694 | 0.3892 | 0.2786 | 0.5279 | 0.1114 |
| XGBoost | 0.9647 | 0.4122 | 0.3210 | 0.5666 | 0.1180 |
| k-NN | 0.9276 | 0.6340 | 0.6584 | 0.8114 | 0.1815 |
| Hybrid_1 | 0.9695 | 0.3883 | 0.2778 | 0.5270 | 0.1112 |
| Hybrid_2 | 0.9697 | 0.3854 | 0.2754 | 0.5248 | 0.1104 |
| Hybrid_3 | 0.9698 | 0.3853 | 0.2753 | 0.5246 | 0.1103 |


Best model for Daily DNI : Hybrid_3  (R2 = 0.9698)
HOURLY-ONLY METRICS TABLE (rows = models, columns = metric-target, GHI-h & DNI-h):

| Model | R2-GHI-h | R2-DNI-h | MAE-GHI-h | MAE-DNI-h | MSE-GHI-h | MSE-DNI-h | RMSE-GHI-h | RMSE-DNI-h | MASE-GHI-h | MASE-DNI-h |
|---|---|---|---|---|---|---|---|---|---|---|
| LR | 0.844 | 0.766 | 90.165 | 136.130 | 13238.041 | 27852.098 | 115.057 | 166.890 | 0.274 | 0.354 |
| DT | 0.876 | 0.830 | 57.389 | 88.457 | 10516.494 | 20220.168 | 102.550 | 142.198 | 0.174 | 0.230 |
| RF | 0.936 | 0.914 | 42.276 | 66.728 | 5397.562 | 10178.117 | 73.468 | 100.887 | 0.128 | 0.174 |
| GBM | 0.927 | 0.904 | 50.133 | 75.771 | 6191.088 | 11378.743 | 78.684 | 106.671 | 0.152 | 0.197 |
| XGBoost | 0.938 | 0.913 | 43.294 | 68.127 | 5309.934 | 10347.053 | 72.869 | 101.720 | 0.131 | 0.177 |
| k-NN | 0.920 | 0.894 | 53.335 | 75.098 | 6766.394 | 12582.811 | 82.258 | 112.173 | 0.162 | 0.195 |
| Hybrid_1 | 0.934 | 0.912 | 46.374 | 70.460 | 5575.918 | 10517.353 | 74.672 | 102.554 | 0.141 | 0.183 |
| Hybrid_2 | 0.938 | 0.917 | 42.569 | 66.324 | 5234.695 | 9935.313 | 72.351 | 99.676 | 0.129 | 0.172 |
| Hybrid_3 | 0.940 | 0.918 | 41.759 | 65.631 | 5076.232 | 9820.580 | 71.248 | 99.099 | 0.127 | 0.171 |

DAILY-ONLY METRICS TABLE (rows = models, columns = metric-target, GHI-d & DNI-d):

| Model | R2-GHI-d | R2-DNI-d | MAE-GHI-d | MAE-DNI-d | MSE-GHI-d | MSE-DNI-d | RMSE-GHI-d | RMSE-DNI-d | MASE-GHI-d | MASE-DNI-d |
|---|---|---|---|---|---|---|---|---|---|---|
| LR | 0.960 | 0.905 | 0.314 | 0.743 | 0.160 | 0.868 | 0.400 | 0.932 | 0.137 | 0.213 |
| DT | 0.998 | 0.940 | 0.075 | 0.545 | 0.010 | 0.550 | 0.100 | 0.741 | 0.033 | 0.156 |
| RF | 0.999 | 0.968 | 0.035 | 0.388 | 0.002 | 0.289 | 0.048 | 0.538 | 0.015 | 0.111 |
| GBM | 0.999 | 0.969 | 0.056 | 0.389 | 0.006 | 0.279 | 0.076 | 0.528 | 0.024 | 0.111 |
| XGBoost | 0.999 | 0.965 | 0.048 | 0.412 | 0.004 | 0.321 | 0.065 | 0.567 | 0.021 | 0.118 |
| k-NN | 0.975 | 0.928 | 0.241 | 0.634 | 0.099 | 0.658 | 0.315 | 0.811 | 0.105 | 0.182 |
| Hybrid_1 | 0.999 | 0.970 | 0.048 | 0.388 | 0.004 | 0.278 | 0.064 | 0.527 | 0.021 | 0.111 |
| Hybrid_2 | 1.000 | 0.970 | 0.033 | 0.385 | 0.002 | 0.275 | 0.045 | 0.525 | 0.014 | 0.110 |
| Hybrid_3 | 1.000 | 0.970 | 0.031 | 0.385 | 0.002 | 0.275 | 0.043 | 0.525 | 0.014 | 0.110 |



---


## STEP 6 starts


---



**10-Fold Cross-Validation Results:**

(Each score is the average across 10 independent folds)


---


| Metric | Value |
|---|---|
| Experiment | Hourly GHI   \|   Total rows : 47489 |
| Each fold | ~4748 rows for testing, ~42741 rows for training |


---


| Model | CV R2 | CV MAE | CV RMSE |
|---|---|---|---|
| LR | 0.8440 | 90.0053 | 114.9629  (±0.0053) |
| DT | 0.8749 | 56.8149 | 102.9486  (±0.0063) |
| RF | 0.9358 | 42.2716 | 73.7664  (±0.0021) |
| GBM | 0.9263 | 50.3072 | 78.9991  (±0.0029) |
| XGBoost | 0.9364 | 43.2623 | 73.3847  (±0.0021) |
| k-NN | 0.9212 | 52.8222 | 81.7142  (±0.0027) |
| Hybrid_1 | 0.9325 | 47.0339 | 75.6266  (±0.0027) |
| Hybrid_2 | 0.9366 | 43.4365 | 73.2938  (±0.0023) |
| Hybrid_3 | 0.9379 | 42.7267 | 72.5273  (±0.0022) |


Best model : Hybrid_3  (CV R2 = 0.9379  ± 0.0022)


---


| Metric | Value |
|---|---|
| Experiment | Hourly DNI   \|   Total rows : 47489 |
| Each fold | ~4748 rows for testing, ~42741 rows for training |


---


| Model | CV R2 | CV MAE | CV RMSE |
|---|---|---|---|
| LR | 0.7622 | 136.8051 | 168.2783  (±0.0033) |
| DT | 0.8353 | 86.6537 | 140.0210  (±0.0068) |
| RF | 0.9156 | 65.8674 | 100.2382  (±0.0028) |
| GBM | 0.9033 | 75.9619 | 107.3048  (±0.0031) |
| XGBoost | 0.9146 | 67.4512 | 100.8250  (±0.0029) |
| k-NN | 0.8958 | 74.3908 | 111.4058  (±0.0037) |
| Hybrid_1 | 0.9099 | 71.5122 | 103.5524  (±0.0031) |
| Hybrid_2 | 0.9156 | 67.4127 | 100.2288  (±0.0030) |
| Hybrid_3 | 0.9168 | 66.6460 | 99.5229  (±0.0029) |


Best model : Hybrid_3  (CV R2 = 0.9168  ± 0.0029)


---


| Metric | Value |
|---|---|
| Experiment | Daily GHI   \|   Total rows : 3653 |
| Each fold | ~365 rows for testing, ~3288 rows for training |


---


| Model | CV R2 | CV MAE | CV RMSE |
|---|---|---|---|
| LR | 0.9595 | 0.3118 | 0.3938  (±0.0022) |
| DT | 0.9977 | 0.0683 | 0.0933  (±0.0003) |
| RF | 0.9995 | 0.0335 | 0.0444  (±0.0000) |
| GBM | 0.9987 | 0.0525 | 0.0704  (±0.0001) |
| XGBoost | 0.9991 | 0.0448 | 0.0595  (±0.0001) |
| k-NN | 0.9741 | 0.2390 | 0.3145  (±0.0023) |
| Hybrid_1 | 0.9991 | 0.0445 | 0.0600  (±0.0001) |
| Hybrid_2 | 0.9995 | 0.0314 | 0.0418  (±0.0000) |
| Hybrid_3 | 0.9996 | 0.0299 | 0.0396  (±0.0000) |


Best model : Hybrid_3  (CV R2 = 0.9996  ± 0.0)


---


| Metric | Value |
|---|---|
| Experiment | Daily DNI   \|   Total rows : 3653 |
| Each fold | ~365 rows for testing, ~3288 rows for training |


---


| Model | CV R2 | CV MAE | CV RMSE |
|---|---|---|---|
| LR | 0.9029 | 0.7488 | 0.9322  (±0.0067) |
| DT | 0.9372 | 0.5428 | 0.7486  (±0.0072) |
| RF | 0.9658 | 0.4064 | 0.5526  (±0.0034) |
| GBM | 0.9676 | 0.4032 | 0.5381  (±0.0037) |
| XGBoost | 0.9619 | 0.4320 | 0.5826  (±0.0050) |
| k-NN | 0.9275 | 0.6222 | 0.8047  (±0.0068) |
| Hybrid_1 | 0.9676 | 0.4020 | 0.5377  (±0.0036) |
| Hybrid_2 | 0.9678 | 0.3995 | 0.5364  (±0.0035) |
| Hybrid_3 | 0.9677 | 0.4002 | 0.5369  (±0.0035) |


Best model : Hybrid_2  (CV R2 = 0.9678  ± 0.0035)


---

COMPARISON - Single split R2 (STEP 5) vs CV R2 (STEP 7)
A small difference means the model is stable and trustworthy

---


Hourly GHI

| Model | Step 5 R2 | Step 7 CV R2 | CV Std | Difference |
|---|---|---|---|---|
| LR | 0.8442 | 0.8440 | 0.0053 | 0.0002  cv is ok. |
| DT | 0.8763 | 0.8749 | 0.0063 | 0.0014  cv is ok. |
| RF | 0.9365 | 0.9358 | 0.0021 | 0.0007  cv is ok. |
| GBM | 0.9272 | 0.9263 | 0.0029 | 0.0009  cv is ok. |
| XGBoost | 0.9375 | 0.9364 | 0.0021 | 0.0011  cv is ok. |
| k-NN | 0.9204 | 0.9212 | 0.0027 | 0.0008  cv is ok. |
| Hybrid_1 | 0.9344 | 0.9325 | 0.0027 | 0.0019  cv is ok. |
| Hybrid_2 | 0.9384 | 0.9366 | 0.0023 | 0.0018  cv is ok. |
| Hybrid_3 | 0.9403 | 0.9379 | 0.0022 | 0.0024  cv is ok. |


Hourly DNI

| Model | Step 5 R2 | Step 7 CV R2 | CV Std | Difference |
|---|---|---|---|---|
| LR | 0.7661 | 0.7622 | 0.0033 | 0.0039  cv is ok. |
| DT | 0.8302 | 0.8353 | 0.0068 | 0.0051  cv is ok. |
| RF | 0.9145 | 0.9156 | 0.0028 | 0.0011  cv is ok. |
| GBM | 0.9045 | 0.9033 | 0.0031 | 0.0012  cv is ok. |
| XGBoost | 0.9131 | 0.9146 | 0.0029 | 0.0015  cv is ok. |
| k-NN | 0.8944 | 0.8958 | 0.0037 | 0.0014  cv is ok. |
| Hybrid_1 | 0.9117 | 0.9099 | 0.0031 | 0.0018  cv is ok. |
| Hybrid_2 | 0.9166 | 0.9156 | 0.0030 | 0.0010  cv is ok. |
| Hybrid_3 | 0.9175 | 0.9168 | 0.0029 | 0.0007  cv is ok. |


Daily GHI

| Model | Step 5 R2 | Step 7 CV R2 | CV Std | Difference |
|---|---|---|---|---|
| LR | 0.9602 | 0.9595 | 0.0022 | 0.0007  cv is ok. |
| DT | 0.9975 | 0.9977 | 0.0003 | 0.0002  cv is ok. |
| RF | 0.9994 | 0.9995 | 0.0000 | 0.0001  cv is ok. |
| GBM | 0.9986 | 0.9987 | 0.0001 | 0.0001  cv is ok. |
| XGBoost | 0.9989 | 0.9991 | 0.0001 | 0.0002  cv is ok. |
| k-NN | 0.9753 | 0.9741 | 0.0023 | 0.0012  cv is ok. |
| Hybrid_1 | 0.9990 | 0.9991 | 0.0001 | 0.0001  cv is ok. |
| Hybrid_2 | 0.9995 | 0.9995 | 0.0000 | 0.0000  cv is ok. |
| Hybrid_3 | 0.9995 | 0.9996 | 0.0000 | 0.0001  cv is ok. |


Daily DNI

| Model | Step 5 R2 | Step 7 CV R2 | CV Std | Difference |
|---|---|---|---|---|
| LR | 0.9046 | 0.9029 | 0.0067 | 0.0017  cv is ok. |
| DT | 0.9396 | 0.9372 | 0.0072 | 0.0024  cv is ok. |
| RF | 0.9682 | 0.9658 | 0.0034 | 0.0024  cv is ok. |
| GBM | 0.9694 | 0.9676 | 0.0037 | 0.0018  cv is ok. |
| XGBoost | 0.9647 | 0.9619 | 0.0050 | 0.0028  cv is ok. |
| k-NN | 0.9276 | 0.9275 | 0.0068 | 0.0001  cv is ok. |
| Hybrid_1 | 0.9695 | 0.9676 | 0.0036 | 0.0019  cv is ok. |
| Hybrid_2 | 0.9697 | 0.9678 | 0.0035 | 0.0019  cv is ok. |
| Hybrid_3 | 0.9698 | 0.9677 | 0.0035 | 0.0021  cv is ok. |



---


## STEP 6.5 - WIDE COMPARISON TABLE (R2 vs CV-R2 for all experiments)


---

Model          R2_h_GHI  CV_R2_h_GHI     R2_h_DNI  CV_R2_h_DNI     R2_d_GHI  CV_R2_d_GHI     R2_d_DNI  CV_R2_d_DNI

---


| LR | 0.8442 | 0.8440 | 0.7661 | 0.7622 | 0.9602 | 0.9595 | 0.9046 | 0.9029 |
|---|---|---|---|---|---|---|---|---|
| DT | 0.8763 | 0.8749 | 0.8302 | 0.8353 | 0.9975 | 0.9977 | 0.9396 | 0.9372 |
| RF | 0.9365 | 0.9358 | 0.9145 | 0.9156 | 0.9994 | 0.9995 | 0.9682 | 0.9658 |
| GBM | 0.9272 | 0.9263 | 0.9045 | 0.9033 | 0.9986 | 0.9987 | 0.9694 | 0.9676 |
| XGBoost | 0.9375 | 0.9364 | 0.9131 | 0.9146 | 0.9989 | 0.9991 | 0.9647 | 0.9619 |
| k-NN | 0.9204 | 0.9212 | 0.8944 | 0.8958 | 0.9753 | 0.9741 | 0.9276 | 0.9275 |
| Hybrid_1 | 0.9344 | 0.9325 | 0.9117 | 0.9099 | 0.9990 | 0.9991 | 0.9695 | 0.9676 |
| Hybrid_2 | 0.9384 | 0.9366 | 0.9166 | 0.9156 | 0.9995 | 0.9995 | 0.9697 | 0.9678 |
| Hybrid_3 | 0.9403 | 0.9379 | 0.9175 | 0.9168 | 0.9995 | 0.9996 | 0.9698 | 0.9677 |

cv_results dictionary holds all cross-validation scores.


---


## STEP 6 ends


---




---


## Step 7 starts


---



Hourly correlation matrix shape: (18, 18)


**Hourly Pearson correlation with the targets:**


|  | GHI | DNI |
|---|---|---|
| T | 0.38 | 0.11 |
| W | -0.10 | -0.11 |
| delta | 0.31 | 0.05 |
| z | -0.80 | -0.38 |
| P | -0.02 | 0.13 |
| H | -0.61 | -0.60 |
| CloudType_0 | 0.30 | 0.66 |
| CloudType_1 | -0.02 | 0.08 |
| CloudType_2 | 0.10 | -0.05 |
| CloudType_3 | -0.11 | -0.27 |
| CloudType_4 | -0.14 | -0.21 |
| CloudType_5 | -0.04 | -0.06 |
| CloudType_6 | -0.19 | -0.27 |
| CloudType_7 | -0.08 | -0.23 |
| CloudType_8 | -0.07 | -0.19 |
| CloudType_9 | -0.11 | -0.11 |
| GHI | 1.00 | 0.77 |
| DNI | 0.77 | 1.00 |

Saved: outputs/plots/Step_7_correlation_hourly.png

Daily correlation matrix shape: (8, 8)


**Daily Pearson correlation with the targets:**


|  | GHI | DNI |
|---|---|---|
| T_avg | 0.42 | -0.02 |
| W_avg | -0.24 | -0.14 |
| delta | 0.60 | 0.08 |
| P_avg | -0.10 | 0.15 |
| H_avg | -0.54 | -0.58 |
| KT | 0.80 | 0.95 |
| GHI | 1.00 | 0.80 |
| DNI | 0.80 | 1.00 |

Saved: outputs/plots/Step_7_correlation_daily.png



---


## Step 7 finished


---




---


## Step 8 starts


---


Computing SHAP values for the best model of each experiment...


Experiment: Hourly GHI  ->  Best model: Hybrid_3 (R2 = 0.9403)

**SHAP table for Hourly GHI experiment:**



**Hourly GHI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Solar Zenith Angle (z) | 184.3546 |
| Cloud Type (0-9) | 100.5923 |
| Humidity (H) | 34.9088 |
| Temperature (T) | 11.8345 |
| Pressure (P) | 4.9052 |
| Wind Speed (W) | 4.7574 |
| Declination Angle (delta) | 4.3011 |




Experiment: Hourly DNI  ->  Best model: Hybrid_3 (R2 = 0.9175)

**SHAP table for Hourly DNI experiment:**



**Hourly DNI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Cloud Type (0-9) | 229.9972 |
| Solar Zenith Angle (z) | 102.1978 |
| Humidity (H) | 48.8050 |
| Declination Angle (delta) | 15.6617 |
| Temperature (T) | 12.5985 |
| Pressure (P) | 7.4733 |
| Wind Speed (W) | 6.5441 |




Experiment: Daily GHI  ->  Best model: Hybrid_2 (R2 = 0.9995)

**SHAP table for Daily GHI experiment:**



**Daily GHI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Clearness Index (KT) | 1.3351 |
| Declination Angle (delta) | 1.0294 |
| Avg Temperature | 0.0033 |
| Avg Humidity | 0.0012 |
| Avg Pressure | 0.0012 |
| Avg Wind Speed | 0.0011 |




Experiment: Daily DNI  ->  Best model: Hybrid_3 (R2 = 0.9698)

**SHAP table for Daily DNI experiment:**



**Daily DNI - features ranked by mean |SHAP|:**


| Feature | Mean \|SHAP\| |
|---|---|
| Clearness Index (KT) | 2.6034 |
| Declination Angle (delta) | 0.1444 |
| Avg Temperature | 0.1420 |
| Avg Pressure | 0.0322 |
| Avg Humidity | 0.0226 |
| Avg Wind Speed | 0.0168 |




| Metric | Value |
|---|---|
| ExactExplainer explainer | 63%\|######3   \| 19/30 [00:00<?, ?it/s] |
| ExactExplainer explainer | 70%\|#######   \| 21/30 [00:10<00:02,  3.25it/s] |
| ExactExplainer explainer | 73%\|#######3  \| 22/30 [00:11<00:03,  2.32it/s] |
| ExactExplainer explainer | 77%\|#######6  \| 23/30 [00:11<00:03,  2.32it/s] |
| ExactExplainer explainer | 80%\|########  \| 24/30 [00:12<00:02,  2.20it/s] |
| ExactExplainer explainer | 83%\|########3 \| 25/30 [00:13<00:02,  2.08it/s] |
| ExactExplainer explainer | 87%\|########6 \| 26/30 [00:13<00:01,  2.07it/s] |
| ExactExplainer explainer | 90%\|######### \| 27/30 [00:13<00:01,  2.17it/s] |
| ExactExplainer explainer | 93%\|#########3\| 28/30 [00:14<00:00,  2.17it/s] |
| ExactExplainer explainer | 97%\|#########6\| 29/30 [00:14<00:00,  2.13it/s] |
| ExactExplainer explainer | 100%\|##########\| 30/30 [00:15<00:00,  2.20it/s] |
| ExactExplainer explainer | 31it [00:15,  2.24it/s] |
| ExactExplainer explainer | 31it [00:15,  1.31s/it] |



**ANALYSIS: Key findings from your SHAP:**



**Hybrid_3:**


| Metric | Value |
|---|---|
| Hourly GHI   - most important feature | Solar Zenith Angle (z) |
| Hourly DNI   - most important feature | Cloud Type (0-9) |
| Daily DNI    - most important feature | Clearness Index (KT) |



**Hybrid_2:**

Daily GHI    - most important feature : Clearness Index (KT)


---


## Step 8 finished


---




---


## Step 8.A starts


---




| Hourly GHI | -> | Winning model: Hybrid_3 |
|---|---|---|
| Feature |  | Mean \|SHAP\| |
| Solar Ze | nith | Angle                204.0495 |
| Cloud Ty | pe | 108.0230 |
| Relative | Hum | idity                  34.1736 |
| Temperat | ure | 9.5756 |
| Pressure |  | 4.2405 |
| delta |  | 4.0295 |
| Wind Spe | ed | 3.5677 |



**Step 8.A summary - winning model and its top-3 SHAP features per experiment:**


| Experiment   | Winner model   | Rank1 feature          |   Rank1 value | Rank2 feature    |   Rank2 value | Rank3 feature   |   Rank3 value |
|--------------|----------------|------------------------|---------------|------------------|---------------|-----------------|---------------|
| Hourly GHI   | Hybrid_3       | Solar Zenith Angle (z) |       204.049 | Cloud Type (0-9) |       108.023 | Humidity (H)    |       34.1736 |


| Hourly DNI | -> | Winning model: Hybrid_3 |
|---|---|---|
| Feature |  | Mean \|SHAP\| |
| Cloud Ty | pe | 237.7945 |
| Solar Ze | nith | Angle                115.9528 |
| Relative | Hum | idity                  52.0912 |
| delta |  | 16.5629 |
| Temperat | ure | 14.0012 |
| Pressure |  | 6.6273 |
| Wind Spe | ed | 5.0380 |



**Step 8.A summary - winning model and its top-3 SHAP features per experiment:**


| Experiment   | Winner model   | Rank1 feature    |   Rank1 value | Rank2 feature          |   Rank2 value | Rank3 feature   |   Rank3 value |
|--------------|----------------|------------------|---------------|------------------------|---------------|-----------------|---------------|
| Hourly DNI   | Hybrid_3       | Cloud Type (0-9) |       237.794 | Solar Zenith Angle (z) |       115.953 | Humidity (H)    |       52.0912 |


| Daily GHI | -> | Winning model: Hybrid_2 |
|---|---|---|
| Feature | Mean \|SHAP\| |  |
| KT | 1.4327 |  |
| delta | 0.9859 |  |
| T_avg | 0.0028 |  |
| W_avg | 0.0012 |  |
| H_avg | 0.0011 |  |
| P_avg | 0.0011 |  |



**Step 8.A summary - winning model and its top-3 SHAP features per experiment:**


| Experiment   | Winner model   | Rank1 feature        |   Rank1 value | Rank2 feature             |   Rank2 value | Rank3 feature   |   Rank3 value |
|--------------|----------------|----------------------|---------------|---------------------------|---------------|-----------------|---------------|
| Daily GHI    | Hybrid_2       | Clearness Index (KT) |        1.4327 | Declination Angle (delta) |        0.9859 | Avg Temperature |        0.0028 |


| Daily DNI | -> | Winning model: Hybrid_3 |
|---|---|---|
| Feature | Mean \|SHAP\| |  |
| KT | 2.6875 |  |
| T_avg | 0.1436 |  |
| delta | 0.1325 |  |
| P_avg | 0.0302 |  |
| H_avg | 0.0207 |  |
| W_avg | 0.0137 |  |



**Step 8.A summary - winning model and its top-3 SHAP features per experiment:**


| Experiment   | Winner model   | Rank1 feature        |   Rank1 value | Rank2 feature   |   Rank2 value | Rank3 feature             |   Rank3 value |
|--------------|----------------|----------------------|---------------|-----------------|---------------|---------------------------|---------------|
| Daily DNI    | Hybrid_3       | Clearness Index (KT) |        2.6875 | Avg Temperature |        0.1436 | Declination Angle (delta) |        0.1325 |


---


## Step 8.A finished


---




---


## Step 9 - CONVERT TXT TO MD


---


