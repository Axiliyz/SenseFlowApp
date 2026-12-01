"""
Advanced Statistical Methods for PCS/ZCR System
Implements: Mahalanobis distance, KDE, GMM, Bootstrap, Percentile estimation
"""

import numpy as np
from typing import Optional, Tuple, Union
from scipy import stats
from scipy.spatial.distance import mahalanobis
from sklearn.mixture import GaussianMixture
from sklearn.neighbors import KernelDensity
from sklearn.covariance import EmpiricalCovariance, MinCovDet


class MahalanobisAnalyzer:
    """
    Mahalanobis distance calculation for multivariate outlier detection
    Accounts for correlations between variables
    """

    def __init__(self, robust: bool = True):
        """
        Args:
            robust: Use robust covariance estimation (MCD) instead of empirical
        """
        self.robust = robust
        self.covariance_estimator = None
        self.mean_ = None
        self.covariance_ = None
        self.inv_covariance_ = None

    def fit(self, X: np.ndarray) -> 'MahalanobisAnalyzer':
        """
        Fit covariance matrix and mean

        Args:
            X: Training data (n_samples, n_features)

        Returns:
            self
        """
        if self.robust:
            self.covariance_estimator = MinCovDet(random_state=42)
        else:
            self.covariance_estimator = EmpiricalCovariance()

        self.covariance_estimator.fit(X)
        self.mean_ = self.covariance_estimator.location_
        self.covariance_ = self.covariance_estimator.covariance_
        self.inv_covariance_ = np.linalg.pinv(self.covariance_)

        return self

    def mahalanobis_distance(self, X: np.ndarray) -> np.ndarray:
        """
        Calculate Mahalanobis distance for each sample

        Formula: D² = (x - μ)ᵀ Σ⁻¹ (x - μ)

        Args:
            X: Data points (n_samples, n_features)

        Returns:
            Array of Mahalanobis distances
        """
        if self.mean_ is None:
            raise ValueError("Must call fit() before calculating distances")

        delta = X - self.mean_
        distances = np.sqrt(np.sum(delta @ self.inv_covariance_ * delta, axis=1))

        return distances

    def detect_outliers(
        self,
        X: np.ndarray,
        threshold: float = 3.0,
        use_chi2: bool = True
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect outliers based on Mahalanobis distance

        Args:
            X: Data to check
            threshold: Distance threshold (in standard deviations or chi-square quantile)
            use_chi2: Use chi-square distribution for threshold (recommended)

        Returns:
            (outlier_mask, distances)
        """
        distances = self.mahalanobis_distance(X)

        if use_chi2:
            # Chi-square distribution with n_features degrees of freedom
            n_features = X.shape[1]
            chi2_threshold = stats.chi2.ppf(0.975, n_features)  # 97.5% confidence
            outliers = distances**2 > chi2_threshold
        else:
            outliers = distances > threshold

        return outliers, distances


class KernelDensityEstimator:
    """
    Kernel Density Estimation for probability density modeling
    Non-parametric density estimation
    """

    def __init__(
        self,
        bandwidth: Union[float, str] = 'scott',
        kernel: str = 'gaussian'
    ):
        """
        Args:
            bandwidth: KDE bandwidth ('scott', 'silverman', or float)
            kernel: Kernel type ('gaussian', 'tophat', 'epanechnikov', etc.)
        """
        self.bandwidth = bandwidth
        self.kernel = kernel
        self.kde = None
        self.X_train = None

    def fit(self, X: np.ndarray) -> 'KernelDensityEstimator':
        """
        Fit KDE model

        Args:
            X: Training data (n_samples, n_features)

        Returns:
            self
        """
        self.X_train = X

        if isinstance(self.bandwidth, str):
            if self.bandwidth == 'scott':
                bw = self._scott_bandwidth(X)
            elif self.bandwidth == 'silverman':
                bw = self._silverman_bandwidth(X)
            else:
                raise ValueError(f"Unknown bandwidth method: {self.bandwidth}")
        else:
            bw = self.bandwidth

        self.kde = KernelDensity(bandwidth=bw, kernel=self.kernel)
        self.kde.fit(X)

        return self

    def score_samples(self, X: np.ndarray) -> np.ndarray:
        """
        Calculate log-likelihood for samples

        Args:
            X: Samples to score

        Returns:
            Log-density values
        """
        if self.kde is None:
            raise ValueError("Must call fit() first")

        return self.kde.score_samples(X)

    def density(self, X: np.ndarray) -> np.ndarray:
        """
        Calculate probability density

        Args:
            X: Points to evaluate

        Returns:
            Density values
        """
        log_density = self.score_samples(X)
        return np.exp(log_density)

    @staticmethod
    def _scott_bandwidth(X: np.ndarray) -> float:
        """Scott's rule for bandwidth selection"""
        n, d = X.shape
        return n ** (-1.0 / (d + 4))

    @staticmethod
    def _silverman_bandwidth(X: np.ndarray) -> float:
        """Silverman's rule for bandwidth selection"""
        n, d = X.shape
        return (n * (d + 2) / 4.0) ** (-1.0 / (d + 4))


class GaussianMixtureModeler:
    """
    Gaussian Mixture Models for multi-modal distributions
    Fits data as mixture of Gaussian components
    """

    def __init__(
        self,
        n_components: int = 3,
        covariance_type: str = 'full',
        max_iter: int = 200,
        n_init: int = 10
    ):
        """
        Args:
            n_components: Number of mixture components
            covariance_type: 'full', 'tied', 'diag', 'spherical'
            max_iter: Maximum EM iterations
            n_init: Number of random initializations
        """
        self.n_components = n_components
        self.gmm = GaussianMixture(
            n_components=n_components,
            covariance_type=covariance_type,
            max_iter=max_iter,
            n_init=n_init,
            random_state=42
        )
        self.fitted = False

    def fit(self, X: np.ndarray) -> 'GaussianMixtureModeler':
        """
        Fit GMM model

        Args:
            X: Training data (n_samples, n_features)

        Returns:
            self
        """
        self.gmm.fit(X)
        self.fitted = True
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Predict component probabilities

        Args:
            X: Data points

        Returns:
            Component probabilities (n_samples, n_components)
        """
        if not self.fitted:
            raise ValueError("Must call fit() first")

        return self.gmm.predict_proba(X)

    def score_samples(self, X: np.ndarray) -> np.ndarray:
        """
        Calculate log-likelihood for samples

        Args:
            X: Samples to score

        Returns:
            Log-likelihood values
        """
        if not self.fitted:
            raise ValueError("Must call fit() first")

        return self.gmm.score_samples(X)

    def sample(self, n_samples: int = 1) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate samples from fitted distribution

        Args:
            n_samples: Number of samples to generate

        Returns:
            (samples, component_labels)
        """
        if not self.fitted:
            raise ValueError("Must call fit() first")

        return self.gmm.sample(n_samples)

    def get_parameters(self) -> dict:
        """Get fitted GMM parameters"""
        if not self.fitted:
            raise ValueError("Must call fit() first")

        return {
            'weights': self.gmm.weights_,
            'means': self.gmm.means_,
            'covariances': self.gmm.covariances_,
            'converged': self.gmm.converged_,
            'n_iter': self.gmm.n_iter_,
            'bic': self.gmm.bic(self.gmm.means_),
            'aic': self.gmm.aic(self.gmm.means_)
        }


class PercentileEstimator:
    """
    Percentile-based interval estimation and target range construction
    """

    @staticmethod
    def compute_percentiles(
        data: np.ndarray,
        percentiles: Union[list, np.ndarray] = None
    ) -> dict:
        """
        Calculate percentile values

        Args:
            data: Input array
            percentiles: List of percentiles to compute (0-100)

        Returns:
            Dictionary of percentile values
        """
        if percentiles is None:
            percentiles = [1, 5, 10, 25, 50, 75, 90, 95, 99]

        result = {}
        for p in percentiles:
            result[f'p{p}'] = np.percentile(data, p)

        return result

    @staticmethod
    def construct_target_range(
        data: np.ndarray,
        method: str = 'iqr',
        lower_percentile: float = 25,
        upper_percentile: float = 75,
        iqr_multiplier: float = 1.5
    ) -> Tuple[float, float]:
        """
        Construct Central Target Range (CTR)

        Args:
            data: Training data (1K observations)
            method: 'iqr' or 'percentile'
            lower_percentile: Lower bound percentile
            upper_percentile: Upper bound percentile
            iqr_multiplier: Multiplier for IQR method

        Returns:
            (lower_bound, upper_bound)
        """
        if method == 'iqr':
            q1 = np.percentile(data, 25)
            q3 = np.percentile(data, 75)
            iqr = q3 - q1
            lower = q1 - iqr_multiplier * iqr
            upper = q3 + iqr_multiplier * iqr
        elif method == 'percentile':
            lower = np.percentile(data, lower_percentile)
            upper = np.percentile(data, upper_percentile)
        else:
            raise ValueError(f"Unknown method: {method}")

        return lower, upper

    @staticmethod
    def percentile_band(
        data: np.ndarray,
        confidence: float = 0.95
    ) -> Tuple[float, float]:
        """
        Calculate confidence band using percentiles

        Args:
            data: Data array
            confidence: Confidence level (e.g., 0.95 for 95%)

        Returns:
            (lower_bound, upper_bound)
        """
        alpha = 1 - confidence
        lower_p = (alpha / 2) * 100
        upper_p = (1 - alpha / 2) * 100

        return np.percentile(data, lower_p), np.percentile(data, upper_p)


class BootstrapAnalyzer:
    """
    Bootstrap resampling for confidence interval estimation
    Non-parametric statistical inference
    """

    def __init__(self, n_bootstrap: int = 10000, random_state: int = 42):
        """
        Args:
            n_bootstrap: Number of bootstrap samples
            random_state: Random seed for reproducibility
        """
        self.n_bootstrap = n_bootstrap
        self.random_state = random_state
        self.rng = np.random.RandomState(random_state)

    def bootstrap_confidence_interval(
        self,
        data: np.ndarray,
        statistic: callable = np.mean,
        confidence: float = 0.95,
        method: str = 'percentile'
    ) -> Tuple[float, float, float]:
        """
        Calculate bootstrap confidence interval

        Args:
            data: Input data
            statistic: Function to compute on each bootstrap sample
            confidence: Confidence level
            method: 'percentile' or 'bca' (bias-corrected accelerated)

        Returns:
            (point_estimate, lower_bound, upper_bound)
        """
        n = len(data)
        bootstrap_stats = np.zeros(self.n_bootstrap)

        for i in range(self.n_bootstrap):
            sample = self.rng.choice(data, size=n, replace=True)
            bootstrap_stats[i] = statistic(sample)

        # Point estimate
        point_estimate = statistic(data)

        # Confidence interval
        alpha = 1 - confidence
        if method == 'percentile':
            lower = np.percentile(bootstrap_stats, alpha / 2 * 100)
            upper = np.percentile(bootstrap_stats, (1 - alpha / 2) * 100)
        elif method == 'bca':
            # Bias-corrected accelerated (simplified version)
            lower, upper = self._bca_interval(data, bootstrap_stats, statistic, confidence)
        else:
            raise ValueError(f"Unknown method: {method}")

        return point_estimate, lower, upper

    def _bca_interval(
        self,
        data: np.ndarray,
        bootstrap_stats: np.ndarray,
        statistic: callable,
        confidence: float
    ) -> Tuple[float, float]:
        """Bias-corrected accelerated bootstrap interval (simplified)"""
        # For simplicity, using percentile method
        # Full BCA requires jackknife estimation
        alpha = 1 - confidence
        lower = np.percentile(bootstrap_stats, alpha / 2 * 100)
        upper = np.percentile(bootstrap_stats, (1 - alpha / 2) * 100)
        return lower, upper

    def bootstrap_variance(
        self,
        data: np.ndarray,
        statistic: callable = np.mean
    ) -> float:
        """
        Estimate variance of a statistic using bootstrap

        Args:
            data: Input data
            statistic: Function to compute

        Returns:
            Bootstrap variance estimate
        """
        n = len(data)
        bootstrap_stats = np.zeros(self.n_bootstrap)

        for i in range(self.n_bootstrap):
            sample = self.rng.choice(data, size=n, replace=True)
            bootstrap_stats[i] = statistic(sample)

        return np.var(bootstrap_stats, ddof=1)
