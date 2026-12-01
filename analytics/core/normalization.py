"""
Advanced Normalization Methods for PCS/ZCR Calculation
Implements multiple normalization techniques for heterogeneous parameter data
"""

import numpy as np
from typing import Union, Optional, Tuple
from scipy import stats
from sklearn.preprocessing import QuantileTransformer, RobustScaler


class Normalizer:
    """
    Comprehensive normalization toolkit for mechanical parameter data
    Supports: mm->normalized, %->normalized, vector->scalar transformations
    """

    @staticmethod
    def zscore_normalization(
        data: np.ndarray,
        axis: Optional[int] = None,
        ddof: int = 0
    ) -> Tuple[np.ndarray, dict]:
        """
        Z-score normalization (standardization)

        Formula: z = (x - μ) / σ

        Args:
            data: Input array
            axis: Axis along which to compute statistics
            ddof: Delta degrees of freedom for std calculation

        Returns:
            Normalized data and statistics dict
        """
        mean = np.mean(data, axis=axis, keepdims=True)
        std = np.std(data, axis=axis, keepdims=True, ddof=ddof)

        # Avoid division by zero
        std = np.where(std == 0, 1.0, std)

        normalized = (data - mean) / std

        stats_dict = {
            'method': 'zscore',
            'mean': float(mean) if mean.size == 1 else mean.tolist(),
            'std': float(std) if std.size == 1 else std.tolist()
        }

        return normalized, stats_dict

    @staticmethod
    def mad_standardization(
        data: np.ndarray,
        axis: Optional[int] = None,
        scale_factor: float = 1.4826
    ) -> Tuple[np.ndarray, dict]:
        """
        Robust MAD (Median Absolute Deviation) standardization
        More robust to outliers than Z-score

        Formula: z = (x - median) / (MAD * scale_factor)
        scale_factor = 1.4826 for normal distribution consistency

        Args:
            data: Input array
            axis: Axis for computation
            scale_factor: Scaling constant (1.4826 for Gaussian equivalence)

        Returns:
            Normalized data and statistics
        """
        median = np.median(data, axis=axis, keepdims=True)
        mad = np.median(np.abs(data - median), axis=axis, keepdims=True)

        # Avoid division by zero
        mad_scaled = np.where(mad == 0, 1.0, mad * scale_factor)

        normalized = (data - median) / mad_scaled

        stats_dict = {
            'method': 'mad',
            'median': float(median) if median.size == 1 else median.tolist(),
            'mad': float(mad) if mad.size == 1 else mad.tolist(),
            'scale_factor': scale_factor
        }

        return normalized, stats_dict

    @staticmethod
    def quantile_normalization(
        data: np.ndarray,
        n_quantiles: int = 1000,
        output_distribution: str = 'uniform',
        subsample: int = 100000
    ) -> Tuple[np.ndarray, object]:
        """
        Quantile normalization (percentile-based)
        Maps data to uniform or normal distribution

        Args:
            data: Input array (n_samples, n_features) or 1D
            n_quantiles: Number of quantiles for mapping
            output_distribution: 'uniform' or 'normal'
            subsample: Max samples for quantile estimation

        Returns:
            Normalized data and fitted transformer
        """
        is_1d = data.ndim == 1
        if is_1d:
            data = data.reshape(-1, 1)

        transformer = QuantileTransformer(
            n_quantiles=min(n_quantiles, len(data)),
            output_distribution=output_distribution,
            subsample=subsample,
            random_state=42
        )

        normalized = transformer.fit_transform(data)

        if is_1d:
            normalized = normalized.ravel()

        return normalized, transformer

    @staticmethod
    def length_scaling(
        data: np.ndarray,
        reference_length: float,
        units: str = 'mm'
    ) -> Tuple[np.ndarray, dict]:
        """
        Length-based normalization for mechanical measurements
        Converts mm to fractions of reference length

        Formula: normalized = value / reference_length

        Args:
            data: Measurements in mm
            reference_length: Reference dimension (e.g., total length)
            units: Input units (for documentation)

        Returns:
            Normalized dimensionless values
        """
        if reference_length <= 0:
            raise ValueError("Reference length must be positive")

        normalized = data / reference_length

        stats_dict = {
            'method': 'length_scaling',
            'reference_length': reference_length,
            'input_units': units,
            'output': 'dimensionless_fraction'
        }

        return normalized, stats_dict

    @staticmethod
    def euclidean_normalization(
        data: np.ndarray,
        axis: int = -1
    ) -> Tuple[np.ndarray, dict]:
        """
        Euclidean normalization in multivariate space
        Normalizes vectors to unit length (L2 norm)

        Formula: x_norm = x / ||x||₂

        Args:
            data: Array of vectors (last axis is feature dimension)
            axis: Axis containing vector components

        Returns:
            Unit-normalized vectors
        """
        norms = np.linalg.norm(data, ord=2, axis=axis, keepdims=True)

        # Avoid division by zero
        norms = np.where(norms == 0, 1.0, norms)

        normalized = data / norms

        stats_dict = {
            'method': 'euclidean_l2',
            'original_norms_mean': float(np.mean(norms)),
            'original_norms_std': float(np.std(norms))
        }

        return normalized, stats_dict

    @staticmethod
    def min_max_normalization(
        data: np.ndarray,
        feature_range: Tuple[float, float] = (0, 1),
        axis: Optional[int] = None
    ) -> Tuple[np.ndarray, dict]:
        """
        Min-Max normalization to specified range

        Formula: x_norm = (x - min) / (max - min) * (range_max - range_min) + range_min

        Args:
            data: Input array
            feature_range: Target (min, max) range
            axis: Axis for min/max calculation

        Returns:
            Normalized data in specified range
        """
        data_min = np.min(data, axis=axis, keepdims=True)
        data_max = np.max(data, axis=axis, keepdims=True)

        # Avoid division by zero
        data_range = data_max - data_min
        data_range = np.where(data_range == 0, 1.0, data_range)

        range_min, range_max = feature_range
        normalized = (data - data_min) / data_range * (range_max - range_min) + range_min

        stats_dict = {
            'method': 'minmax',
            'data_min': float(data_min) if data_min.size == 1 else data_min.tolist(),
            'data_max': float(data_max) if data_max.size == 1 else data_max.tolist(),
            'feature_range': feature_range
        }

        return normalized, stats_dict

    @staticmethod
    def robust_scaling(
        data: np.ndarray,
        with_centering: bool = True,
        with_scaling: bool = True,
        quantile_range: Tuple[float, float] = (25.0, 75.0)
    ) -> Tuple[np.ndarray, object]:
        """
        Robust scaling using IQR (Interquartile Range)
        Resistant to outliers

        Formula: x_scaled = (x - median) / IQR

        Args:
            data: Input array
            with_centering: Whether to center data (subtract median)
            with_scaling: Whether to scale by IQR
            quantile_range: Percentiles for IQR calculation

        Returns:
            Scaled data and fitted scaler
        """
        is_1d = data.ndim == 1
        if is_1d:
            data = data.reshape(-1, 1)

        scaler = RobustScaler(
            with_centering=with_centering,
            with_scaling=with_scaling,
            quantile_range=quantile_range
        )

        normalized = scaler.fit_transform(data)

        if is_1d:
            normalized = normalized.ravel()

        return normalized, scaler


class MultiParameterNormalizer:
    """
    Handles normalization of multiple heterogeneous parameters simultaneously
    Supports different normalization strategies per parameter type
    """

    def __init__(self):
        self.normalizers = {}
        self.statistics = {}

    def fit_transform(
        self,
        data_dict: dict,
        strategies: dict
    ) -> dict:
        """
        Normalize multiple parameters with different strategies

        Args:
            data_dict: {param_name: np.ndarray}
            strategies: {param_name: (method, kwargs)}

        Returns:
            Dictionary of normalized parameters
        """
        normalized_dict = {}

        for param_name, param_data in data_dict.items():
            if param_name not in strategies:
                raise ValueError(f"No normalization strategy for {param_name}")

            method, kwargs = strategies[param_name]
            normalizer = Normalizer()

            method_func = getattr(normalizer, method)
            normalized, stats = method_func(param_data, **kwargs)

            normalized_dict[param_name] = normalized
            self.statistics[param_name] = stats

        return normalized_dict

    def get_statistics(self) -> dict:
        """Return normalization statistics for all parameters"""
        return self.statistics
