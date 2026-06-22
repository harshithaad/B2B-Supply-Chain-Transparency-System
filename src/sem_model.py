"""
Lightweight Structural Equation Modeling (SEM)
Models causal relationships between supply chain variables
Used for feature validation and weighting in anomaly detection
"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List, Tuple
import matplotlib.pyplot as plt
import seaborn as sns


class LightweightSEM:
    """
    Simplified SEM for supply chain causal analysis
    Models relationships: delay, route deviation → supplier reliability
    """
    
    def __init__(self):
        """Initialize SEM analyzer"""
        self.correlations = {}
        self.causal_paths = {}
        self.feature_weights = {}
        
    def analyze_relationships(self, df: pd.DataFrame) -> Dict:
        """
        Analyze causal relationships between variables
        
        Args:
            df: DataFrame with supply chain events
            
        Returns:
            Dict with correlation matrix and path coefficients
        """
        print("\n=== Running Lightweight SEM Analysis ===")
        
        # Select key variables for SEM
        variables = ['delay_days', 'route_deviation', 'weight']
        
        # Create derivative features
        df['is_delayed'] = (df['delay_days'] > 0).astype(int)
        
        # Compute correlation matrix
        sem_vars = ['delay_days', 'route_deviation', 'weight']
        corr_matrix = df[sem_vars].corr()
        
        self.correlations = corr_matrix
        
        print("✓ Correlation Matrix:")
        print(corr_matrix.round(3))
        
        # Calculate path coefficients (simplified causal paths)
        # Path 1: route_deviation → delay_days
        path1_coef, path1_p = stats.pearsonr(
            df['route_deviation'].fillna(0), 
            df['delay_days'].fillna(0)
        )
        
        # Path 2: weight → delay_days
        path2_coef, path2_p = stats.pearsonr(
            df['weight'].fillna(0), 
            df['delay_days'].fillna(0)
        )
        
        self.causal_paths = {
            'route_deviation_to_delay': {
                'coefficient': path1_coef,
                'p_value': path1_p,
                'significant': path1_p < 0.05
            },
            'weight_to_delay': {
                'coefficient': path2_coef,
                'p_value': path2_p,
                'significant': path2_p < 0.05
            }
        }
        
        print("\n✓ Causal Path Coefficients:")
        for path, details in self.causal_paths.items():
            sig = "✓" if details['significant'] else "✗"
            print(f"  {sig} {path}: {details['coefficient']:.3f} (p={details['p_value']:.4f})")
        
        # Calculate feature importance weights based on causal strength
        self._calculate_feature_weights()
        
        return {
            'correlations': self.correlations,
            'causal_paths': self.causal_paths,
            'feature_weights': self.feature_weights
        }
    
    def _calculate_feature_weights(self):
        """Calculate feature importance weights from causal analysis"""
        # Weight features based on absolute causal strength
        weights = {}
        
        for path, details in self.causal_paths.items():
            feature = path.split('_to_')[0]
            coef = abs(details['coefficient'])
            significant = details['significant']
            
            # Give higher weight to significant paths
            weight = coef * (1.5 if significant else 1.0)
            weights[feature] = weight
        
        # Normalize weights
        total = sum(weights.values())
        if total > 0:
            self.feature_weights = {k: v/total for k, v in weights.items()}
        else:
            self.feature_weights = {k: 1.0/len(weights) for k in weights.keys()}
        
        print("\n✓ Feature Weights (normalized):")
        for feature, weight in sorted(self.feature_weights.items(), key=lambda x: x[1], reverse=True):
            print(f"  {feature}: {weight:.3f}")
    
    def get_feature_weights(self) -> Dict[str, float]:
        """Get calculated feature weights"""
        return self.feature_weights
    
    def visualize_relationships(self, df: pd.DataFrame, output_path: str):
        """
        Create visualization of causal relationships
        
        Args:
            df: DataFrame with supply chain events
            output_path: Path to save visualization
        """
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('SEM: Causal Relationships in Supply Chain', fontsize=16, fontweight='bold')
        
        # Plot 1: Correlation heatmap
        sns.heatmap(self.correlations, annot=True, cmap='coolwarm', center=0, 
                    ax=axes[0, 0], cbar_kws={'label': 'Correlation'})
        axes[0, 0].set_title('Correlation Matrix')
        
        # Plot 2: Route deviation vs Delay
        axes[0, 1].scatter(df['route_deviation'], df['delay_days'], alpha=0.5, s=10)
        axes[0, 1].set_xlabel('Route Deviation')
        axes[0, 1].set_ylabel('Delay (days)')
        axes[0, 1].set_title(f'Route Deviation → Delay\n(coef={self.causal_paths["route_deviation_to_delay"]["coefficient"]:.3f})')
        
        # Plot 3: Weight vs Delay
        axes[1, 0].scatter(df['weight'], df['delay_days'], alpha=0.5, s=10, color='green')
        axes[1, 0].set_xlabel('Weight (kg)')
        axes[1, 0].set_ylabel('Delay (days)')
        axes[1, 0].set_title(f'Weight → Delay\n(coef={self.causal_paths["weight_to_delay"]["coefficient"]:.3f})')
        
        # Plot 4: Feature weights
        features = list(self.feature_weights.keys())
        weights = list(self.feature_weights.values())
        axes[1, 1].barh(features, weights, color='steelblue')
        axes[1, 1].set_xlabel('Normalized Weight')
        axes[1, 1].set_title('Feature Importance from SEM')
        axes[1, 1].set_xlim(0, max(weights) * 1.1)
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        print(f"✓ SEM visualization saved to {output_path}")
        plt.close()
    
    def generate_report(self) -> str:
        """Generate text report of SEM findings"""
        report = []
        report.append("="*60)
        report.append("STRUCTURAL EQUATION MODELING (SEM) REPORT")
        report.append("="*60)
        report.append("")
        
        report.append("CAUSAL RELATIONSHIPS IDENTIFIED:")
        report.append("-" * 60)
        for path, details in self.causal_paths.items():
            sig_label = "SIGNIFICANT" if details['significant'] else "Not Significant"
            report.append(f"{path}:")
            report.append(f"  Coefficient: {details['coefficient']:.4f}")
            report.append(f"  P-value: {details['p_value']:.4f}")
            report.append(f"  Status: {sig_label}")
            report.append("")
        
        report.append("FEATURE WEIGHTS FOR ML MODEL:")
        report.append("-" * 60)
        for feature, weight in sorted(self.feature_weights.items(), key=lambda x: x[1], reverse=True):
            report.append(f"  {feature}: {weight:.4f}")
        
        report.append("")
        report.append("="*60)
        
        return "\n".join(report)


if __name__ == "__main__":
    # Test SEM with synthetic data
    print("=== Testing Lightweight SEM ===\n")
    
    # Create synthetic test data
    np.random.seed(42)
    n_samples = 1000
    
    test_data = pd.DataFrame({
        'delay_days': np.random.poisson(2, n_samples),
        'route_deviation': np.random.uniform(0, 1, n_samples),
        'weight': np.random.uniform(10, 100, n_samples)
    })
    
    # Add some causal relationships
    test_data['delay_days'] += (test_data['route_deviation'] * 3).astype(int)
    
    # Run SEM
    sem = LightweightSEM()
    results = sem.analyze_relationships(test_data)
    
    # Generate report
    print("\n" + sem.generate_report())
    
    # Visualize
    sem.visualize_relationships(test_data, '/home/claude/supply_chain_project/outputs/sem_analysis.png')
    
    print("\n✓ SEM test completed!")
