"""
Smart Contract Module for Supply Chain Automation
Implements automated compliance checking, penalties, and rewards
"""

import json
from datetime import datetime
from typing import Dict, List, Any, Tuple
from enum import Enum


class ContractStatus(Enum):
    """Contract execution status"""
    PENDING = "pending"
    EXECUTED = "executed"
    VIOLATED = "violated"
    EXPIRED = "expired"


class SmartContract:
    """
    Smart contract for supply chain automation
    Implements rules for compliance, penalties, and automated actions
    """
    
    def __init__(self, contract_id: str, supplier_id: str, terms: Dict):
        """
        Initialize smart contract
        
        Args:
            contract_id: Unique contract identifier
            supplier_id: Supplier/plant ID
            terms: Contract terms and conditions
        """
        self.contract_id = contract_id
        self.supplier_id = supplier_id
        self.terms = terms
        self.status = ContractStatus.PENDING
        self.creation_time = datetime.now().isoformat()
        self.execution_history = []
        self.violation_count = 0
        self.penalty_total = 0.0
        self.reward_total = 0.0
        
    def evaluate_shipment(self, shipment: Dict) -> Dict:
        """
        Evaluate a shipment against contract terms
        
        Args:
            shipment: Shipment data including delays, route deviation, etc.
            
        Returns:
            Dict with evaluation results
        """
        evaluation = {
            'timestamp': datetime.now().isoformat(),
            'shipment_id': shipment.get('shipment_id'),
            'compliant': True,
            'violations': [],
            'violation_details': {},
            'penalty': 0.0,
            'reward': 0.0,
            'actions_taken': []
        }
        
        # Check Delivery SLA (delay) compliance
        max_delay = self.terms.get('max_delay_days', 3)
        actual_delay = shipment.get('delay_days', 0)
        
        if actual_delay > max_delay:
            violation = {
                'type': 'DELIVERY_SLA_VIOLATION',
                'severity': 'HIGH' if actual_delay > max_delay * 2 else 'MEDIUM',
                'details': f"Delay of {actual_delay} days exceeds SLA limit of {max_delay} days",
                'parameter': 'Delivery SLA',
                'threshold': max_delay,
                'actual': actual_delay
            }
            evaluation['violations'].append(violation)
            evaluation['violation_details']['delivery_sla'] = True
            evaluation['compliant'] = False
            self.violation_count += 1
            
            # Calculate penalty
            penalty_per_day = self.terms.get('delay_penalty_per_day', 100.0)
            penalty = (actual_delay - max_delay) * penalty_per_day
            evaluation['penalty'] = penalty
            self.penalty_total += penalty
            evaluation['actions_taken'].append(f"Delivery SLA Penalty: ${penalty:.2f}")
        else:
            evaluation['violation_details']['delivery_sla'] = False
        
        # Check Route Integrity (route deviation) compliance
        max_route_deviation = self.terms.get('max_route_deviation', 0.3)
        actual_deviation = shipment.get('route_deviation', 0.0)
        
        if actual_deviation > max_route_deviation:
            violation = {
                'type': 'ROUTE_INTEGRITY_VIOLATION',
                'severity': 'HIGH' if actual_deviation > 0.7 else 'MEDIUM',
                'details': f"Route deviation of {actual_deviation:.2f} exceeds integrity limit of {max_route_deviation:.2f}",
                'parameter': 'Route Integrity',
                'threshold': max_route_deviation,
                'actual': actual_deviation
            }
            evaluation['violations'].append(violation)
            evaluation['violation_details']['route_integrity'] = True
            evaluation['compliant'] = False
            self.violation_count += 1
            
            # Calculate penalty
            penalty = self.terms.get('route_deviation_penalty', 500.0)
            evaluation['penalty'] += penalty
            self.penalty_total += penalty
            evaluation['actions_taken'].append(f"Route Integrity Penalty: ${penalty:.2f}")
        else:
            evaluation['violation_details']['route_integrity'] = False
        
        # Check Lifecycle Completeness
        # This would be tracked at shipment level, checking if event_type follows sequence
        event_type = shipment.get('event_type', '')
        lifecycle_complete = shipment.get('lifecycle_complete', True)  # Assume complete by default
        
        if not lifecycle_complete:
            violation = {
                'type': 'LIFECYCLE_COMPLETENESS_VIOLATION',
                'severity': 'MEDIUM',
                'details': f"Incomplete lifecycle - missing event transitions",
                'parameter': 'Lifecycle Completeness',
                'threshold': 'created → dispatched → in_transit → delivered',
                'actual': 'Incomplete'
            }
            evaluation['violations'].append(violation)
            evaluation['violation_details']['lifecycle_completeness'] = True
            evaluation['compliant'] = False
            self.violation_count += 1
            
            penalty = self.terms.get('lifecycle_penalty', 200.0)
            evaluation['penalty'] += penalty
            self.penalty_total += penalty
            evaluation['actions_taken'].append(f"Lifecycle Completeness Penalty: ${penalty:.2f}")
        else:
            evaluation['violation_details']['lifecycle_completeness'] = False
        
        # Check Cargo Priority Compliance (based on weight and service level)
        service_level = shipment.get('service_level', 'Standard')
        weight = shipment.get('weight', 0)
        priority_violated = shipment.get('priority_violated', False)  # Would be calculated elsewhere
        
        if priority_violated:
            violation = {
                'type': 'CARGO_PRIORITY_VIOLATION',
                'severity': 'MEDIUM',
                'details': f"Cargo priority rules violated for {service_level} service",
                'parameter': 'Cargo Priority Compliance',
                'threshold': 'Priority-based processing',
                'actual': 'Violated'
            }
            evaluation['violations'].append(violation)
            evaluation['violation_details']['cargo_priority'] = True
            evaluation['compliant'] = False
            self.violation_count += 1
            
            penalty = self.terms.get('priority_penalty', 150.0)
            evaluation['penalty'] += penalty
            self.penalty_total += penalty
            evaluation['actions_taken'].append(f"Cargo Priority Penalty: ${penalty:.2f}")
        else:
            evaluation['violation_details']['cargo_priority'] = False
        
        # Reward for perfect delivery (all parameters compliant)
        if evaluation['compliant']:
            reward = self.terms.get('on_time_reward', 50.0)
            evaluation['reward'] = reward
            self.reward_total += reward
            evaluation['actions_taken'].append(f"Perfect Compliance Reward: ${reward:.2f}")
        
        # Update status
        if not evaluation['compliant']:
            self.status = ContractStatus.VIOLATED
        
        # Record in history
        self.execution_history.append(evaluation)
        
        return evaluation
    
    def get_performance_summary(self) -> Dict:
        """
        Get supplier performance summary under this contract
        
        Returns:
            Dict with performance metrics
        """
        total_evaluations = len(self.execution_history)
        compliant_count = sum(1 for e in self.execution_history if e['compliant'])
        
        return {
            'contract_id': self.contract_id,
            'supplier_id': self.supplier_id,
            'status': self.status.value,
            'total_shipments_evaluated': total_evaluations,
            'compliant_shipments': compliant_count,
            'compliance_rate': compliant_count / total_evaluations if total_evaluations > 0 else 0,
            'violation_count': self.violation_count,
            'total_penalties': self.penalty_total,
            'total_rewards': self.reward_total,
            'net_financial_impact': self.reward_total - self.penalty_total,
            'creation_time': self.creation_time
        }
    
    def to_dict(self) -> Dict:
        """Convert contract to dictionary representation"""
        return {
            'contract_id': self.contract_id,
            'supplier_id': self.supplier_id,
            'terms': self.terms,
            'status': self.status.value,
            'creation_time': self.creation_time,
            'violation_count': self.violation_count,
            'penalty_total': self.penalty_total,
            'reward_total': self.reward_total,
            'execution_history': self.execution_history
        }


class ContractManager:
    """Manages multiple smart contracts"""
    
    def __init__(self):
        """Initialize contract manager"""
        self.contracts = {}
        
    def create_contract(self, supplier_id: str, terms: Dict) -> str:
        """
        Create a new smart contract for a supplier
        
        Args:
            supplier_id: Supplier ID
            terms: Contract terms
            
        Returns:
            str: Contract ID
        """
        contract_id = f"CONTRACT_{supplier_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        contract = SmartContract(contract_id, supplier_id, terms)
        self.contracts[contract_id] = contract
        return contract_id
    
    def evaluate_shipments(self, shipments: List[Dict]) -> List[Dict]:
        """
        Evaluate multiple shipments against their contracts
        
        Args:
            shipments: List of shipment data
            
        Returns:
            List of evaluation results
        """
        results = []
        
        for shipment in shipments:
            supplier_id = shipment.get('supplier_id')
            
            # Find active contract for supplier
            supplier_contracts = [c for c in self.contracts.values() 
                                if c.supplier_id == supplier_id]
            
            if supplier_contracts:
                # Use most recent contract
                contract = supplier_contracts[-1]
                result = contract.evaluate_shipment(shipment)
                result['contract_id'] = contract.contract_id
                results.append(result)
        
        return results
    
    def get_supplier_summary(self, supplier_id: str) -> Dict:
        """
        Get performance summary for a specific supplier
        
        Args:
            supplier_id: Supplier ID
            
        Returns:
            Dict with aggregated performance
        """
        supplier_contracts = [c for c in self.contracts.values() 
                            if c.supplier_id == supplier_id]
        
        if not supplier_contracts:
            return {'error': 'No contracts found for supplier'}
        
        summaries = [c.get_performance_summary() for c in supplier_contracts]
        
        # Aggregate across all contracts
        total_violations = sum(s['violation_count'] for s in summaries)
        total_penalties = sum(s['total_penalties'] for s in summaries)
        total_rewards = sum(s['total_rewards'] for s in summaries)
        total_shipments = sum(s['total_shipments_evaluated'] for s in summaries)
        compliant_shipments = sum(s['compliant_shipments'] for s in summaries)
        
        return {
            'supplier_id': supplier_id,
            'total_contracts': len(supplier_contracts),
            'total_shipments': total_shipments,
            'compliant_shipments': compliant_shipments,
            'compliance_rate': compliant_shipments / total_shipments if total_shipments > 0 else 0,
            'total_violations': total_violations,
            'total_penalties': total_penalties,
            'total_rewards': total_rewards,
            'net_financial_impact': total_rewards - total_penalties,
            'contracts': summaries
        }
    
    def export_contracts(self, filepath: str):
        """Export all contracts to JSON file"""
        contracts_data = {
            'export_timestamp': datetime.now().isoformat(),
            'total_contracts': len(self.contracts),
            'contracts': [c.to_dict() for c in self.contracts.values()]
        }
        
        with open(filepath, 'w') as f:
            json.dump(contracts_data, f, indent=2)
        
        print(f"✓ {len(self.contracts)} contracts exported to {filepath}")


# Standard contract templates
STANDARD_TERMS = {
    'STRICT': {
        'max_delay_days': 2,
        'max_route_deviation': 0.2,
        'delay_penalty_per_day': 200.0,
        'route_deviation_penalty': 1000.0,
        'lifecycle_penalty': 300.0,
        'priority_penalty': 250.0,
        'on_time_reward': 100.0
    },
    'MODERATE': {
        'max_delay_days': 3,
        'max_route_deviation': 0.3,
        'delay_penalty_per_day': 100.0,
        'route_deviation_penalty': 500.0,
        'lifecycle_penalty': 200.0,
        'priority_penalty': 150.0,
        'on_time_reward': 50.0
    },
    'LENIENT': {
        'max_delay_days': 5,
        'max_route_deviation': 0.5,
        'delay_penalty_per_day': 50.0,
        'route_deviation_penalty': 250.0,
        'lifecycle_penalty': 100.0,
        'priority_penalty': 75.0,
        'on_time_reward': 25.0
    }
}


if __name__ == "__main__":
    # Test smart contracts
    print("=== Testing Smart Contract System ===\n")
    
    # Create contract manager
    manager = ContractManager()
    
    # Create contracts for different suppliers
    contract1 = manager.create_contract('PLANT01', STANDARD_TERMS['STRICT'])
    contract2 = manager.create_contract('PLANT02', STANDARD_TERMS['MODERATE'])
    
    print(f"✓ Created contract {contract1} for PLANT01")
    print(f"✓ Created contract {contract2} for PLANT02")
    
    # Test shipments
    test_shipments = [
        {'shipment_id': 'SH001', 'supplier_id': 'PLANT01', 'delay_days': 1, 'route_deviation': 0.1},
        {'shipment_id': 'SH002', 'supplier_id': 'PLANT01', 'delay_days': 5, 'route_deviation': 0.6},
        {'shipment_id': 'SH003', 'supplier_id': 'PLANT02', 'delay_days': 2, 'route_deviation': 0.2},
    ]
    
    # Evaluate shipments
    print("\n=== Evaluating Shipments ===")
    results = manager.evaluate_shipments(test_shipments)
    
    for result in results:
        print(f"\nShipment {result['shipment_id']}:")
        print(f"  Compliant: {result['compliant']}")
        print(f"  Violations: {len(result['violations'])}")
        print(f"  Penalty: ${result['penalty']:.2f}")
        print(f"  Reward: ${result['reward']:.2f}")
    
    # Get supplier summary
    print("\n=== Supplier Performance Summary ===")
    summary = manager.get_supplier_summary('PLANT01')
    print(json.dumps(summary, indent=2))
    
    print("\n✓ Smart contract test completed!")
