# Kt_calculation with short and long formulas
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# ---------------- LOAD REAL DATA ----------------
real_data = "data/processed/combined_10_year_solar_data.csv"  # combined 10-year solar data (2015-2024)
metadata = pd.read_csv(real_data, nrows=1)
df = pd.read_csv(real_data, skiprows=2)  # skip first 2 metadata rows (NSRDB format)

# ---------------- ADD DATE COLUMNS ----------------
df["datetime"] = pd.to_datetime(df[["Year", "Month", "Day", "Hour"]])
df["day_of_year"] = df["datetime"].dt.dayofyear





# ---------------- ENGINEERED FEATURE: DELTA (declination angle) ----------------
# delta depends only on day of year (n). Formula: delta = 23.45 * sin( (360/365) * (284 + n) )
df["delta"] = 23.45 * np.sin(np.radians((360 / 365) * (284 + df["day_of_year"])))  # unit: degrees (deg)

# ---------------- ENGINEERED FEATURE: Ho (hourly extraterrestrial horizontal irradiance) ----------------
# Ho_hourly: extraterrestrial horizontal irradiance in W/m²
# KT = GHI_daily_kWh / Ho_daily_kWh
# Components:
# Gsc   = solar constant, 1367 W/m2.
# Ho_hourly = Gsc * [1 + 0.033*cos(360*n/365)] * cos(zenith angle) 
Gsc = 1367  # unit: W/m2 (solar constant)
df["cos_zenith"] = np.cos(np.radians(df["Solar Zenith Angle"])).clip(lower=0) # unit: dimensionless; clip sets negative values to zero for night times
df["Ho_hourly"] = Gsc * (1 + 0.033 * np.cos(np.radians(360 * df["day_of_year"] / 365))) * df["cos_zenith"]  # unit: W/m2
print (df["Ho_hourly"])
# Sum the 24 hourly Ho values for each day.
daily1 = (
    df.groupby(["Year", "Month", "Day"], as_index=False)
      .agg(Ho_daily_Wh=("Ho_hourly", "sum"))
)  # unit: Wh/m2/day
print(daily1)


# ---------------- ENGINEERED FEATURE: KT_2 (daily clearness index) ----------------
# Daily extraterrestrial radiation from latitude, declination, and sunset hour angle.
# Formula:
# Ho_daily = (24 / pi) * Gsc * E0 * [cos(phi) * cos(delta) * sin(ws) + ws * sin(phi) * sin(delta)]
# Components:
# Gsc   = solar constant, 1367 W/m2.
# E0    = eccentricity correction factor,
#         1 + 0.033 * cos(360 * day_of_year / 365).
# phi   = site latitude in radians, read from the NSRDB metadata row.
# delta = solar declination angle in radians, calculated above.
# ws    = sunset hour angle in radians,  arccos(-tan(phi) * tan(delta)).
# The result is daily extraterrestrial horizontal radiation in Wh/m2.
# The argument of arccos is clipped to [-1, 1] for numerical stability and
# to support locations or dates with polar-day/polar-night edge cases.
latitude_rad = np.radians(float(metadata.loc[0, "Latitude"]))  # unit: radians (rad)
delta_rad = np.radians(df["delta"])  # unit: radians (rad)
sunset_hour_angle_rad = np.arccos(np.clip(-np.tan(latitude_rad) * np.tan(delta_rad), -1, 1))
# sunset_hour_angle_rad unit: radians (rad)
df["Ho_daily_Wh"] = (
    (24 / np.pi)
    * Gsc
    * (1 + 0.033 * np.cos(np.radians(360 * df["day_of_year"] / 365)))
    * (
        np.cos(latitude_rad)
        * np.cos(delta_rad)
        * np.sin(sunset_hour_angle_rad)
        + sunset_hour_angle_rad
        * np.sin(latitude_rad)
        * np.sin(delta_rad)
    )
)  # unit: Wh/m2/day

daily2 = (
    df.groupby(["Year", "Month", "Day"], as_index=False)
      .agg(Ho_daily_Wh=("Ho_daily_Wh", "first"))
)  # unit: Wh/m2/day
print(daily2)



# Compare both daily calculation methods side by side and save the result as Excel.
daily_comparison = daily1.merge(
    daily2,
    on=["Year", "Month", "Day"],
    how="outer",
    suffixes=("_daily1_hourly_sum", "_daily2_long_formula"),
).sort_values(["Year", "Month", "Day"])
daily_comparison["absolute_difference_Wh"] = (
    daily_comparison["Ho_daily_Wh_daily1_hourly_sum"]
    - daily_comparison["Ho_daily_Wh_daily2_long_formula"]
).abs()  # unit: Wh/m2/day
daily_comparison["percentage_difference"] = (
    daily_comparison["absolute_difference_Wh"]
    / daily_comparison["Ho_daily_Wh_daily2_long_formula"]
    * 100
)  # unit: percent (%)
excel_output = "outputs/reports/Ho_daily_comparison.xlsx"
daily_comparison.to_excel(excel_output, index=False, sheet_name="Daily Comparison")
print(f"Daily comparison Excel file saved to: {excel_output}")




# Plot both daily Ho calculation methods over calendar time for direct comparison.
daily_comparison["datetime"] = pd.to_datetime(
    daily_comparison[["Year", "Month", "Day"]]
)
fig, ax = plt.subplots(figsize=(14, 6), constrained_layout=True)
ax.plot(
    daily_comparison["datetime"],
    daily_comparison["Ho_daily_Wh_daily1_hourly_sum"],
    color="#E07B00",
    linewidth=0.8,
    label="daily1: hourly sum",
)
ax.plot(
    daily_comparison["datetime"],
    daily_comparison["Ho_daily_Wh_daily2_long_formula"],
    color="#1A56A0",
    linewidth=0.8,
    label="daily2: long formula",
)
ax.set_title("Daily Ho Comparison Over Time")
ax.set_xlabel("Date")
ax.set_ylabel("Ho (Wh/m²)")
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax.grid(axis="y", linestyle="--", alpha=0.5)
ax.legend(frameon=False)
fig.savefig("outputs/plots/Ho_daily1_daily2_over_time.png", dpi=300, bbox_inches="tight")
plt.close(fig)
print("Daily time-series plot saved to: outputs/plots/Ho_daily1_daily2_over_time.png")






"""
Variable	                         Unit
Gsc	                                  W/m²
cos_zenith, E0, delta-terms	        dimensionless
Ho_hourly	                        W/m² (power, per record)
daily1.Ho_daily_Wh	                Wh/m²/day (energy)
daily2.Ho_daily_Wh	                Wh/m²/day (energy)
GHI column (NSRDB)              	W/m²
H = sum of GHI	                    Wh/m²/day
KT = H / Ho	                        dimensionless

"""


