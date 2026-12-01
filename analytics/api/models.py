"""
Pydantic models for API request/response validation
Type-safe data models for PCS/ZCR calculations
"""

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, validator


class NormalizationMethod(str, Enum):
    """Available normalization methods"""

    ZSCORE = "zscore"
    MAD = "mad"
    QUANTILE = "quantile"
    MINMAX = "minmax"
    ROBUST = "robust"
    LENGTH_SCALING = "length_scaling"
    EUCLIDEAN = "euclidean"


class ScoringCurve(str, Enum):
    """Available scoring curve types"""

    EXPONENTIAL = "exponential"
    LOGISTIC = "logistic"
    QUADRATIC = "quadratic"
    GAUSSIAN = "gaussian"
    SIGMOID = "sigmoid"


class OutlierPenaltyMode(str, Enum):
    """Outlier penalty calculation modes"""

    EXPONENTIAL = "exponential"
    LINEAR = "linear"
    QUADRATIC = "quadratic"


class SmoothingMethod(str, Enum):
    """Time series smoothing methods"""

    EWMA = "ewma"
    SAVGOL = "savgol"
    MOVING_AVERAGE = "ma"


class ParameterTrainingData(BaseModel):
    """Training data for a single parameter"""

    parameter_name: str = Field(..., description="Name of parameter")
    values: list[float] = Field(..., description="Training observations (typically 1K)")
    unit: str | None = Field(None, description="Measurement unit (mm, %, etc.)")

    @validator("values")
    def validate_values(cls, v):
        if len(v) < 10:
            raise ValueError("Need at least 10 training samples")
        return v


class PCSTrainingRequest(BaseModel):
    """Request to train PCS calculator"""

    parameter_name: str
    training_data: list[float] = Field(..., min_items=10)
    normalization_method: NormalizationMethod = NormalizationMethod.ZSCORE
    scoring_curve: ScoringCurve = ScoringCurve.EXPONENTIAL
    use_ctr: bool = Field(True, description="Use Central Target Range")
    ctr_method: str = Field("iqr", description="CTR construction method")


class MultivariatePCSTrainingRequest(BaseModel):
    """Request to train multivariate PCS calculator"""

    parameter_name: str
    training_data: list[list[float]] = Field(..., description="(n_samples, n_features)")
    scoring_curve: ScoringCurve = ScoringCurve.EXPONENTIAL
    use_robust_covariance: bool = True


class ZCRTrainingRequest(BaseModel):
    """Request to train ZCR calculator"""

    zone_name: str
    parameter_weights: dict[str, float] | None = None
    outlier_penalty_mode: OutlierPenaltyMode = OutlierPenaltyMode.EXPONENTIAL
    outlier_threshold: float = Field(3.0, gt=0)
    min_acceptable_pcs: float = Field(50.0, ge=0, le=100)


class PCSCalculationRequest(BaseModel):
    """Request to calculate PCS for new data"""

    model_id: str = Field(..., description="ID of trained PCS model")
    values: list[float] | list[list[float]] = Field(..., description="Values to score")
    return_details: bool = Field(False, description="Return detailed breakdown")


class ZCRCalculationRequest(BaseModel):
    """Request to calculate ZCR"""

    model_id: str = Field(..., description="ID of trained ZCR model")
    pcs_scores: dict[str, float | list[float]] = Field(..., description="PCS scores per parameter")
    apply_outlier_penalty: bool = True
    return_details: bool = False


class BatchPCSRequest(BaseModel):
    """Batch PCS calculation for multiple parameters"""

    calculations: list[PCSCalculationRequest]


class PCSResponse(BaseModel):
    """PCS calculation response"""

    model_id: str
    parameter_name: str
    pcs_scores: float | list[float]
    details: dict[str, Any] | None = None


class ZCRResponse(BaseModel):
    """ZCR calculation response"""

    model_id: str
    zone_name: str
    zcr_score: float | list[float]
    details: dict[str, Any] | None = None


class ModelInfo(BaseModel):
    """Information about trained model"""

    model_id: str
    model_type: str  # "pcs" or "zcr"
    created_at: str
    configuration: dict[str, Any]


class TrainingResponse(BaseModel):
    """Response after training a model"""

    model_id: str
    status: str = "trained"
    model_info: ModelInfo
    message: str = "Model trained successfully"


class TimeSeriesRequest(BaseModel):
    """Request for time series analysis"""

    timeseries: list[float] = Field(..., min_items=5)
    smoothing_method: SmoothingMethod | None = None
    smoothing_params: dict[str, Any] | None = None


class DSICalculationRequest(TimeSeriesRequest):
    """Request for DSI calculation"""

    window_size: int = Field(10, gt=2)
    return_components: bool = False


class DSIResponse(BaseModel):
    """DSI calculation response"""

    dsi_value: float
    stability_score: float
    components: dict[str, Any] | None = None


class TrajectoryAnalysisRequest(BaseModel):
    """Request for trajectory analysis"""

    trajectory: list[list[float]] = Field(..., description="(n_points, n_dimensions)")
    smooth: bool = True


class TrajectoryAnalysisResponse(BaseModel):
    """Trajectory analysis response"""

    path_length: float
    straightness: float
    smoothness_score: float
    mean_curvature: float
    mean_jerk: float


class AnomalyDetectionRequest(BaseModel):
    """Request for anomaly detection"""

    data: list[float | list[float]] = Field(..., description="Data to check")
    methods: list[str] = Field(["zscore", "isolation_forest"])
    contamination: float = Field(0.1, gt=0, lt=0.5)
    ensemble_voting: bool = True


class AnomalyDetectionResponse(BaseModel):
    """Anomaly detection response"""

    anomaly_labels: list[int] = Field(..., description="-1 for anomaly, 1 for normal")
    method_predictions: dict[str, list[int]]
    anomaly_scores: dict[str, list[float]]
    n_anomalies: int


class SensorOutlierRequest(BaseModel):
    """Request for sensor outlier detection"""

    timeseries: list[float]
    spike_threshold: float = Field(3.0, gt=0)
    drift_window: int = Field(10, gt=2)
    clean_method: str | None = Field(None, description="interpolate, median, or remove")


class SensorOutlierResponse(BaseModel):
    """Sensor outlier detection response"""

    spike_detected: list[bool]
    drift_detected: bool
    cleaned_data: list[float] | None = None
    n_spikes: int


class BatchProcessingRequest(BaseModel):
    """Request for batch processing of multiple datasets"""

    datasets: list[dict[str, Any]]
    processing_config: dict[str, Any]


class BatchProcessingResponse(BaseModel):
    """Batch processing response"""

    results: list[dict[str, Any]]
    processing_time: float
    success_count: int
    error_count: int
    errors: list[dict[str, str]] | None = None


class HealthCheckResponse(BaseModel):
    """Health check response"""

    status: str = "healthy"
    version: str = "1.0.0"
    services: dict[str, str] = {
        "pcs_engine": "operational",
        "zcr_engine": "operational",
        "anomaly_detection": "operational",
        "timeseries_analysis": "operational",
    }


class ErrorResponse(BaseModel):
    """Standard error response"""

    error: str
    message: str
    details: dict[str, Any] | None = None


class StatisticsRequest(BaseModel):
    """Request for statistical analysis"""

    data: list[float]
    compute_percentiles: bool = True
    compute_bootstrap_ci: bool = False
    bootstrap_iterations: int = Field(1000, gt=100, le=100000)
    confidence_level: float = Field(0.95, gt=0, lt=1)


class StatisticsResponse(BaseModel):
    """Statistical analysis response"""

    mean: float
    median: float
    std: float
    variance: float
    min: float
    max: float
    percentiles: dict[str, float] | None = None
    bootstrap_ci: dict[str, float] | None = None


class ModelListResponse(BaseModel):
    """List of available models"""

    models: list[ModelInfo]
    total_count: int


class ModelDeleteResponse(BaseModel):
    """Model deletion response"""

    model_id: str
    status: str = "deleted"
    message: str


class StreamingDataPoint(BaseModel):
    """Single data point for streaming"""

    timestamp: float
    parameter_name: str
    value: float | list[float]


class StreamingPCSRequest(BaseModel):
    """Streaming PCS calculation request"""

    model_id: str
    data_points: list[StreamingDataPoint]


class StreamingPCSResponse(BaseModel):
    """Streaming PCS calculation response"""

    results: list[dict[str, Any]]
    processing_latency_ms: float


class ExportFormat(str, Enum):
    """Available export formats"""

    JSON = "json"
    CSV = "csv"
    PARQUET = "parquet"
    EXCEL = "excel"


class ExportRequest(BaseModel):
    """Request to export calculation results"""

    model_id: str
    format: ExportFormat = ExportFormat.JSON
    include_metadata: bool = True


class ExportResponse(BaseModel):
    """Export response"""

    download_url: str
    format: ExportFormat
    file_size_bytes: int
    expires_at: str | None = None
