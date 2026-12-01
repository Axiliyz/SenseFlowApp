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

from .anomaly.detectors import AnomalyDetector, PhaseErrorDetector, SensorOutlierDetector, SignalInconsistencyDetector
from .core.normalization import MultiParameterNormalizer, Normalizer
from .models.pcs_calculator import MultivariatePCSCalculator, PCSCalculator
from .models.zcr_calculator import MultiZoneRatingSystem, ZCRCalculator
from .scoring.transforms import AdaptiveScoringCurve, ScoringTransforms
from .statistics.advanced_stats import (
    BootstrapAnalyzer,
    GaussianMixtureModeler,
    KernelDensityEstimator,
    MahalanobisAnalyzer,
    PercentileEstimator,
)
from .statistics.timeseries import DynamicStabilityIndex, TimeSeriesSmoother, TrajectoryAnalyzer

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
