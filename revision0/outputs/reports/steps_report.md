# Methods — Solar Radiation Machine Learning Pipeline

This report explains, in simple words, what the code in `main.py` does.
It follows the code step by step. No step is skipped.
The goal is to predict two solar values:

- **GHI** — Global Horizontal Irradiance. The total sunlight on a flat surface.
- **DNI** — Direct Normal Irradiance. The direct beam of sunlight.

The data comes from the NSRDB database. The location is **New Orleans**.
The data covers **10 years (2015–2024)**. Each row is one hour.

---

## Step 1 — Load and Look at the Raw Data

First we load the data file. The first two lines of the file hold notes, not data.
So we skip them.

Then we check the data. We look at:

- The number of rows and columns. One year has about 8,760 rows (365 × 24).
- The main columns: GHI, DNI, Temperature, Relative Humidity, Pressure, Wind Speed, Solar Zenith Angle, and Cloud Type.
- The smallest, average, and largest value of each main column.
- Missing values. We count empty cells.
- Day and night hours. At night the sun is down, so GHI must be 0. In the day GHI must be above 0. This is a quick sanity check.

We then draw four plots. To keep the plots clear, we use **only one year (2024)**.
The training later still uses all 10 years.

The four plots are:

1. GHI for the whole year.
2. DNI for the whole year.
3. One week close-up (10–16 June). GHI and DNI together.
4. Average GHI for each month.

**What to look for:** GHI and DNI should be high in summer and low in winter. Each day should show a smooth bump that peaks near noon.

---

## Step 2 — Make New Features (Delta and KT)

The raw file does not have every value we need. So we build two new ones.

### 2.1 Declination angle (delta)

The declination angle is the tilt of the sun for that day.
It depends only on the day of the year.

Formula:

```
delta = 23.45 × sin( (360 / 365) × (284 + n) )
```

Here `n` is the day number (1 for 1 January, 365 for 31 December).

**Meaning:** delta goes from about **−23.45°** (near 21 December) to **+23.45°** (near 21 June). It is 0 near the spring and autumn equinox. This tells the model the season.

### 2.2 Clearness index (KT)

KT tells us how clear the sky was on that day.
It compares the real sunlight on the ground with the sunlight at the top of the atmosphere.

We build KT in a few small steps:

1. **Solar constant.** `Gsc = 1367 W/m²`. This is the sunlight power just outside the atmosphere.

2. **Angle factor (cos of zenith).**
   ```
   cos_zenith = cos(Solar Zenith Angle)
   ```
   When the sun is low, its rays hit at a shallow angle and give less energy. We set any value below 0 to 0 (the sun is under the horizon).

3. **Hourly top-of-atmosphere sunlight (Ho).**
   ```
   Ho_hourly = Gsc × (1 + 0.033 × cos(360 × n / 365)) × cos_zenith
   ```
   The `0.033` part corrects for the changing distance between the earth and the sun during the year.

4. **Daily totals.** For each day we add up the hourly values and change the unit from Wh to kWh (divide by 1000):
   ```
   GHI_daily_kWh = sum(GHI over the day) / 1000
   Ho_daily_kWh  = sum(Ho_hourly over the day) / 1000
   ```

5. **Clearness index.**
   ```
   KT = GHI_daily_kWh / Ho_daily_kWh
   ```
   We keep KT between 0 and 1.5 to remove impossible values.

**Meaning:** KT near **1** means a clear sky. KT near **0** means a heavy cloudy sky.

We then draw four plots (again for one year, 2024):

1. Delta across the year (a smooth wave).
2. KT across the year (jumps up and down with the weather).
3. Measured GHI against the top-of-atmosphere Ho. The gap is the energy lost in the air.
4. A scatter of KT against daily GHI, coloured by delta (season).

---

## Step 3 — Prepare the Hourly Dataset

Now we get the hourly data ready for training.

### 3.1 Keep only daytime hours

At night GHI and DNI are 0. Training on zeros gives fake high scores.
So we keep only the hours **11 to 23** (UTC). For New Orleans this is the daylight window. For a new place, this window must be checked again.

### 3.2 Handle Cloud Type

Cloud Type is a code (0, 1, 2, …). These codes are names, not amounts.
Code 5 is not "more" than code 2. So we cannot feed the raw number to the model.

We use **one-hot encoding**. Each cloud type becomes its own yes/no column (0 or 1).
We keep the raw code too, only so we can group the columns back later in Step 8.

### 3.3 Build inputs (X) and targets (y)

The input columns (features) are:

- Temperature
- Wind Speed
- Delta
- Solar Zenith Angle
- Pressure
- Relative Humidity
- The one-hot Cloud Type columns

The targets are **GHI** and **DNI**. We train one model for each.

### 3.4 Split into training and testing

We split the data: **80% for training, 20% for testing.**
We use `random_state=42` so the split is the same every run.

---

## Step 4 — Prepare the Daily Dataset

Here we work with whole days instead of single hours.

### 4.1 Group hours into days

We group all hours of the same day into one row. We use all hours (day and night), because a full day total is wanted.

- GHI and DNI are **added** (total energy for the day).
- Temperature, Wind Speed, Pressure, and Humidity are **averaged** (typical day condition).

We change GHI and DNI to kWh (divide by 1000).

### 4.2 Daily clearness index

We compute KT again for each day, the same way as in Step 2.

### 4.3 Build inputs and targets

The daily input columns are:

- Average Temperature
- Average Wind Speed
- Delta
- Average Pressure
- Average Humidity
- KT

The targets are the daily **GHI** and daily **DNI** in kWh.

Note: the daily model does not use Cloud Type. KT already sums up the cloud effect for the whole day in one clean number.

### 4.4 Split into training and testing

Again **80% training, 20% testing**, with `random_state=42`.

---

## Step 5 — Train the Models and Predict

We now have four separate tasks (experiments):

1. Hourly GHI
2. Hourly DNI
3. Daily GHI
4. Daily DNI

For each task we train several models:

- **LR** — Linear Regression
- **DT** — Decision Tree
- **RF** — Random Forest
- **GBM** — Gradient Boosting
- **HistGBRT** — Histogram Gradient Boosting
- **XGBoost** — Extreme Gradient Boosting
- **k-NN** — k Nearest Neighbours (with feature scaling)

k-NN needs scaling because it measures distance. Temperature and Pressure have very different ranges. Scaling puts them on the same footing.

We also build **hybrid (stacking) models**. A stacking model joins several base models.
A final small model (Linear Regression) learns how to blend their answers.
We test blends of 3, 4, 5, and 6 base models (Hybrid_3, Hybrid_4, Hybrid_5, Hybrid_6).

### Metrics

For each model we record five scores:

- **R²** — how much of the change the model explains. Near 1 is best.
- **MAE** — Mean Absolute Error. The average size of the error.
- **MSE** — Mean Squared Error. Errors are squared, so big errors count more.
- **RMSE** — Root Mean Squared Error. The square root of MSE, back in normal units.
- **MASE** — Mean Absolute Scaled Error.

MASE compares the model error with a simple "naive" guess:

```
MASE = (model average error) / (naive average error)
```

The naive guess uses the value from one season back (24 hours back for hourly, 365 days back for daily).
A MASE below **1** means the model beats the naive guess.

For each task we also print the best model by R².

---

## Step 7 — 10-Fold Cross-Validation

One split can be lucky or unlucky. Cross-validation checks this.

We cut the data into **10 equal parts (folds)**.
We train on 9 parts and test on the 1 left out.
We repeat this 10 times, so every part is tested once.
We use `shuffle=True` and `random_state=42`.

We report the average **R², MAE, and RMSE** over the 10 folds.
We also report the **± standard deviation** of R². A small value means the model is steady.

Then we compare the single-split R² (Step 5) with the cross-validation R² (Step 7).
If the two are close, the model is stable and trustworthy.
We flag a model when the gap is **larger than 0.05**.

---

## Step 8 — SHAP and Correlation Analysis

This step explains **why** the models predict what they predict.

### Correlation heatmaps

First we draw correlation heatmaps.
Correlation shows the plain link between each feature and the target.
A value near **+1** means they rise together. A value near **−1** means one rises as the other falls.
We make one heatmap for the hourly data and one for the daily data.

### SHAP values

SHAP shows how much each feature pushed each single prediction up or down.
It is stronger than correlation because it also handles feature teamwork.

To save time, we run SHAP only on the **best model of each task** (best by R² from Step 5).

- For tree models we use the fast `TreeExplainer`.
- For other models we use the general explainer with a small background sample.

The one-hot Cloud Type columns are added back into a single "Cloud Type" item. This keeps the plots simple. SHAP values can be added, so this is exact.

We save these plots:

- **Bar plot** — the average importance of each feature.
- **Beeswarm plot** — the spread of feature effects over many samples.
- **Waterfall and Force plots** — the reasons for one single day. We pick the **clearest day** (highest KT) and the **most cloudy day** (lowest KT).

---

## Step 9 — Make a Markdown Report

The whole run prints a lot of text to the screen and to a log file.
This step turns that log into a clean, readable Markdown file.
A helper function in the `utils` folder does this.

---

## Step 10 — Make an HTML Report

The last step turns the Markdown report into one HTML web page.
Each pipeline step gets its own tab.
All formulas are shown at the start.
Every saved plot is placed inside the page.
The file is self-contained, so it opens on its own in any browser.

---

## Summary of Fixed Settings

These settings stay the same through the whole pipeline:

- Skip the first 2 rows of the NSRDB file.
- The delta and KT formulas above.
- `random_state=42` for every model and split.
- Train/test split: **80% / 20%**.
- Cross-validation: **10 folds**, shuffled.
- SHAP: `TreeExplainer` for tree-based models.

---

## Methods (Article Format)

### Data and pre-processing

Hourly solar radiation records for New Orleans were obtained from the National Solar Radiation Database (NSRDB) for the ten-year period 2015–2024, giving one observation per hour. The two header rows of metadata were removed on import. Each record contained the target variables, Global Horizontal Irradiance (GHI) and Direct Normal Irradiance (DNI), together with the meteorological predictors temperature, relative humidity, pressure, wind speed, solar zenith angle, and cloud type. Before analysis, the dataset was inspected for completeness and physical consistency: descriptive statistics (minimum, mean, and maximum) were computed for the key variables, missing values were counted, and the day–night structure was verified by confirming that GHI was zero during night hours and positive during daylight. To keep the exploratory figures legible, all time-series plots were drawn for a single representative year (2024), whereas the subsequent modelling used the full ten-year record.

### Feature engineering

Two physically motivated features were derived to describe, respectively, the solar geometry and the atmospheric transparency of each day. The solar declination angle was computed as delta = 23.45 × sin[(360/365)(284 + n)], where n is the day of the year; this quantity varies smoothly between −23.45° near the winter solstice and +23.45° near the summer solstice and thus encodes the seasonal position of the sun. The daily clearness index was then obtained by comparing the measured irradiance at the surface with the theoretical irradiance at the top of the atmosphere. The extraterrestrial horizontal irradiance was calculated hourly as Ho = Gsc(1 + 0.033 cos(360 n / 365)) cos(z), with the solar constant Gsc = 1367 W m⁻², z the solar zenith angle, and the 0.033 term correcting for the annual variation in the Earth–Sun distance; negative cosine values (sun below the horizon) were set to zero. The hourly GHI and Ho values were summed over each calendar day and converted from Wh to kWh, and the clearness index was defined as KT = GHI_daily / Ho_daily, constrained to the physically plausible range 0–1.5. Values of KT near unity correspond to clear skies and values near zero to heavily overcast conditions.

### Dataset construction

Two datasets were prepared. For the hourly (instantaneous) dataset, night-time records were excluded by retaining only the daylight window between 11:00 and 23:00 UTC, which corresponds to the observed period of positive irradiance at this location. The categorical cloud-type codes, being nominal rather than ordinal, were one-hot encoded so that no artificial ordering was imposed on the models. The hourly feature matrix comprised temperature, wind speed, declination, solar zenith angle, pressure, relative humidity, and the one-hot cloud-type indicators, with GHI and DNI modelled as separate targets. For the daily dataset, the hourly records were aggregated to one row per day: irradiance was summed to obtain daily energy totals (kWh m⁻²) while the meteorological variables were averaged to represent typical daily conditions. Cloud type was omitted at the daily scale and replaced by KT, which summarises the integrated effect of cloud cover over the day in a single continuous variable. Both datasets were partitioned into training and test subsets in an 80:20 ratio using a fixed random seed (42) to ensure reproducibility.

### Model training and evaluation

Four prediction tasks were defined: hourly GHI, hourly DNI, daily GHI, and daily DNI. For each task a suite of regression models was trained, comprising linear regression, a decision tree, random forest, gradient boosting, histogram-based gradient boosting, extreme gradient boosting (XGBoost), and k-nearest neighbours; distance-based learners were preceded by feature standardisation. In addition, hybrid stacking ensembles combining three, four, five, and six base learners were constructed, with a linear regression meta-learner blending the base predictions. Model performance was quantified with five complementary metrics: the coefficient of determination (R²), mean absolute error (MAE), mean squared error (MSE), root mean squared error (RMSE), and the mean absolute scaled error (MASE), the latter expressing model error relative to a seasonal naïve forecast (a lag of 24 hours for hourly data and 365 days for daily data), for which values below one indicate skill beyond the naïve benchmark.

To confirm that these results did not depend on a single fortunate partition, ten-fold cross-validation was performed with shuffling and the same random seed. The mean and standard deviation of R² across folds were recorded, and the single-split and cross-validated R² values were compared; a discrepancy exceeding 0.05 was flagged as an indication of instability.

### Model interpretation

The relationships learned by the models were examined using both linear correlation and SHapley Additive exPlanations (SHAP). Pearson correlation heatmaps were produced for the hourly and daily datasets to describe the direct association between each predictor and the targets. SHAP analysis was then applied to the best-performing model of each task to quantify the contribution of individual features to individual predictions, using the exact tree explainer for tree-based models and a model-agnostic explainer otherwise. The one-hot cloud-type contributions were recombined into a single cloud-type effect by summation, exploiting the additivity of SHAP values. Global importance was summarised with bar and beeswarm plots, and local explanations were generated with waterfall and force plots for the clearest and most overcast days, identified by the maximum and minimum daily clearness index. Finally, the complete console output was exported to a Markdown document and rendered as a self-contained, tabbed HTML report containing all formulas and figures.
