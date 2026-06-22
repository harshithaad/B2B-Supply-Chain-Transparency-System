"""
Configuration file for Supply Chain Traceability System
"""

# Paths
DATA_PATH = "../data/"
OUTPUTS_PATH = "../outputs/"

# Blockchain Configuration
DIFFICULTY = 4  # Number of leading zeros required in hash
BLOCK_SIZE = 50  # Events per block

# Cryptography
HASH_ALGORITHM = "sha512"

# Firebase Configuration (real mode by default)
FIREBASE_MODE = "real"  # Options: "mock" or "real"
FIREBASE_CREDS_PATH = "../config/firebase_credentials.json"
FIREBASE_DATABASE_URL = "https://blockchain-fd323-default-rtdb.firebaseio.com/"

# ML Configuration
RANDOM_STATE = 42
TEST_SIZE = 0.2
N_ESTIMATORS = 100  # Random Forest trees
MAX_DEPTH = 10

# Anomaly Detection Thresholds
ANOMALY_THRESHOLD = 0.7  # Probability threshold for anomaly
HIGH_RISK_THRESHOLD = 0.6  # Supplier risk score threshold
MEDIUM_RISK_THRESHOLD = 0.3

# Event Schema Mapping
EVENT_TYPES = {
    'created': 0,
    'dispatched': 1,
    'in_transit': 2,
    'delivered': 3
}

# Temperature Simulation (for synthetic field)
TEMP_MIN = -5
TEMP_MAX = 35
TEMP_OPTIMAL_MIN = 5
TEMP_OPTIMAL_MAX = 25
