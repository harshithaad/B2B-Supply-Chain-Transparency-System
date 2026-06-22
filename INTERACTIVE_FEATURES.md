# INTERACTIVE DASHBOARD ENHANCEMENTS

## New Features Summary

### 1. Clickable Risk Badges 🎯
**Location**: Risk Analytics Tab → Supplier Risk Matrix

**What Changed:**
- Risk summary section now shows expandable panels for each risk level (Red/Amber/Green)
- Click on any risk level to see ALL suppliers in that category
- Each supplier is a clickable button showing:
  - Supplier ID
  - Number of violations
  - Risk score
- Clicking a supplier button immediately filters the entire dashboard to that supplier

**How to Use:**
1. Go to "Risk Analytics" tab
2. Look at the right panel "Risk Summary (Click to View)"
3. Expand any risk level (Red, Amber, or Green)
4. Click on any supplier button
5. Dashboard instantly filters to show only that supplier across ALL tabs

---

### 2. Supplier-Filtered Dashboard 📊

**What Changed:**
- When you select a supplier (via sidebar OR clickable risk badge), ALL three tabs filter to that supplier:
  - **Risk Analytics**: Shows only that supplier's performance
  - **Smart Contracts**: Shows only that supplier's contract details
  - **Executive Summary**: Shows supplier-specific insights and recommendations

**Previously:** Tabs showed all suppliers regardless of selection

**Now:** Complete supplier-specific view across the entire dashboard

---

### 3. Enhanced Smart Contract Parameters 📜

**Location**: Smart Contracts Tab

**What Changed:**

#### Detailed Contract Parameters Section
Shows 5 comprehensive compliance rules:

**1. Delivery SLA Violations ⏰**
- Maximum allowed delay (varies by contract type)
- Penalty per excess day
- Current violation count for selected supplier

**2. Route Integrity Violations 🛣️**
- Maximum route deviation threshold (0-1 scale)
- Penalty amount
- Current violation count

**3. Lifecycle Completeness 🔄**
- Required sequence: created → dispatched → in_transit → delivered
- Penalty for incomplete lifecycle
- Monitors missing events and out-of-sequence transitions

**4. Cargo Priority Compliance 📊**
- High-priority cargo processed first
- Service level adherence (Express, Priority, Standard)
- Weight-based prioritization rules

**5. Daily Plant Capacity Constraints 🏭**
- Monitors plant capacity limits
- Prevents overloading
- *Currently monitored (penalties under review)*

#### Violation Breakdown (Supplier View)
When a specific supplier is selected, shows:
- Count of each violation type
- Clear 4-column metrics display
- Easy identification of problem areas

---

### 4. Supplier-Specific Executive Summary 📄

**Location**: Executive Summary Tab

**What Changed:**

#### When "ALL SUPPLIERS" is selected:
- Shows original overall executive summary text

#### When a specific supplier is selected:
Shows comprehensive supplier report including:

**Performance Overview:**
- Risk Level badge
- Total shipments
- Total violations with percentage rate

**Key Performance Indicators:**
- Average and maximum delivery delay
- On-time delivery percentage
- Route deviation metrics
- Overall risk assessment

**Tailored Recommendations:**
- **Red Risk Suppliers**: Urgent action plan with 48-hour timeline
- **Amber Risk Suppliers**: Enhanced monitoring plan with 2-week timeline
- **Green Risk Suppliers**: Maintenance plan with recognition

---

## User Workflows

### Workflow 1: Investigate High-Risk Suppliers
1. Go to Risk Analytics tab
2. Expand "Red Risk" section
3. Click on any red-flagged supplier
4. View their violations in Risk Analytics
5. Switch to Smart Contracts tab to see specific violation types
6. Switch to Executive Summary for action plan

### Workflow 2: Review Specific Supplier
1. Use sidebar dropdown to select supplier
2. All tabs automatically filter
3. Review performance across all dimensions
4. Check contract compliance details
5. Read tailored recommendations

### Workflow 3: Compare Suppliers
1. Select Supplier A from sidebar
2. Note their metrics
3. Select Supplier B from sidebar
4. Compare metrics
5. Make informed sourcing decisions

---

## Technical Implementation

### Session State Management
- Uses `st.session_state.selected_supplier` to maintain selection across tabs
- Clicking risk badge updates session state and triggers dashboard refresh
- Sidebar selection syncs with session state

### Data Filtering
- All functions now accept `selected_supplier` parameter
- Smart filtering logic: `'ALL SUPPLIERS'` vs specific supplier ID
- Consistent filtering across predictions and supplier_risk dataframes

### Smart Contract Enhancements
- New violation types added to `smart_contract.py`:
  - `DELIVERY_SLA_VIOLATION` (replaces DELAY_VIOLATION)
  - `ROUTE_INTEGRITY_VIOLATION` (replaces ROUTE_VIOLATION)
  - `LIFECYCLE_COMPLETENESS_VIOLATION` (new)
  - `CARGO_PRIORITY_VIOLATION` (new)
- Each violation includes detailed parameters and thresholds
- Violation details dictionary for easy filtering

---

## Contract Parameter Details

### Updated Contract Terms

**STRICT Contract** (High Risk):
```python
{
    'max_delay_days': 2,
    'max_route_deviation': 0.2,
    'delay_penalty_per_day': 200.0,
    'route_deviation_penalty': 1000.0,
    'lifecycle_penalty': 300.0,
    'priority_penalty': 250.0,
    'on_time_reward': 100.0
}
```

**MODERATE Contract** (Medium Risk):
```python
{
    'max_delay_days': 3,
    'max_route_deviation': 0.3,
    'delay_penalty_per_day': 100.0,
    'route_deviation_penalty': 500.0,
    'lifecycle_penalty': 200.0,
    'priority_penalty': 150.0,
    'on_time_reward': 50.0
}
```

**LENIENT Contract** (Low Risk):
```python
{
    'max_delay_days': 5,
    'max_route_deviation': 0.5,
    'delay_penalty_per_day': 50.0,
    'route_deviation_penalty': 250.0,
    'lifecycle_penalty': 100.0,
    'priority_penalty': 75.0,
    'on_time_reward': 25.0
}
```

---

## Files Modified

1. **src/dashboard.py** (Major changes)
   - Added session state management
   - Made risk badges clickable with supplier buttons
   - Updated all tab functions to accept supplier parameter
   - Added supplier filtering throughout
   - Created `display_executive_summary_tab()` function
   - Enhanced Smart Contracts tab with detailed parameters

2. **src/smart_contract.py**
   - Enhanced `evaluate_shipment()` method
   - Added detailed violation tracking
   - Added `violation_details` dictionary
   - Updated contract templates with new penalty types
   - Added parameter metadata to violations

---

## Screenshots Guide

### Before:
- Risk badges were static text
- Tabs showed all suppliers always
- Smart contracts showed only basic terms
- Executive summary was generic text

### After:
- Risk badges are expandable with clickable supplier buttons
- All tabs filter by selected supplier
- Smart contracts show 5 detailed parameters with violation counts
- Executive summary provides supplier-specific insights and action plans

---

## Future Enhancement Ideas

1. **Capacity Monitoring**
   - Add actual plant capacity tracking
   - Implement daily capacity constraints
   - Trigger violations when exceeded

2. **Lifecycle Tracking**
   - Calculate lifecycle completeness from actual events
   - Flag out-of-sequence transitions
   - Visualize event flow

3. **Priority Scoring**
   - Implement cargo priority algorithm
   - Track priority compliance violations
   - Optimize processing order

4. **Trend Analysis**
   - Show violation trends over time
   - Predict risk escalation
   - Alert on deteriorating performance

---

*Last Updated: January 29, 2026*
