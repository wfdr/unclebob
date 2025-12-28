"""Price prediction and trend analysis using ML models"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from prophet import Prophet
import logging
import pickle
import os
from typing import Dict, Any, List, Tuple
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class PricePredictor:
    """ML-based price prediction and trend analysis"""

    def __init__(self, model_path: str = "models"):
        """Initialize price predictor"""
        self.model_path = model_path
        self.regression_model = None
        self.time_series_model = None
        self.scaler = StandardScaler()
        self.feature_names = []

    def prepare_features(
        self,
        product_data: pd.DataFrame,
        historical_prices: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Prepare features for price prediction

        Args:
            product_data: Product characteristics
            historical_prices: Historical pricing data

        Returns:
            Feature matrix
        """
        features = []

        # Product features
        if 'category' in product_data.columns:
            # One-hot encode categories
            category_dummies = pd.get_dummies(
                product_data['category'],
                prefix='category'
            )
            features.append(category_dummies)

        # Historical price statistics
        if not historical_prices.empty:
            price_stats = historical_prices.groupby('product_id').agg({
                'price': ['mean', 'std', 'min', 'max']
            }).reset_index()
            price_stats.columns = [
                'product_id',
                'price_mean',
                'price_std',
                'price_min',
                'price_max'
            ]
            features.append(price_stats)

        # Time-based features
        if 'recorded_at' in historical_prices.columns:
            historical_prices['day_of_week'] = pd.to_datetime(
                historical_prices['recorded_at']
            ).dt.dayofweek
            historical_prices['month'] = pd.to_datetime(
                historical_prices['recorded_at']
            ).dt.month
            features.append(
                historical_prices[['product_id', 'day_of_week', 'month']]
            )

        # Combine features
        if features:
            combined_features = pd.concat(features, axis=1)
            return combined_features

        return pd.DataFrame()

    def train_regression_model(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        model_type: str = 'random_forest'
    ) -> Dict[str, float]:
        """
        Train regression model for price prediction

        Args:
            X: Feature matrix
            y: Target prices
            model_type: Type of model ('random_forest' or 'gradient_boosting')

        Returns:
            Training metrics
        """
        try:
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )

            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)

            # Store feature names
            self.feature_names = list(X.columns)

            # Train model
            if model_type == 'random_forest':
                self.regression_model = RandomForestRegressor(
                    n_estimators=100,
                    max_depth=10,
                    random_state=42,
                    n_jobs=-1
                )
            else:
                self.regression_model = GradientBoostingRegressor(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.1,
                    random_state=42
                )

            self.regression_model.fit(X_train_scaled, y_train)

            # Evaluate
            train_score = self.regression_model.score(X_train_scaled, y_train)
            test_score = self.regression_model.score(X_test_scaled, y_test)

            metrics = {
                'train_r2': train_score,
                'test_r2': test_score,
                'model_type': model_type
            }

            logger.info(f"Regression model trained - Test R²: {test_score:.4f}")
            return metrics

        except Exception as e:
            logger.error(f"Error training regression model: {str(e)}")
            raise

    def train_time_series_model(
        self,
        historical_data: pd.DataFrame,
        date_column: str = 'recorded_at',
        price_column: str = 'price'
    ) -> None:
        """
        Train time series model using Prophet

        Args:
            historical_data: Historical price data
            date_column: Name of date column
            price_column: Name of price column
        """
        try:
            # Prepare data for Prophet
            prophet_data = historical_data[[date_column, price_column]].copy()
            prophet_data.columns = ['ds', 'y']
            prophet_data['ds'] = pd.to_datetime(prophet_data['ds'])

            # Initialize and train Prophet model
            self.time_series_model = Prophet(
                yearly_seasonality=True,
                weekly_seasonality=True,
                daily_seasonality=False,
                changepoint_prior_scale=0.05
            )

            self.time_series_model.fit(prophet_data)

            logger.info("Time series model trained successfully")

        except Exception as e:
            logger.error(f"Error training time series model: {str(e)}")
            raise

    def predict_price(
        self,
        product_features: pd.DataFrame
    ) -> np.ndarray:
        """
        Predict price using regression model

        Args:
            product_features: Product feature matrix

        Returns:
            Predicted prices
        """
        if self.regression_model is None:
            raise ValueError("Regression model not trained")

        try:
            # Ensure features match training
            X = product_features[self.feature_names]
            X_scaled = self.scaler.transform(X)

            predictions = self.regression_model.predict(X_scaled)
            return predictions

        except Exception as e:
            logger.error(f"Error predicting price: {str(e)}")
            raise

    def forecast_price_trend(
        self,
        periods: int = 30
    ) -> pd.DataFrame:
        """
        Forecast price trend for future periods

        Args:
            periods: Number of days to forecast

        Returns:
            DataFrame with forecasted prices
        """
        if self.time_series_model is None:
            raise ValueError("Time series model not trained")

        try:
            # Create future dataframe
            future = self.time_series_model.make_future_dataframe(periods=periods)

            # Generate forecast
            forecast = self.time_series_model.predict(future)

            # Return relevant columns
            return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]

        except Exception as e:
            logger.error(f"Error forecasting price trend: {str(e)}")
            raise

    def detect_price_anomalies(
        self,
        historical_prices: pd.DataFrame,
        threshold: float = 2.0
    ) -> List[Dict[str, Any]]:
        """
        Detect price anomalies using statistical methods

        Args:
            historical_prices: Historical price data
            threshold: Number of standard deviations for anomaly detection

        Returns:
            List of anomalies
        """
        try:
            mean_price = historical_prices['price'].mean()
            std_price = historical_prices['price'].std()

            anomalies = []
            for idx, row in historical_prices.iterrows():
                z_score = abs((row['price'] - mean_price) / std_price)
                if z_score > threshold:
                    anomalies.append({
                        'product_id': row['product_id'],
                        'price': row['price'],
                        'timestamp': row['recorded_at'],
                        'z_score': z_score,
                        'type': 'spike' if row['price'] > mean_price else 'drop'
                    })

            logger.info(f"Detected {len(anomalies)} price anomalies")
            return anomalies

        except Exception as e:
            logger.error(f"Error detecting anomalies: {str(e)}")
            return []

    def get_price_trends(
        self,
        product_id: int,
        historical_data: pd.DataFrame,
        window: int = 7
    ) -> Dict[str, Any]:
        """
        Analyze price trends for a product

        Args:
            product_id: Product ID
            historical_data: Historical price data
            window: Moving average window size

        Returns:
            Trend analysis
        """
        try:
            product_data = historical_data[
                historical_data['product_id'] == product_id
            ].sort_values('recorded_at')

            if len(product_data) < 2:
                return {'trend': 'insufficient_data'}

            # Calculate moving average
            product_data['ma'] = product_data['price'].rolling(window=window).mean()

            # Calculate trend
            recent_prices = product_data['price'].tail(window)
            older_prices = product_data['price'].head(window)

            if recent_prices.mean() > older_prices.mean() * 1.05:
                trend = 'increasing'
            elif recent_prices.mean() < older_prices.mean() * 0.95:
                trend = 'decreasing'
            else:
                trend = 'stable'

            return {
                'trend': trend,
                'current_price': product_data['price'].iloc[-1],
                'average_price': product_data['price'].mean(),
                'min_price': product_data['price'].min(),
                'max_price': product_data['price'].max(),
                'volatility': product_data['price'].std()
            }

        except Exception as e:
            logger.error(f"Error analyzing trends: {str(e)}")
            return {'trend': 'error'}

    def save_models(self):
        """Save trained models"""
        os.makedirs(self.model_path, exist_ok=True)

        if self.regression_model:
            regression_file = os.path.join(self.model_path, "price_regression.pkl")
            with open(regression_file, 'wb') as f:
                pickle.dump({
                    'model': self.regression_model,
                    'scaler': self.scaler,
                    'feature_names': self.feature_names
                }, f)
            logger.info(f"Regression model saved to {regression_file}")

        if self.time_series_model:
            ts_file = os.path.join(self.model_path, "price_timeseries.pkl")
            with open(ts_file, 'wb') as f:
                pickle.dump(self.time_series_model, f)
            logger.info(f"Time series model saved to {ts_file}")

    def load_models(self):
        """Load trained models"""
        regression_file = os.path.join(self.model_path, "price_regression.pkl")
        if os.path.exists(regression_file):
            with open(regression_file, 'rb') as f:
                data = pickle.load(f)
                self.regression_model = data['model']
                self.scaler = data['scaler']
                self.feature_names = data['feature_names']
            logger.info("Regression model loaded")

        ts_file = os.path.join(self.model_path, "price_timeseries.pkl")
        if os.path.exists(ts_file):
            with open(ts_file, 'rb') as f:
                self.time_series_model = pickle.load(f)
            logger.info("Time series model loaded")
