"""
Custom Blockchain Implementation for Supply Chain Traceability
Ensures immutability and cryptographic verification of events
"""

import json
from datetime import datetime
from typing import List, Dict, Any
from crypto_utils import CryptoUtils


class Block:
    """Represents a single block in the blockchain"""
    
    def __init__(self, index: int, events: List[Dict], previous_hash: str, timestamp: str = None):
        """
        Initialize a new block
        
        Args:
            index: Block number in the chain
            events: List of supply chain events in this block
            previous_hash: Hash of the previous block
            timestamp: Block creation timestamp (auto-generated if None)
        """
        self.index = index
        self.events = events
        self.previous_hash = previous_hash
        self.timestamp = timestamp or datetime.now().isoformat()
        self.hash = self._calculate_hash()
    
    def _calculate_hash(self) -> str:
        """Calculate the hash of this block"""
        block_data = {
            'index': self.index,
            'events': self.events,
            'previous_hash': self.previous_hash,
            'timestamp': self.timestamp
        }
        return CryptoUtils.compute_hash(block_data)
    
    def to_dict(self) -> Dict:
        """Convert block to dictionary representation"""
        return {
            'index': self.index,
            'events': self.events,
            'previous_hash': self.previous_hash,
            'timestamp': self.timestamp,
            'hash': self.hash,
            'event_count': len(self.events)
        }


class Blockchain:
    """Custom blockchain for supply chain event management"""
    
    def __init__(self, block_size: int = 50):
        """
        Initialize blockchain with genesis block
        
        Args:
            block_size: Maximum number of events per block
        """
        self.chain: List[Block] = []
        self.pending_events: List[Dict] = []
        self.block_size = block_size
        self.verified_events: List[Dict] = []
        
        # Create genesis block
        self._create_genesis_block()
    
    def _create_genesis_block(self):
        """Create the first block in the chain"""
        genesis_block = Block(
            index=0,
            events=[{
                'type': 'genesis',
                'message': 'Supply Chain Blockchain Initialized',
                'timestamp': datetime.now().isoformat()
            }],
            previous_hash='0' * 128  # SHA-512 produces 128 hex characters
        )
        self.chain.append(genesis_block)
        print(f"✓ Genesis block created: {genesis_block.hash[:32]}...")
    
    def add_event(self, event: Dict) -> str:
        """
        Add a supply chain event to pending events
        
        Args:
            event: Event dictionary with supply chain data
            
        Returns:
            str: Event hash for tracking
        """
        # Compute event hash for integrity
        event_hash = CryptoUtils.compute_event_hash(event)
        event['event_hash'] = event_hash
        event['added_to_chain'] = datetime.now().isoformat()
        
        self.pending_events.append(event)
        
        # Create new block if we've reached block size
        if len(self.pending_events) >= self.block_size:
            self._create_new_block()
        
        return event_hash
    
    def _create_new_block(self):
        """Create a new block from pending events"""
        if not self.pending_events:
            return None
        
        # Get events for this block
        events_for_block = self.pending_events[:self.block_size]
        
        # Create new block
        new_block = Block(
            index=len(self.chain),
            events=events_for_block,
            previous_hash=self.chain[-1].hash
        )
        
        self.chain.append(new_block)
        
        # Move events to verified list
        self.verified_events.extend(events_for_block)
        
        # Remove processed events from pending
        self.pending_events = self.pending_events[self.block_size:]
        
        print(f"✓ Block {new_block.index} created with {len(events_for_block)} events")
        return new_block
    
    def finalize_chain(self):
        """Create final block with any remaining pending events"""
        if self.pending_events:
            print(f"Finalizing chain with {len(self.pending_events)} pending events...")
            self._create_new_block()
    
    def verify_integrity(self) -> tuple:
        """
        Verify the integrity of the entire blockchain
        
        Returns:
            tuple: (is_valid: bool, details: dict)
        """
        print("\n=== Verifying Blockchain Integrity ===")
        
        is_valid, tampered_blocks = CryptoUtils.verify_chain_integrity(
            [block.to_dict() for block in self.chain]
        )
        
        details = {
            'is_valid': is_valid,
            'total_blocks': len(self.chain),
            'total_events': sum(len(block.events) for block in self.chain),
            'tampered_blocks': tampered_blocks
        }
        
        if is_valid:
            print(f"✓ Blockchain verified: {details['total_blocks']} blocks, {details['total_events']} events")
        else:
            print(f"✗ Blockchain integrity compromised: {len(tampered_blocks)} tampered blocks")
        
        return is_valid, details
    
    def get_verified_events(self) -> List[Dict]:
        """Get all verified events from the blockchain"""
        all_events = []
        for block in self.chain[1:]:  # Skip genesis block
            all_events.extend(block.events)
        return all_events
    
    def get_block(self, index: int) -> Block:
        """Get a specific block by index"""
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None
    
    def get_chain_summary(self) -> Dict:
        """Get summary statistics of the blockchain"""
        return {
            'total_blocks': len(self.chain),
            'total_events': sum(len(block.events) for block in self.chain),
            'pending_events': len(self.pending_events),
            'chain_length': len(self.chain),
            'latest_block_hash': self.chain[-1].hash if self.chain else None,
            'genesis_hash': self.chain[0].hash if self.chain else None
        }
    
    def export_chain(self, filepath: str):
        """Export blockchain to JSON file"""
        chain_data = {
            'metadata': {
                'export_timestamp': datetime.now().isoformat(),
                'total_blocks': len(self.chain),
                'block_size': self.block_size
            },
            'blocks': [block.to_dict() for block in self.chain]
        }
        
        with open(filepath, 'w') as f:
            json.dump(chain_data, f, indent=2)
        
        print(f"✓ Blockchain exported to {filepath}")


if __name__ == "__main__":
    # Test blockchain functionality
    print("=== Testing Blockchain Implementation ===\n")
    
    # Create blockchain
    bc = Blockchain(block_size=3)
    
    # Add test events
    test_events = [
        {'shipment_id': 'SH001', 'supplier_id': 'PLANT01', 'event_type': 'created'},
        {'shipment_id': 'SH002', 'supplier_id': 'PLANT02', 'event_type': 'dispatched'},
        {'shipment_id': 'SH003', 'supplier_id': 'PLANT01', 'event_type': 'in_transit'},
        {'shipment_id': 'SH004', 'supplier_id': 'PLANT03', 'event_type': 'delivered'},
        {'shipment_id': 'SH005', 'supplier_id': 'PLANT02', 'event_type': 'created'},
    ]
    
    print("Adding test events...")
    for event in test_events:
        event_hash = bc.add_event(event)
        print(f"  Event {event['shipment_id']}: {event_hash[:16]}...")
    
    # Finalize
    bc.finalize_chain()
    
    # Verify integrity
    is_valid, details = bc.verify_integrity()
    
    # Summary
    print(f"\n=== Chain Summary ===")
    summary = bc.get_chain_summary()
    for key, value in summary.items():
        print(f"{key}: {value}")
    
    print("\n✓ Blockchain test completed!")
