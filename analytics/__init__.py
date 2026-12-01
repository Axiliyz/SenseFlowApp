"""
SenseFlow Analytics - Advanced Statistical Computing for Mechanical Parameter Analysis

This package provides comprehensive tools for:
- Parameter Confidence Score (PCS) calculation
- Zone Confidence Rating (ZCR) aggregation
- Time series analysis and Dynamic Stability Index (DSI)
- Anomaly detection and outlier identification
- Robust statistical methods and transformations
"""

__version__ = "1.0.0"
__author__ = "SenseFlow Team"

from .models.pcs_calculator import PCSCalculator, MultivariatePCSCalculator
from .models.zcr_calculator import ZCRCalculator, MultiZoneRatingSystem
from .core.normalization import Normalizer, MultiParameterNormalizer
from .scoring.transforms import ScoringTransforms, AdaptiveScoringCurve
from .statistics.advanced_stats import (
    MahalanobisAnalyzer,
    KernelDensityEstimator,
    GaussianMixtureModeler,
    PercentileEstimator,
    BootstrapAnalyzer
)
from .statistics.timeseries import (
    TimeSeriesSmoother,
    DynamicStabilityIndex,
    TrajectoryAnalyzer
)
from .anomaly.detectors import (
    AnomalyDetector,
    SensorOutlierDetector,
    PhaseErrorDetector,
    SignalInconsistencyDetector
)

__all__ = [
    # Core calculators
    "PCSCalculator",
    "MultivariatePCSCalculator",
    "ZCRCalculator",
    "MultiZoneRatingSystem",

    # Normalization
    "Normalizer",
    "MultiParameterNormalizer",

    # Scoring
    "ScoringTransforms",
    "AdaptiveScoringCurve",

    # Advanced statistics
    "MahalanobisAnalyzer",
    "KernelDensityEstimator",
    "GaussianMixtureModeler",
    "PercentileEstimator",
    "BootstrapAnalyzer",

    # Time series
    "TimeSeriesSmoother",
    "DynamicStabilityIndex",
    "TrajectoryAnalyzer",

    # Anomaly detection
    "AnomalyDetector",
    "SensorOutlierDetector",
    "PhaseErrorDetector",
    "SignalInconsistencyDetector",
]
