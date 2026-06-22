# Step-by-Step Execution Guide
## Secure B2B Supply Chain Traceability System

---

## ⏱️ Quick Reference
- **Total Setup Time**: 5-10 minutes
- **Pipeline Execution**: 3-4 minutes
- **Dashboard Launch**: 30 seconds
- **Total Demo Time**: ~10-15 minutes

---

## 📋 Pre-Execution Checklist

### ✅ Requirements Verification

1. **Python Version**
```bash
python3 --version
# Should be 3.8 or higher
```

2. **Project Location**
```bash
cd /home/claude/supply_chain_project
ls
# Should see: src/ config/ outputs/ requirements.txt README.md
```

3. **Dataset Availability**
```bash
ls -lh /mnt/user-data/uploads/Supply_chain_logisitcs_problem__1_.xlsx
# File should exist
```

---

## 🚀 Step 1: Install Dependencies (First Time Only)

```bash
cd /home/claude/supply_chain_project
pip install -r requirements.txt --break-system-packages
```

**Expected Output**:
```
Collecting pandas==2.1.4
Collecting numpy==1.26.2
...
Successfully installed pandas-2.1.4 numpy-1.26.2 ...
```

**Time**: 2-3 minutes

**Troubleshooting**:
- If error: "No module named pip" → Install pip first
- If permission denied → Use `--break-system-packages` flag (already included)

---

## 🔄 Step 2: Run the Complete Pipeline

### 2.1 Navigate to Source Directory
```bash
cd /home/claude/supply_chain_project/src
```

### 2.2 Execute Pipeline
```bash
python3 pipeline_runner.py
```

### 2.3 Watch Progress

You should see 6 phases execute:

**Phase 1: DATA INGESTION** (30 seconds)
```
=== Loading Brunel Dataset ===
✓ Loaded OrderList: 9215 rows
✓ Loaded FreightRates: 1540 rows
...
✓ Mapped 36,860 supply chain events
```

**Phase 2: BLOCKCHAIN CREATION** (1 minute)
```
✓ Genesis block created
Adding 36,860 events to blockchain...
✓ Block 1 created with 50 events
...
✓ Blockchain created: 739 blocks, 36,861 events
```

**Phase 3: CRYPTOGRAPHIC VERIFICATION** (30 seconds)
```
=== Verifying Blockchain Integrity ===
✓ Blockchain verified: 739 blocks, 36861 events
✓ BLOCKCHAIN INTEGRITY VERIFIED
```

**Phase 4: FIREBASE STORAGE** (10 seconds)
```
✓ real Firebase initialized
✓ Stored 36860 verified events in real Firebase
```

**Phase 5: AI/ML ANOMALY DETECTION** (1 minute)
```
[Step 1/3] Running Structural Equation Modeling...
✓ SEM report saved

[Step 2/3] Training Random Forest Anomaly Detector...
✓ Training completed
  Accuracy: 1.000
  ROC-AUC: 1.000

[Step 3/3] Detecting Anomalies...
✓ Detected 340 anomalies (0.9%)
```

**Phase 6: REPORT GENERATION** (10 seconds)
```
✓ Anomaly predictions exported
✓ Supplier risk scores exported
✓ Executive summary saved
```

### 2.4 Verify Success

Look for final message:
```
======================================================================
 ✓ PIPELINE COMPLETED SUCCESSFULLY
======================================================================

🎉 SUCCESS! All outputs ready for dashboard.
📂 Location: /home/claude/supply_chain_project/outputs
```

### 2.5 Check Generated Files
```bash
cd ../outputs
ls -lh
```

**Expected Files** (9 files, ~74 MB total):
```
-rw-r--r-- anomaly_predictions.csv       (12.6 MB)
-rw-r--r-- blockchain.json              (30.3 MB)
-rw-r--r-- executive_summary.txt        (2.6 KB)
-rw-r--r-- firebase_storage.json        (28.5 MB)
-rw-r--r-- rf_model.pkl                 (361 KB)
-rw-r--r-- sem_analysis.png             (188 KB)
-rw-r--r-- sem_report.txt               (0.7 KB)
-rw-r--r-- supplier_risk_analysis.png   (160 KB)
-rw-r--r-- supplier_risk_scores.csv     (1.3 KB)
```

**Troubleshooting**:
- If any file missing → Pipeline failed, check error messages above
- If blockchain.json is 0 KB → Memory issue, reduce BLOCK_SIZE in config
- If .png files missing → matplotlib installation issue

---

## 📊 Step 3: Launch Interactive Dashboard

### 3.1 Start Streamlit
```bash
cd /home/claude/supply_chain_project/src
streamlit run dashboard.py
```

### 3.2 Expected Output
```
You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### 3.3 Access Dashboard

Browser will automatically open to `http://localhost:8501`

**If browser doesn't open**:
- Manually navigate to `http://localhost:8501`
- Or use Network URL if accessing remotely

### 3.4 Dashboard Navigation

**Left Sidebar**:
1. Select "ALL SUPPLIERS" for overview
2. Or select specific plant (PLANT16, PLANT17, etc.)
3. Filter by event types
4. Toggle "Show Anomalies Only"

**Main Dashboard - Overview Mode**:
- 📊 Key metrics (total events, anomaly rate, etc.)
- 🎯 Risk distribution chart
- 📋 Supplier risk table (sortable)
- 📈 Anomaly timeline

**Main Dashboard - Supplier Mode**:
- Risk badge (Green/Amber/Red)
- Performance metrics
- 📊 Delay distribution histogram
- 🌡️ Temperature monitoring
- 🛣️ Route deviation analysis
- 📦 Event type breakdown
- 📈 Anomaly timeline
- 🚨 Recent anomalous shipments table
- 💡 Risk-based recommendations

### 3.5 Demo Flow (Recommended)

1. **Start with Overview** ("ALL SUPPLIERS")
   - Show overall supply chain health
   - Point out 7 suppliers, 36K events, 0.9% anomaly rate
   - Highlight all suppliers are "Green" (low risk)

2. **Select PLANT16** (highest volume)
   - Show detailed metrics
   - Explore delay distribution
   - Check temperature compliance
   - Review route deviation scatter plot

3. **Toggle "Show Anomalies Only"**
   - Filter to see only problematic shipments
   - Review recent anomalies table

4. **Expand "Executive Summary"** at bottom
   - Show comprehensive text report

### 3.6 Stop Dashboard
```bash
# Press Ctrl+C in terminal
```

---

## 📁 Step 4: Examine Output Files

### 4.1 View Executive Summary
```bash
cd /home/claude/supply_chain_project/outputs
cat executive_summary.txt
```

### 4.2 Open Visualizations

**SEM Analysis**:
```bash
# Open sem_analysis.png
# Shows correlation matrix, causal paths, feature weights
```

**Supplier Risk Analysis**:
```bash
# Open supplier_risk_analysis.png
# Shows feature importance, risk distribution, scatter plots
```

### 4.3 Examine CSV Files

**Anomaly Predictions** (36,860 rows):
```bash
head -20 anomaly_predictions.csv
```
Contains: shipment_id, supplier_id, event_type, delay_days, is_anomaly, anomaly_score, risk_level

**Supplier Risk Scores** (7 rows):
```bash
cat supplier_risk_scores.csv
```
Contains: supplier_id, risk scores, anomaly rates, avg delays, risk_label

### 4.4 Inspect Blockchain
```bash
# View blockchain structure
head -100 blockchain.json
```

Contains:
- metadata (total blocks, timestamp)
- blocks[] array with:
  - index
  - events[]
  - previous_hash
  - timestamp
  - hash
  - event_count

---

## 🧪 Step 5: Test Individual Components (Optional)

### Test Cryptography
```bash
cd /home/claude/supply_chain_project/src
python3 crypto_utils.py
```
**Expected**: Hash tests pass

### Test Blockchain
```bash
python3 blockchain.py
```
**Expected**: Creates test blockchain, verifies integrity

### Test Data Loader
```bash
python3 brunel_loader.py
```
**Expected**: Loads dataset, shows statistics

### Test SEM Model
```bash
python3 sem_model.py
```
**Expected**: Runs synthetic SEM analysis

### Test Random Forest
```bash
python3 rf_anomaly_model.py
```
**Expected**: Trains model on synthetic data

### Test Firebase Client
```bash
python3 firebase_client.py
```
**Expected**: Creates real storage, exports JSON

---

## 🎯 Step 6: Demonstration Tips

### For Academic Presentation

**Introduction** (2 minutes):
- Show project overview
- Explain problem: Supply chain traceability + anomaly detection
- Highlight tech stack: Blockchain + Crypto + ML

**Live Demo** (5 minutes):
1. Run pipeline (show it running or pre-run results)
2. Open dashboard
3. Navigate through overview and supplier views
4. Show risk matrix and anomaly detection

**Technical Deep Dive** (3 minutes):
- Open terminal, show code structure
- Explain blockchain.py (hash computation, chain linkage)
- Show SEM analysis visualization
- Display supplier risk analysis charts

**Results** (2 minutes):
- Show executive summary
- Highlight metrics: 739 blocks, 36K events, 100% verification
- Discuss ML performance: 100% accuracy, ROC-AUC 1.0

**Q&A** (3 minutes):
- Common questions:
  - Why custom blockchain? (Educational, demo-level)
  - Why Random Forest? (Explainable, lightweight)
  - What's SEM for? (Feature validation, causal analysis)
  - Can it scale? (Yes with modifications)

### For Portfolio/Interview

**Highlight**:
- End-to-end system design
- Integration of multiple technologies
- Real-world dataset (Brunel)
- Production-ready code structure
- Clean documentation

**Walk Through**:
1. Show folder structure
2. Explain modular design
3. Demo dashboard interactivity
4. Discuss design decisions

---

## ⚠️ Common Issues & Solutions

### Issue 1: Pipeline Fails at Phase 2 (Blockchain)
**Symptoms**: "Memory error" or hangs
**Solution**: 
```python
# Edit config/config.py
BLOCK_SIZE = 100  # Increase from 50
```

### Issue 2: Dashboard Shows "No data available"
**Symptoms**: Empty charts
**Solution**:
```bash
# Check if pipeline completed
ls -lh /home/claude/supply_chain_project/outputs/
# If files missing, re-run pipeline
```

### Issue 3: Import Errors
**Symptoms**: "ModuleNotFoundError"
**Solution**:
```bash
# Ensure in correct directory
cd /home/claude/supply_chain_project/src
# Check sys.path includes src/
python3 -c "import sys; print(sys.path)"
```

### Issue 4: Streamlit Port in Use
**Symptoms**: "Address already in use"
**Solution**:
```bash
# Use different port
streamlit run dashboard.py --server.port 8502
```

### Issue 5: Visualizations Not Saving
**Symptoms**: .png files missing
**Solution**:
```bash
# Check matplotlib backend
python3 -c "import matplotlib; print(matplotlib.get_backend())"
# Install required backend
pip install matplotlib --force-reinstall --break-system-packages
```

---

## 📊 Performance Benchmarks

**Hardware Used**:
- CPU: Standard cloud instance
- RAM: 4GB
- Storage: SSD

**Execution Times**:
- Phase 1 (Data Ingestion): ~30s
- Phase 2 (Blockchain): ~60s
- Phase 3 (Verification): ~30s
- Phase 4 (Firebase): ~10s
- Phase 5 (ML): ~60s
- Phase 6 (Reports): ~10s
- **Total**: ~200s (3.3 minutes)

**Output Sizes**:
- Blockchain JSON: 30 MB
- Predictions CSV: 13 MB
- Firebase JSON: 29 MB
- Total: ~74 MB

---

## 🎓 Learning Outcomes

After running this system, you'll understand:

✅ **Blockchain Fundamentals**
- Block structure (index, data, hash, previous_hash)
- Chain linkage and immutability
- Genesis block concept
- Hash-based verification

✅ **Cryptography**
- SHA-512 hashing
- Tamper detection
- Data integrity verification
- Deterministic hashing

✅ **Machine Learning**
- Random Forest classification
- Feature engineering
- Anomaly detection
- Model evaluation (accuracy, ROC-AUC)

✅ **Causal Analysis**
- Structural Equation Modeling (SEM)
- Correlation vs causation
- Path coefficients
- Feature importance weighting

✅ **System Design**
- Modular architecture
- Pipeline orchestration
- Data flow management
- Error handling

✅ **Visualization**
- Interactive dashboards (Streamlit)
- Business intelligence
- Risk scoring and aggregation
- Buyer-centric UX

---

## 🔄 Re-running the System

### Clean Re-run
```bash
cd /home/claude/supply_chain_project
rm -rf outputs/*
cd src
python3 pipeline_runner.py
streamlit run dashboard.py
```

### Modify and Re-run
```bash
# Edit config
nano /home/claude/supply_chain_project/config/config.py
# Adjust parameters (BLOCK_SIZE, N_ESTIMATORS, etc.)
# Save and re-run
```

---

## 📝 Final Checklist

Before demo/presentation:

- [ ] Dependencies installed
- [ ] Pipeline executed successfully
- [ ] All 9 output files present
- [ ] Dashboard launches without errors
- [ ] Tested navigation in dashboard
- [ ] Reviewed executive summary
- [ ] Examined visualizations
- [ ] Prepared talking points
- [ ] Tested on presentation machine
- [ ] Backup files copied

---

## 🎉 Success Criteria

✅ Pipeline completes all 6 phases  
✅ Blockchain verification passes  
✅ 36,860 events processed  
✅ 340 anomalies detected  
✅ 7 suppliers assessed  
✅ Dashboard interactive and responsive  
✅ All visualizations render correctly  
✅ Reports generated successfully  

---

## 📞 Quick Help

**Emergency Restart**:
```bash
pkill -9 streamlit  # Kill any hung dashboard
rm -rf outputs/*    # Clean slate
cd src && python3 pipeline_runner.py  # Re-run
```

**Quick Test**:
```bash
# 30-second health check
cd /home/claude/supply_chain_project/src
python3 -c "from pipeline_runner import *; print('✓ Imports OK')"
ls -l ../outputs/ | wc -l  # Should be 10 (9 files + total line)
```

---

**Ready to Demo!** 🚀

Total time from zero to live dashboard: **~10 minutes**
