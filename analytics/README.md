# SenseFlow Analytics

**Advanced Statistical Computing Platform for Mechanical Parameter Analysis**

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)

---

## 📋 Overview

SenseFlow Analytics is a comprehensive data science framework for calculating **Parameter Confidence Scores (PCS)** and **Zone Confidence Ratings (ZCR)** from heterogeneous mechanical measurement data. The system integrates cutting-edge statistical methods, machine learning algorithms, and time series analysis for real-time quality assessment.

### Key Features

- ✅ **16+ Statistical Methods**: Z-score, MAD, Mahalanobis, KDE, GMM, Bootstrap, and more
- ✅ **Multiple Scoring Curves**: Exponential, logistic, quadratic, Gaussian transformations
- ✅ **Time Series Analysis**: Savitzky-Golay filter, EWMA, Dynamic Stability Index (DSI)
- ✅ **Anomaly Detection**: Isolation Forest, LOF, One-Class SVM ensemble
- ✅ **Production-Ready API**: FastAPI with Pydantic validation
- ✅ **Docker Support**: Complete containerization for deployment
- ✅ **Extensive Documentation**: Jupyter notebooks and examples

---

## 🏗️ Architecture

```
analytics/
├── core/                   # Core normalization algorithms
│   └── normalization.py    # Z-score, MAD, Quantile, Length scaling, Euclidean
├── models/                 # PCS/ZCR calculation engines
│   ├── pcs_calculator.py   # Parameter Confidence Score
│   └── zcr_calculator.py   # Zone Confidence Rating
├── scoring/                # Scoring transformation functions
│   └── transforms.py       # Exponential, Logistic, Quadratic curves
├── statistics/             # Advanced statistical methods
│   ├── advanced_stats.py   # Mahalanobis, KDE, GMM, Bootstrap
│   └── timeseries.py       # DSI, SG filter, EWMA, trajectory analysis
├── anomaly/                # Anomaly detection system
│   └── detectors.py        # Multi-method outlier detection
├── api/                    # FastAPI REST endpoints
│   ├── models.py           # Pydantic validation models
│   └── endpoints.py        # API routes
└── examples/               # Demo notebooks
    └── pcs_zcr_demo.ipynb  # Complete usage tutorial
```

---

## 📊 Statistical Methods Implemented

### Normalization Techniques

1. **Z-score Normalization** – Standard score transformation
2. **Robust MAD Standardization** – Median Absolute Deviation scaling
3. **Quantile Normalization** – Percentile-based mapping
4. **Length Scaling** – Dimensional normalization (mm → fractions)
5. **Euclidean Normalization** – L2 norm in multivariate space
6. **Min-Max Normalization** – Range-based scaling
7. **Robust Scaling (IQR)** – Interquartile range standardization

### Advanced Statistics

8. **Mahalanobis Distance** – Multivariate outlier detection
9. **Kernel Density Estimation (KDE)** – Non-parametric density modeling
10. **Gaussian Mixture Models (GMM)** – Multi-modal distribution fitting
11. **Percentile Estimation** – Central Target Range (CTR) construction
12. **Bootstrap Confidence Intervals** – Non-parametric inference

### Scoring Transforms

13. **Exponential Penalty Functions** – Decay-based scoring
14. **Logistic/Sigmoid Transforms** – S-curve transformations
15. **Piecewise Quadratic Scoring** – Multi-region penalty curves
16. **Gaussian Scoring** – Normal distribution-based curves
17. **Inverse Distance Weighting** – Proximity-based scoring

### Time Series Analysis

18. **Savitzky-Golay Filter** – Polynomial smoothing
19. **Exponential Weighted Moving Average (EWMA)** – Adaptive smoothing
20. **Dynamic Stability Index (DSI)** – Variance-based stability metric
21. **Trajectory Analysis** – Path curvature, jerk, smoothness

### Anomaly Detection

22. **Isolation Forest** – Tree-based anomaly detection
23. **Local Outlier Factor (LOF)** – Density-based detection
24. **One-Class SVM** – Support vector boundary detection
25. **Statistical Outliers** – Z-score and IQR methods
26. **Sensor Drift Detection** – Temporal trend analysis

---

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/your-org/senseflow.git
cd senseflow

# Install dependencies
pip install -r requirements.txt

# Or use Docker
docker-compose up -d
```

### Basic Usage

```python
from analytics import PCSCalculator, ZCRCalculator
import numpy as np

# Generate training data (1000 observations)
training_data = np.random.normal(loc=50.0, scale=5.0, size=1000)

# Train PCS model
pcs = PCSCalculator(
    parameter_name="displacement",
    normalization_method="zscore",
    scoring_curve="exponential"
)
pcs.fit(training_data)

# Calculate scores for new measurements
test_data = np.array([48.5, 52.1, 45.3, 60.2])
scores = pcs.calculate_pcs(test_data)
print(f"PCS Scores: {scores}")
# Output: [95.2, 97.8, 89.3, 71.4]

# Create ZCR aggregator
zcr = ZCRCalculator(
    zone_name="Zone_A",
    parameter_weights={"displacement": 0.5, "angle": 0.3, "velocity": 0.2}
)
zcr.add_parameter(pcs_displacement, weight=0.5)
zcr.fit()

# Calculate zone rating
pcs_dict = {"displacement": [95.2], "angle": [88.1], "velocity": [92.5]}
zcr_score = zcr.calculate_zcr(pcs_dict)
print(f"ZCR Score: {zcr_score}")
# Output: 92.1
```

---

## 🌐 REST API

### Start API Server

```bash
# Local development
python -m uvicorn analytics.api.endpoints:app --reload --port 8000

# Production (Docker)
docker-compose up analytics-api
```

### API Endpoints

#### Train PCS Model

```bash
curl -X POST "http://localhost:8000/api/v1/pcs/train" \
  -H "Content-Type: application/json" \
  -d '{
    "parameter_name": "displacement",
    "training_data": [50.1, 49.8, 51.2, ...],
    "normalization_method": "zscore",
    "scoring_curve": "exponential"
  }'
```

**Response:**
```json
{
  "model_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "trained",
  "model_info": {
    "parameter_name": "displacement",
    "ctr_bounds": {"lower": 45.2, "center": 50.0, "upper": 54.8}
  }
}
```

#### Calculate PCS

```bash
curl -X POST "http://localhost:8000/api/v1/pcs/calculate" \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": "550e8400-e29b-41d4-a716-446655440000",
    "values": [48.5, 52.1, 45.3],
    "return_details": true
  }'
```

**Response:**
```json
{
  "model_id": "550e8400-e29b-41d4-a716-446655440000",
  "parameter_name": "displacement",
  "pcs_scores": [95.2, 97.8, 89.3],
  "details": {
    "normalized_values": [-0.3, 0.42, -0.94],
    "deviations": [0, 0, 0.12],
    "ctr_bounds": {"lower": 45.2, "upper": 54.8}
  }
}
```

#### Calculate ZCR

```bash
curl -X POST "http://localhost:8000/api/v1/zcr/calculate" \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": "zcr-model-id",
    "pcs_scores": {
      "displacement": [95.2],
      "angle": [88.1],
      "velocity": [92.5]
    },
    "return_details": true
  }'
```

#### Additional Endpoints

- `POST /api/v1/timeseries/dsi` – Calculate Dynamic Stability Index
- `POST /api/v1/timeseries/trajectory` – Analyze trajectory metrics
- `POST /api/v1/anomaly/detect` – Multi-method anomaly detection
- `POST /api/v1/statistics/analyze` – Comprehensive statistical analysis
- `GET /api/v1/models` – List all trained models
- `DELETE /api/v1/models/{model_id}` – Delete model

---

## 📈 Example Use Cases

### 1. Mechanical Assembly Quality Control

```python
# Train on 1000 historical "good" assemblies
pcs_gap = PCSCalculator("gap_distance", "mad", "exponential")
pcs_gap.fit(historical_gaps)

# Score new assembly
gap_measurement = 2.34  # mm
score = pcs_gap.calculate_pcs(np.array([gap_measurement]))

if score < 70:
    print("⚠️ Assembly failed quality check")
```

### 2. Sensor Drift Detection

```python
from analytics.anomaly import SensorOutlierDetector

detector = SensorOutlierDetector(spike_threshold=3.0, drift_window=10)
timeseries = sensor.read_last_1000_samples()

# Detect spikes
spikes = detector.detect_spikes(timeseries)
print(f"Found {spikes.sum()} anomalous readings")

# Check for drift
if detector.detect_drift(timeseries):
    print("⚠️ Sensor calibration drift detected")
```

### 3. Dynamic Motion Analysis

```python
from analytics.statistics import DynamicStabilityIndex

dsi_calc = DynamicStabilityIndex(window_size=10, smoothing_method='ewma')
dsi, components = dsi_calc.calculate_dsi(motion_trajectory, return_components=True)

stability_score = dsi_calc.calculate_stability_score(motion_trajectory)
print(f"Motion stability: {stability_score:.1f}/100")
```

---

## 🔬 Mathematical Foundation

### PCS Calculation Pipeline

1. **Data Normalization**
   ```
   z = (x - μ) / σ  (Z-score)
   z_robust = (x - median) / (MAD × 1.4826)  (MAD)
   ```

2. **CTR Construction** (Central Target Range)
   ```
   CTR = [Q₁ - 1.5×IQR, Q₃ + 1.5×IQR]
   ```

3. **Deviation Calculation**
   ```
   δ = { x - CTR_upper,  if x > CTR_upper
         x - CTR_lower,  if x < CTR_lower
         0,              otherwise }
   ```

4. **Scoring Transform**
   ```
   PCS = 100 × exp(-λ|δ|)  (Exponential)
   PCS = 100 / (1 + exp(k·δ))  (Logistic)
   ```

### ZCR Aggregation

```
ZCR = (Σᵢ wᵢ · PCSᵢ) × P_outlier

where:
  wᵢ = normalized parameter weights
  P_outlier = exp(-0.5 × n_outliers)  (penalty factor)
```

### Mahalanobis Distance

```
D²(x) = (x - μ)ᵀ Σ⁻¹ (x - μ)

Outlier if: D² > χ²₀.₉₇₅(p)
```

### Dynamic Stability Index

```
DSI = 0.4·σ_local + 0.3·|d²x/dt²| + 0.2·(range/μ) + 0.1·CV

Stability Score = 100 × exp(-0.5·DSI)
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v --cov=analytics

# Run specific test module
pytest tests/test_pcs_calculator.py -v

# Generate coverage report
pytest --cov=analytics --cov-report=html
```

---

## 📦 Tech Stack

| Category | Technologies |
|----------|-------------|
| **Core** | Python 3.11+, NumPy, SciPy |
| **ML** | scikit-learn, statsmodels |
| **Data** | Pandas, Polars, PyArrow |
| **API** | FastAPI, Pydantic, Uvicorn |
| **Viz** | Matplotlib, Seaborn, Plotly |
| **Deploy** | Docker, Docker Compose |
| **DB** | PostgreSQL, Redis (optional) |
| **Testing** | pytest, pytest-asyncio |

---

## 📚 Documentation

- **[API Documentation](http://localhost:8000/docs)** – Interactive Swagger UI
- **[Example Notebook](examples/pcs_zcr_demo.ipynb)** – Complete tutorial
- **[Architecture Guide](docs/architecture.md)** – System design
- **[Mathematical Reference](docs/mathematics.md)** – Statistical methods

---

## 🤝 Contributing

```bash
# Install development dependencies
pip install -r requirements.txt

# Format code
black analytics/ tests/
isort analytics/ tests/

# Run linters
flake8 analytics/
mypy analytics/

# Run tests
pytest tests/ -v
```

---

## 📄 License

Source-available, all rights reserved. See [LICENSE](../LICENSE).

---

## 🙏 Acknowledgments

Statistical methods based on:
- Robust Statistics (Huber, Rousseeuw)
- Time Series Analysis (Box-Jenkins, Savitzky-Golay)
- Multivariate Outlier Detection (Mahalanobis, 1936)
- Machine Learning (Breiman, Schölkopf, Cortes)

---

## 📞 Contact

- **Project**: SenseFlow Analytics v1.0.0
- **Author**: Data Science Team
- **Issues**: [GitHub Issues](https://github.com/your-org/senseflow/issues)
- **Documentation**: [Full Docs](https://senseflow.readthedocs.io)

---

**Built with ❤️ for precision mechanical analysis**
