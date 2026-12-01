"""
Anomaly Detection System for PCS/ZCR Analysis
Detects sensor outliers, phase errors, signal inconsistencies
"""

import numpy as np
from typing import Dict, List, Optional, Tuple, Union
from scipy import stats
from sklearn.ensemble import IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.neighbors import LocalOutlierFactor
from ..statistics.advanced_stats import MahalanobisAnalyzer


class AnomalyDetector:
    """
    Multi-method anomaly detection system
    Combines statistical and ML-based approaches
    """

    def __init__(
        self,
        methods: Optional[List[str]] = None,
        contamination: float = 0.1
    ):
        """
        Args:
            methods: List of detection methods to use
                     Options: 'zscore', 'iqr', 'isolation_forest', 'lof', 'mahalanobis'
            contamination: Expected proportion of outliers
        """
        self.methods = methods or ['zscore', 'isolation_forest']
        self.contamination = contamination
        self.detectors = {}
        self.fitted = False

    def fit(self, X: np.ndarray) -> 'AnomalyDetector':
        """
        Fit anomaly detection models

        Args:
            X: Training data (n_samples, n_features)

        Returns:
            self
        """
        if X.ndim == 1:
            X = X.reshape(-1, 1)

        for method in self.methods:
            if method == 'isolation_forest':
                detector = IsolationForest(
                    contamination=self.contamination,
                    random_state=42,
                    n_estimators=100
                )
                detector.fit(X)
                self.detectors[method] = detector

            elif method == 'lof':
                # LOF is a transductive method, store training data
                detector = LocalOutlierFactor(
                    contamination=self.contamination,
                    novelty=True
                )
                detector.fit(X)
                self.detectors[method] = detector

            elif method == 'ocsvm':
                detector = OneClassSVM(
                    nu=self.contamination,
                    kernel='rbf',
                    gamma='auto'
                )
                detector.fit(X)
                self.detectors[method] = detector

            elif method == 'mahalanobis':
                detector = MahalanobisAnalyzer(robust=True)
                detector.fit(X)
                self.detectors[method] = detector

            elif method in ['zscore', 'iqr']:
                # Statistical methods don't need fitting, store statistics
                if method == 'zscore':
                    self.detectors[method] = {
                        'mean': np.mean(X, axis=0),
                        'std': np.std(X, axis=0)
                    }
                elif method == 'iqr':
                    q1 = np.percentile(X, 25, axis=0)
                    q3 = np.percentile(X, 75, axis=0)
                    iqr = q3 - q1
                    self.detectors[method] = {
                        'q1': q1,
                        'q3': q3,
                        'iqr': iqr
                    }

        self.fitted = True
        return self

    def predict(
        self,
        X: np.ndarray,
        ensemble_voting: bool = True
    ) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
        """
        Detect anomalies in new data

        Args:
            X: Data to check (n_samples, n_features)
            ensemble_voting: Use majority voting across methods

        Returns:
            (anomaly_labels, method_predictions)
            anomaly_labels: -1 for anomalies, 1 for normal
            method_predictions: Individual predictions per method
        """
        if not self.fitted:
            raise ValueError("Must call fit() first")

        if X.ndim == 1:
            X = X.reshape(-1, 1)

        predictions = {}

        for method, detector in self.detectors.items():
            if method == 'zscore':
                z_scores = np.abs((X - detector['mean']) / (detector['std'] + 1e-10))
                # Anomaly if any feature has |z| > 3
                predictions[method] = np.where(np.any(z_scores > 3, axis=1), -1, 1)

            elif method == 'iqr':
                lower_bound = detector['q1'] - 1.5 * detector['iqr']
                upper_bound = detector['q3'] + 1.5 * detector['iqr']
                # Anomaly if any feature outside bounds
                outliers = np.any((X < lower_bound) | (X > upper_bound), axis=1)
                predictions[method] = np.where(outliers, -1, 1)

            elif method == 'mahalanobis':
                distances = detector.mahalanobis_distance(X)
                threshold = stats.chi2.ppf(0.975, X.shape[1])
                predictions[method] = np.where(distances**2 > threshold, -1, 1)

            else:
                # ML-based methods
                predictions[method] = detector.predict(X)

        if ensemble_voting and len(predictions) > 1:
            # Majority voting
            votes = np.array(list(predictions.values()))
            ensemble_pred = np.where(np.mean(votes, axis=0) < 0, -1, 1)
        else:
            # Use first method
            ensemble_pred = list(predictions.values())[0]

        return ensemble_pred, predictions

    def anomaly_scores(self, X: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Get anomaly scores (higher = more anomalous)

        Args:
            X: Data to score

        Returns:
            Dictionary of scores per method
        """
        if not self.fitted:
            raise ValueError("Must call fit() first")

        if X.ndim == 1:
            X = X.reshape(-1, 1)

        scores = {}

        for method, detector in self.detectors.items():
            if method == 'zscore':
                z_scores = np.abs((X - detector['mean']) / (detector['std'] + 1e-10))
                scores[method] = np.max(z_scores, axis=1)  # Max z-score across features

            elif method == 'iqr':
                q1, q3, iqr = detector['q1'], detector['q3'], detector['iqr']
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr

                # Distance from IQR bounds
                lower_dist = np.maximum(0, lower_bound - X)
                upper_dist = np.maximum(0, X - upper_bound)
                scores[method] = np.max(lower_dist + upper_dist, axis=1)

            elif method == 'mahalanobis':
                scores[method] = detector.mahalanobis_distance(X)

            elif method == 'isolation_forest':
                # Invert scores (IF returns negative for anomalies)
                scores[method] = -detector.score_samples(X)

            elif method in ['lof', 'ocsvm']:
                # Decision function (negative for anomalies)
                scores[method] = -detector.decision_function(X)

        return scores


class SensorOutlierDetector:
    """
    Specialized detector for sensor measurement outliers
    Handles single-point spikes and drift
    """

    def __init__(
        self,
        spike_threshold: float = 3.0,
        drift_window: int = 10
    ):
        """
        Args:
            spike_threshold: Z-score threshold for spike detection
            drift_window: Window size for drift detection
        """
        self.spike_threshold = spike_threshold
        self.drift_window = drift_window

    def detect_spikes(
        self,
        timeseries: np.ndarray,
        return_mask: bool = True
    ) -> Union[np.ndarray, Tuple[np.ndarray, np.ndarray]]:
        """
        Detect single-point spikes in sensor data

        Args:
            timeseries: Time series sensor data (1D)
            return_mask: Return boolean mask instead of indices

        Returns:
            Spike locations (mask or indices)
        """
        # Use median and MAD for robustness
        median = np.median(timeseries)
        mad = np.median(np.abs(timeseries - median))
        modified_z_scores = 0.6745 * (timeseries - median) / (mad + 1e-10)

        spike_mask = np.abs(modified_z_scores) > self.spike_threshold

        if return_mask:
            return spike_mask
        else:
            return np.where(spike_mask)[0]

    def detect_drift(
        self,
        timeseries: np.ndarray,
        threshold: float = 2.0
    ) -> bool:
        """
        Detect gradual drift in sensor readings

        Args:
            timeseries: Time series data
            threshold: Drift significance threshold

        Returns:
            True if drift detected
        """
        n = len(timeseries)
        if n < 2 * self.drift_window:
            return False

        # Compare first and last windows
        first_window = timeseries[:self.drift_window]
        last_window = timeseries[-self.drift_window:]

        # Welch's t-test
        t_stat, p_value = stats.ttest_ind(first_window, last_window, equal_var=False)

        # Significant difference indicates drift
        return p_value < 0.01

    def clean_sensor_data(
        self,
        timeseries: np.ndarray,
        method: str = 'interpolate'
    ) -> np.ndarray:
        """
        Remove/replace detected outliers

        Args:
            timeseries: Raw sensor data
            method: 'interpolate', 'median', or 'remove'

        Returns:
            Cleaned time series
        """
        spike_mask = self.detect_spikes(timeseries)
        cleaned = timeseries.copy()

        if method == 'interpolate':
            # Linear interpolation over spikes
            spike_indices = np.where(spike_mask)[0]
            good_indices = np.where(~spike_mask)[0]

            if len(spike_indices) > 0 and len(good_indices) > 1:
                cleaned[spike_indices] = np.interp(
                    spike_indices,
                    good_indices,
                    timeseries[good_indices]
                )

        elif method == 'median':
            # Replace with rolling median
            window = 5
            for idx in np.where(spike_mask)[0]:
                start = max(0, idx - window // 2)
                end = min(len(timeseries), idx + window // 2 + 1)
                window_data = timeseries[start:end]
                cleaned[idx] = np.median(window_data[~spike_mask[start:end]])

        elif method == 'remove':
            # Return only non-spike data
            cleaned = timeseries[~spike_mask]

        return cleaned


class PhaseErrorDetector:
    """
    Detects phase inconsistencies in multi-channel signals
    """

    def __init__(self, expected_phase_diff: Optional[float] = None):
        """
        Args:
            expected_phase_diff: Expected phase difference (radians)
        """
        self.expected_phase_diff = expected_phase_diff

    def detect_phase_errors(
        self,
        signal1: np.ndarray,
        signal2: np.ndarray,
        threshold: float = np.pi / 4
    ) -> Tuple[bool, float]:
        """
        Detect phase errors between two signals

        Args:
            signal1: First signal
            signal2: Second signal
            threshold: Maximum acceptable phase difference

        Returns:
            (has_error, phase_difference)
        """
        # Cross-correlation to find phase shift
        correlation = np.correlate(signal1, signal2, mode='full')
        lag = np.argmax(correlation) - (len(signal1) - 1)

        # Convert lag to phase (assuming periodic signals)
        phase_diff = 2 * np.pi * lag / len(signal1)

        if self.expected_phase_diff is not None:
            error = abs(phase_diff - self.expected_phase_diff)
            has_error = error > threshold
        else:
            has_error = abs(phase_diff) > threshold

        return has_error, phase_diff

    def check_signal_coherence(
        self,
        signals: List[np.ndarray],
        coherence_threshold: float = 0.7
    ) -> Tuple[bool, float]:
        """
        Check coherence across multiple signals

        Args:
            signals: List of signal arrays
            coherence_threshold: Minimum coherence value

        Returns:
            (is_coherent, coherence_score)
        """
        if len(signals) < 2:
            return True, 1.0

        n = len(signals)
        correlations = []

        for i in range(n):
            for j in range(i + 1, n):
                # Normalize signals
                s1 = (signals[i] - np.mean(signals[i])) / (np.std(signals[i]) + 1e-10)
                s2 = (signals[j] - np.mean(signals[j])) / (np.std(signals[j]) + 1e-10)

                # Pearson correlation
                corr = np.corrcoef(s1, s2)[0, 1]
                correlations.append(abs(corr))

        # Mean coherence
        coherence_score = np.mean(correlations)
        is_coherent = coherence_score >= coherence_threshold

        return is_coherent, coherence_score


class SignalInconsistencyDetector:
    """
    Detects inconsistencies between related sensor signals
    """

    @staticmethod
    def detect_impossible_values(
        measurements: Dict[str, np.ndarray],
        physical_constraints: Dict[str, Tuple[float, float]]
    ) -> Dict[str, np.ndarray]:
        """
        Detect physically impossible values

        Args:
            measurements: {sensor_name: values}
            physical_constraints: {sensor_name: (min, max)}

        Returns:
            Dictionary of violation masks
        """
        violations = {}

        for sensor, values in measurements.items():
            if sensor in physical_constraints:
                min_val, max_val = physical_constraints[sensor]
                violations[sensor] = (values < min_val) | (values > max_val)

        return violations

    @staticmethod
    def detect_rate_violations(
        timeseries: np.ndarray,
        max_rate_of_change: float,
        dt: float = 1.0
    ) -> np.ndarray:
        """
        Detect unrealistic rate of change

        Args:
            timeseries: Time series data
            max_rate_of_change: Maximum allowable change per time unit
            dt: Time step

        Returns:
            Boolean mask of violations
        """
        rate = np.abs(np.diff(timeseries)) / dt

        # Pad to match input length
        rate = np.concatenate([[0], rate])

        violations = rate > max_rate_of_change

        return violations

    @staticmethod
    def detect_correlation_violations(
        signal1: np.ndarray,
        signal2: np.ndarray,
        expected_correlation: float,
        tolerance: float = 0.2
    ) -> bool:
        """
        Check if correlation matches expected relationship

        Args:
            signal1: First signal
            signal2: Second signal
            expected_correlation: Expected correlation coefficient
            tolerance: Acceptable deviation

        Returns:
            True if violation detected
        """
        actual_corr = np.corrcoef(signal1, signal2)[0, 1]
        deviation = abs(actual_corr - expected_correlation)

        return deviation > tolerance
