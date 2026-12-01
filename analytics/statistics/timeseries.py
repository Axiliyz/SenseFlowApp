"""
Time Series Analysis and Dynamic Stability Modeling
Implements: DSI (Dynamic Stability Index), Savitzky-Golay filter, EWMA smoothing
"""

import numpy as np
from typing import Optional, Tuple, Union
from scipy.signal import savgol_filter
from scipy.ndimage import uniform_filter1d


class TimeSeriesSmoother:
    """
    Time series smoothing methods for trajectory and dynamic parameter analysis
    """

    @staticmethod
    def savitzky_golay_filter(
        data: np.ndarray,
        window_length: int = 5,
        polyorder: int = 2,
        deriv: int = 0,
        mode: str = 'interp'
    ) -> np.ndarray:
        """
        Savitzky-Golay filter for smoothing time series data
        Preserves high-frequency components better than moving average

        Args:
            data: Input time series (1D or 2D with time on axis 0)
            window_length: Length of filter window (must be odd)
            polyorder: Polynomial order for fitting
            deriv: Order of derivative (0 = smoothing only)
            mode: Edge handling mode

        Returns:
            Smoothed data
        """
        if window_length % 2 == 0:
            window_length += 1  # Must be odd

        if data.ndim == 1:
            return savgol_filter(data, window_length, polyorder, deriv=deriv, mode=mode)
        else:
            return np.apply_along_axis(
                lambda x: savgol_filter(x, window_length, polyorder, deriv=deriv, mode=mode),
                axis=0,
                arr=data
            )

    @staticmethod
    def exponential_weighted_moving_average(
        data: np.ndarray,
        alpha: float = 0.3,
        adjust: bool = False
    ) -> np.ndarray:
        """
        Exponential Weighted Moving Average (EWMA)

        Formula: y[t] = α * x[t] + (1-α) * y[t-1]

        Args:
            data: Input time series
            alpha: Smoothing factor (0 < α < 1), higher = less smoothing
            adjust: Whether to adjust for initialization bias

        Returns:
            Smoothed data
        """
        if not 0 < alpha <= 1:
            raise ValueError("Alpha must be in (0, 1]")

        if data.ndim == 1:
            return TimeSeriesSmoother._ewma_1d(data, alpha, adjust)
        else:
            return np.apply_along_axis(
                lambda x: TimeSeriesSmoother._ewma_1d(x, alpha, adjust),
                axis=0,
                arr=data
            )

    @staticmethod
    def _ewma_1d(data: np.ndarray, alpha: float, adjust: bool) -> np.ndarray:
        """EWMA for 1D array"""
        n = len(data)
        result = np.zeros(n)
        result[0] = data[0]

        if adjust:
            # Adjusted EWMA (reduces initialization bias)
            for t in range(1, n):
                weight = 1.0 - (1.0 - alpha) ** (t + 1)
                result[t] = alpha * data[t] + (1.0 - alpha) * result[t - 1]
                result[t] /= weight
        else:
            # Standard EWMA
            for t in range(1, n):
                result[t] = alpha * data[t] + (1.0 - alpha) * result[t - 1]

        return result

    @staticmethod
    def moving_average(
        data: np.ndarray,
        window_size: int = 5,
        mode: str = 'same'
    ) -> np.ndarray:
        """
        Simple moving average

        Args:
            data: Input time series
            window_size: Size of averaging window
            mode: 'same' (output same size) or 'valid' (no edge effects)

        Returns:
            Smoothed data
        """
        if data.ndim == 1:
            if mode == 'same':
                return uniform_filter1d(data, size=window_size, mode='nearest')
            else:
                return np.convolve(data, np.ones(window_size) / window_size, mode=mode)
        else:
            return np.apply_along_axis(
                lambda x: uniform_filter1d(x, size=window_size, mode='nearest'),
                axis=0,
                arr=data
            )

    @staticmethod
    def double_exponential_smoothing(
        data: np.ndarray,
        alpha: float = 0.3,
        beta: float = 0.1
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Double Exponential Smoothing (Holt's method)
        Handles data with trend

        Args:
            data: Input time series (1D)
            alpha: Smoothing parameter for level
            beta: Smoothing parameter for trend

        Returns:
            (smoothed_level, trend)
        """
        n = len(data)
        level = np.zeros(n)
        trend = np.zeros(n)

        level[0] = data[0]
        trend[0] = data[1] - data[0] if n > 1 else 0

        for t in range(1, n):
            level[t] = alpha * data[t] + (1 - alpha) * (level[t-1] + trend[t-1])
            trend[t] = beta * (level[t] - level[t-1]) + (1 - beta) * trend[t-1]

        return level, trend


class DynamicStabilityIndex:
    """
    Dynamic Stability Index (DSI) for measuring parameter variability over time
    Quantifies how stable/consistent a parameter is
    """

    def __init__(
        self,
        window_size: int = 10,
        smoothing_method: str = 'ewma',
        smoothing_params: Optional[dict] = None
    ):
        """
        Args:
            window_size: Window for local variance calculation
            smoothing_method: 'ewma', 'savgol', or 'ma'
            smoothing_params: Parameters for smoothing method
        """
        self.window_size = window_size
        self.smoothing_method = smoothing_method
        self.smoothing_params = smoothing_params or {}
        self.smoother = TimeSeriesSmoother()

    def calculate_dsi(
        self,
        timeseries: np.ndarray,
        return_components: bool = False
    ) -> Union[float, Tuple[float, dict]]:
        """
        Calculate Dynamic Stability Index

        DSI combines:
        1. Local variance (rolling window)
        2. Trend stability
        3. Range of variation

        Lower DSI = more stable parameter

        Args:
            timeseries: Time series data (1D)
            return_components: Return breakdown of DSI components

        Returns:
            DSI value or (dsi, components)
        """
        if len(timeseries) < self.window_size:
            raise ValueError(f"Time series too short for window_size={self.window_size}")

        # Apply smoothing first
        if self.smoothing_method == 'ewma':
            smoothed = self.smoother.exponential_weighted_moving_average(
                timeseries,
                **self.smoothing_params
            )
        elif self.smoothing_method == 'savgol':
            smoothed = self.smoother.savitzky_golay_filter(
                timeseries,
                **self.smoothing_params
            )
        elif self.smoothing_method == 'ma':
            smoothed = self.smoother.moving_average(
                timeseries,
                **self.smoothing_params
            )
        else:
            smoothed = timeseries

        # Component 1: Local variance (rolling window)
        local_variances = self._rolling_variance(timeseries, self.window_size)
        mean_local_variance = np.mean(local_variances)

        # Component 2: Trend instability (second derivative)
        trend_instability = self._calculate_trend_instability(smoothed)

        # Component 3: Normalized range
        data_range = np.ptp(timeseries)  # peak-to-peak
        mean_value = np.mean(timeseries)
        normalized_range = data_range / (abs(mean_value) + 1e-10)

        # Component 4: Coefficient of Variation
        cv = np.std(timeseries) / (abs(mean_value) + 1e-10)

        # Aggregate DSI (weighted combination)
        dsi = (
            0.4 * mean_local_variance +
            0.3 * trend_instability +
            0.2 * normalized_range +
            0.1 * cv
        )

        if return_components:
            components = {
                'dsi': float(dsi),
                'local_variance': float(mean_local_variance),
                'trend_instability': float(trend_instability),
                'normalized_range': float(normalized_range),
                'coefficient_variation': float(cv),
                'raw_std': float(np.std(timeseries)),
                'raw_mean': float(mean_value),
                'smoothed_series': smoothed.tolist()
            }
            return dsi, components

        return dsi

    @staticmethod
    def _rolling_variance(data: np.ndarray, window_size: int) -> np.ndarray:
        """Calculate rolling window variance"""
        n = len(data)
        variances = np.zeros(n - window_size + 1)

        for i in range(len(variances)):
            window = data[i:i + window_size]
            variances[i] = np.var(window)

        return variances

    @staticmethod
    def _calculate_trend_instability(data: np.ndarray) -> float:
        """
        Calculate trend instability using second derivative

        Measures how much the trend changes direction
        """
        # First derivative (velocity)
        first_deriv = np.diff(data)

        # Second derivative (acceleration)
        second_deriv = np.diff(first_deriv)

        # Mean absolute second derivative indicates trend instability
        trend_instability = np.mean(np.abs(second_deriv))

        return trend_instability

    def calculate_stability_score(
        self,
        timeseries: np.ndarray,
        scale: float = 100.0
    ) -> float:
        """
        Convert DSI to stability score [0, 100]
        Higher score = more stable

        Args:
            timeseries: Time series data
            scale: Maximum score

        Returns:
            Stability score
        """
        dsi = self.calculate_dsi(timeseries)

        # Convert DSI to score using exponential decay
        # Typical DSI ranges from 0 to ~10 for normalized data
        stability_score = scale * np.exp(-0.5 * dsi)

        return float(np.clip(stability_score, 0, scale))


class TrajectoryAnalyzer:
    """
    Analysis of dynamic trajectories (e.g., mechanical motion paths)
    """

    @staticmethod
    def calculate_path_length(trajectory: np.ndarray) -> float:
        """
        Calculate total path length of trajectory

        Args:
            trajectory: (n_points, n_dimensions) array

        Returns:
            Total Euclidean path length
        """
        deltas = np.diff(trajectory, axis=0)
        segment_lengths = np.linalg.norm(deltas, axis=1)
        total_length = np.sum(segment_lengths)
        return float(total_length)

    @staticmethod
    def calculate_straightness(trajectory: np.ndarray) -> float:
        """
        Calculate trajectory straightness (0 to 1)
        1 = perfectly straight, 0 = very curved

        Formula: straightness = direct_distance / path_length

        Args:
            trajectory: (n_points, n_dimensions) array

        Returns:
            Straightness ratio
        """
        direct_distance = np.linalg.norm(trajectory[-1] - trajectory[0])
        path_length = TrajectoryAnalyzer.calculate_path_length(trajectory)

        if path_length < 1e-10:
            return 1.0

        straightness = direct_distance / path_length
        return float(np.clip(straightness, 0, 1))

    @staticmethod
    def calculate_curvature(trajectory: np.ndarray, smooth: bool = True) -> np.ndarray:
        """
        Calculate local curvature along trajectory

        Args:
            trajectory: (n_points, n_dimensions) array
            smooth: Apply smoothing before curvature calculation

        Returns:
            Curvature values at each point
        """
        if smooth:
            smoother = TimeSeriesSmoother()
            trajectory = smoother.savitzky_golay_filter(
                trajectory,
                window_length=5,
                polyorder=2
            )

        # First derivative (velocity)
        velocity = np.gradient(trajectory, axis=0)

        # Second derivative (acceleration)
        acceleration = np.gradient(velocity, axis=0)

        # Curvature = ||v × a|| / ||v||³
        # For 2D: simplified calculation
        if trajectory.shape[1] == 2:
            cross_product = velocity[:, 0] * acceleration[:, 1] - velocity[:, 1] * acceleration[:, 0]
            velocity_norm = np.linalg.norm(velocity, axis=1)
            curvature = np.abs(cross_product) / (velocity_norm ** 3 + 1e-10)
        else:
            # General case (3D+)
            cross = np.cross(velocity, acceleration)
            curvature = np.linalg.norm(cross, axis=1) / (np.linalg.norm(velocity, axis=1) ** 3 + 1e-10)

        return curvature

    @staticmethod
    def calculate_jerk(trajectory: np.ndarray) -> np.ndarray:
        """
        Calculate jerk (third derivative) - measure of smoothness

        Args:
            trajectory: (n_points, n_dimensions) array

        Returns:
            Jerk magnitude at each point
        """
        # First derivative
        velocity = np.gradient(trajectory, axis=0)

        # Second derivative
        acceleration = np.gradient(velocity, axis=0)

        # Third derivative (jerk)
        jerk = np.gradient(acceleration, axis=0)

        # Magnitude
        jerk_magnitude = np.linalg.norm(jerk, axis=1)

        return jerk_magnitude

    @staticmethod
    def trajectory_smoothness_score(
        trajectory: np.ndarray,
        scale: float = 100.0
    ) -> float:
        """
        Calculate overall trajectory smoothness score

        Lower jerk and curvature variance = higher smoothness

        Args:
            trajectory: (n_points, n_dimensions) array
            scale: Maximum score

        Returns:
            Smoothness score [0, scale]
        """
        jerk = TrajectoryAnalyzer.calculate_jerk(trajectory)
        mean_jerk = np.mean(jerk)

        curvature = TrajectoryAnalyzer.calculate_curvature(trajectory)
        curvature_var = np.var(curvature)

        # Combine metrics (exponential penalty for high jerk/variance)
        roughness = mean_jerk + curvature_var
        smoothness = scale * np.exp(-0.1 * roughness)

        return float(np.clip(smoothness, 0, scale))
