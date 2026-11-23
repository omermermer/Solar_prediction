# LOG to output.txt file
import utils.console_to_markdown as console_to_markdown
from utils.output_logger import OutputLogger
logger = OutputLogger("output.txt")


# STEP 1 - LOAD DATA and VISUALIZE BASIC INFORMATION
import pandas as pd
print("=" * 50); print("STEP 1 starts. Loading data...");print("=" * 50); 
df = pd.read_csv("848283_29.97_-90.06_2024.csv", skiprows=2);  # skip first 2 metadata rows
df.head()
df.info() # print number of total rows, columns, and data types

# STEP 1.1 - READ DATA 
rows, cols = df.shape
print("\nSee  nummber of rows and columns:"); print("---------------------");
print(f"\nRows    : {rows}    :one row per hour makes 8,760 rows per year  (365*24) ")
print(f"Columns   : {cols}    :number of measured  parameters(features)")
print();print(); 
print("\nAll column names:"); print("---------------------");
for i, col in enumerate(df.columns):
    print(f"  {i+1:>2}. {col}")
print(); print(); 

#STEP 1.2 - SEE IMPORTANT COLUMNS
print("\nMin-max-mean of the important columns:")
key_cols = ["GHI", "DNI", "Temperature", "Relative Humidity","Pressure", "Wind Speed", "Solar Zenith Angle", "Cloud Type", "Precipitable Water", "Ozone", "Wind Direction"];
print(df[key_cols].describe().round(2).to_string())
print();print();

# STEP 1.3 - CHECK MISSING VALUES
missing = df[key_cols].isnull().sum()
print("\nNumber of missing values per column:"); print(missing.to_string()); 
print(); print();

# STEP 1.4 - CHECK NON-NUMERIC COLUMNS
numeric_cols = df[key_cols].select_dtypes(include="number").columns.tolist() #find numeric columns
non_numeric_cols = [c for c in key_cols if c not in numeric_cols] #find non-numeric columns
column_count_table = pd.DataFrame({  #count non-numeric and numeric columns
        "Category": ["Numeric columns", "Non-numeric columns", "All selected key columns"],
        "Count": [len(numeric_cols), len(non_numeric_cols), len(key_cols)],})
print("Key column counts:")
print(column_count_table.to_string(index=False)); 
print();print();

# STEP 1.5 - COUNT DARK NIGHT HOURS
print("Night time check on GHI and DNI:")
daytime_hours = (df["GHI"] > 0).sum()  # GHI and DNI should be positive during the day.
night_hours   = (df["GHI"] == 0).sum() # GHI and DNI should be 0 at night.
print(f"Daytime hours (GHI > 0)    : {daytime_hours}")
print(f"Night-time hours (GHI=0)   : {night_hours}")
print(f"Total hours                : {daytime_hours + night_hours}")
print();print();

print("STEP 1 finished");print("=" * 55); print();print();
#¯\_(ツ)_/¯  .  . .  ____ . . . _____  . . .   ¯\_(ツ)_/¯"


# STEP 1.6 - EXPLORE DATA
#   Plot 1 - GHI across the whole year (hourly)
#   Plot 2 - DNI across the whole year (hourly)
#   Plot 3 - One week close-up comparing GHI vs DNI
#   Plot 4 - Monthly average GHI (daytime hours only)
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# STEP 1.7 - ADD FORMATTED DATE COLUMN
# Build a new date time column for new plot axis. So x-axis be able to show real calendar dates.
# We combine Year, Month, Day, Hour into one proper date-time column as 2015-01-01 00:00:00
df["datetime"] = pd.to_datetime(df[["Year", "Month", "Day", "Hour"]].rename(columns={"Year": "year", "Month": "month","Day": "day",   "Hour": "hour"}))
print("\nDatetime column formed successfully. Sample values:")
print(df["datetime"].head(3).to_string()); print();print();

# Set style
plt.style.use('seaborn-v0_8-white') 
fig, axes = plt.subplots(4, 1, figsize=(10, 12), constrained_layout=True)
fig.suptitle("Solar Radiation Close-up (2024)", fontsize=16, fontweight="bold", y=0.98)

for ax in axes:
    ax.tick_params(axis='x', labelsize=12)
    ax.tick_params(axis='y', labelsize=12)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.set_ylabel("W/m²")


# Format x-axis to show month names (Jan, Feb ...) instead of raw numbers
for ax in axes[:3]: 
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())

# 10 yıllık datada ilk yıl alınacak. 
# Calculate Annual Averages
ghi_annual_avg = df["GHI"].mean()
dni_annual_avg = df["DNI"].mean()

# PLOT 1 - Hourly GHI with 7-Day Trend and Annual Average
axes[0].plot(df["datetime"], df["GHI"], color="#E07B00", linewidth=0.3, alpha=0.4, label="Hourly")
axes[0].plot(df["datetime"], df["GHI"].rolling(window=24*7).mean(), color="black", linewidth=1.2, label="7-Day Avg")
axes[0].axhline(y=ghi_annual_avg, color="#E07B00", linestyle=":", linewidth=2, label="Yearly Avg")
axes[0].set_title("Hourly GHI, Weekly Trend & Annual Avg", loc='left', fontsize=12, fontweight="bold")
axes[0].legend(loc='upper right', frameon=False, ncol=3, fontsize=11)

# PLOT 2 - Hourly DNI with 7-Day Trend and Annual Average
axes[1].plot(df["datetime"], df["DNI"], color="#1A56A0", linewidth=0.3, alpha=0.4, label="Hourly")
axes[1].plot(df["datetime"], df["DNI"].rolling(window=24*7).mean(), color="black", linewidth=1.2, label="7-Day Avg")
axes[1].axhline(y=dni_annual_avg, color="#1A56A0", linestyle=":", linewidth=2, label="Yearly Avg")
axes[1].set_title("Hourly DNI, Weekly Trend & Annual Avg", loc='left', fontsize=12, fontweight="bold")
axes[1].legend(loc='upper right', frameon=False, ncol=3, fontsize=11)
# PLOT 3 - Weekly Close-up
week = df[(df["Month"] == 6) & (df["Day"].between(10, 16))]
axes[2].fill_between(week["datetime"], week["GHI"], alpha=0.3, color="#E07B00", label="GHI")
axes[2].fill_between(week["datetime"], week["DNI"], alpha=0.3, color="#1A56A0", label="DNI")
axes[2].set_title("Weekly Close-up (June 10–16)", loc='left', fontsize=12, fontweight="bold")
axes[2].legend(frameon=False, loc='upper right')
# PLOT 4 - Monthly Average
monthly_avg = df[df["GHI"] > 0].groupby("Month")["GHI"].mean()
axes[3].bar(monthly_avg.index, monthly_avg.values, color="#0F6E56", edgecolor="white", alpha=0.8)
axes[3].set_title("Monthly Average GHI (Daytime)", loc='left', fontsize=12, fontweight="bold")
axes[3].set_xticks(range(1, 13))
axes[3].set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])


plt.savefig("Step_1_plot.png", dpi=300, bbox_inches="tight")
plt.show()
print("XLS data views are plotted and saved as view_XLS_data.png")

#You should see 4 panels: 1. GHI full year  2. DNI full year   3. One week GHI vs DNI  4. Monthly bar chart"
print("Step 2 finished.");print("=" * 55); print(); print();
#¯\_(ツ)_/¯  .  . .  ____ . . . _____  . . .   ¯\_(ツ)_/¯")












# STEP 2 - Calculate New Features (Delta and KT) and Plot
import numpy as np # These two columns do not exist in the raw NSRDB file.  We calculate them using standard solar formulas. They are used as additional input features when training.
from tabulate import tabulate
print("=" * 55); print("\n" * 3);print("STEP 3 is starts. New features are calculated and plotted"); 
df["day_of_year"] = df["datetime"].dt.dayofyear # First of all, add a new day-of-year column to data frame df (1 = Jan 1, 365 = Dec 31)

# STEP 2.1 Calculate Declination Angle (delta)
# Calculate delta for every row and put into delta column. It depends ONLY on the day of the year (n), nothing else. Key days are:  June 21  → +23.45° and Dec 21   → -23.45°   and Mar/Sep  →   0°   
df["delta"] = 23.45 * np.sin( np.radians((360 / 365) * (284 + df["day_of_year"]))); # np.radians() converts degrees to radians (required by np.sin)
print("Calculated Delta Values: delta = 23.45 * sin( (360/365) * (284 + n) )");
print(f"  Minimum value : {df['delta'].min():.2f}°  (around Dec 21)") 
print(f"  Maximum value : {df['delta'].max():.2f}°  (around Jun 21)")
print(f"  Value on Jan 1: {df.loc[0, 'delta']:.2f}°")  # Quick check - these must be close to -23.45 and +23.45. If they are, the formula is working correctly.
print();

# STEP 2.2 Calculate  Daily Clearness Index (KT) 
# KT measures how transparent the atmosphere was on that day. 
#   Calculate 1st: cos_zenith      
#   Calculate 2nd: Ho_hourly               Ho  =  total GHI that would arrive with NO atmosphere (kWh/m²)
#   Calculate 3rd: GHI_daily_kWh           total GHI measured at the surface that day (kWh/m²)
#   Calculate 4th: Ho_daily_kWh
#   Calculate 5th: delta0                  delta(0) =  first delta value 
#   Calculate 6th: KT                      KT  = GHI_daily_kWh / Ho_daily_kWh

print("Calculating cos(zenith) and Ho_hourly for each hour:")
print ("KT close to 1 means:     Very clear sky or little cloud  " );
print("KT close to 0 means:      Heavily overcast, most sunlight blocked"); 
print(); print();

print("KT calculation formulas: ")
data = [
    ["Formula 1", "Gsc = 1367", "solar constant in W/m²"],
    ["Formula 2", "cos(zenith) = cos(Solar Zenith Angle)", "angle penalty for low sun"],
    ["Formula 3", "Ho_hourly   = Gsc * (1 + 0.033 * cos(360 * n / 365)) * cos(zenith)", "# Hourly extraterrestrial irradiance (W/m²)"],
    ["Formula 4", "GHI_daily_Wh  = sum(GHI)", "Hourly GHI summed over 24 hours (Wh/m²)"],
    ["Formula 5", "Ho_daily_Wh   = sum(Ho_hourly)", "Hourly Ho summed over 24 hours (Wh/m²)"],
    ["Formula 6", "delta0 = first delta value of the day", "Declination angle at the start of the day (degrees) "],
    ["Formula 7", "KT = GHI_daily_kWh / Ho_daily_kWh", "Clearness index (dimensionless)"]
]
# Print as a nice table
print(tabulate(data, headers=["No", "Formula", "Expalanation"], tablefmt="grid"))

# STEP 2.3 Build a new daily table 
Gsc = 1367;   # Calculate sum hourly values to get daily totals    We group all rows that share the same Year, Month, Day and sum GHI and Ho_hourly to get the day's total energy.
df["cos_zenith"] = np.cos(np.radians(df["Solar Zenith Angle"])).clip(lower=0)  #Formula 1: cos_zenith # cos(zenith) tells us the angle penalty - when the sun is lowon the horizon its rays hit the surface at a shallow angle. clip(lower=0) removes any negative values (below horizon).
df["Ho_hourly"] = (Gsc* (1 + 0.033 * np.cos(np.radians(360 * df["day_of_year"] / 365)))* df["cos_zenith"])   #Formula 2: Ho_hourly   # Calculate hourly Ho (extraterrestrial horizontal irradiance)   # This is how much sunlight would hit a horizontal surface outside the atmosphere at each hour, adjusted for the earth-sun distance and the sun's angle in the sky.
daily = df.groupby(["Year", "Month", "Day"]).agg(
    GHI_daily_Wh  = ("GHI",       "sum"), #Formula 3: GHI_daily_kWh
    Ho_daily_Wh   = ("Ho_hourly", "sum"), #Formula 4: Ho_daily_kWh
    delta         = ("delta",     "first")   #Formula 5: delta0  # same value all day  
).reset_index()
daily["GHI_daily_kWh"] = daily["GHI_daily_Wh"] / 1000; # Dividing by 1000 converts Wh → kWh.
daily["Ho_daily_kWh"]  = daily["Ho_daily_Wh"]  / 1000; # Dividing by 1000 converts Wh → kWh.
daily["KT"] = (daily["GHI_daily_kWh"] / daily["Ho_daily_kWh"]).clip(0, 1.5); #Formula 6: KT  # clip(0, 1.5) removes any physically impossible values
daily["KT"] = daily["KT"].fillna(0); # fillna(0) handles the rare edge case of Ho = 0 (polar night)

print()
print("Min-Max-Mean (KT) Values:")
print(f"  Number of days : {len(daily)}")
print(f"  KT minimum     : {daily['KT'].min():.3f}  (heavily overcast day)")
print(f"  KT maximum     : {daily['KT'].max():.3f}  (very clear day)")
print(f"  KT annual mean : {daily['KT'].mean():.3f}")
print()

print()
print("Sample of calculated KT values of daily table (first 5 days):")
print(daily[["Year", "Month", "Day", "delta",
             "GHI_daily_kWh", "Ho_daily_kWh",
             "KT", "delta"]].head(5).round(3).to_string(index=False))
print();

print("\nNew Columns and DataFrames after New Feature calculations: ")
print("  Two new columns added to hourly  df       : delta, day_of_year, cos_zenith, Ho_hourly")
print("  One new dataframe produced                : daily  (366 rows, one per day)")
print("  Daily data frameis produced. It contains  : GHI_daily_kWh, Ho_daily_kWh, KT, delta")
print();

# STEP 2.3 - Plot delta and KT values
#   Plot 1 - Declination angle across the year             - It is a smooth sine wave -23.45° to +23.45°
#   Plot 2 - Daily clearness index KT across the year      - It is a volatile daily signal, mean around 0.55
#   Plot 3 - Measured GHI vs extraterrestrial Ho           - GHI & Ho gap shows atmospheric losses when absorbs and scatters
#   Plot 4 - Scatter: KT vs daily GHI, coloured by delta   - Summer days produce more GHI than winter days even at the same KT value

# Build a new date column for the daily table
daily["date"] = pd.to_datetime( daily[["Year", "Month", "Day"]].rename(columns={"Year": "year", "Month": "month", "Day": "day"}))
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
axes[1].plot(daily["date"], daily["KT"], color="#0F6E56", linewidth=0.8, alpha=0.7)
axes[1].axhline(daily["KT"].mean(), color="#E07B00", linewidth=1.5, linestyle="--", label=f"Mean KT: {daily['KT'].mean():.2f}")
axes[1].set_title("Daily Clearness Index (KT)", loc='left', fontsize=14, fontweight="bold")
axes[1].set_ylabel("KT (1=Clear)")
axes[1].legend(frameon=False)

# --- PLOT 3: GHI vs Ho ---  # PLOT 3 - Measured GHI vs extraterrestrial Ho    # Ho is the theoretical maximum - what would arrive with no atmosphere. The gap between Ho and GHI is the energy the atmosphere absorbed, scattered, or reflected back to space.
axes[2].fill_between(daily["date"], daily["Ho_daily_kWh"], alpha=0.3, color="#1A56A0", label="Extraterrestrial (Ho)")
axes[2].fill_between(daily["date"], daily["GHI_daily_kWh"], alpha=0.6, color="#E07B00", label="Measured GHI")
axes[2].set_title("Measured GHI vs Extraterrestrial Ho", loc='left', fontsize=14, fontweight="bold")
axes[2].set_ylabel("kWh/m²")
axes[2].legend(frameon=False)

# --- PLOT 4: Scatter Plot ---    # PLOT 4 - Scatter: KT vs daily GHI, coloured by delta     # This shows the relationship between all three variables at once.Colour represents delta (season): blue = winter, red = summer.
sc = axes[3].scatter(daily["KT"], daily["GHI_daily_kWh"], c=daily["delta"], cmap="RdYlBu_r", alpha=0.6, s=30)
cbar = plt.colorbar(sc, ax=axes[3])
cbar.set_label("Declination Angle (°)", rotation=270, labelpad=15)
axes[3].set_title("Correlation: KT vs Daily GHI (Coloured by Delta)", loc='left', fontsize=14, fontweight="bold")
axes[3].set_xlabel("Clearness Index (KT)", fontsize=12, fontweight="bold")
axes[3].set_ylabel("Daily GHI\n(kWh/m²)")


plt.savefig("Step_2_plot.png", dpi=300, bbox_inches="tight")
plt.show()

print("STEP 2  finished"); print("=" * 55); print(); print();
#____ . . . _____    ¯\_(ツ)_/¯





"""
# PLOT 1 - Declination angle across the year
day_once = df.drop_duplicates("day_of_year").sort_values("day_of_year") # delta has the same value for every hour of the same day,so we take one row per day to avoid overplotting.
axes[0].plot(day_once["day_of_year"], day_once["delta"],color="#1A56A0", linewidth=2)
axes[0].axhline(0,      color="gray",    linewidth=0.8, linestyle="--",label="Equinox (0°)")
axes[0].axhline( 23.45, color="#E07B00", linewidth=0.8, linestyle=":",label="Summer solstice (+23.45°)")
axes[0].axhline(-23.45, color="#E07B00", linewidth=0.8, linestyle=":",label="Winter solstice (−23.45°)")
axes[0].set_title("Declination Angle (delta) across 2024",fontsize=14, fontweight="bold")
axes[0].set_xlabel("Month");axes[0].set_ylabel("delta (degrees)", fontsize=14);axes[0].set_xticks([1,32,61,92,122,153,183,214,245,275,306,336])
axes[0].set_xticklabels(["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"], fontsize=14);
axes[0].legend(fontsize=12)
# What to notice: a smooth sine wave between -23.45 and +23.45.It crosses zero twice - at the spring and autumn equinoxes.This single column encodes all seasonal information for the model.

# PLOT 2 - Daily clearness index KT across the year
axes[1].plot(daily["date"], daily["KT"],color="#0F6E56", linewidth=0.8, alpha=0.7)
axes[1].axhline(daily["KT"].mean(), color="#E07B00", linewidth=1.5,linestyle="--",label=f"Annual mean KT = {daily['KT'].mean():.3f}")
axes[1].set_title("Daily Clearness Index (KT) 2024", fontsize=14, fontweight="bold");
axes[1].set_ylabel("KT  (1 = clear)", fontsize=14);axes[1].set_ylim(0, 1.1);axes[1].legend(fontsize=14)
# What to notice: KT spikes up on clear days and crashes oncloudy days. It is very volatile day to day - this is why it is the single most important predictor in the daily model.

# PLOT 3 - Measured GHI vs extraterrestrial Ho    # Ho is the theoretical maximum - what would arrive with no atmosphere. The gap between Ho and GHI is the energy the atmosphere absorbed, scattered, or reflected back to space.
axes[2].fill_between(daily["date"], daily["Ho_daily_kWh"],alpha=0.4, color="#1A56A0", label="Extraterrestrial Ho (no atmosphere)")
axes[2].fill_between(daily["date"], daily["GHI_daily_kWh"],alpha=0.7, color="#E07B00",label="Measured GHI at surface")
axes[2].set_title( "Daily GHI vs Extraterrestrial Ho - the gap is what the atmosphere blocks", fontsize=11, fontweight="bold")
axes[2].set_ylabel("kWh/m²", fontsize=14);axes[2].legend(fontsize=14)
# What to notice: Ho (blue) follows a smooth seasonal curve - it only depends on geometry, not weather. GHI (orange) is  jagged because clouds vary day to day. KT is simply the ratio of the orange area to the blue area each day.

# PLOT 4 - Scatter: KT vs daily GHI, coloured by delta     # This shows the relationship between all three variables at once.Colour represents delta (season): blue = winter, red = summer.
sc = axes[3].scatter(daily["KT"], daily["GHI_daily_kWh"],c=daily["delta"], cmap="RdYlBu",alpha=0.6, s=20)
plt.colorbar(sc, ax=axes[3], label="Declination angle \n delta (°)")
axes[3].set_title("KT vs daily GHI - coloured by declination angle (season)", fontsize=12, fontweight="bold")
axes[3].set_xlabel("Clearness Index KT",fontsize=14);axes[3].set_ylabel("Daily GHI \n (kWh/m²)", fontsize=14);axes[3].set_xlim(0, 1.1);axes[3].set_ylim(0, 10);
# What to notice: even with the same KT value, summer days (red dots) produce more GHI than winter days (blue dots). This is why delta needs to be included as a feature alongside KT - KT alone is not enough to predict daily GHI.

# Show plot and save it as png image
plt.tight_layout(pad=2.5);plt.savefig("view_calculated_plot.png", dpi=150, bbox_inches="tight");plt.show()
"""

















#____ . . . _____   
print("\n"*3);
print("\nAll column names in HOURLY data frame (df):")
for i, col in enumerate(df.columns):
    print(f"  {i+1:>2}. {col}")
print();    


print("\n"*3);
print("\nAll column names in DAILY data frame (daily):")
for i, col in enumerate(daily.columns):
    print(f"  {i+1:>2}. {col}")
print();
#____ . . . _____    ¯\_(ツ)_/¯





























# STEP 3 - PREPARE HOURLY DATASET FOR TRAINING
#   1. Filter nights                                           -(6.00 to 18.00)removes all 4,015 night-time rows where GHI and DNI are zero. You are left with 4,745 rows covering hours 6 to 18. Training on night-time zeros would give artificially high accuracy scores that mean nothing.
#   2. Build the feature matrix X and targets y_GHI, y_DNI     - Feature matrix gives you 16 input columns in total: 6 meteorological features plus 10 cloud type binary columns. This matches the paper's approach exactly.
#   4. Split into 70% training and 30% testing   - 70/30 split gives 3,321 rows for training and 1,424 rows for testing. The random_state=42 means you will get the identical split every time you run the script, which makes your results reproducible - important for a paper.
print("=" * 55); print("\n" * 3);print("STEP 4 is starts. Hourly dataset is prepared for training");
from sklearn.model_selection import train_test_split
# After this step you get 8 variables ready:
#   X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test
#   X_dni_train, X_dni_test, y_dni_train, y_dni_test

# STEP 3.1 FILTER ZERO VALUES 
daytime = df[df["Hour"].between(6, 18)].copy()   # Erase zeros from data and take day values between 6 to 18 oclock.  
print("\nHourly Dataset Preparation: ");
print(f"Total hourly rows        : {len(df)}")
print(f"Daytime rows (6-18)      : {len(daytime)}  (night removed)")
print(f"Night rows removed       : {len(df) - len(daytime)}")
print();

# Step 3.2 ADD CATEGORICAL VALUES
daytime["Cloud Type"] = pd.to_numeric(daytime["Cloud Type"], errors="coerce") # Cloud Type to a numeric feature between (0–9) as a categorical code.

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
    "Ozone",             # O  - ozone in Dobson units   SONRADAN EKLENDİ
    "Wind Direction",     # WD - wind direction in degrees   SONRADAN EKLENDİ
    "Precipitable Water", # PW - precipitable water in cm   SONRADAN EKLENDİ
    "Cloud Type",         # Cloud category from the original input data (0–9)
]
# Features matrix (X)
X = daytime[feature_cols] #Feature matrix is same X for both GHI and DNI models
# Target matrix 1 (y)
y_ghi = daytime["GHI"]   # target 1 for the GHI model
# Target matrix 2 (y)
y_dni = daytime["DNI"]   # target 2 for the DNI model
print(f"\nFeature columns ({len(feature_cols)} total):")
for i, col in enumerate(feature_cols): print(f"  {i+1:>2}. {col}"); print(); 
print(f"\nTarget columns (2 total):"); 
print (f"  1. GHI (target for GHI model)"); 
print(f"  2. DNI (target for DNI model)") ; 
print();


# Step 3.4 MIN-MAX CHECK TABLE
summary_cols = feature_cols + ["GHI", "DNI"]  # Summary statistics table for the daytime dataframe
summary_labels = {
    "Temperature": "T",
    "Wind Speed": "W",
    "delta": "delta",
    "Solar Zenith Angle": "z",
    "Pressure": "P",
    "Relative Humidity": "H",
    "Ozone": "O",
    "Wind Direction": "WD",
    "Precipitable Water": "PW",
    "Cloud Type": "Cloud Type",
    "GHI": "GHI",
    "DNI": "DNI",
}
summary_stats = daytime[summary_cols].agg(["min", "mean", "max"]).round(2) #place values in table and round 2 decimals
summary_stats = summary_stats.rename(columns=summary_labels) #replace column headers with short labels for better readability
summary_stats.index = ["min", "mean", "max"]  #row labels
print("\nSummary statistics for daytime dataframe (min / mean / max):")
print(summary_stats.to_string())
print()


# Step 3.5 SPLIT DATA INTO TRAINING (70%) AND TESTING (30%) - # random_state=42 makes the split reproducible - you will get the same split every time you run the script. test_size=0.3 means 30% goes to testing, 70% to training.
X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test = train_test_split(X, y_ghi, test_size=0.3, random_state=42)
X_dni_train, X_dni_test, y_dni_train, y_dni_test = train_test_split(X, y_dni, test_size=0.3, random_state=42)
print(f"\nNumber of sets after dataset split (70% train / 30% test):")
print(f"  GHI - Training rows : {len(X_ghi_train)}")
print(f"  GHI - Testing rows  : {len(X_ghi_test)}")
print(f"  DNI - Training rows : {len(X_dni_train)}")
print(f"  DNI - Testing rows  : {len(X_dni_test)}")
print()
print()


print(" Split preparation is done. Ready for model training")
print()
print("  New variables that are filled with %30/70 train/test data:")
print("  GHI variables:   X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test")
print("  DNI variables:   X_dni_train, X_dni_test, y_dni_train, y_dni_test")
print(f"  Feature X matrix shape : {X.shape}   ")
print(); 

summary_table = pd.DataFrame(
    {        "Metric": [
            "Total hourly rows",
            "Daytime rows (6-18)",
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
print();

print("STEP 3  finished."); print("=" * 55); print("\n" * 3);
#____ . . . _____    ¯\_(ツ)_/¯



















# STEP 4 - PREPARE THE DAILY DATASET FOR TRAINING
#   1. Gather hourly df in one row per day                    --  Aggregation collapses your 8,760 hourly rows down to 365 daily rows - one per day. GHI and DNI are summed because you want the total energy delivered that day. Temperature, humidity, pressure, and wind speed are averaged because you want the typical conditions for the day.
#   2. Compute daily GHI and DNI totals in kWh/m²                     --  #Unit conversion changes W/m² (power, measured each hour) into kWh/m² (energy, accumulated over the day). You simply divide the sum by 1,000. This is the unit the paper reports all daily results in.
#   3. Build the feature matrix using daily averages. Include + KT + delta       -- Feature differences from Step 4 - the daily model uses only 6 features instead of 16. The 10 Cloud Type one-hot columns are dropped entirely and replaced by the single KT column. This makes sense: KT already captures the combined effect of all cloud types across the full day in one clean number.
#   4. Split into 70% training and 30% testing                        --  What you now have ready - four datasets from Step 4 (hourly GHI and DNI train/test) plus four more from Step 5 (daily GHI and DNI train/test). All eight of these feed directly into Step 6 where you will train all nine models and compare their accuracy.
# After this step you have 8 more variables ready for model training:
#   X_ghi_d_train, X_ghi_d_test, y_ghi_d_train, y_ghi_d_test
#   X_dni_d_train, X_dni_d_test, y_dni_d_train, y_dni_d_test
print("=" * 55); print("\n" * 3); print("STEP 4  starts. Daily dataset is preparation for training"); print();

# Step 4.1 SUM HOURLY ROWS IN DAILY ROWS
print("Hourly to Daily Aggregation Procedure:")  # We group all 24 hourly rows for each calendar day. 
print("GHI & DNI         :       Summed (total energy) ")
print("Temperature & Wind:       Averaged  ")  
daily = df.groupby(["Year", "Month", "Day"]).agg(
    GHI_daily_Wh = ("GHI",              "sum"),
    DNI_daily_Wh = ("DNI",              "sum"),
    Ho_daily_Wh  = ("Ho_hourly",        "sum"),
    delta        = ("delta",            "first"),  # same all day
    T_avg        = ("Temperature",      "mean"),
    W_avg        = ("Wind Speed",       "mean"),
    P_avg        = ("Pressure",         "mean"),
    H_avg        = ("Relative Humidity","mean"),
).reset_index()
print("Properties of prepared daily dataset: ")
print(f"Total days in dataset : {len(daily)}     (one row per day)")

# Step 4.2 CALCULATE DAILY KT   
daily["GHI_daily_kWh"] = daily["GHI_daily_Wh"] / 1000  #Dividing by 1000 gives kWh/m²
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
print("\nSummary statistics for daily dataframe (min / mean / max):")
print(daily_summary_stats.to_string())
print()





# Step 4.4. SPLIT INTO TRAINING (70%) AND TESTING (30%)
# Same approach as in Step 4. random_state=42 keeps it reproducible. With 365 days: 255 go to training, 110 go to testing.
X_ghi_d_train, X_ghi_d_test, y_ghi_d_train, y_ghi_d_test = train_test_split(X_daily, y_ghi_daily, test_size=0.3, random_state=42)
X_dni_d_train, X_dni_d_test, y_dni_d_train, y_dni_d_test = train_test_split(X_daily, y_dni_daily, test_size=0.3, random_state=42)
print(f"\nDataset split (70% train / 30% test):")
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
print("\n Step 5 done. Ready for model training in Step 6.")
print(" New variables (X_ghi_d_train, X_ghi_d_test etc.) added to memory for daily model training and testing:")
print(f"  Feature matrix shape : {X_daily.shape}")



print("STEP 4 is finished."); print("=" * 55); print("\n" * 3);
#____ . . . _____    ¯\_(ツ)_/¯





















# STEP 5 - Train all nine models and compare results
# # We run four separate experiments:
#   Experiment 1 - Hourly GHI  (instantaneous)
#   Experiment 2 - Hourly DNI  (instantaneous)
#   Experiment 3 - Daily GHI
#   Experiment 4 - Daily DNI
#  
#   Nine models are trained in each experiment:
#   LR, DT, RF, ET, GBM, LGBM, XGBoost, k-NN, MLP
#
#   Five metrics are recorded for each: #   R2, MAE, MSE, RMSE, MASE  
print("=" * 55); print("\n" * 3); print("STEP 6 is starts. All nine models are trained and evaluated on all four experiments"); print();
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (RandomForestRegressor,
                              ExtraTreesRegressor,
                              GradientBoostingRegressor)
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

def evaluate(model, X_train, X_test, y_train, y_test, m):
    """Train a model and return all five metrics on the test set."""
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    return {
        "R2"  : round(r2_score(y_test, y_pred),                    4),
        "MAE" : round(mean_absolute_error(y_test, y_pred),          4),
        "MSE" : round(mean_squared_error(y_test, y_pred),           4),
        "RMSE": round(np.sqrt(mean_squared_error(y_test, y_pred)),  4),
        "MASE": mase(y_test, y_pred, m),
    }

# STEP 5.2 DEFINE THE NINE MODELS
models = {
   #"LR"     : LinearRegression(),
   #"DT"     : DecisionTreeRegressor(max_depth=None, random_state=42),
    "RF"     : RandomForestRegressor(n_estimators=100, random_state=42),
   #"ET"     : ExtraTreesRegressor(n_estimators=100, random_state=42),
   #"GBM"    : GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=3, random_state=42),
   #"LGBM"   : LGBMRegressor(n_estimators=100, learning_rate=0.1, verbose=-1, random_state=42),
    "XGBoost": XGBRegressor(n_estimators=100, eta=0.3, max_depth=6, verbosity=0, random_state=42),
   #"k-NN"   : KNeighborsRegressor(n_neighbors=5),
   #"MLP"    : Pipeline([("scaler", StandardScaler()),        ("mlp", MLPRegressor(hidden_layer_sizes=(100,), activation="relu", solver="adam", max_iter=1000, random_state=42))]),
}
# MLP (neural network) is wrapped in a Pipeline with StandardScaler - this normalises all features to the same scale before training, which MLP requires to work properly. The other models do not need this.


# STEP 5.3. DEFINE THE FOUR PREDICTION EXPERIMENTS

experiments = [
    ("Hourly GHI", X_ghi_train, X_ghi_test, y_ghi_train, y_ghi_test,   24),
    ("Hourly DNI", X_dni_train, X_dni_test, y_dni_train, y_dni_test,   24),
    ("Daily GHI",  X_ghi_d_train, X_ghi_d_test, y_ghi_d_train, y_ghi_d_test, 365),
    ("Daily DNI",  X_dni_d_train, X_dni_d_test, y_dni_d_train, y_dni_d_test, 365),
]

# STEP 5.4. TRAIN AND EVALUATE ALL MODELS
# Results are stored in a dictionary so we can print comparison tables and build plots afterwards.

all_results = {}   # { experiment_name : { model_name : metrics } }
print("Training all nine models on all four experiments: ");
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

#The MLP fix - you may have noticed that without the StandardScaler wrapper, MLP gives a wildly negative R2 on the daily datasets. This is because MLP is very sensitive to features being on different scales - temperature is in the range 0–40 while pressure is 980–1000. Scaling all features to the same range before training fixes this immediately, jumping R2 from −25 to 0.99.
#MASE shows nan for daily experiments - this happens because with only 365 rows, the seasonal lag of m=365 leaves zero rows to compute the naive forecast from. This is expected and matches what you would see in a real paper - MASE is simply not reportable for daily data with only one year of observations.
    for model_name, model in models.items(): 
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

# STEP 5.5 SCORE SUMMARY TABLE OF ALL EXPERIMENTS
print("\nSUMMARY - R2 scores for all models across all experiments")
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

print(f"\n Step 5 finished.")
print("'all_results' dictionary holds every metric for every model and experiment ")










# STEP 6 - 10-Fold Cross-Validation
# In Step 6 we trained on one fixed 70/30 split.  The risk is that split might be lucky or unlucky by chance.
# Cross-validation fixes this by repeating the experiment 10 times, each time using a different 10% as the test set
# and the remaining 90% for training. The final score is the average across all 10 rounds.
#
# If Step 2 and Step 3 scores are close → the model is consistent and trustworthy.If they are very different → the Step 11 result was lucky.
#For each experiment you get a table showing CV R2, CV MAE, and CV RMSE averaged across all 10 folds, plus a ±std value in brackets. Then a final comparison table puts Step 11 and Step 12 R2 side by side so you can instantly see how stable each model is.
#ET is still the winner - its CV R2 of 0.9981 for daily GHI and 0.9625 for hourly GHI barely change from Step 11, confirming it was not a lucky split.
#The ±std column matters - a small standard deviation (like ±0.003 for ET) means the model performs consistently across all 10 folds. A large std means performance varies a lot depending on which data it sees - a warning sign for a paper.
#k-NN and LR show the largest gaps - their single-split R2 and cross-validation R2 differ more than the tree-based models, meaning they are less stable. This is an interesting finding worth discussing in your paper's results section.

print("=" * 55); print("\n" * 3); print("STEP 7 is starts. 10-Fold Cross-Validation is performed"); print();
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

# Step 6.3. RUN CROSS-VALIDATION FOR ALL MODELS
cv_results = {}   # stores results for the comparison table

print("=" * 65);print("STEP 7 - 10-Fold Cross-Validation Results");print("=" * 65)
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
print("COMPARISON - Single split R2 (Step 11) vs CV R2 (Step 12)")
print("A small difference means the model is stable and trustworthy")
print(f"{'=' * 65}")

for exp_name in [e[0] for e in cv_experiments]:
    print(f"\n  {exp_name}")
    print(f"  {'Model':<10}  {'Step 3 R2':>11}  "
          f"{'Step 4 CV R2':>14}  {'Difference':>11}")
    print(f"  {'-'*10}  {'-'*11}  {'-'*14}  {'-'*11}")
    for model_name in models.keys():
        s11 = all_results[exp_name][model_name]["R2"]
        s12 = cv_results[exp_name][model_name]["CV_R2"]
        diff = abs(s11 - s12)
        flag = "  cv is ok." if diff < 0.02 else "  cv is not ok.check."
        print(f"  {model_name:<10}  {s11:>11.4f}"  f"{s12:>14.4f}  {diff:>11.4f}{flag}")

print(f"\n Step 6 finished")
print("  cv_results dictionary holds all cross-validation scores.")





# STEP 8 - SHAP Feature Importance Analysis
# SHAP (SHapley Additive exPlanations) measures how much each input feature contributed to each individual prediction.
# Unlike simple correlation, SHAP accounts for interactions between features and gives a direction (positive/negative).
# This version runs SHAP for every model defined in Step 6 and creates a separate figure for each model.
import shap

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

# STEP 8.3 COMPUTE SHAP VALUES FOR ALL MODELS AND ALL EXPERIMENTS
shap_values_store = {}

print("\nComputing SHAP values for all models...")

# Loop through every model and run SHAP analysis on each experiment to compare feature importance across models.
for model_name, base_model in models.items(): #for each model 
    model_store = {}
    print(f"\n\nModel: {model_name}")

    for exp_name, X_full, y_full, fcols in shap_experiments: #for each experiment
        model = clone(base_model)
        model.fit(X_full, y_full)
        sample = X_full.sample(min(300, len(X_full)), random_state=42)

        # Use the fast tree-based SHAP path for ensemble/tree models; use the general explainer for non-tree models.
        if isinstance(model, (RandomForestRegressor, ExtraTreesRegressor,
                              GradientBoostingRegressor, XGBRegressor, LGBMRegressor)):
            explainer = shap.TreeExplainer(model)
            shap_vals = explainer.shap_values(sample)
        else:
            explainer = shap.Explainer(model, sample)
            shap_vals = explainer(sample).values

        if isinstance(shap_vals, list):
            shap_arr = np.array(shap_vals)
            if shap_arr.ndim == 3:
                mean_abs = np.abs(shap_arr).mean(axis=(0, 1))
            else:
                mean_abs = np.abs(shap_arr).mean(axis=0)
        else:
            shap_arr = np.array(shap_vals)
            mean_abs = np.abs(shap_arr).mean(axis=0) if shap_arr.ndim == 2 else np.abs(shap_arr).mean()

        model_store[exp_name] = {
            "model"         : model,
            "explainer"     : explainer,
            "shap_values"   : shap_vals,
            "sample"        : sample,
            "mean_abs_shap" : mean_abs,
            "feature_cols"  : fcols,
            "display"       : display_hourly if "Hourly" in exp_name else display_daily,
        }

        # Print ranked feature importance to terminal
        print("SHAP tables for each experiment:")
        print();
        sorted_idx = np.argsort(mean_abs)[::-1]
        print(f"\n  {exp_name} - features ranked by mean |SHAP|:")
        print(f"  {'Feature':<28}  {'Mean |SHAP|':>12}")
        print(f"  {'-'*28}  {'-'*12}")
        for i in sorted_idx:
            fname = model_store[exp_name]["display"].get(fcols[i], fcols[i])
            print(f"  {fname:<28}  {mean_abs[i]:>12.4f}")
        print();

    shap_values_store[model_name] = model_store

print("\nSHAP values computed for all models."); 
print();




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
            f"shap_bar_{model_name.lower()}_{exp_name.lower().replace(' ', '_')}.png",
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
            f"shap_beeswarm_{model_name.lower()}_{exp_name.lower().replace(' ', '_')}.png",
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
                    f"shap_waterfall_{model_name.lower()}_{exp_name.lower().replace(' ', '_')}_{label}.png",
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
                    f"shap_force_{model_name.lower()}_{exp_name.lower().replace(' ', '_')}_{label}.png",
                    dpi=150,
                    bbox_inches="tight",
                )
                plt.close()

# STEP 8.5 PLOT - BAR CHARTS OF MEAN ABSOLUTE SHAP VALUES
"""for model_name, model_store in shap_values_store.items():
    fig, axes = plt.subplots(2, 2, figsize=(8, 10))
    fig.suptitle(
        f"SHAP Feature Importance - {model_name}\n"
        "(Mean absolute SHAP value)",
        fontsize=12,
        fontweight="bold",
        y=0.94,
    )
    axes = axes.flatten()
    exp_order = [exp_name for exp_name, _, _, _ in shap_experiments]

    for ax, exp_name in zip(axes, exp_order):
        store = model_store[exp_name]
        mean_abs = np.asarray(store["mean_abs_shap"], dtype=float)
        sorted_idx = np.argsort(mean_abs)[::-1]
        sorted_names = [store["display"].get(store["feature_cols"][i], store["feature_cols"][i]) for i in sorted_idx]
        sorted_vals = mean_abs[sorted_idx]

        ax.barh(sorted_names, sorted_vals, color="#1A56A0", edgecolor="grey", height=0.5)
        ax.invert_yaxis()
        ax.set_title(exp_name, fontsize=14, fontweight="bold")
        ax.set_xlabel("Mean |SHAP value|  (contribution to prediction)")
        ax.set_xlim(left=0)

    plt.tight_layout(pad=2.5)
    plt.savefig(f"step8_shap_{model_name}.png", dpi=150, bbox_inches="tight")
    plt.show()
"""
print("\nSTEP 8 finished. SHAP plots generated.")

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



"""
# Reuse the SHAP values already computed earlier in Step 8 and place
# them into a 2x2 image frame for each model.
for model_name, model_store in shap_values_store.items():
    fig, axes = plt.subplots(2, 2, figsize=(16, 14))
    fig.suptitle(
        f"SHAP Summary Plot - {model_name} Model\n"
        "New Orleans (2015-2024)",
        fontsize=12, fontweight="bold", y=1.01,
    )
    axes = axes.flatten()
    exp_order = [exp_name for exp_name, _, _, _ in shap_experiments]

    for ax, exp_name in zip(axes, exp_order):
        store = model_store[exp_name]
        mean_abs = np.asarray(store["mean_abs_shap"], dtype=float)
        sorted_idx = np.argsort(mean_abs)[::-1]
        sorted_names = [store["display"].get(store["feature_cols"][i], store["feature_cols"][i]) for i in sorted_idx]
        sorted_vals = mean_abs[sorted_idx]

        ax.barh(sorted_names, sorted_vals, color="#1A56A0", edgecolor="grey", height=0.5)
        ax.invert_yaxis()
        ax.set_title(exp_name, fontsize=11, fontweight="bold")
        ax.set_xlabel("Mean |SHAP value|  (contribution to prediction)")
        ax.set_xlim(left=0)

    plt.tight_layout(pad=2.5)
    plt.savefig(f"shap_summary_{model_name.lower()}.png", dpi=150, bbox_inches="tight")
    plt.show()

print("\n SHAP summary figures saved for each model.")

"""
















#export output.txt to report.md file
from utils.console_to_markdown import convert_file
convert_file("output.txt", "report.md")
print("\nAll steps completed. Output saved to 'output.txt' and 'report.md'.")
