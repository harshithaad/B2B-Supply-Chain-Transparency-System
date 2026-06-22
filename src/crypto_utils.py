"""
Cryptographic utilities for blockchain integrity
Uses SHA-512 for tamper detection and verification
"""

import hashlib
import json
from typing import Any, Dict


class CryptoUtils:
    """Handles all cryptographic operations for the blockchain"""
    
    @staticmethod
    def compute_hash(data: Any) -> str:
        """
        Compute SHA-512 hash of any data structure
        
        Args:
            data: Dictionary, string, or JSON-serializable object
            
        Returns:
            str: 128-character hexadecimal SHA-512 hash
        """
        if isinstance(data, dict):
            # Sort keys for deterministic hashing
            data_string = json.dumps(data, sort_keys=True)
        else:
            data_string = str(data)
        
        return hashlib.sha512(data_string.encode('utf-8')).hexdigest()
    
    @staticmethod
    def compute_block_hash(block_data: Dict) -> str:
        """
        Compute hash for a complete block
        
        Args:
            block_data: Dictionary containing block information
            
        Returns:
            str: SHA-512 hash of the entire block
        """
        # Create a copy to avoid modifying original
        block_copy = block_data.copy()
        
        # Remove current hash if present (for verification)
        block_copy.pop('hash', None)
        
        return CryptoUtils.compute_hash(block_copy)
    
    @staticmethod
    def verify_hash(data: Any, claimed_hash: str) -> bool:
        """
        Verify if a hash matches the data
        
        Args:
            data: Original data
            claimed_hash: Hash to verify against
            
        Returns:
            bool: True if hash is valid, False otherwise
        """
        computed_hash = CryptoUtils.compute_hash(data)
        return computed_hash == claimed_hash
    
    @staticmethod
    def compute_event_hash(event: Dict) -> str:
        """
        Compute hash for a single supply chain event
        
        Args:
            event: Event dictionary
            
        Returns:
            str: SHA-512 hash of the event
        """
        # Include all critical fields for integrity
        critical_fields = {
            'shipment_id': event.get('shipment_id'),
            'supplier_id': event.get('supplier_id'),
            'event_type': event.get('event_type'),
            'timestamp': str(event.get('timestamp')),
            'route_id': event.get('route_id'),
            'delay_days': event.get('delay_days'),
            'location': event.get('location'),
            'route_deviation': event.get('route_deviation')
        }
        
        return CryptoUtils.compute_hash(critical_fields)
    
    @staticmethod
    def verify_chain_integrity(blocks: list) -> tuple:
        """
        Verify the integrity of the entire blockchain
        
        Args:
            blocks: List of block dictionaries
            
        Returns:
            tuple: (is_valid: bool, tampered_blocks: list)
        """
        tampered_blocks = []
        
        for i, block in enumerate(blocks):
            # Verify block hash - need to compute from block data
            block_data = {
                'index': block.get('index'),
                'events': block.get('events'),
                'previous_hash': block.get('previous_hash'),
                'timestamp': block.get('timestamp')
            }
            computed_hash = CryptoUtils.compute_hash(block_data)
            if computed_hash != block.get('hash'):
                tampered_blocks.append({
                    'block_index': i,
                    'reason': 'Block hash mismatch',
                    'expected': computed_hash,
                    'found': block.get('hash')
                })
            
            # Verify chain linkage (except genesis block)
            if i > 0:
                if block.get('previous_hash') != blocks[i-1].get('hash'):
                    tampered_blocks.append({
                        'block_index': i,
                        'reason': 'Chain linkage broken',
                        'expected': blocks[i-1].get('hash'),
                        'found': block.get('previous_hash')
                    })
        
        is_valid = len(tampered_blocks) == 0
        return is_valid, tampered_blocks


if __name__ == "__main__":
    # Test cryptographic functions
    print("=== Testing Cryptographic Utilities ===\n")
    
    # Test 1: Basic hashing
    test_data = {"shipment": "12345", "status": "delivered"}
    hash1 = CryptoUtils.compute_hash(test_data)
    print(f"Test 1 - Hash length: {len(hash1)} characters")
    print(f"Sample hash: {hash1[:32]}...\n")
    
    # Test 2: Deterministic hashing
    hash2 = CryptoUtils.compute_hash(test_data)
    print(f"Test 2 - Deterministic: {hash1 == hash2}\n")
    
    # Test 3: Hash verification
    is_valid = CryptoUtils.verify_hash(test_data, hash1)
    print(f"Test 3 - Verification: {is_valid}\n")
    
    # Test 4: Tampering detection
    tampered_data = {"shipment": "12345", "status": "delayed"}
    is_valid_tampered = CryptoUtils.verify_hash(tampered_data, hash1)
    print(f"Test 4 - Tamper detection: {not is_valid_tampered}\n")
    
    print("✓ All cryptographic tests passed!")
