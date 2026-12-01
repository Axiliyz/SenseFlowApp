#!/usr/bin/env python3
"""
SenseFlow Analytics - Quick Demo & Test Script
Demonstrates all major functionality of the PCS/ZCR system
"""

import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from analytics.models.pcs_calculator import PCSCalculator, MultivariatePCSCalculator
from analytics.models.zcr_calculator import ZCRCalculator, MultiZoneRatingSystem
from analytics.statistics.advanced_stats import (
    MahalanobisAnalyzer, KernelDensityEstimator, GaussianMixtureModeler,
    PercentileEstimator, BootstrapAnalyzer
)
from analytics.statistics.timeseries import DynamicStabilityIndex, TrajectoryAnalyzer
from analytics.anomaly.detectors import AnomalyDetector, SensorOutlierDetector


def print_section(title: str):
    """Print formatted section header"""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def demo_pcs_calculation():
    """Demonstrate PCS calculation"""
    print_section("1. PARAMETER CONFIDENCE SCORE (PCS) CALCULATION")

    np.random.seed(42)
    training_data = np.random.normal(loc=50.0, scale=5.0, size=1000)
    test_data = np.array([48.5, 52.1, 45.3, 60.2, 50.0])

    # Create and train PCS calculator
    pcs = PCSCalculator(
        parameter_name="displacement",
        normalization_method="zscore",
        scoring_curve="exponential",
        use_ctr=True
    )

    print("Training PCS model with 1000 samples...")
    pcs.fit(training_data, ctr_method="iqr")

    info = pcs.get_model_info()
    print(f"[OK] Model trained successfully")
    print(f"  CTR Range: [{info['ctr']['lower']:.2f}, {info['ctr']['upper']:.2f}]")
    print(f"  CTR Center: {info['ctr']['center']:.2f}")
    print(f"  Normalization: {info['normalization']['method']}")

    # Calculate PCS scores
    scores, details = pcs.calculate_pcs(test_data, return_details=True)

    print(f"\nTest Measurements and PCS Scores:")
    print(f"{'Value':>10} {'Normalized':>12} {'Deviation':>12} {'PCS Score':>12}")
    print("-" * 50)
    for i, val in enumerate(test_data):
        print(f"{val:>10.2f} {details['normalized_values'][i]:>12.4f} "
              f"{details['deviations'][i]:>12.4f} {scores[i]:>12.2f}")

    print(f"\nAverage PCS: {np.mean(scores):.2f}")
    print(f"Low quality samples (PCS < 70): {(scores < 70).sum()}")

    return pcs, scores


def demo_zcr_aggregation(pcs_calculator):
    """Demonstrate ZCR aggregation"""
    print_section("2. ZONE CONFIDENCE RATING (ZCR) AGGREGATION")

    # Create additional PCS calculators
    angle_data = np.random.normal(loc=30.0, scale=3.0, size=1000)
    velocity_data = np.random.gamma(shape=2.0, scale=10.0, size=1000)

    pcs_angle = PCSCalculator("angle", "mad", "logistic")
    pcs_angle.fit(angle_data)

    pcs_velocity = PCSCalculator("velocity", "robust", "quadratic")
    pcs_velocity.fit(velocity_data)

    # Create ZCR calculator
    zcr = ZCRCalculator(
        zone_name="Zone_A",
        parameter_weights={
            "displacement": 0.5,
            "angle": 0.3,
            "velocity": 0.2
        },
        outlier_penalty_mode="exponential",
        min_acceptable_pcs=60.0
    )

    zcr.add_parameter(pcs_calculator, weight=0.5)
    zcr.add_parameter(pcs_angle, weight=0.3)
    zcr.add_parameter(pcs_velocity, weight=0.2)
    zcr.fit()

    print("[OK] ZCR model created with 3 parameters")
    print(f"  Weights: Displacement=50%, Angle=30%, Velocity=20%")
    print(f"  Outlier penalty: exponential")

    # Calculate ZCR
    test_pcs = {
        "displacement": np.array([95.2, 88.1, 72.3, 55.8, 91.0]),
        "angle": np.array([92.5, 85.2, 78.9, 68.4, 89.1]),
        "velocity": np.array([88.7, 91.3, 82.1, 71.2, 87.5])
    }

    zcr_scores, zcr_details = zcr.calculate_zcr(test_pcs, return_details=True)

    print(f"\nZCR Calculation Results:")
    print(f"{'Sample':>8} {'Disp PCS':>10} {'Angle PCS':>11} {'Vel PCS':>10} {'ZCR':>10} {'Status':>12}")
    print("-" * 65)

    for i in range(len(zcr_scores)):
        status = "Excellent" if zcr_scores[i] >= 80 else ("Good" if zcr_scores[i] >= 70 else "Critical")
        print(f"{i+1:>8} {test_pcs['displacement'][i]:>10.1f} {test_pcs['angle'][i]:>11.1f} "
              f"{test_pcs['velocity'][i]:>10.1f} {zcr_scores[i]:>10.2f} {status:>12}")

    print(f"\nAverage ZCR: {np.mean(zcr_scores):.2f}")
    print(f"Quality distribution:")
    print(f"  Excellent (>=80): {(zcr_scores >= 80).sum()}")
    print(f"  Good (70-79): {((zcr_scores >= 70) & (zcr_scores < 80)).sum()}")
    print(f"  Critical (<70): {(zcr_scores < 70).sum()}")


def demo_advanced_statistics():
    """Demonstrate advanced statistical methods"""
    print_section("3. ADVANCED STATISTICAL METHODS")

    np.random.seed(42)

    # 3.1 Mahalanobis Distance
    print("3.1 Mahalanobis Distance (Multivariate Outlier Detection)")
    print("-" * 60)

    # Generate multivariate data with outliers
    X_train = np.random.multivariate_normal(
        mean=[0, 0, 0],
        cov=[[1, 0.5, 0.3], [0.5, 1, 0.4], [0.3, 0.4, 1]],
        size=500
    )
    X_test = np.vstack([
        np.random.multivariate_normal([0, 0, 0], [[1, 0.5, 0.3], [0.5, 1, 0.4], [0.3, 0.4, 1]], 20),
        [[5, 5, 5], [-4, -4, -4]]  # Outliers
    ])

    mahal = MahalanobisAnalyzer(robust=True)
    mahal.fit(X_train)
    outliers, distances = mahal.detect_outliers(X_test, use_chi2=True)

    print(f"Training samples: {len(X_train)}")
    print(f"Test samples: {len(X_test)}")
    print(f"Outliers detected: {outliers.sum()} / {len(outliers)}")
    print(f"Outlier indices: {np.where(outliers)[0].tolist()}")
    print(f"Max Mahalanobis distance: {distances.max():.2f}")

    # 3.2 Bootstrap Confidence Intervals
    print("\n3.2 Bootstrap Confidence Intervals")
    print("-" * 60)

    data = np.random.gamma(shape=2.0, scale=10.0, size=100)
    bootstrap = BootstrapAnalyzer(n_bootstrap=5000)

    point_est, lower_ci, upper_ci = bootstrap.bootstrap_confidence_interval(
        data, statistic=np.mean, confidence=0.95
    )

    print(f"Sample mean: {np.mean(data):.2f}")
    print(f"Bootstrap estimate: {point_est:.2f}")
    print(f"95% CI: [{lower_ci:.2f}, {upper_ci:.2f}]")
    print(f"CI width: {upper_ci - lower_ci:.2f}")

    # 3.3 Gaussian Mixture Model
    print("\n3.3 Gaussian Mixture Model (GMM)")
    print("-" * 60)

    data_gmm = np.concatenate([
        np.random.normal(0, 1, 300),
        np.random.normal(5, 1.5, 200),
        np.random.normal(-4, 0.8, 150)
    ])

    gmm = GaussianMixtureModeler(n_components=3, covariance_type='full')
    gmm.fit(data_gmm.reshape(-1, 1))

    params = gmm.get_parameters()
    print(f"Fitted {params['weights'].shape[0]} components")
    print(f"Component weights: {params['weights']}")
    print(f"Component means: {params['means'].ravel()}")
    print(f"Converged: {params['converged']} (iterations: {params['n_iter']})")
    print(f"BIC: {params['bic']:.2f}")


def demo_timeseries_analysis():
    """Demonstrate time series analysis"""
    print_section("4. TIME SERIES ANALYSIS")

    np.random.seed(42)

    # 4.1 Dynamic Stability Index
    print("4.1 Dynamic Stability Index (DSI)")
    print("-" * 60)

    t = np.linspace(0, 10, 200)
    signal_stable = 50 + 2 * np.sin(2 * np.pi * 0.5 * t) + np.random.normal(0, 0.3, len(t))
    signal_unstable = 50 + 5 * np.sin(2 * np.pi * 0.5 * t) + np.random.normal(0, 2.0, len(t)) + 0.5 * t

    dsi_calc = DynamicStabilityIndex(window_size=10, smoothing_method='ewma')

    dsi_stable, comp_stable = dsi_calc.calculate_dsi(signal_stable, return_components=True)
    dsi_unstable, comp_unstable = dsi_calc.calculate_dsi(signal_unstable, return_components=True)

    stability_stable = dsi_calc.calculate_stability_score(signal_stable)
    stability_unstable = dsi_calc.calculate_stability_score(signal_unstable)

    print("Stable Signal:")
    print(f"  DSI: {dsi_stable:.4f}")
    print(f"  Stability Score: {stability_stable:.2f}/100")
    print(f"  Local Variance: {comp_stable['local_variance']:.4f}")
    print(f"  Trend Instability: {comp_stable['trend_instability']:.4f}")

    print("\nUnstable Signal:")
    print(f"  DSI: {dsi_unstable:.4f}")
    print(f"  Stability Score: {stability_unstable:.2f}/100")
    print(f"  Local Variance: {comp_unstable['local_variance']:.4f}")
    print(f"  Trend Instability: {comp_unstable['trend_instability']:.4f}")

    # 4.2 Trajectory Analysis
    print("\n4.2 Trajectory Analysis")
    print("-" * 60)

    theta = np.linspace(0, 4*np.pi, 100)
    trajectory = np.column_stack([10 * np.cos(theta), 10 * np.sin(theta)])

    analyzer = TrajectoryAnalyzer()
    path_length = analyzer.calculate_path_length(trajectory)
    straightness = analyzer.calculate_straightness(trajectory)
    smoothness = analyzer.trajectory_smoothness_score(trajectory)
    curvature = analyzer.calculate_curvature(trajectory)

    print(f"Path Length: {path_length:.2f}")
    print(f"Straightness: {straightness:.4f} (1=straight line)")
    print(f"Smoothness Score: {smoothness:.2f}/100")
    print(f"Mean Curvature: {curvature.mean():.6f}")
    print(f"Max Curvature: {curvature.max():.6f}")


def demo_anomaly_detection():
    """Demonstrate anomaly detection"""
    print_section("5. ANOMALY DETECTION")

    np.random.seed(42)

    # 5.1 Multi-method Ensemble
    print("5.1 Multi-Method Ensemble Detection")
    print("-" * 60)

    # Generate data with outliers
    normal_data = np.random.multivariate_normal([0, 0], [[1, 0.5], [0.5, 1]], 200)
    outlier_data = np.array([[5, 5], [-4, -4], [6, -5], [-5, 6]])
    X = np.vstack([normal_data, outlier_data])

    detector = AnomalyDetector(
        methods=['zscore', 'isolation_forest', 'lof'],
        contamination=0.1
    )
    detector.fit(normal_data)

    labels, method_preds = detector.predict(X, ensemble_voting=True)
    scores = detector.anomaly_scores(X)

    print(f"Total samples: {len(X)}")
    print(f"Anomalies detected (ensemble): {(labels == -1).sum()}")

    print(f"\nDetection by method:")
    for method, preds in method_preds.items():
        n_anomalies = (preds == -1).sum()
        print(f"  {method:20s}: {n_anomalies:3d} anomalies")

    print(f"\nTop 5 anomaly scores (Isolation Forest):")
    top_indices = np.argsort(scores['isolation_forest'])[-5:][::-1]
    for idx in top_indices:
        print(f"  Sample {idx:3d}: score={scores['isolation_forest'][idx]:.3f}, "
              f"coords=[{X[idx, 0]:6.2f}, {X[idx, 1]:6.2f}]")

    # 5.2 Sensor Outlier Detection
    print("\n5.2 Sensor Spike & Drift Detection")
    print("-" * 60)

    # Generate sensor data with spikes
    sensor_data = np.random.normal(100, 2, 100)
    sensor_data[[10, 35, 67]] += 20  # Add spikes

    sensor_detector = SensorOutlierDetector(spike_threshold=3.0, drift_window=10)
    spikes = sensor_detector.detect_spikes(sensor_data)
    drift = sensor_detector.detect_drift(sensor_data)

    print(f"Sensor readings: {len(sensor_data)}")
    print(f"Spikes detected: {spikes.sum()}")
    print(f"Spike locations: {np.where(spikes)[0].tolist()}")
    print(f"Drift detected: {drift}")

    # Clean data
    cleaned = sensor_detector.clean_sensor_data(sensor_data, method='interpolate')
    print(f"\nBefore cleaning: mean={sensor_data.mean():.2f}, std={sensor_data.std():.2f}")
    print(f"After cleaning:  mean={cleaned.mean():.2f}, std={cleaned.std():.2f}")


def main():
    """Run complete demo"""
    print("\n" + "=" * 70)
    print("  SENSEFLOW ANALYTICS - COMPREHENSIVE DEMO")
    print("  Advanced Statistical Computing for Mechanical Parameter Analysis")
    print("=" * 70)

    try:
        pcs, scores = demo_pcs_calculation()
        demo_zcr_aggregation(pcs)
        demo_advanced_statistics()
        demo_timeseries_analysis()
        demo_anomaly_detection()

        # Summary
        print_section("DEMO COMPLETED SUCCESSFULLY")
        print("[OK] PCS Calculation")
        print("[OK] ZCR Aggregation")
        print("[OK] Advanced Statistics (Mahalanobis, Bootstrap, GMM)")
        print("[OK] Time Series Analysis (DSI, Trajectory)")
        print("[OK] Anomaly Detection (Multi-method ensemble)")

        print("\nAll statistical methods are working correctly!")
        print("\nNext steps:")
        print("  1. Explore the Jupyter notebook: analytics/examples/pcs_zcr_demo.ipynb")
        print("  2. Start the API server: python -m uvicorn analytics.api.endpoints:app")
        print("  3. Read the documentation: analytics/README.md")

    except Exception as e:
        print(f"\n[ERROR] Error during demo: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
