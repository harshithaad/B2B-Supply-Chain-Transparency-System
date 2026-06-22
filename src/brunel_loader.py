"""
Brunel Supply Chain Dataset Loader and Event Mapper
Loads the Excel dataset and maps to unified event schema
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'config'))
from config import *


class BrunelLoader:
    """Load and preprocess Brunel supply chain dataset"""
    
    def __init__(self, filepath: str):
        """
        Initialize loader with dataset path
        
        Args:
            filepath: Path to Brunel Excel file
        """
        self.filepath = filepath
        self.order_list = None
        self.freight_rates = None
        self.plant_ports = None
        self.datasets = {}
        
    def load_all_sheets(self):
        """Load all sheets from Excel file"""
        print("=== Loading Brunel Dataset ===")
        
        excel_file = pd.ExcelFile(self.filepath)
        
        for sheet in excel_file.sheet_names:
            self.datasets[sheet] = pd.read_excel(excel_file, sheet_name=sheet)
            print(f"✓ Loaded {sheet}: {self.datasets[sheet].shape[0]} rows")
        
        # Store primary sheets
        self.order_list = self.datasets['OrderList']
        self.freight_rates = self.datasets.get('FreightRates')
        self.plant_ports = self.datasets.get('PlantPorts')
        
        return self.datasets
    
    def get_order_list(self) -> pd.DataFrame:
        """Get the main order list dataframe"""
        if self.order_list is None:
            self.load_all_sheets()
        return self.order_list
    
    def get_statistics(self) -> Dict:
        """Get dataset statistics"""
        if self.order_list is None:
            self.load_all_sheets()
        
        stats = {
            'total_orders': len(self.order_list),
            'unique_plants': self.order_list['Plant Code'].nunique(),
            'unique_customers': self.order_list['Customer'].nunique(),
            'unique_products': self.order_list['Product ID'].nunique(),
            'date_range': (
                self.order_list['Order Date'].min(),
                self.order_list['Order Date'].max()
            ),
            'total_weight': self.order_list['Weight'].sum(),
            'orders_with_delays': len(self.order_list[self.order_list['Ship Late Day count'] > 0]),
            'orders_shipped_early': len(self.order_list[self.order_list['Ship ahead day count'] > 0])
        }
        
        return stats


class EventMapper:
    """Map Brunel orders to unified supply chain event schema"""
    
    def __init__(self, loader: BrunelLoader):
        """
        Initialize mapper with loaded data
        
        Args:
            loader: BrunelLoader instance with loaded data
        """
        self.loader = loader
        self.order_list = loader.get_order_list()
    
    def calculate_route_deviation(self, row: pd.Series) -> float:
        """
        Calculate route deviation score (0-1)
        
        Args:
            row: Order row
            
        Returns:
            float: Route deviation score
        """
        # Use combination of transit time vs expected and ports
        expected_tpt = row['TPT']
        
        # If ship late, assume route deviation occurred
        if row['Ship Late Day count'] > 0:
            deviation = min(row['Ship Late Day count'] / expected_tpt, 1.0) * 0.7
            deviation += np.random.uniform(0, 0.3)
        else:
            deviation = np.random.uniform(0, 0.2)
        
        return np.clip(deviation, 0, 1)
    
    def map_to_events(self) -> List[Dict]:
        """
        Map Brunel orders to supply chain events
        
        Returns:
            List of event dictionaries in unified schema
        """
        print("\n=== Mapping Brunel Orders to Events ===")
        
        events = []
        
        for idx, row in self.order_list.iterrows():
            # Generate multiple events per order (lifecycle)
            order_date = row['Order Date']
            
            # Calculate timestamps for different events
            # 1. ORDER CREATED
            created_event = {
                'shipment_id': str(int(row['Order ID'])),
                'supplier_id': row['Plant Code'],
                'event_type': 'created',
                'timestamp': order_date.isoformat(),
                'route_id': f"{row['Origin Port']}-{row['Destination Port']}",
                'origin_port': row['Origin Port'],
                'destination_port': row['Destination Port'],
                'delay_days': 0,
                'location': row['Origin Port'],
                'carrier': row['Carrier'],
                'service_level': row['Service Level'],
                'weight': row['Weight'],
                'quantity': row['Unit quantity'],
                'customer': row['Customer'],
                'product_id': str(row['Product ID']),
                'route_deviation': 0.0
            }
            events.append(created_event)
            
            # 2. DISPATCHED (account for ship ahead)
            dispatch_date = order_date + timedelta(days=int(row['Ship ahead day count']))
            dispatched_event = created_event.copy()
            dispatched_event.update({
                'event_type': 'dispatched',
                'timestamp': dispatch_date.isoformat(),
                'delay_days': 0
            })
            events.append(dispatched_event)
            
            # 3. IN-TRANSIT
            transit_date = dispatch_date + timedelta(days=row['TPT'] // 2)
            route_dev = self.calculate_route_deviation(row)
            in_transit_event = created_event.copy()
            in_transit_event.update({
                'event_type': 'in_transit',
                'timestamp': transit_date.isoformat(),
                'location': f"En route",
                'delay_days': 0,
                'route_deviation': route_dev
            })
            events.append(in_transit_event)
            
            # 4. DELIVERED (account for delays)
            delivery_date = dispatch_date + timedelta(days=row['TPT'] + int(row['Ship Late Day count']))
            delivered_event = created_event.copy()
            delivered_event.update({
                'event_type': 'delivered',
                'timestamp': delivery_date.isoformat(),
                'location': row['Destination Port'],
                'delay_days': int(row['Ship Late Day count']),
                'route_deviation': route_dev
            })
            events.append(delivered_event)
            
            if (idx + 1) % 1000 == 0:
                print(f"  Processed {idx + 1}/{len(self.order_list)} orders...")
        
        print(f"✓ Mapped {len(self.order_list)} orders to {len(events)} events")
        
        return events
    
    def create_event_dataframe(self, events: List[Dict]) -> pd.DataFrame:
        """
        Convert events list to DataFrame
        
        Args:
            events: List of event dictionaries
            
        Returns:
            DataFrame with all events
        """
        df = pd.DataFrame(events)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df


if __name__ == "__main__":
    # Test loader and mapper
    print("=== Testing Brunel Loader and Mapper ===\n")
    
    # Load dataset
    filepath = '/mnt/user-data/uploads/Supply_chain_logisitcs_problem__1_.xlsx'
    loader = BrunelLoader(filepath)
    loader.load_all_sheets()
    
    # Get statistics
    print("\n=== Dataset Statistics ===")
    stats = loader.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    # Test mapper
    mapper = EventMapper(loader)
    events = mapper.map_to_events()
    
    print(f"\n=== Sample Events ===")
    for i, event in enumerate(events[:3]):
        print(f"\nEvent {i+1}:")
        for key, value in event.items():
            print(f"  {key}: {value}")
    
    print("\n✓ Loader and Mapper test completed!")
