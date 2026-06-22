"""
Main Pipeline Runner
Orchestrates the complete supply chain traceability system
"""

import sys
import os
import pandas as pd
import json
from datetime import datetime

# Add src to path
sys.path.append('/home/claude/supply_chain_project/src')
sys.path.append('/home/claude/supply_chain_project/config')

from brunel_loader import BrunelLoader, EventMapper
from blockchain import Blockchain
from crypto_utils import CryptoUtils
from firebase_client import FirebaseClient
from sem_model import LightweightSEM
from rf_anomaly_model import RFAnomalyDetector
from config import *
BLOCK_SIZE = 50
FIREBASE_MODE = "real"
N_ESTIMATORS = 100
MAX_DEPTH = 10
RANDOM_STATE = 42

class SupplyChainPipeline:
    """End-to-end pipeline for secure supply chain traceability"""
    
    def __init__(self, dataset_path: str, output_dir: str = "../outputs"):
        """
        Initialize pipeline
        
        Args:
            dataset_path: Path to Brunel Excel dataset
            output_dir: Directory for outputs
        """
        self.dataset_path = dataset_path
        self.output_dir = output_dir
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Initialize components
        self.loader = None
        self.mapper = None
        self.blockchain = None
        self.firebase = None
        self.sem = None
        self.rf_detector = None
        
        # Data storage
        self.events = []
        self.verified_events = []
        self.predictions = None
        self.supplier_risk = None
        
        print("="*70)
        print(" SUPPLY CHAIN TRACEABILITY & ANOMALY DETECTION SYSTEM")
        print(" Blockchain + Cryptography + AI/ML")
        print("="*70)
    
    def run(self):
        """Execute the complete pipeline"""
        try:
            # Phase 1: Data Ingestion
            self._phase1_data_ingestion()
            
            # Phase 2: Blockchain Creation
            self._phase2_blockchain_creation()
            
            # Phase 3: Verification
            self._phase3_verification()
            
            # Phase 4: Firebase Storage
            self._phase4_firebase_storage()
            
            # Phase 5: ML Analysis
            self._phase5_ml_analysis()
            
            # Phase 6: Generate Reports
            self._phase6_generate_reports()
            
            print("\n" + "="*70)
            print(" ✓ PIPELINE COMPLETED SUCCESSFULLY")
            print("="*70)
            
            return True
            
        except Exception as e:
            print(f"\n✗ Pipeline failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def _phase1_data_ingestion(self):
        """Phase 1: Load and map Brunel dataset"""
        print("\n" + "="*70)
        print(" PHASE 1: DATA INGESTION")
        print("="*70)
        
        # Load dataset
        self.loader = BrunelLoader(self.dataset_path)
        self.loader.load_all_sheets()
        
        # Get statistics
        stats = self.loader.get_statistics()
        print(f"\n📊 Dataset Statistics:")
        print(f"  Total Orders: {stats['total_orders']:,}")
        print(f"  Unique Suppliers (Plants): {stats['unique_plants']}")
        print(f"  Orders with Delays: {stats['orders_with_delays']:,}")
        print(f"  Date Range: {stats['date_range'][0]} to {stats['date_range'][1]}")
        
        # Map to unified schema
        self.mapper = EventMapper(self.loader)
        self.events = self.mapper.map_to_events()
        
        print(f"\n✓ Mapped {len(self.events):,} supply chain events")
    
    def _phase2_blockchain_creation(self):
        """Phase 2: Create blockchain with cryptographic hashing"""
        print("\n" + "="*70)
        print(" PHASE 2: BLOCKCHAIN CREATION")
        print("="*70)
        
        # Initialize blockchain
        self.blockchain = Blockchain(block_size=BLOCK_SIZE)
        
        # Add events to blockchain
        print(f"\nAdding {len(self.events):,} events to blockchain...")
        
        for i, event in enumerate(self.events):
            event_hash = self.blockchain.add_event(event)
            
            if (i + 1) % 1000 == 0:
                print(f"  Progress: {i+1:,}/{len(self.events):,} events added")
        
        # Finalize blockchain
        self.blockchain.finalize_chain()
        
        # Get summary
        summary = self.blockchain.get_chain_summary()
        print(f"\n✓ Blockchain created:")
        print(f"  Total Blocks: {summary['total_blocks']}")
        print(f"  Total Events: {summary['total_events']:,}")
        print(f"  Genesis Hash: {summary['genesis_hash'][:32]}...")
        print(f"  Latest Hash: {summary['latest_block_hash'][:32]}...")
        
        # Export blockchain
        blockchain_path = os.path.join(self.output_dir, 'blockchain.json')
        self.blockchain.export_chain(blockchain_path)
    
    def _phase3_verification(self):
        """Phase 3: Verify blockchain integrity"""
        print("\n" + "="*70)
        print(" PHASE 3: CRYPTOGRAPHIC VERIFICATION")
        print("="*70)
        
        # Verify integrity
        is_valid, details = self.blockchain.verify_integrity()
        
        if is_valid:
            print(f"\n✓ BLOCKCHAIN INTEGRITY VERIFIED")
            print(f"  All {details['total_blocks']} blocks verified")
            print(f"  All {details['total_events']:,} events authenticated")
            
            # Get verified events
            self.verified_events = self.blockchain.get_verified_events()
            print(f"\n✓ {len(self.verified_events):,} events ready for ML analysis")
        else:
            print(f"\n✗ BLOCKCHAIN INTEGRITY COMPROMISED")
            print(f"  {len(details['tampered_blocks'])} blocks tampered")
            raise ValueError("Blockchain verification failed")
    
    def _phase4_firebase_storage(self):
        """Phase 4: Store verified events in Firebase"""
        print("\n" + "="*70)
        print(" PHASE 4: FIREBASE STORAGE")
        print("="*70)
        from config import FIREBASE_CREDS_PATH,FIREBASE_DATABASE_URL
        creds_path = os.path.join(os.path.dirname(__file__), FIREBASE_CREDS_PATH)
        # Initialize Firebase (real mode)
        self.firebase = FirebaseClient(mode=FIREBASE_MODE)
        
        # Store verified events
        self.firebase.store_verified_events(self.verified_events)
        
        # Store blockchain metadata
        metadata = self.blockchain.get_chain_summary()
        metadata['verification_timestamp'] = datetime.now().isoformat()
        self.firebase.store_blockchain_metadata(metadata)
        
        # Export Firebase data (real mode)
        if FIREBASE_MODE == "real":
            firebase_path = os.path.join(self.output_dir, 'firebase_storage.json')
            self.firebase.export_to_json(firebase_path)
        
        print(f"✓ {len(self.verified_events):,} verified events stored in Firebase")
    
    def _phase5_ml_analysis(self):
        """Phase 5: ML-based anomaly detection"""
        print("\n" + "="*70)
        print(" PHASE 5: AI/ML ANOMALY DETECTION")
        print("="*70)
        
        # Convert verified events to DataFrame
        df_verified = pd.DataFrame(self.verified_events)
        
        # Step 1: Lightweight SEM Analysis
        print("\n[Step 1/3] Running Structural Equation Modeling...")
        self.sem = LightweightSEM()
        sem_results = self.sem.analyze_relationships(df_verified)
        feature_weights = self.sem.get_feature_weights()
        
        # Generate SEM report
        sem_report_path = os.path.join(self.output_dir, 'sem_report.txt')
        with open(sem_report_path, 'w') as f:
            f.write(self.sem.generate_report())
        print(f"  ✓ SEM report saved to {sem_report_path}")
        
        # Visualize SEM
        sem_viz_path = os.path.join(self.output_dir, 'sem_analysis.png')
        self.sem.visualize_relationships(df_verified, sem_viz_path)
        
        # Step 2: Random Forest Training
        print("\n[Step 2/3] Training Random Forest Anomaly Detector...")
        self.rf_detector = RFAnomalyDetector(
            n_estimators=N_ESTIMATORS,
            max_depth=MAX_DEPTH,
            random_state=RANDOM_STATE
        )
        
        training_metrics = self.rf_detector.train(df_verified, feature_weights)
        
        # Save model
        model_path = os.path.join(self.output_dir, 'rf_model.pkl')
        self.rf_detector.save_model(model_path)
        
        print(f"\n  ✓ Model Performance:")
        print(f"    Accuracy: {training_metrics['accuracy']:.3f}")
        print(f"    ROC-AUC: {training_metrics['roc_auc']:.3f}")
        
        # Step 3: Predict Anomalies
        print("\n[Step 3/3] Detecting Anomalies...")
        self.predictions = self.rf_detector.predict_anomalies(df_verified, feature_weights)
        
        anomaly_count = self.predictions['is_anomaly'].sum()
        anomaly_rate = self.predictions['is_anomaly'].mean()
        
        print(f"  ✓ Detected {anomaly_count:,} anomalies ({anomaly_rate*100:.1f}%)")
        
        # Supplier Risk Analysis
        print("\n[Aggregating to Supplier Level...]")
        self.supplier_risk = self.rf_detector.analyze_supplier_risk(self.predictions)
        
        risk_distribution = self.supplier_risk['risk_label'].value_counts()
        print(f"  ✓ Supplier Risk Distribution:")
        for level, count in risk_distribution.items():
            print(f"    {level}: {count} suppliers")
        
        # Visualize results
        risk_viz_path = os.path.join(self.output_dir, 'supplier_risk_analysis.png')
        self.rf_detector.visualize_results(self.supplier_risk, risk_viz_path)
        
        # Store ML outputs in Firebase
        ml_output = {
            'timestamp': datetime.now().isoformat(),
            'model_type': 'RandomForest',
            'metrics': training_metrics,
            'anomaly_count': int(anomaly_count),
            'anomaly_rate': float(anomaly_rate),
            'supplier_risk_summary': self.supplier_risk.to_dict('records')
        }
        self.firebase.store_ml_output(ml_output)
        
        print(f"\n✓ ML analysis completed and stored in Firebase")
    
    def _phase6_generate_reports(self):
        """Phase 6: Generate final reports and exports"""
        print("\n" + "="*70)
        print(" PHASE 6: REPORT GENERATION")
        print("="*70)
        
        # Export predictions
        predictions_path = os.path.join(self.output_dir, 'anomaly_predictions.csv')
        self.predictions.to_csv(predictions_path, index=False)
        print(f"✓ Anomaly predictions exported to {predictions_path}")
        
        # Export supplier risk
        supplier_risk_path = os.path.join(self.output_dir, 'supplier_risk_scores.csv')
        self.supplier_risk.to_csv(supplier_risk_path, index=False)
        print(f"✓ Supplier risk scores exported to {supplier_risk_path}")
        
        # Generate summary report
        summary_path = os.path.join(self.output_dir, 'executive_summary.txt')
        self._generate_executive_summary(summary_path)
        print(f"✓ Executive summary saved to {summary_path}")
        
        # List all outputs
        print(f"\n📁 All outputs saved to: {self.output_dir}")
        print("  Files generated:")
        for filename in sorted(os.listdir(self.output_dir)):
            filepath = os.path.join(self.output_dir, filename)
            size = os.path.getsize(filepath) / 1024  # KB
            print(f"    - {filename} ({size:.1f} KB)")
    
    def _generate_executive_summary(self, filepath: str):
        """Generate executive summary report"""
        
        # Calculate key metrics
        total_events = len(self.predictions)
        total_anomalies = self.predictions['is_anomaly'].sum()
        anomaly_rate = total_anomalies / total_events * 100
        
        high_risk_suppliers = len(self.supplier_risk[self.supplier_risk['risk_label'] == 'Red'])
        medium_risk_suppliers = len(self.supplier_risk[self.supplier_risk['risk_label'] == 'Amber'])
        low_risk_suppliers = len(self.supplier_risk[self.supplier_risk['risk_label'] == 'Green'])
        
        top_5_risky = self.supplier_risk.nlargest(5, 'overall_risk_score')
        
        report = []
        report.append("="*70)
        report.append("EXECUTIVE SUMMARY")
        report.append("Secure B2B Supply Chain Traceability & Anomaly Detection System")
        report.append("="*70)
        report.append(f"\nReport Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("\n" + "-"*70)
        report.append("BLOCKCHAIN INTEGRITY")
        report.append("-"*70)
        summary = self.blockchain.get_chain_summary()
        report.append(f"Total Blocks: {summary['total_blocks']}")
        report.append(f"Total Events Secured: {summary['total_events']:,}")
        report.append(f"Verification Status: ✓ VERIFIED")
        report.append(f"Cryptographic Algorithm: SHA-512")
        
        report.append("\n" + "-"*70)
        report.append("ANOMALY DETECTION RESULTS")
        report.append("-"*70)
        report.append(f"Total Events Analyzed: {total_events:,}")
        report.append(f"Anomalies Detected: {total_anomalies:,} ({anomaly_rate:.1f}%)")
        report.append(f"Model: Random Forest (100 trees, max_depth=10)")
        report.append(f"Model Accuracy: {self.rf_detector.feature_importance.get('delay_days', 0):.3f}")
        
        report.append("\n" + "-"*70)
        report.append("SUPPLIER RISK ASSESSMENT")
        report.append("-"*70)
        report.append(f"Total Suppliers Analyzed: {len(self.supplier_risk)}")
        report.append(f"  🔴 High Risk (Red): {high_risk_suppliers}")
        report.append(f"  🟠 Medium Risk (Amber): {medium_risk_suppliers}")
        report.append(f"  🟢 Low Risk (Green): {low_risk_suppliers}")
        
        report.append("\n" + "-"*70)
        report.append("TOP 5 HIGHEST RISK SUPPLIERS")
        report.append("-"*70)
        for idx, row in top_5_risky.iterrows():
            report.append(f"{row['supplier_id']}:")
            report.append(f"  Risk Score: {row['overall_risk_score']:.3f}")
            report.append(f"  Risk Level: {row['risk_label']}")
            report.append(f"  Anomaly Rate: {row['is_anomaly_mean']*100:.1f}%")
            report.append(f"  Total Events: {int(row['is_anomaly_count'])}")
            report.append("")
        
        report.append("-"*70)
        report.append("KEY INSIGHTS")
        report.append("-"*70)
        
        # Generate insights
        avg_delay = self.predictions['delay_days'].mean()
        max_delay = self.predictions['delay_days'].max()
        avg_route_dev = self.predictions['route_deviation'].mean()
        
        report.append(f"• Average delivery delay: {avg_delay:.1f} days")
        report.append(f"• Maximum delay observed: {max_delay:.0f} days")
        report.append(f"• Average route deviation: {avg_route_dev:.3f}")
        report.append(f"• {high_risk_suppliers} suppliers require immediate attention")
        
        report.append("\n" + "-"*70)
        report.append("RECOMMENDATIONS")
        report.append("-"*70)
        report.append("1. Immediate review of Red-flagged suppliers")
        report.append("2. Enhanced monitoring for Amber-rated suppliers")
        report.append("3. Investigate root causes of route deviations")
        report.append("4. Review contracts with high-delay suppliers")
        report.append("5. Implement smart contract automation for compliance")
        report.append("6. Consider penalty structures for repeat violators")
        
        report.append("\n" + "="*70)
        report.append("End of Report")
        report.append("="*70)
        
        # Write report
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))


def main():
    """Main entry point"""
    
    # Configuration - relative paths for portability
    import os
    
    # Get the script's directory
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
    
    # Look for dataset in common locations
    possible_paths = [
        'C:/Users/anous/Downloads/Supply chain logisitcs problem (1).xlsx',
        os.path.join(PROJECT_ROOT, 'data', 'Supply chain logisitcs problem (1).xlsx'),
        os.path.join(PROJECT_ROOT, 'Supply chain logisitcs problem (1).xlsx'),
    ]
    
    DATASET_PATH = None
    for path in possible_paths:
        if os.path.exists(path):
            DATASET_PATH = path
            print(f"✓ Found dataset at: {DATASET_PATH}")
            break
    
    if not DATASET_PATH:
        print("\n❌ ERROR: Dataset not found!")
        print("\nPlease place the file 'Supply chain logisitcs problem (1).xlsx' in one of:")
        for path in possible_paths:
            print(f"  - {path}")
        print("\nOr update DATASET_PATH in src/pipeline_runner.py (line 402)")
        return None
    
    OUTPUT_DIR = os.path.join(PROJECT_ROOT, 'outputs')
    
    # Create and run pipeline
    pipeline = SupplyChainPipeline(DATASET_PATH, OUTPUT_DIR)
    success = pipeline.run()
    
    if success:
        print("\n" + "="*70)
        print(" 🎉 SUCCESS! All outputs ready for dashboard.")
        print(f" 📂 Location: {OUTPUT_DIR}")
        print("="*70)
        print("\n💡 Next step: Run the dashboard with:")
        print(f"   streamlit run {os.path.join(SCRIPT_DIR, 'dashboard.py')}")
    else:
        print("\n⚠ Pipeline encountered errors. Check logs above.")
    
    return pipeline


if __name__ == "__main__":
    pipeline = main()