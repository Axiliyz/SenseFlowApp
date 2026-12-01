"""
Scoring Transform Functions for PCS Calculation
Implements: Exponential penalty, Logistic/Sigmoid, Piecewise quadratic curves
"""

import numpy as np
from typing import Optional, Union, Tuple, Callable
from scipy.special import expit  # Logistic sigmoid function


class ScoringTransforms:
    """
    Collection of scoring transformation functions
    Maps normalized parameter deviations to PCS scores [0, 100]
    """

    @staticmethod
    def exponential_penalty(
        deviation: np.ndarray,
        lambda_param: float = 1.0,
        scale: float = 100.0
    ) -> np.ndarray:
        """
        Exponential penalty function for distance from target

        Formula: score = scale * exp(-λ * |deviation|)

        Args:
            deviation: Distance from target (normalized)
            lambda_param: Decay rate (higher = steeper penalty)
            scale: Maximum score (typically 100)

        Returns:
            Penalty scores
        """
        abs_deviation = np.abs(deviation)
        scores = scale * np.exp(-lambda_param * abs_deviation)
        return scores

    @staticmethod
    def double_exponential_penalty(
        deviation: np.ndarray,
        lambda_inside: float = 0.5,
        lambda_outside: float = 2.0,
        threshold: float = 1.0,
        scale: float = 100.0
    ) -> np.ndarray:
        """
        Double exponential with different penalties inside/outside threshold

        Args:
            deviation: Distance from target
            lambda_inside: Decay rate inside threshold (gentler)
            lambda_outside: Decay rate outside threshold (steeper)
            threshold: Switch point
            scale: Maximum score

        Returns:
            Asymmetric penalty scores
        """
        abs_dev = np.abs(deviation)

        # Different lambdas for inside/outside
        lambda_arr = np.where(abs_dev <= threshold, lambda_inside, lambda_outside)

        scores = scale * np.exp(-lambda_arr * abs_dev)
        return scores

    @staticmethod
    def logistic_transform(
        deviation: np.ndarray,
        midpoint: float = 0.0,
        steepness: float = 1.0,
        scale: float = 100.0,
        invert: bool = True
    ) -> np.ndarray:
        """
        Logistic (sigmoid) scoring function

        Formula: score = scale / (1 + exp(steepness * (deviation - midpoint)))

        Args:
            deviation: Input values
            midpoint: Center point (inflection)
            steepness: Curve steepness (k parameter)
            scale: Maximum score
            invert: If True, higher deviation = lower score

        Returns:
            Logistic scores
        """
        z = steepness * (deviation - midpoint)

        if invert:
            # Higher deviation → lower score
            scores = scale / (1.0 + np.exp(z))
        else:
            # Higher deviation → higher score
            scores = scale / (1.0 + np.exp(-z))

        return scores

    @staticmethod
    def sigmoid_transform(
        x: np.ndarray,
        x_min: float = 0.0,
        x_max: float = 1.0,
        scale: float = 100.0
    ) -> np.ndarray:
        """
        Standard sigmoid mapping [x_min, x_max] → [0, scale]

        Uses scipy.special.expit for numerical stability

        Args:
            x: Input values
            x_min: Minimum input value (maps to ~0)
            x_max: Maximum input value (maps to ~scale)
            scale: Output scale

        Returns:
            Sigmoid scores
        """
        # Normalize to [-6, 6] range (sigmoid is ~flat outside this)
        x_normalized = 12 * (x - x_min) / (x_max - x_min) - 6
        scores = scale * expit(x_normalized)
        return scores

    @staticmethod
    def piecewise_quadratic(
        deviation: np.ndarray,
        breakpoint: float = 1.0,
        scale: float = 100.0
    ) -> np.ndarray:
        """
        Piecewise quadratic scoring function

        Inside breakpoint: gentle quadratic penalty
        Outside breakpoint: steeper quadratic penalty

        Formula:
            |dev| <= bp: score = scale * (1 - (dev/bp)²)
            |dev| > bp:  score = scale * (bp/dev)²

        Args:
            deviation: Distance from target
            breakpoint: Switch point between regions
            scale: Maximum score

        Returns:
            Piecewise quadratic scores
        """
        abs_dev = np.abs(deviation)

        # Inside breakpoint: 1 - (x/bp)^2
        inside_mask = abs_dev <= breakpoint
        inside_scores = scale * (1.0 - (abs_dev / breakpoint) ** 2)

        # Outside breakpoint: (bp/x)^2
        outside_scores = scale * (breakpoint / np.maximum(abs_dev, 1e-10)) ** 2

        scores = np.where(inside_mask, inside_scores, outside_scores)
        return np.clip(scores, 0, scale)

    @staticmethod
    def gaussian_scoring(
        deviation: np.ndarray,
        sigma: float = 1.0,
        scale: float = 100.0
    ) -> np.ndarray:
        """
        Gaussian (normal distribution) scoring

        Formula: score = scale * exp(-(deviation² / (2σ²)))

        Args:
            deviation: Distance from target (mean = 0)
            sigma: Standard deviation (width of peak)
            scale: Maximum score

        Returns:
            Gaussian scores
        """
        scores = scale * np.exp(-(deviation ** 2) / (2 * sigma ** 2))
        return scores

    @staticmethod
    def inverse_distance_scoring(
        deviation: np.ndarray,
        power: float = 1.0,
        epsilon: float = 0.1,
        scale: float = 100.0
    ) -> np.ndarray:
        """
        Inverse distance weighting

        Formula: score = scale / (|deviation| + ε)^p

        Args:
            deviation: Distance from target
            power: Distance power (1=linear, 2=quadratic)
            epsilon: Regularization to avoid division by zero
            scale: Maximum score

        Returns:
            Inverse distance scores
        """
        abs_dev = np.abs(deviation)
        scores = scale / ((abs_dev + epsilon) ** power)
        return np.clip(scores, 0, scale)

    @staticmethod
    def step_function_scoring(
        deviation: np.ndarray,
        thresholds: list,
        scores: list
    ) -> np.ndarray:
        """
        Step function with multiple thresholds

        Args:
            deviation: Absolute deviation values
            thresholds: List of threshold values (ascending)
            scores: List of scores for each region (len = len(thresholds) + 1)

        Returns:
            Step scores

        Example:
            thresholds = [0.5, 1.0, 2.0]
            scores = [100, 75, 50, 25, 0]
        """
        abs_dev = np.abs(deviation)
        result = np.full_like(abs_dev, scores[-1], dtype=float)

        for i, threshold in enumerate(reversed(thresholds)):
            mask = abs_dev <= threshold
            result = np.where(mask, scores[-(i+2)], result)

        return result


class AdaptiveScoringCurve:
    """
    Adaptive scoring curve that selects optimal transform based on data distribution
    """

    def __init__(
        self,
        curve_type: str = 'exponential',
        auto_tune: bool = True
    ):
        """
        Args:
            curve_type: 'exponential', 'logistic', 'quadratic', 'gaussian'
            auto_tune: Automatically tune parameters from training data
        """
        self.curve_type = curve_type
        self.auto_tune = auto_tune
        self.params = {}
        self.fitted = False

    def fit(self, deviations: np.ndarray) -> 'AdaptiveScoringCurve':
        """
        Fit curve parameters to deviation distribution

        Args:
            deviations: Training deviations from target

        Returns:
            self
        """
        if not self.auto_tune:
            self._set_default_params()
            self.fitted = True
            return self

        abs_dev = np.abs(deviations)

        if self.curve_type == 'exponential':
            # Tune lambda to median deviation
            median_dev = np.median(abs_dev)
            self.params['lambda_param'] = 1.0 / max(median_dev, 0.1)

        elif self.curve_type == 'logistic':
            # Tune steepness to IQR
            q75 = np.percentile(abs_dev, 75)
            self.params['steepness'] = 2.0 / max(q75, 0.1)
            self.params['midpoint'] = np.median(abs_dev)

        elif self.curve_type == 'quadratic':
            # Tune breakpoint to 75th percentile
            self.params['breakpoint'] = np.percentile(abs_dev, 75)

        elif self.curve_type == 'gaussian':
            # Tune sigma to std deviation
            self.params['sigma'] = np.std(deviations)

        self.fitted = True
        return self

    def _set_default_params(self):
        """Set default parameters for each curve type"""
        defaults = {
            'exponential': {'lambda_param': 1.0},
            'logistic': {'steepness': 1.0, 'midpoint': 0.0},
            'quadratic': {'breakpoint': 1.0},
            'gaussian': {'sigma': 1.0}
        }
        self.params = defaults.get(self.curve_type, {})

    def transform(self, deviation: np.ndarray) -> np.ndarray:
        """
        Apply fitted scoring transform

        Args:
            deviation: Deviations to score

        Returns:
            Scores [0, 100]
        """
        if not self.fitted:
            raise ValueError("Must call fit() first")

        scorer = ScoringTransforms()

        if self.curve_type == 'exponential':
            return scorer.exponential_penalty(deviation, **self.params)
        elif self.curve_type == 'logistic':
            return scorer.logistic_transform(deviation, **self.params)
        elif self.curve_type == 'quadratic':
            return scorer.piecewise_quadratic(deviation, **self.params)
        elif self.curve_type == 'gaussian':
            return scorer.gaussian_scoring(deviation, **self.params)
        else:
            raise ValueError(f"Unknown curve type: {self.curve_type}")

    def get_params(self) -> dict:
        """Return fitted parameters"""
        return self.params.copy()
