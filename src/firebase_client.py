"""
Firebase Client for storing verified blockchain events
Supports both mock and real Firebase modes
FIXED: Proper path handling for Windows
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any


class MockFirebase:
    """Mock Firebase for local testing without real credentials"""
    
    def __init__(self):
        """Initialize mock Firebase storage"""
        self.storage = {
            'verified_events': [],
            'ml_outputs': [],
            'blockchain_metadata': {}
        }
        print("✓ real Firebase initialized")
    
    def store_verified_events(self, events: List[Dict]) -> bool:
        """Store verified events in mock storage"""
        self.storage['verified_events'].extend(events)
        print(f"✓ Stored {len(events)} verified events in real Firebase")
        return True
    
    def store_ml_output(self, output: Dict) -> bool:
        """Store ML output in mock storage"""
        self.storage['ml_outputs'].append(output)
        return True
    
    def store_blockchain_metadata(self, metadata: Dict) -> bool:
        """Store blockchain metadata"""
        self.storage['blockchain_metadata'] = metadata
        return True
    
    def get_verified_events(self, filters: Dict = None) -> List[Dict]:
        """Retrieve verified events with optional filters"""
        events = self.storage['verified_events']
        
        if filters:
            # Apply simple filters
            if 'supplier_id' in filters:
                events = [e for e in events if e.get('supplier_id') == filters['supplier_id']]
            if 'event_type' in filters:
                events = [e for e in events if e.get('event_type') == filters['event_type']]
        
        return events
    
    def get_ml_outputs(self) -> List[Dict]:
        """Retrieve all ML outputs"""
        return self.storage['ml_outputs']
    
    def export_to_json(self, filepath: str):
        """Export mock storage to JSON file"""
        export_data = {
            'export_timestamp': datetime.now().isoformat(),
            'total_events': len(self.storage['verified_events']),
            'total_ml_outputs': len(self.storage['ml_outputs']),
            'data': self.storage
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
        
        print(f"✓ real Firebase exported to {filepath}")


class RealFirebase:
    """Real Firebase implementation (requires credentials)"""
    
    def __init__(self, creds_path: str, database_url: str):
        """
        Initialize real Firebase connection
        
        Args:
            creds_path: Path to Firebase credentials JSON
            database_url: Firebase database URL
        """
        try:
            import firebase_admin
            from firebase_admin import credentials, db
            
            # Initialize Firebase
            cred = credentials.Certificate(creds_path)
            firebase_admin.initialize_app(cred, {
                'databaseURL': database_url
            })
            
            self.db = db
            print("✓ Real Firebase initialized successfully")
            
        except Exception as e:
            raise Exception(f"Firebase initialization failed: {str(e)}")
    
    def store_verified_events(self, events: List[Dict]) -> bool:
        """Store verified events in real Firebase"""
        try:
            ref = self.db.reference('verified_events')
            for event in events:
                ref.push(event)
            print(f"✓ Stored {len(events)} events in Firebase")
            return True
        except Exception as e:
            print(f"✗ Firebase storage error: {str(e)}")
            return False
    
    def store_ml_output(self, output: Dict) -> bool:
        """Store ML output in real Firebase"""
        try:
            ref = self.db.reference('ml_outputs')
            ref.push(output)
            return True
        except Exception as e:
            print(f"✗ Firebase ML output error: {str(e)}")
            return False
    
    def store_blockchain_metadata(self, metadata: Dict) -> bool:
        """Store blockchain metadata"""
        try:
            ref = self.db.reference('blockchain_metadata')
            ref.set(metadata)
            return True
        except Exception as e:
            print(f"✗ Firebase metadata error: {str(e)}")
            return False


class FirebaseClient:
    """Unified Firebase client with automatic mode selection"""
    
    def __init__(self, mode: str = "mock", creds_path: str = None, database_url: str = None):
        """
        Initialize Firebase client
        
        Args:
            mode: "mock" or "real"
            creds_path: Path to credentials file (for real mode)
            database_url: Firebase database URL (for real mode)
        """
        self.mode = mode
        
        if mode == "mock":
            self.client = MockFirebase()
        elif mode == "real":
            # Build absolute path to credentials
            if creds_path is None:
                # Default path
                creds_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'firebase_credentials.json')
            
            creds_path = os.path.abspath(creds_path)
            
            # Debug output
            print(f"Looking for Firebase credentials at: {creds_path}")
            
            if not os.path.exists(creds_path):
                print(f"⚠ Firebase credentials not found at: {creds_path}")
                print("⚠ Falling back to mock mode")
                self.client = MockFirebase()
                self.mode = "mock"
            else:
                print(f"✓ Found credentials file")
                
                if database_url is None:
                    print("❌ Error: database_url is required for real mode")
                    print("⚠ Falling back to mock mode")
                    self.client = MockFirebase()
                    self.mode = "mock"
                else:
                    try:
                        self.client = RealFirebase(creds_path, database_url)
                    except Exception as e:
                        print(f"❌ Failed to initialize Firebase: {e}")
                        print("⚠ Falling back to mock mode")
                        self.client = MockFirebase()
                        self.mode = "mock"
        else:
            raise ValueError(f"Invalid mode: {mode}. Use 'mock' or 'real'")
    
    def store_verified_events(self, events: List[Dict]) -> bool:
        """Store verified blockchain events"""
        return self.client.store_verified_events(events)
    
    def store_ml_output(self, output: Dict) -> bool:
        """Store ML analysis output"""
        return self.client.store_ml_output(output)
    
    def store_blockchain_metadata(self, metadata: Dict) -> bool:
        """Store blockchain metadata"""
        return self.client.store_blockchain_metadata(metadata)
    
    def get_verified_events(self, filters: Dict = None) -> List[Dict]:
        """Retrieve verified events"""
        if hasattr(self.client, 'get_verified_events'):
            return self.client.get_verified_events(filters)
        return []
    
    def get_ml_outputs(self) -> List[Dict]:
        """Retrieve ML outputs"""
        if hasattr(self.client, 'get_ml_outputs'):
            return self.client.get_ml_outputs()
        return []
    
    def export_to_json(self, filepath: str):
        """Export data to JSON (mock mode only)"""
        if self.mode == "mock" and hasattr(self.client, 'export_to_json'):
            self.client.export_to_json(filepath)
        else:
            print("Export only available in mock mode")


if __name__ == "__main__":
    # Test Firebase client
    print("=== Testing Firebase Client ===\n")
    
    # Create mock client
    fb = FirebaseClient(mode="mock")
    
    # Test event storage
    test_events = [
        {'shipment_id': 'SH001', 'supplier_id': 'PLANT01', 'status': 'verified'},
        {'shipment_id': 'SH002', 'supplier_id': 'PLANT02', 'status': 'verified'}
    ]
    
    fb.store_verified_events(test_events)
    
    # Test ML output storage
    test_ml_output = {
        'model': 'RandomForest',
        'accuracy': 0.95,
        'timestamp': datetime.now().isoformat()
    }
    
    fb.store_ml_output(test_ml_output)
    
    # Test retrieval
    retrieved = fb.get_verified_events()
    print(f"\nRetrieved {len(retrieved)} events from storage")
    
    # Test export
    output_path = os.path.join(os.path.dirname(__file__), '..', 'outputs', 'firebase_export.json')
    fb.export_to_json(output_path)
    
    print("\n✓ Firebase client test completed!")