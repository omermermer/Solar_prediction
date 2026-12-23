# LOG to output.txt file
import utils.console_to_markdown as console_to_markdown
from utils.output_logger import OutputLogger
from utils.console_print_helpers import print_step, print_plot_comment
logger = OutputLogger("outputs/logs/output.txt")

"""
Naming conventions: 
     GHI, DNI refers HOURLY 
     GHI_daily_kWh, DNI_daily_kWh refers DAILY

Pipeline steps (aligned with CLAUDE.md numbering):
Step 1 : Load, inspect and plot raw data
Step 2 : Engineer solar features (delta, KT) and plot
Step 3 : Prepare hourly (instantaneous) training data + 80/20 split
Step 4 : Prepare daily training data + 80/20 split
Step 5 : Train and evaluate all models (metrics = STEP 6 folded in)
Step 6 : 10-fold cross-validation
Step 7 : Correlation heatmaps (hourly + daily)
Step 8 : SHAP analysis and plots
Step 9 : Export console log to markdown report
Step 10: Tabbed HTML report (formulas + inline figures)


IMPORTANT NOTE:
1- For hourly training data is filtered between 11-23
2- For daily training data is unfiltered. Used as is. Whole df is used to aggregatee each calendar day.
3- Double check formulas before real use. 
"""




#-----------------------------------------
# STEP 1 - Load, inspect and plot raw data
#-----------------------------------------
import pandas as pd
print_step("STEP 1 starts")

short_data = "data/raw/2024_NewOrleans_Solar_3_Months.csv"
test_data = "data/raw/2024_NewOrleans_SolarRadiation.csv" #1 year data (2024)
real_data="data/processed/combined_10_year_solar_data.csv" #combined_10_year_solar_data (2015-2024)
df = pd.read_csv(real_data, skiprows=2);  # skip first 2 metadata rows
df.head()
df.info() # print number of total rows, columns, and data types

# STEP 1.1 - READ DATA 
rows, cols = df.shape
print("See  nummber of rows and columns:"); 
print(f"Rows    : {rows}      :one row per hour makes 8,760 rows per year  (365*24) ")
print(f"Columns   : {cols}    :number of measured  parameters(features)");print();print(); 
print("All column names:");
for i, col in enumerate(df.columns):
    print(f"  {i+1:>2}. {col}")
print(); 

#STEP 1.2 - SEE MIN-MAX STATS OF IMPORTANT COLUMNS
print("Min-max-mean of the important columns:")
key_cols = ["GHI", "DNI", "Temperature", "Relative Humidity","Pressure", "Wind Speed", "Solar Zenith Angle", "Cloud Type"];
print(df[key_cols].describe().round(2).to_string());print();

# STEP 1.3 - CHECK MISSING VALUES
missing = df[key_cols].isnull().sum(); print("Number of missing values per column:"); print(missing.to_string()); print(); print();

# STEP 1.4 - CHECK NON-NUMERIC COLUMNS AMONG KEY COLUMNS
numeric_cols = df[key_cols].select_dtypes(include="number").columns.tolist() #find numeric columns
non_numeric_cols = [c for c in key_cols if c not in numeric_cols] #find non-numeric columns
column_count_table = pd.DataFrame({  #count non-numeric and numeric columns
        "Category": ["Numeric columns", "Non-numeric columns", "All selected key columns"],
        "Count": [len(numeric_cols), len(non_numeric_cols), len(key_cols)],})
print("Key column counts:")
print(column_count_table.to_string(index=False)); print();print();

# STEP 1.5 - COUNT DARK NIGHT HOURS
print("Night time check on GHI and DNI:")
daytime_hours = (df["GHI"] > 0).sum()  # GHI and DNI should be positive during the day.
night_hours   = (df["GHI"] == 0).sum() # GHI and DNI should be 0 at night.
print(f"Daytime hours (GHI > 0)    : {daytime_hours}")
print(f"Night-time hours (GHI=0)   : {night_hours}")
print(f"Total hours                : {daytime_hours + night_hours}");print();print();

print("STEP 1 finished");print("=" * 55); print();print();
#¯\_(ツ)_/¯  .  . .  ____ . . . _____  . . .   ¯\_(ツ)_/¯"


# STEP 1.6 - EXPLORE DATA
"""   Plot 1 - GHI across the whole year (hourly)
      Plot 2 - DNI across the whole year (hourly)
      Plot 3 - One week close-up comparing GHI vs DNI
      Plot 4 - Monthly average GHI (daytime hours only)
"""
import matplotlib
matplotlib.use("Agg")  # non-interactive backend: we only save PNGs, never open windows.
                       # Avoids Tkinter's "main thread is not in main loop" / Tcl_AsyncDelete
                       # crashes that can abort the run during heavy SHAP plotting.
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# STEP 1.6.1 - ADD FORMATTED DATE COLUMN FOR PLOTS
"""# Build a new date time column for new plot axis. So x-axis be able to show real calendar dates.
# We combine Year, Month, Day, Hour into one proper date-time column as 2015-01-01 00:00:00
# Form a ne datetime column for plot axis
"""
df["datetime"] = pd.to_datetime(df[["Year", "Month", "Day", "Hour"]].rename(columns={"Year": "year", "Month": "month","Day": "day",   "Hour": "hour"}))
print("5 sample datetime values are:")
print(df["datetime"].head(5).to_string()); print();print();

# STEP 1.6.2 - PLOTTING SUBSET (single year)
# Training later uses all 10 years (2015-2024), but the time-series panels below
# only read cleanly for ONE year. We plot 2024. Change plot_year to replot another year.
plot_year = 2024
df_plot = df[df["Year"] == plot_year].copy()
print(f"Time-series plots use a single year only: {plot_year}  ({len(df_plot)} hourly rows)");print();

# Set style
plt.style.use('seaborn-v0_8-white')
fig, axes = plt.subplots(4, 1, figsize=(10, 12), constrained_layout=True)
fig.suptitle(f"Solar Radiation Close-up ({plot_year})", fontsize=16, fontweight="bold", y=0.98)

for ax in axes:
    ax.tick_params(axis='x', labelsize=12)
    ax.tick_params(axis='y', labelsize=12)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.set_ylabel("W/m2")


# Format x-axis to show month names (Jan, Feb ...) instead of raw numbers
for ax in axes[:3]: 
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())

# Calculate Annual Averages (single plot year only)
ghi_annual_avg = df_plot["GHI"].mean()
dni_annual_avg = df_plot["DNI"].mean()

# PLOT 1 - Hourly GHI with 7-Day Trend and Annual Average
axes[0].plot(df_plot["datetime"], df_plot["GHI"], color="#E07B00", linewidth=0.3, alpha=0.4, label="Hourly")
axes[0].plot(df_plot["datetime"], df_plot["GHI"].rolling(window=24*7).mean(), color="black", linewidth=1.2, label="7-Day Avg")
axes[0].axhline(y=ghi_annual_avg, color="#E07B00", linestyle=":", linewidth=2, label="Yearly Avg")
axes[0].set_title("Hourly GHI, Weekly Trend & Annual Avg", loc='left', fontsize=12, fontweight="bold")
axes[0].legend(loc='upper right', frameon=False, ncol=3, fontsize=11)

# PLOT 2 - Hourly DNI with 7-Day Trend and Annual Average
axes[1].plot(df_plot["datetime"], df_plot["DNI"], color="#1A56A0", linewidth=0.3, alpha=0.4, label="Hourly")
axes[1].plot(df_plot["datetime"], df_plot["DNI"].rolling(window=24*7).mean(), color="black", linewidth=1.2, label="7-Day Avg")
axes[1].axhline(y=dni_annual_avg, color="#1A56A0", linestyle=":", linewidth=2, label="Yearly Avg")
axes[1].set_title("Hourly DNI, Weekly Trend & Annual Avg", loc='left', fontsize=12, fontweight="bold")
axes[1].legend(loc='upper right', frameon=False, ncol=3, fontsize=11)
# PLOT 3 - Weekly Close-up (June 10-16 of the plot year)
week = df_plot[(df_plot["Month"] == 6) & (df_plot["Day"].between(10, 16))]
axes[2].fill_between(week["datetime"], week["GHI"], alpha=0.3, color="#E07B00", label="GHI")
axes[2].fill_between(week["datetime"], week["DNI"], alpha=0.3, color="#1A56A0", label="DNI")
axes[2].set_title("Weekly Close-up (June 10–16)", loc='left', fontsize=12, fontweight="bold")
axes[2].legend(frameon=False, loc='upper right')
# PLOT 4 - Monthly Average
monthly_avg = df_plot[df_plot["GHI"] > 0].groupby("Month")["GHI"].mean()
axes[3].bar(monthly_avg.index, monthly_avg.values, color="#0F6E56", edgecolor="white", alpha=0.8)
axes[3].set_title("Monthly Average GHI (Daytime)", loc='left', fontsize=12, fontweight="bold")
axes[3].set_xticks(range(1, 13))
axes[3].set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])

plt.savefig("outputs/plots/Step_1_plot.png", dpi=300, bbox_inches="tight")
plt.show()


#You should see 4 panels: 1. GHI full year  2. DNI full year   3. One week GHI vs DNI  4. Monthly bar chart"
print_step("STEP 1 finished.");
#-----------------------------------------
# STEP 1 - FINISHES
#-----------------------------------------


















#-----------------------------------------
# STEP 2 - Calculate New Features (Delta and KT) and Plot
#-----------------------------------------
""" Delta and KT columns do not exist in the raw NSRDB file.
We calculate them using standard solar formulas. 
They are inserted to be additional input features for training.
"""


import numpy as np
from tabulate import tabulate
print_step("STEP 2 starts. New features are calculated and plotted"); 

# STEP 2.1 Calculate Declination Angle (delta)
"""
# Calculate delta for every row and put into delta column. 
# It depends ONLY on the day of the year (n), nothing else. 
# Key days are:  June 21  → +23.45° and Dec 21   → -23.45°   and Mar/Sep  →   0°   
"""
df["day_of_year"] = df["datetime"].dt.dayofyear # Find  n value--> First of all, add a new day-of-year column to data frame df (1 = Jan 1, 365 = Dec 31)
df["delta"] = 23.45 * np.sin( np.radians((360 / 365) * (284 + df["day_of_year"]))); # np.radians() converts degrees to radians (required by np.sin)
print("Calculate Delta: delta = 23.45 * sin( (360/365) * (284 + n) )");
print(f"  Minimum value : {df['delta'].min():.2f}°  (around Dec 21)") 
print(f"  Maximum value : {df['delta'].max():.2f}°  (around Jun 21)")
print(f"  Value on Jan 1: {df.loc[0, 'delta']:.2f}°")  # Quick check - these must be close to -23.45 and +23.45. If they are, the formula is working correctly.
print();







# STEP 2.2 Calculate  Daily Clearness Index (KT) 
"""# KT measures how transparent the atmosphere was on that day. 
#   Calculate 1st: cos_zenith      
#   Calculate 2nd: Ho_hourly               Ho  =  total GHI that would arrive with NO atmosphere (kWh/m2)
#   Calculate 3rd: GHI_daily_kWh           total GHI measured at the surface that day (kWh/m2)
#   Calculate 4th: Ho_daily_kWh
#   Calculate 5th: delta0                  delta(0) =  first delta value 
#   Calculate 6th: KT                      KT  = GHI_daily_kWh / Ho_daily_kWh
"""


print("Calculating cos(zenith) and Ho_hourly for each hour:")
print ("KT close to 1 means:     Very clear sky or little cloud  " );
print("KT close to 0 means:      Heavily overcast, most sunlight blocked"); 
print(); print();

print("KT calculation formulas: ")
KT_formulas = [
    ["Formula 1", "Gsc = 1367", "solar constant in W/m2"],
    ["Formula 2", "cos(zenith) = cos(Solar Zenith Angle)", "angle penalty for low sun"],
    ["Formula 3", "Ho_hourly   = Gsc * (1 + 0.033 * cos(360 * n / 365)) * cos(zenith)", "# Hourly extraterrestrial irradiance (W/m2)"],
    ["Formula 4", "GHI_daily_Wh  = sum(GHI)", "Hourly GHI summed over 24 hours (Wh/m2)"],
    ["Formula 5", "Ho_daily_Wh   = sum(Ho_hourly)", "Hourly Ho summed over 24 hours (Wh/m2)"],
    ["Formula 6", "delta0 = first delta value of the day", "Declination angle at the start of the day (degrees) "],
    ["Formula 7", "KT = GHI_daily_kWh / Ho_daily_kWh", "Clearness index (dimensionless)"]
]
# Print as a nice table
print(tabulate(KT_formulas, headers=["No", "Formula", "Expalanation"], tablefmt="grid"))





# STEP 2.3 Build a new daily table 
Gsc = 1367;   # Calculate sum hourly values to get daily totals    We group all rows that share the same Year, Month, Day and sum GHI and Ho_hourly to get the day's total energy.
df["cos_zenith"] = np.cos(np.radians(df["Solar Zenith Angle"])).clip(lower=0)  #Formula 1: cos_zenith # cos(zenith) tells us the angle penalty - when the sun is lowon the horizon its rays hit the surface at a shallow angle. clip(lower=0) removes any negative values (below horizon).
df["Ho_hourly"] = (Gsc* (1 + 0.033 * np.cos(np.radians(360 * df["day_of_year"] / 365)))* df["cos_zenith"])   #Formula 2: Ho_hourly   # Calculate hourly Ho (extraterrestrial horizontal irradiance)   # This is how much sunlight would hit a horizontal surface outside the atmosphere at each hour, adjusted for the earth-sun distance and the sun's angle in the sky.
daily0 = df.groupby(["Year", "Month", "Day"]).agg(
    GHI_daily_Wh  = ("GHI",       "sum"), #Formula 3: GHI_daily_kWh
    Ho_daily_Wh   = ("Ho_hourly", "sum"), #Formula 4: Ho_daily_kWh
    delta         = ("delta",     "first")   #Formula 5: delta0  # same value all day  
).reset_index()
daily0["GHI_daily_kWh"] = daily0["GHI_daily_Wh"] / 1000; # Dividing by 1000 converts Wh → kWh.
daily0["Ho_daily_kWh"]  = daily0["Ho_daily_Wh"]  / 1000; # Dividing by 1000 converts Wh → kWh.
daily0["KT"] = (daily0["GHI_daily_kWh"] / daily0["Ho_daily_kWh"]).clip(0, 1.5); #Formula 6: KT  # clip(0, 1.5) removes any physically impossible values
daily0["KT"] = daily0["KT"].fillna(0); # fillna(0) handles the rare edge case of Ho = 0 (polar night)

print()
print("Min-Max-Mean (KT) Values:")
print(f"  Number of days : {len(daily0)}")
print(f"  KT minimum     : {daily0['KT'].min():.3f}  (heavily overcast day)")
print(f"  KT maximum     : {daily0['KT'].max():.3f}  (very clear day)")
print(f"  KT annual mean : {daily0['KT'].mean():.3f}")
print()

#tabulate________starts TEST
# rows
table_data = [
    ["Number of days", f"{len(daily0)}", "Total days processed"],
    ["KT minimum", f"{daily0['KT'].min():.3f}", "Heavily overcast day"],
    ["KT maximum", f"{daily0['KT'].max():.3f}", "Very clear day"],
    ["KT annual mean", f"{daily0['KT'].mean():.3f}", "Yearly average"]
]
# column names
headers = ["Metric", "Value", "Condition / Context"]
# Markdown print
print("### Min-Max-Mean (KT) Values\n")
print(tabulate(table_data, headers=headers, tablefmt="github"))
#tabulate________starts



print()
print("Sample of calculated KT values of daily table (first 5 days):")
print(daily0[["Year", "Month", "Day", "delta","GHI_daily_kWh", "Ho_daily_kWh","KT", "delta"]].head(5).round(3).to_string(index=False))
print();

print("\nNew Columns and DataFrames after New Feature calculations: ")
print("  Two new columns added to hourly  df       : delta, day_of_year, cos_zenith, Ho_hourly")
print(f"  One new dataframe produced                : daily0  ({len(daily0)} rows, one per day across all years)")
print("  Daily0 data frame is produced. It contains  : GHI_daily_kWh, Ho_daily_kWh, KT, delta")
print();



# STEP 2.3 - Plot delta and KT values
"""
#   Plot 1 - Declination angle across the year             - It is a smooth sine wave -23.45° to +23.45°
#   Plot 2 - Daily clearness index KT across the year      - It is a volatile daily signal, mean around 0.55
#   Plot 3 - Measured GHI vs extraterrestrial Ho           - GHI & Ho gap shows atmospheric losses when absorbs and scatters
#   Plot 4 - Scatter: KT vs daily GHI, coloured by delta   - Summer days produce more GHI than winter days even at the same KT value
"""
# Build a new date column for the daily table
daily0["date"] = pd.to_datetime( daily0[["Year", "Month", "Day"]].rename(columns={"Year": "year", "Month": "month", "Day": "day"}))
# Single-year subset for the time-series panels (same plot_year as Step 1)
daily0_plot = daily0[daily0["Year"] == plot_year].copy()
fig, axes = plt.subplots(4, 1, figsize=(10, 14), constrained_layout=True)
fig.suptitle("Calculated Features: Delta, KT", fontsize=14, fontweight="bold", y=0.98)
for ax in axes: # Format the date-based x-axes with month names and larger tick text
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.tick_params(axis='x', labelsize=12)
    ax.tick_params(axis='y', labelsize=12)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
   # ax.set_ylabel(ax.get_ylabel(), fontsize=12, fontweight="bold")
plt.style.use('seaborn-v0_8-white') # Set a professional visual style

# --- PLOT 1: Declination Angle ---
day_once = df.drop_duplicates("day_of_year").sort_values("day_of_year")
axes[0].plot(day_once["day_of_year"], day_once["delta"], color="#1A56A0", linewidth=2)
axes[0].axhline(0, color="gray", linewidth=0.8, linestyle="--", label="Equinox (0°)")
axes[0].axhline(23.45, color="#E07B00", linewidth=0.8, linestyle=":", label="Summer Solstice")
axes[0].axhline(-23.45, color="#E07B00", linewidth=0.8, linestyle=":", label="Winter Solstice")
axes[0].set_title("Declination Angle (Delta) Over Time", loc='left', fontsize=14, fontweight="bold")
axes[0].set_ylabel("Delta (°)")
axes[0].legend(frameon=False, ncol=3)

# --- PLOT 2: Daily Clearness Index (KT) ---
axes[1].plot(daily0_plot["date"], daily0_plot["KT"], color="#0F6E56", linewidth=0.8, alpha=0.7)
axes[1].axhline(daily0_plot["KT"].mean(), color="#E07B00", linewidth=1.5, linestyle="--", label=f"Mean KT: {daily0_plot['KT'].mean():.2f}")
axes[1].set_title("Daily Clearness Index (KT)", loc='left', fontsize=14, fontweight="bold")
axes[1].set_ylabel("KT (1=Clear)")
axes[1].legend(frameon=False)

# --- PLOT 3: GHI vs Ho ---  # PLOT 3 - Measured GHI vs extraterrestrial Ho    # Ho is the theoretical maximum - what would arrive with no atmosphere. The gap between Ho and GHI is the energy the atmosphere absorbed, scattered, or reflected back to space.
axes[2].fill_between(daily0_plot["date"], daily0_plot["Ho_daily_kWh"], alpha=0.3, color="#1A56A0", label="Extraterrestrial (Ho)")
axes[2].fill_between(daily0_plot["date"], daily0_plot["GHI_daily_kWh"], alpha=0.6, color="#E07B00", label="Measured GHI")
axes[2].set_title("Measured GHI vs Extraterrestrial Ho", loc='left', fontsize=14, fontweight="bold")
axes[2].set_ylabel("kWh/m2")
axes[2].legend(frameon=False)

# --- PLOT 4: Scatter Plot ---    # PLOT 4 - Scatter: KT vs daily GHI, coloured by delta     # This shows the relationship between all three variables at once.Colour represents delta (season): blue = winter, red = summer.
sc = axes[3].scatter(daily0_plot["KT"], daily0_plot["GHI_daily_kWh"], c=daily0_plot["delta"], cmap="RdYlBu_r", alpha=0.6, s=30)
cbar = plt.colorbar(sc, ax=axes[3])
cbar.set_label("Declination Angle (°)", rotation=270, labelpad=15)
axes[3].set_title("Correlation: KT vs Daily GHI (Coloured by Delta)", loc='left', fontsize=14, fontweight="bold")
axes[3].set_xlabel("Clearness Index (KT)", fontsize=12, fontweight="bold")
axes[3].set_ylabel("Daily GHI\n(kWh/m2)")


plt.savefig("outputs/plots/Step_2_plot.png", dpi=300, bbox_inches="tight")
plt.show()



print_step("STEP 2  finished");
#-----------------------------------------
# STEP 2 - FINISHES
#-----------------------------------------























#____ . . . _____   
print();
print("All HOURLY columns in (df) df:")
for i, col in enumerate(df.columns):
    print(f"  {i+1:>2}. {col}")
print();    


print();
print("All DAILY columns in (daily0) df:")
for i, col in enumerate(daily0.columns):
    print(f"  {i+1:>2}. {col}")
print();
#____ . . . _____    ¯\_(ツ)_/¯




























#-----------------------------------------
# STEP 3 - PREPARE HOURLY DATASET FOR TRAINING
#-----------------------------------------
"""
#   1. Filter nights                                          
           (11.00 to 23.00)removes all night-time rows where GHI and DNI are zero. 
           You are left with illuminated date times. 
           Training on night-time zeros would give artificially high accuracy scores that mean nothing.
#   2. Build the feature matrix X and targets y_GHI, y_DNI     - 
#          Feature matrix gives you 16 input columns in total: 
#          6 meteorological features plus 10 cloud type binary columns. 
#   3. Convert categorical values to one-hot matrix
           Cloud Type has 10 categories
#   4. Split into 80% training and 20% testing  



# After this step you get 8 variables ready:
                                            #   X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test
                                            #   X_dni_train, X_dni_test, y_dni_train, y_dni_test

"""

print_step("STEP 3 starts");
from sklearn.model_selection import train_test_split

# STEP 3.1 FILTER ZERO VALUES
#        NOTE: "Hour" is in UTC. 
#        Checked against the data: 
#        GHI>0 falls almost entirely in UTC 11-23 interval for New Orleans. 
#        peak corresponds at UTC 18 = local noon
#        11-23 matches the observed daylight window.
#        For a different location , re-check which UTC hours carry GHI>0 first.
sunrise = 11
sunset = 23
daytime = df[df["Hour"].between(sunrise, sunset)].copy() 
print(f"sunrise:  {sunrise}")
print(f"sunset : {sunset}")   


print("Hourly Dataset Preparation: ");
print(f"Total hourly rows        : {len(df)}")
print(f"Daytime rows (11-23)      : {len(daytime)}")
print(f"Night rows removed       : {len(df) - len(daytime)}")
print();


print("## Observe daytime hours for GHI and DNI :")
print(daytime[["Year", "Month", "Day", "Hour", "GHI", "DNI"]].head(25)) # print first 50 rows


# Step 3.2 ADD CATEGORICAL VALUES
"""
# Cloud Type codes (0-9) are unordered categories (clear, cirrus, cumulus, ...), not a
# magnitude scale, so most of our 9 models (all but LightGBM/XGBoost-native) would treat
# raw integer codes as ordered numbers if left as-is. One-hot encoding avoids that for
# every model. The raw numeric column is kept (not fed into X) so SHAP can regroup the
# one-hot columns back into a single "Cloud Type" feature in Step 8.
"""
daytime["Cloud Type"] = pd.to_numeric(daytime["Cloud Type"], errors="coerce") # keep raw numeric codes (0-9) for SHAP regrouping / summary stats
cloudtype_onehot = pd.get_dummies(daytime["Cloud Type"], prefix="CloudType").astype(int) # int, not bool - bool columns break SHAP's masker (np.isclose on mixed dtypes)
cloudtype_cols = cloudtype_onehot.columns.tolist(); #['CloudType_0', 'CloudType_2',..... 'CloudType_9']
print(cloudtype_cols);
daytime = pd.concat([daytime, cloudtype_onehot], axis=1); # daytime df'e 10 tane cloud one-hot eklendi.
print(daytime)

# Step 3.3 BUILD FEATURE AND TARGET MATRIX
# Features matrix (X) = the columns the model uses as inputs.
# Target matrix (y) = the column the model tries to predict
feature_cols = [
    "Temperature",       # T  - air temperature in °C
    "Wind Speed",        # W  - wind speed in m/s
    "delta",             # delta -- declination angle (engineered)
    "Solar Zenith Angle",# z  - sun's angle above horizon
    "Pressure",          # P  - atmospheric pressure in mbar
    "Relative Humidity", # H  - relative humidity in %
    *cloudtype_cols,      # 10 one-hot Cloud Type columns ('CloudType_0' ...'CloudType_9') added here
]
# Features matrix (X)
X = daytime[feature_cols] #Feature matrix X is same for both GHI and DNI models
y_ghi = daytime["GHI"]   # target 1 for the GHI model   - # Target matrix 1 (y)
y_dni = daytime["DNI"]   # target 2 for the DNI model   - # Target matrix 2 (y)

print(f"## All feature columns ({len(feature_cols)} total):")
for i, col in enumerate(feature_cols): print(f"  {i+1:>2}. {col}"); print(); 

print(f"## All target columns (2 total):"); 
print (f"  1. GHI (target for GHI model)"); 
print(f"  2. DNI (target for DNI model)") ; 
print();


# Step 3.4 MIN-MAX CHECK TABLE
# Cloud Type shown here uses the raw numeric codes (0-9), not the one-hot columns,
# since min/mean/max of a one-hot column isn't a meaningful summary statistic.
summary_cols = [c for c in feature_cols if c not in cloudtype_cols] + ["Cloud Type", "GHI", "DNI"]
summary_labels = {
    "Temperature": "T",
    "Wind Speed": "W",
    "delta": "delta",
    "Solar Zenith Angle": "z",
    "Pressure": "P",
    "Relative Humidity": "H",
 #   "Cloud Type": "Cloud Type",#Cloud type çıkarılabilir, one hot olduğu için
    "GHI": "GHI",
    "DNI": "DNI",
}
summary_stats = daytime[summary_cols].agg(["min", "mean", "max"]).round(1) #place values in table and round 1 decimals
summary_stats = summary_stats.rename(columns=summary_labels) #replace column headers with short labels for better readability
summary_stats.index = ["min", "mean", "max"]  #row labels
print("\nSummary statistics for daytime dataframe (min / mean / max):")
print(summary_stats.to_string())
print()


# Step 3.5 SPLIT DATA INTO TRAINING (80%) AND TESTING (20%) - 
"""
        # random_state=42 makes the split reproducible - 
        # you will get the same split every time you run the script. 
        # test_size=0.2 means 20% goes to testing, 80% to training.
"""
X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test = train_test_split(X, y_ghi, test_size=0.2, random_state=42)
X_dni_train, X_dni_test, y_dni_train, y_dni_test = train_test_split(X, y_dni, test_size=0.2, random_state=42)
print(f"Number of sets after split (80% train / 20% test):")
print(f"  GHI - Training rows : {len(X_ghi_train)}")
print(f"  GHI - Testing rows  : {len(X_ghi_test)}")
print(f"  DNI - Training rows : {len(X_dni_train)}")
print(f"  DNI - Testing rows  : {len(X_dni_test)}")
print()


print(" Split preparation is done. Ready for model training")
print()
print("  New variables that are filled with %80/%20 train/test data:")
print("  GHI variables:   X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test")
print("  DNI variables:   X_dni_train, X_dni_test, y_dni_train, y_dni_test")
print(f"  Feature X matrix shape : {X.shape}   ")
print(); 

summary_table = pd.DataFrame(
    {        "Metric": [
            "Total hourly rows",
            "Daytime rows (11-23)",
            "Night rows removed",
            "Feature columns",
            "GHI train rows",
            "GHI test rows",
            "DNI train rows",
            "DNI test rows",
            "Feature matrix shape",        ],
        "Value": [
            len(df),
            len(daytime),
            len(df) - len(daytime),
            len(feature_cols),
            len(X_ghi_train),
            len(X_ghi_test),
            len(X_dni_train),
            len(X_dni_test),
            f"{X.shape[0]} rows x {X.shape[1]} cols",],})

print("\nDataset summary table:")
print(summary_table.to_string(index=False))
print_step("###STEP 3  finished."); 
print();
#-----------------------------------------
# STEP 3 -  ENDS 
#-----------------------------------------



















#-----------------------------------------
# STEP 4 - PREPARE THE DAILY DATASET FOR TRAINING
#-----------------------------------------
"""
#   1. Gather hourly df in one row per day 
#              Aggregation collapses your 8,760 hourly rows down to 365 daily rows - one per day. 
#              GHI and DNI are summed because we want the total energy delivered that day.
#              Temperature, humidity, pressure, and wind speed are averaged because we want
#               the typical conditions for the day.
#   2. Compute daily GHI and DNI totals in kWh/m2
#               Unit conversion changes W/m2 (power, measured each hour) 
#               into kWh/m2 (energy, accumulated over the day). 
#               You simply divide the sum by 1,000. 
#               This is the unit the paper reports all daily results in.
#   3. Build the feature matrix using daily averages. 
#               Include  KT and delta in to X
#                 Feature differences from Step 3
#                   the daily model needs only 6 features instead of 16. 
#                   The 10 Cloud Type one-hot columns are dropped entirely 
#                   and replaced by the single KT column. 
#                   This makes sense: KT already captures the combined effect of all cloud types
#                    across the full day in one clean number.
#   4. Split into 80% training and 20% testing 


#                  
# After this step you have 8 more variables ready for model training:
                                    #   X_ghi_d_train, X_ghi_d_test, y_ghi_d_train, y_ghi_d_test
                                    #   X_dni_d_train, X_dni_d_test, y_dni_d_train, y_dni_d_test
"""
print_step("STEP 4  starts"); 

# Step 4.1 SUM HOURLY ROWS IN DAILY ROWS
print("Hourly to Daily Aggregation Procedure:")  
# We group all 24 hourly rows for each calendar day. 

# NOTE: See df before proceeding 
print("Preview of df (first 50 rows) before daily aggregation - checking night values are present:")
print(df[["Year", "Month", "Day", "Hour", "GHI", "DNI"]].head(50).to_string());print();


print("GHI & DNI         :       Summed (total energy) ")
print("Temperature & Wind:       Averaged  ")  
daily = df.groupby(["Year", "Month", "Day"]).agg(   #df bütün saatleri içeriyor. Geceler filtrelenmemiş. Dikkat!
    GHI_daily_Wh = ("GHI",              "sum"),    #aynı gündeki GHI'ları topla
    DNI_daily_Wh = ("DNI",              "sum"),
    Ho_daily_Wh  = ("Ho_hourly",        "sum"),
    delta        = ("delta",            "first"),  ##aynı gündeki ilk delta'yı al
    T_avg        = ("Temperature",      "mean"),
    W_avg        = ("Wind Speed",       "mean"),   ##aynı gündeki rüzgar hızının ortalamasını al
    P_avg        = ("Pressure",         "mean"),
    H_avg        = ("Relative Humidity","mean"),
).reset_index()
print("Properties of prepared daily dataset: ")
print(f"Total days in dataset : {len(daily)}     (one row per day)")
print("All column names in DAILY data frame (daily):")
for i, col in enumerate(daily.columns):
    print(f"  {i+1:>2}. {col}")
print();

# Step 4.2 CALCULATE DAILY KT   
daily["GHI_daily_kWh"] = daily["GHI_daily_Wh"] / 1000  #Dividing by 1000 gives kWh/m2
daily["DNI_daily_kWh"] = daily["DNI_daily_Wh"] / 1000
daily["Ho_daily_kWh"]  = daily["Ho_daily_Wh"]  / 1000
daily["KT"] = ( daily["GHI_daily_kWh"] / daily["Ho_daily_kWh"]).clip(0, 1.5).fillna(0)# Clearness index KT = measured GHI / theoretical maximum Ho   # clip(0, 1.5) removes physically impossible values   # fillna(0) handles any days where Ho = 0





# Step 4.3 BUILD THE FEATURE MATRIX and TARGET MATRIX
# Features:
#   T_avg  - daily average temperature (°C)
#   W_avg  - daily average wind speed (m/s)
#   delta  - declination angle (same for all hours of the day)
#   P_avg  - daily average atmospheric pressure (mbar)
#   H_avg  - daily average relative humidity (%)
#   KT     - daily clearness index (engineered feature)
# For the daily model the paper uses daily averages of the meteorological variables, and replaces Cloud Type with KT.
# Cloud Type is not used here because it is an hourly category that does not aggregate meaningfully into a daily value.
feature_cols_daily = ["T_avg", "W_avg", "delta", "P_avg", "H_avg", "KT"]
# Features matrix (X)
X_daily = daily[feature_cols_daily]
# Target matrix 1 (y)
y_ghi_daily = daily["GHI_daily_kWh"]
# Target matrix 2 (y)
y_dni_daily = daily["DNI_daily_kWh"]


print(f"List column names for daily model:")
for i, col in enumerate(feature_cols_daily): print(f"  {i+1}. {col}"); # Note: the daily model has only 6 features vs 10 for the hourly model. This is because Cloud Type (10 one-hot columns) is replaced by the single KT column.
print(f"List column names for daily model:");print(f"  1. GHI_daily_kWh (target for GHI model)"); print(f"  2. DNI_daily_kWh (target for DNI model)")



#STEP 4.4 CHECK MIN-MAX TABLE
# Summary statistics table for the daily dataframe (similar to the hourly version)
daily_summary_cols = feature_cols_daily + ["GHI_daily_kWh", "DNI_daily_kWh"]
daily_summary_labels = {
    "T_avg": "T_avg",
    "W_avg": "W_avg",
    "delta": "delta",
    "P_avg": "P_avg",
    "H_avg": "H_avg",
    "KT": "KT",
    "GHI_daily_kWh": "GHI",
    "DNI_daily_kWh": "DNI",
}
daily_summary_stats = daily[daily_summary_cols].agg(["min", "mean", "max"]).round(2)
daily_summary_stats = daily_summary_stats.rename(columns=daily_summary_labels)
daily_summary_stats.index = ["min", "mean", "max"]
print("Summary statistics for daily dataframe (min / mean / max):")
print(daily_summary_stats.to_string())
print()





# Step 4.4. SPLIT INTO TRAINING (80%) AND TESTING (20%)
# Same approach as in Step 4. random_state=42 keeps it reproducible. 80% of the days go to training, 20% to testing.
X_ghi_d_train, X_ghi_d_test, y_ghi_d_train, y_ghi_d_test = train_test_split(X_daily, y_ghi_daily, test_size=0.2, random_state=42)
X_dni_d_train, X_dni_d_test, y_dni_d_train, y_dni_d_test = train_test_split(X_daily, y_dni_daily, test_size=0.2, random_state=42)
print(f"\nDataset split (80% train / 20% test):")
print(f"  GHI daily - Training days : {len(X_ghi_d_train)}")
print(f"  GHI daily - Testing days  : {len(X_ghi_d_test)}")
print(f"  DNI daily - Training days : {len(X_dni_d_train)}")
print(f"  DNI daily - Testing days  : {len(X_dni_d_test)}")

# Step 4.5. PREVIEW THE DAILY TABLE
print("\nFirst 5 rows of the daily feature table:")
print(daily[feature_cols_daily + ["GHI_daily_kWh", "DNI_daily_kWh"]].head(5).round(3).to_string(index=False))
daily_summary_table = pd.DataFrame(
    {
        "Metric": [
            "Total daily rows",
            "Feature columns",
            "GHI train days",
            "GHI test days",
            "DNI train days",
            "DNI test days",
            "Feature matrix shape",
        ],
        "Value": [
            len(daily),
            len(feature_cols_daily),
            len(X_ghi_d_train),
            len(X_ghi_d_test),
            len(X_dni_d_train),
            len(X_dni_d_test),
            f"{X_daily.shape[0]} rows x {X_daily.shape[1]} cols",
        ],
    }
)

print("\nDaily dataset summary table:")
print(daily_summary_table.to_string(index=False))
print("\n Step 4 done. Ready for model training in Step 5.")
print(" New variables (X_ghi_d_train, X_ghi_d_test etc.) added to memory for daily model training and testing:")
print(f"  Feature matrix shape : {X_daily.shape}")



print_step("# STEP 4 finished");
#-----------------------------------------
# STEP 4 - ENDS
#-----------------------------------------




















#-----------------------------------------
# STEP 5 - TRAIN MODELS and PREDICT
#-----------------------------------------
"""# # We run four separate experiments:
            #   Experiment 1 - Hourly GHI  (instantaneous)
            #   Experiment 2 - Hourly DNI  (instantaneous)
            #   Experiment 3 - Daily GHI
            #   Experiment 4 - Daily DNI
            #  
            #   Many models are trained in each experiment:
            #   LR, DT, RF, ET, GBM, XGBoost, k-NN
            #
#   Five metrics are recorded for each: #   R2, MAE, MSE, RMSE, MASE  """


print_step("STEP 5 starts"); 
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (RandomForestRegressor,
                              ExtraTreesRegressor,
                              GradientBoostingRegressor,
                              AdaBoostRegressor,
                              HistGradientBoostingRegressor)
from sklearn.neighbors import KNeighborsRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
from sklearn.base import clone
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
import warnings
warnings.filterwarnings("ignore")

# STEP 5.1 DEFINE THE FIVE METRICS  : R2, MAE, MSE, RMSE, MASE
def mase(y_true, y_pred, m):
    """
    Mean Absolute Scaled Error.   
    Used instead of MAPE when data contains zeros.
    m = seasonal period (24 for hourly, 365 for daily).
    A value below 1 means the model beats a naive forecast.
    """
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    mae_model = np.mean(np.abs(y_true - y_pred))
    naive     = np.mean(np.abs(y_true[m:] - y_true[:-m]))
    return round(mae_model / naive, 4) if naive != 0 else np.nan



# the function that makes training, prediction and calculate metrics. Returns metrics.
def evaluate(model, X_train, X_test, y_train, y_test, m):
    """Train a model and return all five metrics on the test set."""
    model.fit(X_train, y_train)      #
    y_pred = model.predict(X_test)
    return {
        "R2"  : round(r2_score(y_test, y_pred),                    4),
        "MAE" : round(mean_absolute_error(y_test, y_pred),          4),
        "MSE" : round(mean_squared_error(y_test, y_pred),           4),
        "RMSE": round(np.sqrt(mean_squared_error(y_test, y_pred)),  4),
        "MASE": mase(y_test, y_pred, m),
    }

# STEP 5.2 DEFINE MODELS

# Histogram-based Gradient Boosting Regression Trees (HistGBRT)
models = {
   "LR"     : LinearRegression(),
   "DT"     : DecisionTreeRegressor(max_depth=None, random_state=42),
   "RF"     : RandomForestRegressor(n_estimators=100, random_state=42),
  #"ET"     : ExtraTreesRegressor(n_estimators=100, random_state=42),
   "GBM"    : GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42),
  #"HistGBRT": HistGradientBoostingRegressor(max_iter=100, learning_rate=0.1, max_depth=None, random_state=42),
  #"LGBM"   : LGBMRegressor(n_estimators=100, learning_rate=0.1, verbose=-1, random_state=42),
   "XGBoost": XGBRegressor(n_estimators=100, eta=0.3, max_depth=6, verbosity=0, random_state=42),
  #"AdaBoost": AdaBoostRegressor(n_estimators=100, learning_rate=0.1, random_state=42),
   "k-NN"   : Pipeline([("scaler", StandardScaler()), ("knn", KNeighborsRegressor(n_neighbors=5))]),
  #"MLP"    : Pipeline([("scaler", StandardScaler()), ("mlp", MLPRegressor(hidden_layer_sizes=(100,), activation="relu", solver="adam", max_iter=1000, random_state=42))]),
}
# NOTE: k-NN and MLP are distance/gradient-based models, 
#               so both are wrapped in a Pipeline with StandardScaler to normalise feature scales
#              (e.g. temperature 0-40 vs. pressure 980-1000) before training. 
#               The other (tree-based/linear) models do not need this.


# STEP 5.2.1 POPULATE MODELS WITH HYBRIDIZATION OF MODELS
from sklearn.ensemble import StackingRegressor
#This step injects a new model. 

# 1. Ortak meta-learner (Hakem model)
meta_learner = LinearRegression() #Final meta-learner to blend predictions smoothly without overfitting

# 2. Base estimators for the ensemble (Diversity setup using your best model + different architectures)
estimators_1 = [
    ('knn', models['k-NN']),
    ('dt', models['DT']),
    ('gbm', models['GBM'])
]

estimators_2 = [
    ('knn', models['k-NN']),
    ('dt', models['DT']),
    ('gbm', models['GBM']),
    ('rf', models['RF'])
]

estimators_3 = [
    ('knn', models['k-NN']),
    ('dt', models['DT']),
    ('gbm', models['GBM']),
    ('rf', models['RF']),
    ('xgboost', models['XGBoost'])
]
# 3. Define and inject the Hybrid Stacking Regressor into the main models dictionary
#a new hybrid model inserted into models
models['Hybrid_1'] = StackingRegressor(
    estimators=estimators_1,
    final_estimator=meta_learner,
    cv=5,
    n_jobs=-1
)

models['Hybrid_2'] = StackingRegressor(
    estimators=estimators_2,
    final_estimator=meta_learner,
    cv=5,
    n_jobs=-1
)

models['Hybrid_3'] = StackingRegressor(
    estimators=estimators_3,
    final_estimator=meta_learner,
    cv=5,
    n_jobs=-1
)







# STEP 5.3. DEFINE THE FOUR PREDICTION EXPERIMENTS

experiments = [
    ("Hourly GHI", X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test,   24),
    ("Hourly DNI", X_dni_train, X_dni_test, y_dni_train, y_dni_test,   24),
    ("Daily GHI",  X_ghi_d_train, X_ghi_d_test, y_ghi_d_train, y_ghi_d_test, 365),
    ("Daily DNI",  X_dni_d_train, X_dni_d_test, y_dni_d_train, y_dni_d_test, 365),
]

# STEP 5.4. TRAIN AND EVALUATE ALL selected MODELS
# Results are stored in a dictionary so we can print comparison tables and build plots afterwards.

#Calculate metrics
all_results = {}   # { experiment_name : { model_name : metrics } }
print("Training all models on all four experiments: ");
# OUTER LOOP: goes through the 4 experiments (Hourly GHI, Hourly DNI, Daily GHI, Daily DNI)
for exp_name, Xtr, Xte, ytr, yte, m in experiments:
    print(f"\n{'-' * 65}")
    print(f"  Experiment : {exp_name}")
    print(f"  Train rows : {len(Xtr)}    Test rows : {len(Xte)}")
    print(f"{'-' * 65}")
    header = (
        f"  {'Model':<10}  {'R2':>7}  {'MAE':>8}  "
        f"{'MSE':>10}  {'RMSE':>8}  {'MASE':>7}"
    )
    print(header)
    print(f"  {'-'*10}  {'-'*7}  {'-'*8}  {'-'*10}  {'-'*8}  {'-'*7}")
    exp_results = {}

    # INNER LOOP: for the current experiment, trains + evaluates each of the 9 models
    for model_name, model in models.items():
        #result keeps the train results of evaluate()
        #evaluate() has training lines in  def evaluate() which are  model.fit(X_train, y_train). The next line, y_pred = model.predict(X_test), then generates predictions used to compute the metrics.
        result = evaluate(clone(model), Xtr, Xte, ytr, yte, m)          # clone() opens a fresh copy so previous training does not carry over between experiments
        exp_results[model_name] = result

        mase_str = f"{result['MASE']:>7.4f}" if result["MASE"] \
                   is not np.nan else "    n/a"
        print(f"  {model_name:<10}  "
              f"{result['R2']:>7.4f}  "
              f"{result['MAE']:>8.4f}  "
              f"{result['MSE']:>10.4f}  "
              f"{result['RMSE']:>8.4f}  "
              f"{mase_str}")
    all_results[exp_name] = exp_results

    # Find and highlight the best model by R2
    best = max(exp_results, key=lambda k: exp_results[k]["R2"])
    print(f"\n  Best model for {exp_name} : "f"{best}  (R2 = {exp_results[best]['R2']})")




"""
# STEP 5.5 PRINT SCORES
print("\nSUMMARY - R2 scores for all selected models across all experiments")
summary_header = (
    f"  {'Model':<10}  {'Hourly GHI':>12}  {'Hourly DNI':>12}  "
    f"{'Daily GHI':>11}  {'Daily DNI':>11}"
)
print(summary_header)
print(f"  {'-'*10}  {'-'*12}  {'-'*12}  {'-'*11}  {'-'*11}")

for model_name in models.keys():
    r_hghi = all_results["Hourly GHI"][model_name]["R2"]
    r_hdni = all_results["Hourly DNI"][model_name]["R2"]
    r_dghi = all_results["Daily GHI"][model_name]["R2"]
    r_ddni = all_results["Daily DNI"][model_name]["R2"]
    print(f"  {model_name:<10}  {r_hghi:>12.4f}  {r_hdni:>12.4f}  "
          f"{r_dghi:>11.4f}  {r_ddni:>11.4f}")

print_step(" Step 5 finished.")
print("'all_results' dictionary holds every metric for every model and experiment ")



# STEP 5.5.1 SCORE SUMMARY TABLE OF GHI EXPERIMENTS
print("\nSUMMARY - GHI-only metrics for all selected models (Hourly + Daily)")
ghi_header = (
    f"  {'Model':<10}  {'Hourly R2':>10}  {'Hourly MAE':>11}  {'Hourly MSE':>11}  "
    f"{'Hourly RMSE':>12}  {'Hourly MASE':>12}  "
    f"{'Daily R2':>9}  {'Daily MAE':>10}  {'Daily MSE':>10}  "
    f"{'Daily RMSE':>11}  {'Daily MASE':>11}"
)
print(ghi_header)
print(f"  {'-'*10}  {'-'*10}  {'-'*11}  {'-'*11}  {'-'*12}  {'-'*12}  "
      f"{'-'*9}  {'-'*10}  {'-'*10}  {'-'*11}  {'-'*11}")

for model_name in models.keys():
    h = all_results["Hourly GHI"][model_name]
    d = all_results["Daily GHI"][model_name]
    h_mase = f"{h['MASE']:>12.4f}" if h["MASE"] else f"{'nan':>12}"
    d_mase = f"{d['MASE']:>11.4f}" if d["MASE"] else f"{'nan':>11}"
    print(f"  {model_name:<10}  {h['R2']:>10.4f}  {h['MAE']:>11.4f}  {h['MSE']:>11.4f}  "
          f"{h['RMSE']:>12.4f}  {h_mase}  "
          f"{d['R2']:>9.4f}  {d['MAE']:>10.4f}  {d['MSE']:>10.4f}  "
          f"{d['RMSE']:>11.4f}  {d_mase}")



# STEP 5.5.2 SCORE SUMMARY TABLE OF DNI EXPERIMENTS
print("\nSUMMARY - DNI-only metrics for all selected models (Hourly + Daily)")
dni_header = (
    f"  {'Model':<10}  {'Hourly R2':>10}  {'Hourly MAE':>11}  {'Hourly MSE':>11}  "
    f"{'Hourly RMSE':>12}  {'Hourly MASE':>12}  "
    f"{'Daily R2':>9}  {'Daily MAE':>10}  {'Daily MSE':>10}  "
    f"{'Daily RMSE':>11}  {'Daily MASE':>11}"
)
print(dni_header)
print(f"  {'-'*10}  {'-'*10}  {'-'*11}  {'-'*11}  {'-'*12}  {'-'*12}  "
      f"{'-'*9}  {'-'*10}  {'-'*10}  {'-'*11}  {'-'*11}")

for model_name in models.keys():
    h = all_results["Hourly DNI"][model_name]
    d = all_results["Daily DNI"][model_name]
    h_mase = f"{h['MASE']:>12.4f}" if h["MASE"] else f"{'nan':>12}"
    d_mase = f"{d['MASE']:>11.4f}" if d["MASE"] else f"{'nan':>11}"
    print(f"  {model_name:<10}  {h['R2']:>10.4f}  {h['MAE']:>11.4f}  {h['MSE']:>11.4f}  "
          f"{h['RMSE']:>12.4f}  {h_mase}  "
          f"{d['R2']:>9.4f}  {d['MAE']:>10.4f}  {d['MSE']:>10.4f}  "
          f"{d['RMSE']:>11.4f}  {d_mase}")

"""




# STEP 5.6 PRINT ALL SCORES
# One wide table: rows = models, columns = metric-target-resolution
# (R2-GHI-h, R2-DNI-h, R2-GHI-d, R2-DNI-d, MAE-GHI-h, ... , MASE-GHI-d, MASE-DNI-d)

# STEP 5.6.1 - MAP COLUMN SUFFIXES TO EXPERIMENT NAMES USED IN all_results
# "-h" = hourly (instantaneous), "-d" = daily (aggregated)
suffix_to_experiment = {
    "GHI-h": "Hourly GHI",
    "DNI-h": "Hourly DNI",
    "GHI-d": "Daily GHI",
    "DNI-d": "Daily DNI",
}
metrics_order  = ["R2", "MAE", "MSE", "RMSE", "MASE"]           # column block order
suffixes_order = ["GHI-h", "DNI-h", "GHI-d", "DNI-d"]           # column order within each block

# STEP 5.6.2 - BUILD ONE ROW PER MODEL BY READING VALUES OUT OF all_results (filled in Step 5.4)
table_rows = []
for model_name in models.keys():
    row = {"Model": model_name}
    for metric in metrics_order:
        for suffix in suffixes_order:
            exp_name = suffix_to_experiment[suffix]
            row[f"{metric}-{suffix}"] = all_results[exp_name][model_name][metric]
    table_rows.append(row)

all_metrics_table = pd.DataFrame(table_rows)  # keep "Model" as a plain column, not a named index -
                                               # a named index prints on its own line in to_string(),
                                               # which breaks the console->markdown table parser

# STEP 5.6.3 - PRINT THE TABLE
#print("\nALL-METRICS COMPARISON TABLE (rows = models, columns = metric-target-resolution):")
#print(all_metrics_table.round(4).to_string(index=False))


# STEP 5.6.4 - SAVE TABLE FOR THE REPORT
#all_metrics_table.round(4).to_csv("outputs/reports/all_models_all_metrics_table.csv", index=False)

"""# STEP 5.6.5 - GHI-ONLY TABLE (subset of all_metrics_table: only GHI-h / GHI-d columns)
ghi_cols = ["Model"] + [f"{metric}-{suffix}" for metric in metrics_order for suffix in ("GHI-h", "GHI-d")]
ghi_only_table = all_metrics_table[ghi_cols]
print("\nGHI-ONLY METRICS TABLE (rows = models, columns = metric-resolution):")
print(ghi_only_table.round(4).to_string(index=False))
print()
print()
ghi_only_table.round(4).to_csv("outputs/reports/ghi_only_metrics_table.csv", index=False)

# STEP 5.6.6 - DNI-ONLY TABLE (subset of all_metrics_table: only DNI-h / DNI-d columns)
dni_cols = ["Model"] + [f"{metric}-{suffix}" for metric in metrics_order for suffix in ("DNI-h", "DNI-d")]
dni_only_table = all_metrics_table[dni_cols]
print("\nDNI-ONLY METRICS TABLE (rows = models, columns = metric-resolution):")
print(dni_only_table.round(4).to_string(index=False))
print()
print()
dni_only_table.round(4).to_csv("outputs/reports/dni_only_metrics_table.csv", index=False)
"""


# STEP 5.6.7 - HOURLY TABLE (subset of all_metrics_table: only GHI-h , DNI-h columns)
hourly_cols = ["Model"] + [f"{metric}-{suffix}" for metric in metrics_order for suffix in ("GHI-h", "DNI-h")]
hourly_only_table = all_metrics_table[hourly_cols]
print("HOURLY-ONLY METRICS TABLE (rows = models, columns = metric-target, GHI-h & DNI-h):")
print(hourly_only_table.round(3).to_string(index=False))


# STEP 5.6.8 - DAILY TABLE (subset of all_metrics_table: only GHI-d , DNI-d columns)
daily_cols = ["Model"] + [f"{metric}-{suffix}" for metric in metrics_order for suffix in ("GHI-d", "DNI-d")]
daily_only_table = all_metrics_table[daily_cols]
print("DAILY-ONLY METRICS TABLE (rows = models, columns = metric-target, GHI-d & DNI-d):")
print(daily_only_table.round(3).to_string(index=False))

#-----------------------------------------
# STEP 5 - ENDS
#-----------------------------------------








#-----------------------------------------
# STEP 6 - 10-FOLD CROSS VALIDATION
#-----------------------------------------
# In Step 4 and Step 5 we trained on one fixed 80/20 split.  The risk is that split might be lucky or unlucky by chance.
# Cross-validation fixes this by repeating the experiment 10 times, each time using a different 10% as the test set
# and the remaining 90% for training. The final score is the average across all 10 rounds.
#
# If Step 4-5 and Step 6 scores are close → the model is consistent and trustworthy.If they are very different → the Step 4-5 result was lucky.
#For each experiment you get a table showing CV R2, CV MAE, and CV RMSE averaged across all 10 folds, plus a ±std value in brackets. Then a final comparison table puts Step 11 and Step 12 R2 side by side so you can instantly see how stable each model is.

print_step("STEP 6 starts");
from sklearn.model_selection import KFold, cross_validate

# Step 6.1. DEFINE THE CROSS-VALIDATION STRATEGY
# n_splits=10  → 10 folds (rounds)
# shuffle=True → randomly mix rows before splitting so folds are not just sequential time blocks
# random_state=42 → reproducible shuffle every run
kf = KFold(n_splits=10, shuffle=True, random_state=42)


# Step 6.2. DEFINE THE FOUR FULL DATASETS
# Note: cross_validate works on the FULL dataset (X, y) -  it handles the splitting internally across all 10 folds.
# We do NOT pass X_train / X_test here.
cv_experiments = [
    ("Hourly GHI", daytime[feature_cols],       daytime["GHI"]),
    ("Hourly DNI", daytime[feature_cols],       daytime["DNI"]),
    ("Daily GHI",  daily[feature_cols_daily],   daily["GHI_daily_kWh"]),
    ("Daily DNI",  daily[feature_cols_daily],   daily["DNI_daily_kWh"]),
]

# Step 6.3. RUN CROSS-VALIDATION FOR ALL selected MODELS
cv_results = {}   # stores results for the comparison table
print("10-Fold Cross-Validation Results: ");
print("(Each score is the average across 10 independent folds)")

for exp_name, X_full, y_full in cv_experiments:
    print(f"\n{'-' * 65}")
    print(f"  Experiment : {exp_name}   |   Total rows : {len(X_full)}")
    print(f"  Each fold  : ~{len(X_full)//10} rows for testing, "  f"~{len(X_full) - len(X_full)//10} rows for training")
    print(f"{'-' * 65}")
    print(f"  {'Model':<10}  {'CV R2':>8}  {'CV MAE':>9}  {'CV RMSE':>9}")
    print(f"  {'-'*10}  {'-'*8}  {'-'*9}  {'-'*9}")

    exp_cv = {}

    for model_name, model in models.items():
        # cross_validate trains and tests across all 10 folds
        # n_jobs=-1 uses all CPU cores to run folds in parallel
        cv = cross_validate(
            clone(model), X_full, y_full,
            cv=kf,
            scoring=["r2",
                     "neg_mean_absolute_error",
                     "neg_root_mean_squared_error"],
            n_jobs=-1
        )

        # Scores are negative for MAE/RMSE in sklearn convention
        # (because sklearn minimises, so lower = better).
        # We flip the sign back to positive with the minus sign.
        cv_r2   =  cv["test_r2"].mean()
        cv_mae  = -cv["test_neg_mean_absolute_error"].mean()
        cv_rmse = -cv["test_neg_root_mean_squared_error"].mean()
        cv_r2_std = cv["test_r2"].std()

        exp_cv[model_name] = {
            "CV_R2"  : round(cv_r2,   4),
            "CV_MAE" : round(cv_mae,  4),
            "CV_RMSE": round(cv_rmse, 4),
            "CV_R2_std": round(cv_r2_std, 4),
        }

        print(f"  {model_name:<10}  "
              f"{cv_r2:>8.4f}  "
              f"{cv_mae:>9.4f}  "
              f"{cv_rmse:>9.4f}  "
              f"(±{cv_r2_std:.4f})")

    cv_results[exp_name] = exp_cv

    best_cv = max(exp_cv, key=lambda k: exp_cv[k]["CV_R2"])
    print(f"\n  Best model : {best_cv}  " f"(CV R2 = {exp_cv[best_cv]['CV_R2']}  " f"± {exp_cv[best_cv]['CV_R2_std']})")



# Step 6.4. COMPARISON TABLE - Step 6 vs Step 7 R2 scores
# This is the key check. If the two R2 values are close, the model is stable. A big gap means the Step 6 result was influenced by how the data happened to be split.

print(f"\n{'=' * 65}")
print("COMPARISON - Single split R2 (STEP 5) vs CV R2 (STEP 7)")
print("A small difference means the model is stable and trustworthy")
print(f"{'=' * 65}")

for exp_name in [e[0] for e in cv_experiments]:
    print(f"\n  {exp_name}")
    print(f"  {'Model':<10}  {'Step 5 R2':>11}  "
          f"{'Step 7 CV R2':>14}  {'CV Std':>9}  {'Difference':>11}")
    print(f"  {'-'*10}  {'-'*11}  {'-'*14}  {'-'*9}  {'-'*11}")
    for model_name in models.keys():
        s11 = all_results[exp_name][model_name]["R2"]
        s12 = cv_results[exp_name][model_name]["CV_R2"]
        s12_std = cv_results[exp_name][model_name]["CV_R2_std"]
        diff = abs(s11 - s12)
        flag = "  cv is ok." if diff <= 0.05 else "  cv is not ok.check."
        print(f"  {model_name:<10}  {s11:>11.4f}"  f"{s12:>14.4f}  {s12_std:>9.4f}  {diff:>11.4f}{flag}")



# Step 6.5. WIDE COMPARISON TABLE - all experiments side by side
# One row per model. For each experiment we show a pair of columns:
# R2 (single split, Step 5) and CV-R2 (10-fold, Step 7), so the reader can
# scan a single model across every experiment on one line.

exp_names = [e[0] for e in cv_experiments]

# Turn each experiment name into a short column suffix, e.g.
# "Hourly GHI" -> "h_GHI", "Daily DNI" -> "d_DNI". This keeps the
# single-row header compact while still identifying each column.
def exp_suffix(exp_name):
    period, target = exp_name.split()
    return f"{period[0].lower()}_{target}"

# One flat header row: a labelled R2 and CV_R2 column per experiment.
col_w = 13
headers = []
for exp_name in exp_names:
    suffix = exp_suffix(exp_name)
    headers.append(f"R2_{suffix}")
    headers.append(f"CV_R2_{suffix}")

table_w = 12 + col_w * len(headers)
print(f"\n{'=' * table_w}")
print("STEP 6.5 - WIDE COMPARISON TABLE (R2 vs CV-R2 for all experiments)")
print(f"{'=' * table_w}")

# Single header row at the top.
header = f"  {'Model':<10}" + "".join(f"{h:>{col_w}}" for h in headers)
print(header)
print(f"  {'-'*10}" + f"{'-'*col_w}" * len(headers))

# Print one row per model, pulling R2 from Step 5 and CV-R2 from Step 7.
for model_name in models.keys():
    row = f"  {model_name:<10}"
    for exp_name in exp_names:
        r2    = all_results[exp_name][model_name]["R2"]
        cv_r2 = cv_results[exp_name][model_name]["CV_R2"]
        row += f"{r2:>{col_w}.4f}{cv_r2:>{col_w}.4f}"
    print(row)

print("  cv_results dictionary holds all cross-validation scores.")
print_step("STEP 6 ends")
#-----------------------------------------
# STEP 6 - ENDS
#-----------------------------------------













#-----------------------------------------
# STEP 7 - CORRELATION HEATMAPS
#-----------------------------------------
# Pearson correlation between all features and both targets, for the hourly
# (daytime-filtered) and daily datasets. Correlation shows the raw linear
# relationship of each feature with GHI/DNI - this is independent of and
# complements SHAP (Step 8), which instead measures each feature's
# contribution inside a trained model.
# matplotlib only (no seaborn), fixed -1..+1 colour scale so the two heatmaps
# are directly comparable.

print_step("Step 7 starts")

def plot_corr_heatmap(corr, title, fname, targets=("GHI", "DNI")):
    """Draw an annotated correlation heatmap with imshow and save as PNG.
    Also prints a data-driven figure comment naming the strongest positive
    and negative correlations with the first target."""
    fig, ax = plt.subplots(figsize=(0.9 * len(corr) + 2, 0.9 * len(corr) + 1))
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr))); ax.set_xticklabels(corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr))); ax.set_yticklabels(corr.columns)
    for r in range(len(corr)):
        for c in range(len(corr)):
            v = corr.values[r, c]
            # white text on dark (strong-correlation) cells, black on light ones
            ax.text(c, r, f"{v:.2f}", ha="center", va="center", fontsize=8,
                    color="white" if abs(v) > 0.6 else "black")
    ax.set_title(title)
    fig.colorbar(im, ax=ax, shrink=0.8, label="Pearson r")
    plt.tight_layout()
    plt.savefig(fname, dpi=150)
    plt.close(fig)
    print(f"Saved: {fname}")



# Hourly: daytime-filtered features + both targets, short labels for readability
corr_hourly = daytime[feature_cols + ["GHI", "DNI"]].corr().rename(
    columns=summary_labels, index=summary_labels).round(2)
print(f"\nHourly correlation matrix shape: {corr_hourly.shape}")
print("\nHourly Pearson correlation with the targets:")
print(corr_hourly[["GHI", "DNI"]].to_string())
plot_corr_heatmap(corr_hourly, "Hourly correlation (daytime data) - New Orleans",
                  "outputs/plots/Step_7_correlation_hourly.png")

# Daily: aggregated features + both daily targets
corr_daily = daily[feature_cols_daily + ["GHI_daily_kWh", "DNI_daily_kWh"]].corr().rename(
    columns=daily_summary_labels, index=daily_summary_labels).round(2)
print(f"\nDaily correlation matrix shape: {corr_daily.shape}")
print("\nDaily Pearson correlation with the targets:")
print(corr_daily[["GHI", "DNI"]].to_string())
plot_corr_heatmap(corr_daily, "Daily correlation - New Orleans",
                  "outputs/plots/Step_7_correlation_daily.png")
print()

print_step("Step 7 finished")
#-----------------------------------------
# STEP 7 - ENDS
#-----------------------------------------











#-----------------------------------------
# STEP 8 - SHAP FEATURE IMPORTANCE ANALYSIS
#-----------------------------------------
# SHAP (SHapley Additive exPlanations) measures how much each input feature contributed to each individual prediction.
# Unlike simple correlation, SHAP accounts for interactions between features and gives a direction (positive/negative).
# This version runs SHAP for every model defined in Step 6 and creates a separate figure for each model.
import shap
print_step("Step 8 starts")


# STEP 8.1 PREPARE THE FOUR EXPERIMENTS
# For hourly data we use a random sample of 300 rows to keep computation fast. For daily data we use all available rows.
shap_experiments = [
    ("Hourly GHI", daytime[feature_cols], daytime["GHI"], feature_cols),
    ("Hourly DNI", daytime[feature_cols], daytime["DNI"], feature_cols),
    ("Daily GHI",  daily[feature_cols_daily], daily["GHI_daily_kWh"], feature_cols_daily),
    ("Daily DNI",  daily[feature_cols_daily], daily["DNI_daily_kWh"], feature_cols_daily),
]

# STEP 8.2 PREPARE HUMAN-READABLE FEATURE NAMES FOR FIGURES
display_hourly = {
    "Temperature"        : "Temperature (T)",
    "Wind Speed"         : "Wind Speed (W)",
    "delta"              : "Declination Angle (delta)",
    "Solar Zenith Angle" : "Solar Zenith Angle (z)",
    "Pressure"           : "Pressure (P)",
    "Relative Humidity"  : "Humidity (H)",
    "Cloud Type"         : "Cloud Type (0-9)",
    "Ozone"              : "Ozone (O)",
    "Wind Direction"     : "Wind Direction (WD)",
    "Precipitable Water" : "Precipitable Water (PW)",
}

display_daily = {
    "T_avg" : "Avg Temperature",
    "W_avg" : "Avg Wind Speed",
    "delta" : "Declination Angle (delta)",
    "P_avg" : "Avg Pressure",
    "H_avg" : "Avg Humidity",
    "KT"    : "Clearness Index (KT)",
}




def group_onehot_shap(shap_vals, sample, feature_cols, prefix, group_name, raw_series):
    """Collapse one-hot SHAP columns for a categorical feature into a single group.
    SHAP values are additive, so summing the one-hot columns' SHAP values per sample
    gives the exact total contribution of the original feature. This keeps Cloud Type
    as one bar/line in every SHAP plot instead of ten near-invisible CloudType_X ones."""
    group_cols = [c for c in feature_cols if c.startswith(prefix)]
    if not group_cols:
        return np.asarray(shap_vals), sample, feature_cols

    idx = [feature_cols.index(c) for c in group_cols]
    keep_idx = [i for i in range(len(feature_cols)) if i not in idx]

    vals = np.asarray(shap_vals)
    grouped_val = vals[:, idx].sum(axis=1, keepdims=True)
    new_vals = np.concatenate([vals[:, keep_idx], grouped_val], axis=1)

    new_sample = sample[[feature_cols[i] for i in keep_idx]].copy()
    new_sample[group_name] = raw_series.loc[sample.index].values

    new_feature_cols = [feature_cols[i] for i in keep_idx] + [group_name]
    return new_vals, new_sample, new_feature_cols




""""""
# STEP 8.3 COMPUTE SHAP VALUES FOR THE BEST MODEL OF EACH EXPERIMENT
# Instead of running SHAP for every model, we look up the best model per experiment
# (by R2, from the Step 5 results) and only compute SHAP for that one - this saves a lot
# of time, especially for non-tree models where SHAP falls back to the slow general explainer.
shap_values_store = {}

print("Computing SHAP values for the best model of each experiment...")

# Loop through each experiment, pick its best model by R2, and run SHAP analysis only on that model.
for exp_name, X_full, y_full, fcols in shap_experiments: #for each experiment
    best_model_name = max(all_results[exp_name], key=lambda k: all_results[exp_name][k]["R2"])
    base_model = models[best_model_name]
    model_store = shap_values_store.setdefault(best_model_name, {})
    print(f"\n\nExperiment: {exp_name}  ->  Best model: {best_model_name} "
          f"(R2 = {all_results[exp_name][best_model_name]['R2']})")

    model = clone(base_model)
    model.fit(X_full, y_full)
    sample = X_full.sample(min(300, len(X_full)), random_state=42)

    # Use the fast tree-based SHAP path for ensemble/tree models; use the general explainer for non-tree models.
    if isinstance(model, (RandomForestRegressor, ExtraTreesRegressor,
                          GradientBoostingRegressor, HistGradientBoostingRegressor,
                          XGBRegressor, LGBMRegressor)):
        explainer = shap.TreeExplainer(model)
        shap_vals = explainer.shap_values(sample)

    else:
        # 1. Hatayı ve uyarıyı engellemek için arka plan (referans) verisini 100 örnekle sınırlıyoruz
        bg_sample = sample.sample(min(100, len(sample)), random_state=42)
        
        # 2. Açıklayıcıyı bu temiz 100 örnekli veriyle başlatıyoruz (Hata veren parametreyi kaldırdık)
        explainer = shap.Explainer(model.predict, bg_sample)
        
        # 3. silent=True ile akan yazıyı gizleyerek 300 örneğin tamamı için SHAP değerlerini hesaplıyoruz
        # the SHAP values are held in the local variable shap_vals 
        shap_vals = explainer(sample, silent=True).values


    # Normalize shap_vals to a plain 2D array (n_samples, n_features) before any
    # further processing; regression single-output models return this directly,
    # older SHAP versions can return a one-item list here.
    if isinstance(shap_vals, list) and len(shap_vals) == 1:   # normalization check
        shap_vals = shap_vals[0]

    # Group the one-hot Cloud Type SHAP columns back into a single "Cloud Type"
    # column so bar/beeswarm/waterfall/force plots show one feature, not ten
    # (see group_onehot_shap above - SHAP values are additive across columns).
    if not isinstance(shap_vals, list):
        shap_vals, sample, fcols = group_onehot_shap(
            shap_vals, sample, fcols, prefix="CloudType_",
            group_name="Cloud Type", raw_series=daytime["Cloud Type"],   #cloud type'ları tek değer olarak topla. shap_vals'ı güncelle
        )

    #mean-shap_vals values are calculated abd ranked by mean_abs 
    if isinstance(shap_vals, list):
        shap_arr = np.array(shap_vals)
        if shap_arr.ndim == 3:
            mean_abs = np.abs(shap_arr).mean(axis=(0, 1))
        else:
            mean_abs = np.abs(shap_arr).mean(axis=0)
    else:
        shap_arr = np.array(shap_vals)
        mean_abs = np.abs(shap_arr).mean(axis=0) if shap_arr.ndim == 2 else np.abs(shap_arr).mean()

    #store wining model's values and details to be printed and plotted later
    model_store[exp_name] = {
        "model"         : model,
        "explainer"     : explainer,
        "shap_values"   : shap_vals,
        "sample"        : sample,
        "mean_abs_shap" : mean_abs,
        "feature_cols"  : fcols,
        "display"       : display_hourly if "Hourly" in exp_name else display_daily,
    }



    # Print ordered feature importance result
    print(f"SHAP table for {exp_name} experiment:")
    sorted_idx = np.argsort(mean_abs)[::-1]
    print(f"\n  {exp_name} - features ranked by mean |SHAP|:")
    print(f"  {'Feature':<28}  {'Mean |SHAP|':>12}")
    print(f"  {'-'*28}  {'-'*12}")
    for i in sorted_idx:
        fname = model_store[exp_name]["display"].get(fcols[i], fcols[i])
        print(f"  {fname:<28}  {mean_abs[i]:>12.4f}")
    print();


# Step 8.4+ all read from shap_values_store[model_name][exp_name], built above.
# Fields used downstream: "shap_values" (bar/beeswarm/waterfall/force/decision plots),
# "sample" (the rows those SHAP values belong to), "explainer" (re-queried for single-day
# and 30-day window waterfall/force/decision plots), "feature_cols" and "display"
# (axis/feature labels), and "mean_abs_shap" (ranking table + "most important feature" summary).


# STEP 8.4 PLOT - SHAP BAR PLOTS USING SHAP'S BUILT-IN BAR FUNCTION
# This block loops through every trained model and every experiment,
# then produces and saves a SHAP bar plot for each combination.
# The first attempt uses SHAP's standard plotting API. If the stored
# SHAP values are not in the expected format, it falls back to
# constructing a shap.Explanation object manually and plotting that.
for model_name, model_store in shap_values_store.items(): # loop through each model
    for exp_name, store in model_store.items(): #loop through each experiment
        shap_vals = store["shap_values"]
        sample = store["sample"]

        plt.figure(figsize=(10, 6))
        try:
            shap.plots.bar(shap_vals, max_display=10, show=False)
        except TypeError:
            shap.plots.bar(
                shap.Explanation(
                    values=np.asarray(shap_vals),
                    base_values=np.zeros(len(sample)),
                    data=sample.values,
                    feature_names=sample.columns.tolist(),
                ),
                max_display=10,
                show=False,
            )

        #shap bar plot
        plt.title(f"SHAP Bar Plot - {model_name} - {exp_name}", fontsize=12, fontweight="bold")
        plt.tight_layout()
        plt.savefig(
            f"outputs/plots/shap_bar_{model_name.lower()}_{exp_name.lower().replace(' ', '_')}.png",
            dpi=150,
            bbox_inches="tight",
        )
        plt.close()



        # Add a SHAP bee swarm summary plot for the same model/experiment.
        plt.figure(figsize=(10, 6))
        try:
            shap.summary_plot(shap_vals, sample, plot_type="dot", show=False)
        except Exception:
            shap.summary_plot(
                shap.Explanation(
                    values=np.asarray(shap_vals),
                    base_values=np.zeros(len(sample)),
                    data=sample.values,
                    feature_names=sample.columns.tolist(),
                ),
                plot_type="dot",
                show=False,
            )

        # bee swarm summary plot 
        plt.title(f"SHAP Bee Swarm Summary - {model_name} - {exp_name}", fontsize=12, fontweight="bold")
        plt.tight_layout()
        plt.savefig(
            f"outputs/plots/shap_beeswarm_{model_name.lower()}_{exp_name.lower().replace(' ', '_')}.png",
            dpi=150,
            bbox_inches="tight",
        )
        plt.close()

  

        # Plot local SHAP waterfall and force plots for the clearest and most overcast days.
        if "Daily" in exp_name:
            # use the full daily dataset in the experiment for selecting extreme days
            full_X = daily[store["feature_cols"]]
            full_y = daily["GHI_daily_kWh"] if "GHI" in exp_name else daily["DNI_daily_kWh"]

            # Find clearest and most overcast days by KT
            clearest_idx = daily["KT"].idxmax()     #clearest day has the highest KT value (max 1)
            overcast_idx = daily["KT"].idxmin()     #overcast day has the lowest KT value (min 0)

            # Generate SHAP waterfall and force plots for both clearest and overcast days
            for label, idx in [("clearest", clearest_idx), ("overcast", overcast_idx)]:
                x_row = full_X.loc[[idx]]
                if isinstance(shap_vals, list):
                    expl = store["explainer"]
                    shap_exp = expl(x_row)
                else:
                    expl = store["explainer"]
                    shap_exp = expl(x_row)

                plt.figure(figsize=(10, 6))
                try:
                    shap.plots.waterfall(shap_exp[0], show=False)
                except Exception:
                    shap.plots.waterfall(shap_exp, show=False)
               
                # waterfall plot
                plt.title(f"SHAP Waterfall - {model_name} - {exp_name} - {label} day", fontsize=12, fontweight="bold")
                plt.tight_layout()
                plt.savefig(
                    f"outputs/plots/shap_waterfall_{model_name.lower()}_{exp_name.lower().replace(' ', '_')}_{label}.png",
                    dpi=150,
                    bbox_inches="tight",
                )
                plt.close()



                plt.figure(figsize=(10, 6))
                try:
                    shap.plots.force(shap_exp[0], matplotlib=True, show=False)
                except Exception:
                    shap.plots.force(shap_exp, matplotlib=True, show=False)
                
                # force plot
                plt.title(f"SHAP Force - {model_name} - {exp_name} - {label} day", fontsize=12, fontweight="bold")
                plt.tight_layout()
                plt.savefig(
                    f"outputs/plots/shap_force_{model_name.lower()}_{exp_name.lower().replace(' ', '_')}_{label}.png",
                    dpi=150,
                    bbox_inches="tight",
                )
                plt.close()

            # Stacked SHAP decision plot: 30-day window (+-15 days) centered on the clearest day.
            # This is the static/matplotlib equivalent of a multi-instance force plot.
            clearest_pos = daily.index.get_loc(clearest_idx)
            window_start = max(0, clearest_pos - 15)
            window_end = min(len(daily), clearest_pos + 15)
            window_idx = daily.index[window_start:window_end]

            window_X = full_X.loc[window_idx]
            window_shap = store["explainer"](window_X)

            plt.figure(figsize=(10, 8))
            shap.decision_plot(
                window_shap.base_values[0],
                window_shap.values,
                window_X,
                show=False,
            )

            # decision plot (stacked, 30-day window centered on clearest day)
            plt.title(
                f"SHAP Decision Plot - {model_name} - {exp_name} - 30-day window centered on clearest day",
                fontsize=12,
                fontweight="bold",
            )
            plt.tight_layout()
            plt.savefig(
                f"outputs/plots/shap_decision_{model_name.lower()}_{exp_name.lower().replace(' ', '_')}_clearest_30d.png",
                dpi=150,
                bbox_inches="tight",
            )
            plt.close()

            # Stacked SHAP force plot: same 30-day window (+-15 days) centered on the clearest day.
            # Force plot only supports a single instance in its static (matplotlib) form, so the
            # multi-instance/stacked version is rendered as an interactive HTML file instead.
            force_html = shap.plots.force(
                window_shap.base_values[0],
                window_shap.values,
                window_X,
            )
            shap.save_html(
                f"outputs/plots/NewOrleans_{model_name.lower()}_force_{exp_name.lower().replace(' ', '_')}_clearest_30d.html",
                force_html,
            )



print("\nANALYSIS: Key findings from your SHAP:")
for model_name, model_store in shap_values_store.items():
    print(f"\n{model_name}:")
    for exp_name in model_store:
        store = model_store[exp_name]
        ma = store["mean_abs_shap"]
        fcols = store["feature_cols"]
        disp = store["display"]
        top_idx = np.argmax(ma)
        top_f = disp.get(fcols[top_idx], fcols[top_idx])
        print(f"  {exp_name:<12} - most important feature : {top_f}")
#-----------------------------------
print_step("Step 8 finished")
#-----------------------------------



#-----------------------------------------
# STEP 8.A - SHAP EXPLAINABILITY SUITE (WINNING MODEL ONLY)
#-----------------------------------------
# This is a simplified, standalone version of Step 8. For each experiment it takes
# the model that already won that experiment (by Step 5 R2), computes its SHAP
# values once, and then produces the four classic SHAP figures from that single
# computation:
#     8.A.4  Bar plot        - global ranking: which feature matters most overall?
#     8.A.5  Bee swarm plot   - global + direction: how each feature pushes predictions.
#     8.A.6  Waterfall plots  - local: how ONE prediction is built feature by feature.
#     8.A.7  Force plots      - local: the same single prediction as a pushing-forces bar.
# It does NOT group Cloud Type and does NOT touch shap_values_store - it stays
# self-contained so each block can be read and run on its own.
#
# WHY read a SHAP figure:
#   - Bar / bee swarm are GLOBAL views (averaged over many rows).
#   - Waterfall / force are LOCAL views (one specific day / hour).
# The global plots answer "what drives the model", the local plots answer
# "why did the model predict THIS value for THIS sample".

print_step("Step 8.A starts")


# ---- 8.A.0  HELPER FUNCTION: MERGE CLOUD TYPE ONE-HOT COLUMNS -----------------------
# Cloud Type was one-hot encoded into many columns (CloudType_0, CloudType_1, ...),
# so every SHAP plot shows a dozen tiny near-invisible Cloud Type bars. SHAP values
# are ADDITIVE, so the true combined effect of Cloud Type is simply the SUM of those
# columns. This helper takes a SHAP Explanation, sums the CloudType_* columns into a
# single "Cloud Type" column, and returns the collapsed Explanation + its new names.
# For daily experiments (no CloudType_* columns) it returns everything unchanged.
def merge_cloudtype(expl, names):
    cloud = [i for i, n in enumerate(names) if str(n).startswith("CloudType_")]
    if not cloud:                                   # nothing to merge (daily data)
        return expl, names
    keep = [i for i in range(len(names)) if i not in cloud]

    v = np.asarray(expl.values)
    d = np.asarray(expl.data)
    merged_val = v[:, cloud].sum(axis=1, keepdims=True)      # additive: SUM the SHAP values
    merged_dat = d[:, cloud].argmax(axis=1).reshape(-1, 1)   # which cloud code was active (for colour)
    new_values = np.concatenate([v[:, keep], merged_val], axis=1)
    new_data   = np.concatenate([d[:, keep], merged_dat], axis=1)
    new_names  = [names[i] for i in keep] + ["Cloud Type"]
    return shap.Explanation(values=new_values, base_values=expl.base_values,
                            data=new_data, feature_names=new_names), new_names


# for each experiment plot shap images for best models
for exp_name, X_full, y_full, fcols in shap_experiments:

    # ---- 8.A.1  FIT THE WINNING MODEL FOR THIS EXPERIMENT -----------------
    # Look up the model that scored the highest R2 in Step 5 for this experiment,
    # then clone + refit it on the full feature matrix so SHAP explains a fresh,
    # fully-trained copy (clone avoids mutating the model stored elsewhere).
    best_model_name = max(all_results[exp_name], key=lambda k: all_results[exp_name][k]["R2"])
    model = clone(models[best_model_name])
    model.fit(X_full, y_full)

    # ---- 8.A.2  TAKE A SMALL SAMPLE OF ROWS ------------------------------
    # SHAP is computed per row, so explaining every row would be slow. Tree models
    # are fast (exact SHAP), so they get 300 rows; non-tree models fall back to the
    # slow row-by-row PermutationExplainer, so we cap them at 100 rows to keep the
    # wait reasonable - 100 rows is still plenty for stable global rankings.
    is_tree = isinstance(model, (RandomForestRegressor, ExtraTreesRegressor,
                                 GradientBoostingRegressor, HistGradientBoostingRegressor,
                                 XGBRegressor, LGBMRegressor))
    n_rows = 300 if is_tree else 100    #take 100 samples instead of 300 for speed
    sample = X_full.sample(min(n_rows, len(X_full)), random_state=42)

    # ---- 8.A.3  COMPUTE SHAP VALUES AS AN EXPLANATION OBJECT -------------
    # Tree-based models use the fast exact TreeExplainer; other models fall back to
    # the slower general Explainer with a small background set. In BOTH cases we call
    # the explainer in its "callable" form -> it returns a shap.Explanation that
    # carries .values, .base_values and .data. Waterfall and force plots need those
    # base_values, so this single object feeds all four plot types below.
    if is_tree:
        explainer = shap.TreeExplainer(model)   # tree modeli için hassas ol
    else:
        background = sample.sample(min(100, len(sample)), random_state=42)
        explainer = shap.Explainer(model.predict, background)

    # The two explainers accept DIFFERENT keywords, so we branch on is_tree:
    #   - TreeExplainer  accepts check_additivity (turn off rare numeric crashes),
    #                    but NOT silent (it has no progress bar anyway).
    #   - general Explainer accepts silent=True (hides the per-row "PermutationExplainer
    #                    6/300" tqdm bar), but NOT check_additivity.
    if is_tree:
        shap_exp = explainer(sample, check_additivity=False)
    else:
        shap_exp = explainer(sample, silent=True)

    # ---- 8.A.3b  COLLAPSE CLOUD TYPE INTO A SINGLE FEATURE ---------------
    # Sum the many CloudType_* one-hot SHAP columns into one "Cloud Type" column
    # (see merge_cloudtype above). fcols is updated to match, so every block below
    # - the ranked table, the summary, and all plots - shows one combined Cloud Type.
    shap_exp, fcols = merge_cloudtype(shap_exp, list(fcols))

    # Give the Explanation readable axis labels (falls back to raw names if missing).
    display_map = display_daily if "Daily" in exp_name else display_hourly
    shap_exp.feature_names = [display_map.get(c, c) for c in fcols]

    # ---- 8.A.4  PRINT THE RANKED SHAP TABLE ------------------------------
    # Printing is kept OUT of the plotting/calculation blocks (project rule).
    # Rank features by mean |SHAP| - the average absolute contribution across the sample.
    mean_abs = np.abs(shap_exp.values).mean(axis=0)
    sorted_idx = np.argsort(mean_abs)[::-1]
    print(f"\n{exp_name}  ->  Winning model: {best_model_name}")
    print(f"  {'Feature':<28}  {'Mean |SHAP|':>12}")
    for i in sorted_idx:
        print(f"  {fcols[i]:<28}  {mean_abs[i]:>12.4f}")




    # -----8.A.4.1 STORE BEST MODELL NAME AND RANK VALUES----------------------------------
    # Save this experiment's winner + its three most important features (rank 1-3)
    # into the summary list. sorted_idx is already high-to-low, so the first three
    # entries are the top-3 features; display names make the final table readable.

    # Collect one summary row per experiment as we go, so we can print a single
    # overview table at the very end (winner model + its top-3 SHAP features).
    step8A_summary = []

    top3 = sorted_idx[:3]    #  ranking of  positions. ie. sorted_idx = [1, 0, 2, ...]   # "slot 1 is biggest, then slot 0, then slot 2"
    step8A_summary.append([
        exp_name,
        best_model_name,
        display_map.get(fcols[top3[0]], fcols[top3[0]]), round(mean_abs[top3[0]], 4),
        display_map.get(fcols[top3[1]], fcols[top3[1]]), round(mean_abs[top3[1]], 4),
        display_map.get(fcols[top3[2]], fcols[top3[2]]), round(mean_abs[top3[2]], 4),
    ])

    # ---- 8.A.4.2  SUMMARY TABLE - WINNER + TOP-3 FEATURES PER EXPERIMENT ------
    # One row per experiment: the winning model and its three strongest SHAP
    # features (name + mean |SHAP| value). This is printed once, after the loop,
    # so all four experiments sit side by side for an at-a-glance comparison.
    print("\nStep 8.A summary - winning model and its top-3 SHAP features per experiment:\n")
    print(tabulate(
        step8A_summary,
        headers=["Experiment", "Winner model",
                "Rank1 feature", "Rank1 value",
                "Rank2 feature", "Rank2 value",
                "Rank3 feature", "Rank3 value"],
        tablefmt="github",
    ))


    # File-name stub shared by every figure saved for this experiment.
    stub = f"{best_model_name.lower()}_{exp_name.lower().replace(' ', '_')}"

    # ---- 8.A.5  BAR PLOT (global importance) -----------------------------
    # One bar per feature = mean |SHAP|. Longest bar = most influential feature overall.
    plt.figure(figsize=(10, 6))
    shap.plots.bar(shap_exp, max_display=10, show=False)
    plt.title(f"SHAP Bar Plot (Step 8.A) - {best_model_name} - {exp_name}", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"outputs/plots/step8A_shap_bar_{stub}.png", dpi=150, bbox_inches="tight")
    plt.close()

    # ---- 8.A.6  BEE SWARM PLOT (global importance + direction) -----------
    # Each dot is one sample. Colour = feature value (red high / blue low); horizontal
    # position = that feature's SHAP value. It shows not just how much a feature matters
    # but WHICH DIRECTION high/low values push the prediction.
    plt.figure(figsize=(10, 6))
    shap.plots.beeswarm(shap_exp, max_display=10, show=False)
    plt.title(f"SHAP Bee Swarm (Step 8.A) - {best_model_name} - {exp_name}", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"outputs/plots/step8A_shap_beeswarm_{stub}.png", dpi=150, bbox_inches="tight")
    plt.close()

    # ---- 8.A.7  PICK TWO EXTREME SAMPLES FOR THE LOCAL PLOTS -------------
    # Local plots explain ONE prediction, so we pick two physically meaningful rows:
    # the highest-irradiance row ("clearest") and the lowest ("overcast"). We locate
    # them by the target value within the sample, then convert the label index to the
    # positional index that shap_exp[...] expects.
    y_sample = y_full.loc[sample.index]
    extremes = [
        ("clearest", sample.index.get_loc(y_sample.idxmax())),
        ("overcast", sample.index.get_loc(y_sample.idxmin())),
    ]

    # ---- 8.A.8  WATERFALL PLOTS (local, one prediction) ------------------
    # Starts at the model's base value (average prediction) and adds each feature's
    # SHAP contribution one at a time until it reaches this sample's final prediction.
    # Reads top-to-bottom as "why this specific value".
    for label, pos in extremes:
        plt.figure(figsize=(10, 6))
        shap.plots.waterfall(shap_exp[pos], show=False)
        plt.title(f"SHAP Waterfall (Step 8.A) - {best_model_name} - {exp_name} - {label} day",
                  fontsize=12, fontweight="bold")
        plt.tight_layout()
        plt.savefig(f"outputs/plots/step8A_shap_waterfall_{stub}_{label}.png", dpi=150, bbox_inches="tight")
        plt.close()

    # ---- 8.A.9  FORCE PLOTS (local, one prediction) ----------------------
    # Same single prediction as the waterfall, drawn as opposing "forces": red features
    # push the prediction higher, blue push it lower, meeting at the final value.
    # matplotlib=True renders it as a static PNG instead of interactive HTML.
    for label, pos in extremes:
        plt.figure(figsize=(12, 4))
        shap.plots.force(shap_exp[pos], matplotlib=True, show=False)
        plt.title(f"SHAP Force (Step 8.A) - {best_model_name} - {exp_name} - {label} day",
                  fontsize=12, fontweight="bold")
        plt.tight_layout()
        plt.savefig(f"outputs/plots/step8A_shap_force_{stub}_{label}.png", dpi=150, bbox_inches="tight")
        plt.close()

    # ---- 8.A.10  DECISION PLOT (30-day window around the clearest day) ---
    # A decision plot stacks MANY predictions on one chart. Each line is one day:
    # it starts at the model's base value (bottom) and moves left/right as each
    # feature adds its SHAP contribution, ending at that day's final prediction (top).
    # Instead of one row, we take a contiguous 30-row window (+/-15 rows) centred on
    # the clearest day, so we can see how the model reasons across a run of
    # neighbouring days rather than a single isolated one.
    center_pos = X_full.index.get_loc(y_full.idxmax())   # position of the clearest day
    start = max(0, center_pos - 15)                       # 15 days before ...
    end = min(len(X_full), center_pos + 15)              # ... to 15 days after
    window_X = X_full.iloc[start:end]                    # the contiguous 30-day slice

    # Compute SHAP for just this window, then collapse Cloud Type the same way as
    # above so this plot matches the others (silent=True hides the tqdm bar).
    if is_tree:
        window_exp = explainer(window_X, check_additivity=False)
    else:
        window_exp = explainer(window_X, silent=True)
    window_exp, win_names = merge_cloudtype(window_exp, list(window_X.columns))

    plt.figure(figsize=(10, 8))
    shap.decision_plot(
        window_exp.base_values[0],                       # shared starting point (base value)
        window_exp.values,                               # SHAP values for all 30 days
        window_exp.data,                                 # feature values for all 30 days (merged)
        feature_names=[display_map.get(c, c) for c in win_names],
        show=False,
    )
    plt.title(f"SHAP Decision Plot (Step 8.A) - {best_model_name} - {exp_name} - 30-day window",
              fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(f"outputs/plots/step8A_shap_decision_{stub}_30d.png", dpi=150, bbox_inches="tight")
    plt.close()



print_step("Step 8.A finished")
#-----------------------------------------
# STEP 8.A - ENDS
#-----------------------------------------










#-----------------------------------
print_step("Step 9 - CONVERT TXT TO MD ")
#-----------------------------------
#export output.txt to report.md file
from utils.console_to_markdown import convert_file
convert_file("outputs/logs/output.txt", "outputs/reports/report.md")
print("Report is saved to 'output.txt' and 'report.md'.")
#-----------------------------------
print_step("Step 9 - ENDS ")
#-----------------------------------





#-----------------------------------
print_step("Step 10 - CONVERT MD TO HTML ")
#-----------------------------------
# Convert report.md into a single self-contained tabbed HTML report:
# one tab per pipeline step, all formulas (delta, Ho, KT, metrics) on the
# first tab rendered with MathJax, and every saved PNG figure embedded
# inline as base64 so the file stays portable on its own.
from utils.report_to_html import convert_file as report_to_html
report_to_html("outputs/reports/report.md", "outputs/plots","outputs/reports/Report_NewOrleans_web.html", city="NewOrleans")
print("HTML report saved to 'outputs/reports/Report_NewOrleans_web.html'.")
#-----------------------------------
print_step("Step 10 - ENDS ")
#-----------------------------------