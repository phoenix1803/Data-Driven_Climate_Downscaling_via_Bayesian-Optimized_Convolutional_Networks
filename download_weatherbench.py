"""
Download WeatherBench2 ERA5 2m Temperature Data
Downloading both low-resolution (5.625°) and creating high-resolution subset
Memory-efficient: downloads only required years
"""

import os
import xarray as xr
import gcsfs
import numpy as np

# Configuration
DATA_DIR = r"d:\research-1\data"
os.makedirs(DATA_DIR, exist_ok=True)

# Years to download (keeping data small: ~5-7GB total)
YEARS = list(range(2015, 2021))  # 2015-2020 (6 years)

print("="*60)
print("WeatherBench2 Data Downloader")
print("="*60)

# Connect to Google Cloud Storage (anonymous access)
print("\nConnecting to Google Cloud Storage...")
fs = gcsfs.GCSFileSystem(token='anon')

# ============================================

print("\n Loading ERA5 5.625° (Low Resolution: 32x64)...")

try:
    # Open the zarr store directly
    lr_path = 'gs://weatherbench2/datasets/era5/1959-2022-6h-64x32_equiangular_conservative.zarr'
    
    ds_lr = xr.open_zarr(
        fs.get_mapper(lr_path),
        consolidated=True
    )
    
    print(f"   Available variables: {list(ds_lr.data_vars)}")
    print(f"   Time range: {ds_lr.time.values[0]} to {ds_lr.time.values[-1]}")
    print(f"   Grid: {ds_lr.dims}")
    
    # Select 2m temperature and specific years
    print(f"\n   Selecting years {YEARS[0]}-{YEARS[-1]}...")
    
    # Find 2m temperature variable
    temp_var = None
    for var in ['2m_temperature', '2t', 't2m', 'temperature']:
        if var in ds_lr.data_vars:
            temp_var = var
            break
    
    if temp_var is None:
        print("   Available variables:", list(ds_lr.data_vars))
        temp_var = list(ds_lr.data_vars)[0]
    
    print(f"   Using variable: {temp_var}")
    
    # Select subset
    ds_lr_subset = ds_lr[temp_var].sel(
        time=slice(f"{YEARS[0]}-01-01", f"{YEARS[-1]}-12-31")
    )
    
    # Subsample to daily (to reduce size)
    print("   Subsampling to daily means...")
    ds_lr_daily = ds_lr_subset.resample(time='1D').mean()
    
    # Save to NetCDF
    lr_file = os.path.join(DATA_DIR, "era5_lr_5.625deg_2015-2020_daily.nc")
    print(f"\n Saving to: {lr_file}")
    ds_lr_daily.to_netcdf(lr_file)
    
    file_size = os.path.getsize(lr_file) / (1024**3)
    print(f" Saved! Size: {file_size:.2f} GB")
    
except Exception as e:
    print(f" Error with 5.625° data: {e}")
    print(" Trying alternative path...")
    
    try:
        # Try alternative zarr path
        lr_path = 'gs://weatherbench2/datasets/era5/1959-2023_01_10-6h-240x121_equiangular_with_poles_conservative.zarr'
        ds_lr = xr.open_zarr(fs.get_mapper(lr_path), consolidated=True)
        print(f"   Found alternative dataset: {ds_lr.dims}")
        print(f"   Variables: {list(ds_lr.data_vars)[:10]}...")
    except Exception as e2:
        print(f" Alternative also failed: {e2}")

# ============================================

print("\n Loading ERA5 1.40625° (High Resolution: 128x256)...")

try:
    hr_path = 'gs://weatherbench2/datasets/era5/1959-2022-6h-256x128_equiangular_conservative.zarr'
    
    ds_hr = xr.open_zarr(
        fs.get_mapper(hr_path),
        consolidated=True
    )
    
    print(f"   Grid: {ds_hr.dims}")
    print(f"   Variables: {list(ds_hr.data_vars)[:5]}...")
    
    # Find temperature variable
    temp_var = None
    for var in ['2m_temperature', '2t', 't2m', 'temperature']:
        if var in ds_hr.data_vars:
            temp_var = var
            break
    
    if temp_var:
        print(f"   Using variable: {temp_var}")
        
        # Select subset
        ds_hr_subset = ds_hr[temp_var].sel(
            time=slice(f"{YEARS[0]}-01-01", f"{YEARS[-1]}-12-31")
        )
        
        # Subsample to daily
        print("   Subsampling to daily means...")
        ds_hr_daily = ds_hr_subset.resample(time='1D').mean()
        
        # Save
        hr_file = os.path.join(DATA_DIR, "era5_hr_1.40625deg_2015-2020_daily.nc")
        print(f"\n   Saving to: {hr_file}")
        ds_hr_daily.to_netcdf(hr_file)
        
        file_size = os.path.getsize(hr_file) / (1024**3)
        print(f"   Saved! Size: {file_size:.2f} GB")
    
except Exception as e:
    print(f"  Error: {e}")

print("\n" + "="*60)
print("Download complete! Check the data folder.")
print("="*60)

# List downloaded files
print("\nDownloaded files:")
if os.path.exists(DATA_DIR):
    for f in os.listdir(DATA_DIR):
        fp = os.path.join(DATA_DIR, f)
        size = os.path.getsize(fp) / (1024**3)
        print(f"   - {f}: {size:.2f} GB")
