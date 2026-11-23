import pandas as pd
import glob

# 1. Define your path
path = r'C:\Users\ahmet\Desktop\Solar Radiation - Copy\New Orleans Solar DAta\New Orleans 10 years'
all_files = glob.glob(path + "/*.csv")

# 2. Extract header from the first file
with open(all_files[0], 'r') as f:
    header_line1 = f.readline()
    header_line2 = f.readline()

# 3. Read and combine the data (skipping the metadata rows)
data_frames = []
for filename in all_files:
    # skiprows=2 skips the two lines we already captured
    df = pd.read_csv(filename, skiprows=2)
    data_frames.append(df)

combined_data = pd.concat(data_frames, axis=0, ignore_index=True)

# 4. Save to CSV by writing the header lines and then the data
with open('combined_10_year_solar_data.csv', 'w', newline='') as f:
    # .strip() removes existing newline characters to prevent double-spacing
    f.write(header_line1.strip() + '\n')
    f.write(header_line2.strip() + '\n')
    
    # Write the dataframe content
    # header=True ensures the column names (Year, Month, etc.) are written
    combined_data.to_csv(f, index=False)

print("Finished: combined_10_year_solar_data.csv  successfully.")