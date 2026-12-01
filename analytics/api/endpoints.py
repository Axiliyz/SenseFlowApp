"""
FastAPI endpoints for PCS/ZCR real-time calculations
Production-ready REST API with comprehensive statistical computing
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
import numpy as np
import uuid
from typing import Dict, Any
from datetime import datetime
import time

from .models import (
    PCSTrainingRequest, PCSCalculationRequest, PCSResponse,
    ZCRTrainingRequest, ZCRCalculationRequest, ZCRResponse,
    TrainingResponse, ModelInfo, HealthCheckResponse,
    DSICalculationRequest, DSIResponse,
    TrajectoryAnalysisRequest, TrajectoryAnalysisResponse,
    AnomalyDetectionRequest, AnomalyDetectionResponse,
    SensorOutlierRequest, SensorOutlierResponse,
    StatisticsRequest, StatisticsResponse,
    ModelListResponse, ModelDeleteResponse,
    ErrorResponse
)

from ..models.pcs_calculator import PCSCalculator, MultivariatePCSCalculator
from ..models.zcr_calculator import ZCRCalculator
from ..statistics.timeseries import DynamicStabilityIndex, TrajectoryAnalyzer, TimeSeriesSmoother
from ..anomaly.detectors import AnomalyDetector, SensorOutlierDetector
from ..statistics.advanced_stats import BootstrapAnalyzer, PercentileEstimator


# Global storage for trained models (in production, use Redis/database)
pcs_models: Dict[str, PCSCalculator] = {}
zcr_models: Dict[str, ZCRCalculator] = {}
model_metadata: Dict[str, Dict[str, Any]] = {}


app = FastAPI(
    title="SenseFlow Analytics API",
    description="Advanced statistical computing for PCS/ZCR mechanical parameter analysis",
    version="1.0.0"
)


@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Check API health status"""
    return HealthCheckResponse()


@app.get("/api/v1/status")
async def api_status():
    """Get API statistics"""
    return {
        "status": "operational",
        "models": {
            "pcs_models": len(pcs_models),
            "zcr_models": len(zcr_models),
            "total": len(model_metadata)
        },
        "uptime_seconds": time.time(),
        "version": "1.0.0"
    }


@app.post("/api/v1/pcs/train", response_model=TrainingResponse)
async def train_pcs_model(request: PCSTrainingRequest):
    """
    Train a new PCS calculator model

    This endpoint trains a Parameter Confidence Score model using provided training data.
    The model learns the Central Target Range and scoring parameters.
    """
    try:
        # Create PCS calculator
        calculator = PCSCalculator(
            parameter_name=request.parameter_name,
            normalization_method=request.normalization_method.value,
            scoring_curve=request.scoring_curve.value,
            use_ctr=request.use_ctr
        )

        # Train on data
        training_array = np.array(request.training_data)
        calculator.fit(training_array, ctr_method=request.ctr_method)

        model_id = str(uuid.uuid4())
        pcs_models[model_id] = calculator

        model_metadata[model_id] = {
            "type": "pcs",
            "parameter_name": request.parameter_name,
            "created_at": datetime.utcnow().isoformat(),
            "training_samples": len(request.training_data),
            "config": calculator.get_model_info()
        }

        return TrainingResponse(
            model_id=model_id,
            model_info=ModelInfo(
                model_id=model_id,
                model_type="pcs",
                created_at=model_metadata[model_id]["created_at"],
                configuration=model_metadata[model_id]["config"]
            )
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@app.post("/api/v1/pcs/calculate", response_model=PCSResponse)
async def calculate_pcs(request: PCSCalculationRequest):
    """
    Calculate PCS scores for new data using trained model

    Returns Parameter Confidence Scores [0-100] for input measurements.
    """
    if request.model_id not in pcs_models:
        raise HTTPException(status_code=404, detail="Model not found")

    try:
        calculator = pcs_models[request.model_id]
        data_array = np.array(request.values)

        if request.return_details:
            scores, details = calculator.calculate_pcs(data_array, return_details=True)
        else:
            scores = calculator.calculate_pcs(data_array, return_details=False)
            details = None

        if isinstance(scores, np.ndarray):
            scores = scores.tolist()
        else:
            scores = float(scores)

        return PCSResponse(
            model_id=request.model_id,
            parameter_name=calculator.parameter_name,
            pcs_scores=scores,
            details=details
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation failed: {str(e)}")


@app.post("/api/v1/zcr/train", response_model=TrainingResponse)
async def train_zcr_model(request: ZCRTrainingRequest):
    """
    Train a new ZCR calculator model

    Creates a Zone Confidence Rating model that aggregates multiple PCS scores.
    """
    try:
        calculator = ZCRCalculator(
            zone_name=request.zone_name,
            parameter_weights=request.parameter_weights,
            outlier_penalty_mode=request.outlier_penalty_mode.value,
            outlier_threshold=request.outlier_threshold,
            min_acceptable_pcs=request.min_acceptable_pcs
        )

        calculator.fit()

        model_id = str(uuid.uuid4())
        zcr_models[model_id] = calculator

        model_metadata[model_id] = {
            "type": "zcr",
            "zone_name": request.zone_name,
            "created_at": datetime.utcnow().isoformat(),
            "config": calculator.get_model_info()
        }

        return TrainingResponse(
            model_id=model_id,
            model_info=ModelInfo(
                model_id=model_id,
                model_type="zcr",
                created_at=model_metadata[model_id]["created_at"],
                configuration=model_metadata[model_id]["config"]
            )
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Training failed: {str(e)}")


@app.post("/api/v1/zcr/calculate", response_model=ZCRResponse)
async def calculate_zcr(request: ZCRCalculationRequest):
    """
    Calculate ZCR score from PCS scores

    Aggregates multiple Parameter Confidence Scores into a Zone Confidence Rating.
    """
    if request.model_id not in zcr_models:
        raise HTTPException(status_code=404, detail="Model not found")

    try:
        calculator = zcr_models[request.model_id]

        pcs_scores_converted = {}
        for param, score in request.pcs_scores.items():
            if isinstance(score, list):
                pcs_scores_converted[param] = np.array(score)
            else:
                pcs_scores_converted[param] = score

        if request.return_details:
            zcr, details = calculator.calculate_zcr(
                pcs_scores_converted,
                apply_outlier_penalty=request.apply_outlier_penalty,
                return_details=True
            )
        else:
            zcr = calculator.calculate_zcr(
                pcs_scores_converted,
                apply_outlier_penalty=request.apply_outlier_penalty,
                return_details=False
            )
            details = None

        if isinstance(zcr, np.ndarray):
            zcr = zcr.tolist()
        else:
            zcr = float(zcr)

        return ZCRResponse(
            model_id=request.model_id,
            zone_name=calculator.zone_name,
            zcr_score=zcr,
            details=details
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation failed: {str(e)}")


@app.post("/api/v1/timeseries/dsi", response_model=DSIResponse)
async def calculate_dsi(request: DSICalculationRequest):
    """
    Calculate Dynamic Stability Index

    Measures parameter stability and consistency over time.
    Lower DSI = more stable parameter.
    """
    try:
        timeseries = np.array(request.timeseries)

        dsi_calculator = DynamicStabilityIndex(
            window_size=request.window_size,
            smoothing_method=request.smoothing_method.value if request.smoothing_method else 'ewma',
            smoothing_params=request.smoothing_params or {}
        )

        if request.return_components:
            dsi, components = dsi_calculator.calculate_dsi(timeseries, return_components=True)
        else:
            dsi = dsi_calculator.calculate_dsi(timeseries, return_components=False)
            components = None

        stability_score = dsi_calculator.calculate_stability_score(timeseries)

        return DSIResponse(
            dsi_value=float(dsi),
            stability_score=float(stability_score),
            components=components
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DSI calculation failed: {str(e)}")


@app.post("/api/v1/timeseries/trajectory", response_model=TrajectoryAnalysisResponse)
async def analyze_trajectory(request: TrajectoryAnalysisRequest):
    """
    Analyze trajectory quality metrics

    Computes path length, straightness, curvature, jerk, and smoothness score.
    """
    try:
        trajectory = np.array(request.trajectory)
        analyzer = TrajectoryAnalyzer()

        path_length = analyzer.calculate_path_length(trajectory)
        straightness = analyzer.calculate_straightness(trajectory)
        smoothness = analyzer.trajectory_smoothness_score(trajectory)

        curvature = analyzer.calculate_curvature(trajectory, smooth=request.smooth)
        jerk = analyzer.calculate_jerk(trajectory)

        return TrajectoryAnalysisResponse(
            path_length=float(path_length),
            straightness=float(straightness),
            smoothness_score=float(smoothness),
            mean_curvature=float(np.mean(curvature)),
            mean_jerk=float(np.mean(jerk))
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Trajectory analysis failed: {str(e)}")


@app.post("/api/v1/anomaly/detect", response_model=AnomalyDetectionResponse)
async def detect_anomalies(request: AnomalyDetectionRequest):
    """
    Detect anomalies using ensemble methods

    Combines multiple detection algorithms: Z-score, IQR, Isolation Forest, LOF, Mahalanobis.
    """
    try:
        data = np.array(request.data)

        detector = AnomalyDetector(
            methods=request.methods,
            contamination=request.contamination
        )

        detector.fit(data)
        labels, method_preds = detector.predict(data, ensemble_voting=request.ensemble_voting)
        scores = detector.anomaly_scores(data)

        method_preds_list = {k: v.tolist() for k, v in method_preds.items()}
        scores_list = {k: v.tolist() for k, v in scores.items()}

        return AnomalyDetectionResponse(
            anomaly_labels=labels.tolist(),
            method_predictions=method_preds_list,
            anomaly_scores=scores_list,
            n_anomalies=int(np.sum(labels == -1))
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Anomaly detection failed: {str(e)}")


@app.post("/api/v1/anomaly/sensor-outliers", response_model=SensorOutlierResponse)
async def detect_sensor_outliers(request: SensorOutlierRequest):
    """
    Detect sensor spikes and drift

    Specialized detection for sensor measurement outliers and gradual drift.
    """
    try:
        timeseries = np.array(request.timeseries)

        detector = SensorOutlierDetector(
            spike_threshold=request.spike_threshold,
            drift_window=request.drift_window
        )

        spike_mask = detector.detect_spikes(timeseries, return_mask=True)
        drift_detected = detector.detect_drift(timeseries)

        cleaned = None
        if request.clean_method:
            cleaned = detector.clean_sensor_data(timeseries, method=request.clean_method)
            cleaned = cleaned.tolist()

        return SensorOutlierResponse(
            spike_detected=spike_mask.tolist(),
            drift_detected=drift_detected,
            cleaned_data=cleaned,
            n_spikes=int(np.sum(spike_mask))
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sensor outlier detection failed: {str(e)}")


@app.post("/api/v1/statistics/analyze", response_model=StatisticsResponse)
async def analyze_statistics(request: StatisticsRequest):
    """
    Comprehensive statistical analysis

    Computes descriptive statistics, percentiles, and bootstrap confidence intervals.
    """
    try:
        data = np.array(request.data)

        result = {
            "mean": float(np.mean(data)),
            "median": float(np.median(data)),
            "std": float(np.std(data)),
            "variance": float(np.var(data)),
            "min": float(np.min(data)),
            "max": float(np.max(data))
        }

        if request.compute_percentiles:
            estimator = PercentileEstimator()
            percentiles = estimator.compute_percentiles(data)
            result["percentiles"] = {k: float(v) for k, v in percentiles.items()}

        if request.compute_bootstrap_ci:
            bootstrap = BootstrapAnalyzer(
                n_bootstrap=request.bootstrap_iterations
            )
            point, lower, upper = bootstrap.bootstrap_confidence_interval(
                data,
                confidence=request.confidence_level
            )
            result["bootstrap_ci"] = {
                "point_estimate": float(point),
                "lower_bound": float(lower),
                "upper_bound": float(upper),
                "confidence_level": request.confidence_level
            }

        return StatisticsResponse(**result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Statistical analysis failed: {str(e)}")


@app.get("/api/v1/models", response_model=ModelListResponse)
async def list_models():
    """List all trained models"""
    models = []
    for model_id, metadata in model_metadata.items():
        models.append(ModelInfo(
            model_id=model_id,
            model_type=metadata["type"],
            created_at=metadata["created_at"],
            configuration=metadata["config"]
        ))

    return ModelListResponse(
        models=models,
        total_count=len(models)
    )


@app.get("/api/v1/models/{model_id}", response_model=ModelInfo)
async def get_model_info(model_id: str):
    """Get detailed information about a specific model"""
    if model_id not in model_metadata:
        raise HTTPException(status_code=404, detail="Model not found")

    metadata = model_metadata[model_id]
    return ModelInfo(
        model_id=model_id,
        model_type=metadata["type"],
        created_at=metadata["created_at"],
        configuration=metadata["config"]
    )


@app.delete("/api/v1/models/{model_id}", response_model=ModelDeleteResponse)
async def delete_model(model_id: str):
    """Delete a trained model"""
    if model_id not in model_metadata:
        raise HTTPException(status_code=404, detail="Model not found")

    metadata = model_metadata.pop(model_id)

    if metadata["type"] == "pcs":
        pcs_models.pop(model_id, None)
    elif metadata["type"] == "zcr":
        zcr_models.pop(model_id, None)

    return ModelDeleteResponse(
        model_id=model_id,
        message=f"Model {model_id} deleted successfully"
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail, "message": str(exc)}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "message": str(exc)}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
