"""
Random Forest Anomaly Detection Model
Detects anomalous supply chain behavior at shipment and supplier levels
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
from typing import Dict, List, Tuple
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'config'))
from config import *
TEST_SIZE = 0.2                    # 20% for testing
RANDOM_STATE = 42                  # For reproducibility
N_ESTIMATORS = 100                 # Random Forest trees
MAX_DEPTH = 10                     # Tree depth
ANOMALY_THRESHOLD = 0.7            # Probability threshold
HIGH_RISK_THRESHOLD = 0.6          # Supplier high risk
MEDIUM_RISK_THRESHOLD = 0.3        # Supplier medium risk

class RFAnomalyDetector:
    """Random Forest-based anomaly detection for supply chain events"""
    
    def __init__(self, n_estimators: int = N_ESTIMATORS, max_depth: int = MAX_DEPTH, 
                 random_state: int = RANDOM_STATE):
        """
        Initialize Random Forest anomaly detector
        
        Args:
            n_estimators: Number of trees in forest
            max_depth: Maximum depth of trees
            random_state: Random seed for reproducibility
        """
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            class_weight='balanced'  # Handle imbalanced classes
        )
        self.scaler = StandardScaler()
        self.feature_names = []
        self.feature_importance = {}
        self.is_trained = False
        
    def prepare_features(self, df: pd.DataFrame, feature_weights: Dict = None) -> pd.DataFrame:
        """
        Prepare feature matrix for training/prediction
        
        Args:
            df: DataFrame with supply chain events
            feature_weights: Optional SEM-derived weights
            
        Returns:
            DataFrame with engineered features
        """
        features = df.copy()
        
        # Core features
        features['delay_days'] = df['delay_days'].fillna(0)
        features['route_deviation'] = df['route_deviation'].fillna(0)
        features['weight_log'] = np.log1p(df['weight'].fillna(1))
        
        # Interaction features
        features['delay_route_interaction'] = features['delay_days'] * features['route_deviation']
        
        # Event type encoding
        event_type_map = {'created': 0, 'dispatched': 1, 'in_transit': 2, 'delivered': 3}
        features['event_type_encoded'] = df['event_type'].map(event_type_map).fillna(0)
        
        # Time-based features
        if 'timestamp' in df.columns:
            features['hour'] = pd.to_datetime(df['timestamp']).dt.hour
            features['day_of_week'] = pd.to_datetime(df['timestamp']).dt.dayofweek
            features['month'] = pd.to_datetime(df['timestamp']).dt.month
        
        # Apply SEM weights if provided
        if feature_weights:
            for feature, weight in feature_weights.items():
                if feature in features.columns:
                    features[f'{feature}_weighted'] = features[feature] * weight
        
        return features
    
    def create_labels(self, df: pd.DataFrame) -> np.ndarray:
        """
        Create anomaly labels based on multiple criteria
        
        Args:
            df: DataFrame with supply chain events
            
        Returns:
            Binary array (1=anomaly, 0=normal)
        """
        # Define anomaly conditions
        is_anomaly = (
            (df['delay_days'] > 3) |  # Significant delay
            (df['route_deviation'] > 0.5) |  # Major route deviation
            ((df['delay_days'] > 1) & (df['route_deviation'] > 0.3))  # Combined factors
        )
        
        return is_anomaly.astype(int).values
    
    def train(self, df: pd.DataFrame, feature_weights: Dict = None) -> Dict:
        """
        Train Random Forest on verified events
        
        Args:
            df: DataFrame with verified supply chain events
            feature_weights: Optional SEM-derived weights
            
        Returns:
            Dict with training metrics
        """
        print("\n=== Training Random Forest Anomaly Detector ===")
        
        # Prepare features
        feature_df = self.prepare_features(df, feature_weights)
        
        # Select feature columns
        self.feature_names = [
            'delay_days', 'route_deviation', 'weight_log',
            'delay_route_interaction', 
            'event_type_encoded', 'hour', 'day_of_week', 'month'
        ]
        
        X = feature_df[self.feature_names].fillna(0)
        y = self.create_labels(df)
        
        print(f"Dataset: {len(X)} samples, {len(self.feature_names)} features")
        print(f"Anomalies: {y.sum()} ({y.mean()*100:.1f}%)")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        print("Training Random Forest...")
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        y_proba = self.model.predict_proba(X_test_scaled)[:, 1]
        
        # Metrics
        metrics = {
            'accuracy': (y_pred == y_test).mean(),
            'roc_auc': roc_auc_score(y_test, y_proba),
            'classification_report': classification_report(y_test, y_pred, output_dict=True),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
        }
        
        # Feature importance
        self.feature_importance = dict(zip(self.feature_names, self.model.feature_importances_))
        
        print(f"✓ Training completed")
        print(f"  Accuracy: {metrics['accuracy']:.3f}")
        print(f"  ROC-AUC: {metrics['roc_auc']:.3f}")
        
        return metrics
    
    def predict_anomalies(self, df: pd.DataFrame, feature_weights: Dict = None) -> pd.DataFrame:
        """
        Predict anomalies for new events
        
        Args:
            df: DataFrame with events to analyze
            feature_weights: Optional SEM weights
            
        Returns:
            DataFrame with anomaly predictions
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        # Prepare features
        feature_df = self.prepare_features(df, feature_weights)
        X = feature_df[self.feature_names].fillna(0)
        X_scaled = self.scaler.transform(X)
        
        # Predict
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)[:, 1]
        
        # Add predictions to dataframe
        results = df.copy()
        results['is_anomaly'] = predictions
        results['anomaly_score'] = probabilities
        results['risk_level'] = pd.cut(
            probabilities,
            bins=[0, MEDIUM_RISK_THRESHOLD, HIGH_RISK_THRESHOLD, 1.0],
            labels=['Low', 'Medium', 'High']
        )
        
        return results
    
    def analyze_supplier_risk(self, df_with_predictions: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregate anomaly scores to supplier level
        
        Args:
            df_with_predictions: DataFrame with anomaly predictions
            
        Returns:
            DataFrame with supplier risk scores
        """
        supplier_risk = df_with_predictions.groupby('supplier_id').agg({
            'is_anomaly': ['sum', 'mean', 'count'],
            'anomaly_score': ['mean', 'max', 'std'],
            'delay_days': 'mean',
            'route_deviation': 'mean'
        }).reset_index()
        
        # Flatten column names
        supplier_risk.columns = ['_'.join(col).strip('_') for col in supplier_risk.columns.values]
        supplier_risk.rename(columns={'supplier_id': 'supplier_id'}, inplace=True)
        
        # Calculate overall risk score
        supplier_risk['overall_risk_score'] = (
            supplier_risk['is_anomaly_mean'] * 0.4 +
            supplier_risk['anomaly_score_mean'] * 0.4 +
            supplier_risk['anomaly_score_max'] * 0.2
        )
        
        # Assign risk labels based on VIOLATION COUNT
        # 0 violations = Green (Low Risk)
        # 1-100 violations = Amber (Medium Risk)  
        # >100 violations = Red (High Risk)
        supplier_risk['risk_label'] = supplier_risk['is_anomaly_sum'].apply(
            lambda x: 'Green' if x == 0 else ('Amber' if x <= 100 else 'Red')
        )
        
        return supplier_risk
    
    def visualize_results(self, supplier_risk: pd.DataFrame, output_path: str):
        """
        Create visualization of supplier risk analysis
        
        Args:
            supplier_risk: Supplier risk DataFrame
            output_path: Path to save visualization
        """
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Random Forest: Supplier Risk Analysis', fontsize=16, fontweight='bold')
        
        # Plot 1: Feature importance
        importance_sorted = sorted(self.feature_importance.items(), key=lambda x: x[1], reverse=True)
        features, importances = zip(*importance_sorted[:10])
        axes[0, 0].barh(features, importances, color='steelblue')
        axes[0, 0].set_xlabel('Importance')
        axes[0, 0].set_title('Top 10 Feature Importances')
        axes[0, 0].invert_yaxis()
        
        # Plot 2: Risk distribution
        risk_counts = supplier_risk['risk_label'].value_counts()
        colors = {'Green': 'green', 'Amber': 'orange', 'Red': 'red'}
        axes[0, 1].bar(risk_counts.index, risk_counts.values, 
                       color=[colors.get(x, 'gray') for x in risk_counts.index])
        axes[0, 1].set_xlabel('Risk Level')
        axes[0, 1].set_ylabel('Number of Suppliers')
        axes[0, 1].set_title('Supplier Risk Distribution')
        
        # Plot 3: Risk score vs anomaly rate
        axes[1, 0].scatter(supplier_risk['is_anomaly_mean'], 
                           supplier_risk['overall_risk_score'],
                           c=supplier_risk['is_anomaly_count'], 
                           cmap='YlOrRd', s=100, alpha=0.6)
        axes[1, 0].set_xlabel('Anomaly Rate')
        axes[1, 0].set_ylabel('Overall Risk Score')
        axes[1, 0].set_title('Risk Score vs Anomaly Rate')
        cbar = plt.colorbar(axes[1, 0].collections[0], ax=axes[1, 0])
        cbar.set_label('Event Count')
        
        # Plot 4: Top 10 riskiest suppliers
        top_risky = supplier_risk.nlargest(10, 'overall_risk_score')
        axes[1, 1].barh(top_risky['supplier_id'], top_risky['overall_risk_score'], 
                        color='crimson', alpha=0.7)
        axes[1, 1].set_xlabel('Risk Score')
        axes[1, 1].set_title('Top 10 Highest Risk Suppliers')
        axes[1, 1].invert_yaxis()
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"✓ Risk analysis visualization saved to {output_path}")
        plt.close()
    
    def save_model(self, filepath: str):
        """Save trained model to disk"""
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'feature_importance': self.feature_importance
        }
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        print(f"✓ Model saved to {filepath}")
    
    def load_model(self, filepath: str):
        """Load trained model from disk"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_names = model_data['feature_names']
        self.feature_importance = model_data['feature_importance']
        self.is_trained = True
        print(f"✓ Model loaded from {filepath}")


if __name__ == "__main__":
    print("=== Testing Random Forest Anomaly Detector ===\n")
    
    # Create synthetic test data
    np.random.seed(42)
    n_samples = 5000
    
    test_data = pd.DataFrame({
        'shipment_id': [f'SH{i:05d}' for i in range(n_samples)],
        'supplier_id': np.random.choice(['PLANT01', 'PLANT02', 'PLANT03'], n_samples),
        'event_type': np.random.choice(['created', 'dispatched', 'in_transit', 'delivered'], n_samples),
        'timestamp': pd.date_range('2023-01-01', periods=n_samples, freq='H'),
        'delay_days': np.random.poisson(1, n_samples),
        'route_deviation': np.random.uniform(0, 0.8, n_samples),
        'weight': np.random.uniform(10, 100, n_samples)
    })
    
    # Train detector
    detector = RFAnomalyDetector()
    metrics = detector.train(test_data)
    
    # Predict
    results = detector.predict_anomalies(test_data)
    print(f"\nPredicted {results['is_anomaly'].sum()} anomalies")
    
    # Supplier risk analysis
    supplier_risk = detector.analyze_supplier_risk(results)
    print(f"\nSupplier Risk Summary:")
    print(supplier_risk[['supplier_id', 'overall_risk_score', 'risk_label']])
    
    print("\n✓ Random Forest test completed!")
