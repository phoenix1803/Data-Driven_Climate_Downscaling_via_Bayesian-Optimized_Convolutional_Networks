"""
Download WeatherBench2 ERA5 2m Temperature Data - Part 2
Download high resolution data
"""

import os
import xarray as xr
import gcsfs
import numpy as np

DATA_DIR = r"d:\research-1\data"
YEARS = list(range(2015, 2021))

print("="*60)
print("Downloading High Resolution Data")
print("="*60)

fs = gcsfs.GCSFileSystem(token='anon')

# List available datasets
print("\nListing available WeatherBench2 datasets...")
try:
    datasets = fs.ls('weatherbench2/datasets/era5/')
    print("Available ERA5 datasets:")
    for d in datasets[:15]:
        print(f"   - {d}")
except Exception as e:
    print(f"Could not list: {e}")

# Try 2.8125 degree (128x64) which is more common
print("\nLoading ERA5 2.8125° (Medium Resolution: 128x64)...")

try:
    # This is the 2.8125 degree resolution (128x64)
    hr_path = 'gs://weatherbench2/datasets/era5/1959-2022-6h-128x64_equiangular_conservative.zarr'
    
    ds_hr = xr.open_zarr(
        fs.get_mapper(hr_path),
        consolidated=True
    )
    
    print(f"   Grid: {ds_hr.dims}")
    print(f"   Variables: {list(ds_hr.data_vars)[:10]}...")
    
    # Get 2m temperature
    temp_var = '2m_temperature'
    print(f"   Using variable: {temp_var}")
    
    # Select subset
    ds_hr_subset = ds_hr[temp_var].sel(
        time=slice(f"{YEARS[0]}-01-01", f"{YEARS[-1]}-12-31")
    )
    
    # Subsample to daily
    print("   Subsampling to daily means (this may take a few minutes)...")
    ds_hr_daily = ds_hr_subset.resample(time='1D').mean()
    
    # Save
    hr_file = os.path.join(DATA_DIR, "era5_hr_2.8125deg_2015-2020_daily.nc")
    print(f"\n   Saving to: {hr_file}")
    ds_hr_daily.to_netcdf(hr_file)
    
    file_size = os.path.getsize(hr_file) / (1024**3)
    print(f"   Saved! Size: {file_size:.2f} GB")
    
except Exception as e:
    print(f"  Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("All downloaded files:")
if os.path.exists(DATA_DIR):
    total_size = 0
    for f in os.listdir(DATA_DIR):
        fp = os.path.join(DATA_DIR, f)
        size = os.path.getsize(fp) / (1024**3)
        total_size += size
        print(f"   - {f}: {size:.2f} GB")
    print(f"\n   Total: {total_size:.2f} GB")
print("="*60)
