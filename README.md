# Climate Downscaling with Bayesian Optimization

Deep learning-based spatial downscaling of climate data with automated hyperparameter tuning using Optuna.

## Project Overview

This project implements:
- **SRCNN** (Super-Resolution CNN) - Simple 3-layer baseline
- **Lightweight UNet** - Configurable encoder-decoder with skip connections
- **Bayesian Optimization** via Optuna for hyperparameter tuning
- Comprehensive evaluation metrics and publication-ready visualizations

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

For Cartopy (optional, for map projections):
```bash
conda install -c conda-forge cartopy
```

### 2. Run the Notebook

Open `climate_downscaling_bayesian_optimization.ipynb` in Jupyter or VS Code.

### 3. Using Your Own Data

Modify the configuration in the notebook:
```python
Config.DATA_DIR = r"path\to\your\data"
```

## Dataset

The notebook supports:
- **WeatherBench2** (ERA5 reanalysis data)
- **Custom NetCDF files** with temperature data
- **Synthetic data** for testing the pipeline

### Downloading WeatherBench2

```python
# From Google Cloud Storage (requires gcsfs)
import xarray as xr
import gcsfs

fs = gcsfs.GCSFileSystem(token='anon')
ds = xr.open_zarr(
    fs.get_mapper('gs://weatherbench2/datasets/era5/1959-2022-6h-128x64.zarr'),
    consolidated=True
)
```

## Project Structure

```
research-1/
├── climate_downscaling_bayesian_optimization.ipynb  # Main notebook
├── requirements.txt                                  # Dependencies
├── README.md                                         # This file
├── data/                                             # Data directory
├── models/                                           # Saved model checkpoints
│   ├── srcnn_baseline.pth
│   ├── srcnn_optimized.pth
│   ├── unet_baseline.pth
│   ├── unet_optimized.pth
└── outputs/                                          # Results and figures
    ├── experiment_results.json
    ├── table1_main_results.csv
    ├── table2_*_hyperparameters.csv
    ├── table3_computational_cost.csv
    ├── fig1_comparison_maps_*.png
    ├── fig2_rmse_by_latitude.png
    ├── fig3_spatial_rmse.png
```

## 🔧 Hyperparameter Search Space

| Hyperparameter | Range | Type |
|----------------|-------|------|
| Learning Rate | 1e-5 to 1e-2 | Log-uniform |
| Kernel Size | 3, 5, 7 | Categorical |
| Depth (UNet) | 2, 3, 4 | Integer |
| Base Channels | 16, 32, 64 | Categorical |
| Loss Function | MSE, MAE, SmoothL1 | Categorical |
| Optimizer | Adam, AdamW | Categorical |
| Weight Decay | 1e-6 to 1e-3 | Log-uniform |

## Expected Results

With proper tuning, expect:
- **1-3% RMSE improvement** over baseline models
- Optimized models typically prefer:
  - Lower learning rates (1e-4 to 1e-3)
  - Larger kernel sizes (5-7)
  - Deeper networks (depth 3-4)
  - Smooth L1 or MSE loss

## License

MIT License
