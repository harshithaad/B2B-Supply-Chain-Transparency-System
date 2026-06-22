"""
Streamlit Dashboard for Supply Chain Traceability System
Buyer-centric view of supplier risk and anomaly detection
UPDATED: Larger fonts, improved visualizations, and Smart Contract tab
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os
import json

# Import smart contract module
sys.path.append(os.path.dirname(__file__))
from smart_contract import ContractManager, STANDARD_TERMS

# Set page configuration
st.set_page_config(
    page_title="Supply Chain Traceability Dashboard",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with LARGER fonts
st.markdown("""
<style>
    /* Increase all font sizes */
    html, body, [class*="css"] {
        font-size: 18px !important;
    }
    
    h1 {
        font-size: 3.5rem !important;
        font-weight: 700 !important;
    }
    
    h2 {
        font-size: 2.5rem !important;
        font-weight: 600 !important;
    }
    
    h3 {
        font-size: 2rem !important;
        font-weight: 600 !important;
    }
    
    .stMetric label {
        font-size: 1.2rem !important;
        font-weight: 600 !important;
    }
    
    .stMetric .metric-value {
        font-size: 2.5rem !important;
        font-weight: 700 !important;
    }
    
    .stDataFrame {
        font-size: 1.1rem !important;
    }
    
    .risk-green { 
        background-color: #28a745; 
        color: white; 
        padding: 20px; 
        border-radius: 10px; 
        text-align: center;
        font-size: 2rem !important;
        font-weight: bold;
    }
    .risk-amber { 
        background-color: #ffc107; 
        color: black; 
        padding: 20px; 
        border-radius: 10px; 
        text-align: center;
        font-size: 2rem !important;
        font-weight: bold;
    }
    .risk-red { 
        background-color: #dc3545; 
        color: white; 
        padding: 20px; 
        border-radius: 10px; 
        text-align: center;
        font-size: 2rem !important;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    """Load all output data"""
    # Use relative path for Windows
    output_dir = os.path.join(os.path.dirname(__file__), '..', 'outputs')
    
    # Load predictions
    predictions = pd.read_csv(os.path.join(output_dir, 'anomaly_predictions.csv'))
    predictions['timestamp'] = pd.to_datetime(predictions['timestamp'])
    
    # Load supplier risk
    supplier_risk = pd.read_csv(os.path.join(output_dir, 'supplier_risk_scores.csv'))
    
    # Load executive summary
    summary_path = os.path.join(output_dir, 'executive_summary.txt')
    if os.path.exists(summary_path):
        with open(summary_path, 'r', encoding='utf-8') as f:
            exec_summary = f.read()
    else:
        exec_summary = "Executive summary not available."
    
    return predictions, supplier_risk, exec_summary

def display_risk_badge(risk_label):
    """Display colored risk badge"""
    if risk_label == 'Green':
        return f'<div class="risk-green"><strong>✓ LOW RISK</strong></div>'
    elif risk_label == 'Amber':
        return f'<div class="risk-amber"><strong>⚠ MEDIUM RISK</strong></div>'
    else:
        return f'<div class="risk-red"><strong>✗ HIGH RISK</strong></div>'

def main():
    # Header with larger fonts
    st.title("🔗 Supply Chain Traceability & Risk Dashboard")
    st.markdown("### Blockchain-Secured | AI-Powered Anomaly Detection | Smart Contracts")
    
    # Initialize session state for supplier selection
    if 'selected_supplier' not in st.session_state:
        st.session_state.selected_supplier = 'ALL SUPPLIERS'
    
    # Load data
    try:
        predictions, supplier_risk, exec_summary = load_data()
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.info("Make sure the pipeline has completed and output files exist in ../outputs/")
        return
    
    # Sidebar - Supplier Selection
    st.sidebar.header("🏭 Supplier Selection")
    
    suppliers = sorted(predictions['supplier_id'].unique())
    
    # Supplier selector
    selected_supplier = st.sidebar.selectbox(
        "Select Supplier/Plant:",
        options=['ALL SUPPLIERS'] + suppliers,
        key='supplier_selector',
        index=(['ALL SUPPLIERS'] + suppliers).index(st.session_state.selected_supplier)
    )
    
    # Update session state
    st.session_state.selected_supplier = selected_supplier
    
    st.sidebar.markdown("---")
    st.sidebar.header("📊 Dashboard Filters")
    
    event_types = st.sidebar.multiselect(
        "Event Types:",
        options=predictions['event_type'].unique(),
        default=list(predictions['event_type'].unique())
    )
    
    show_anomalies_only = st.sidebar.checkbox("Show Anomalies Only", value=False)
    
    # Tab navigation
    tab1, tab2, tab3 = st.tabs(["📊 Risk Analytics", "📜 Smart Contracts", "📄 Executive Summary"])
    
    with tab1:
        display_risk_analytics_tab(predictions, supplier_risk, selected_supplier, event_types, show_anomalies_only)
    
    with tab2:
        display_smart_contracts_tab(predictions, supplier_risk, selected_supplier)
    
    with tab3:
        display_executive_summary_tab(predictions, supplier_risk, exec_summary, selected_supplier)


def display_risk_analytics_tab(predictions, supplier_risk):
    """Display the risk analytics tab"""
    
def display_risk_analytics_tab(predictions, supplier_risk, selected_supplier, event_types, show_anomalies_only):
    """Display the risk analytics tab with supplier filtering"""
    
    # Main Dashboard
    if selected_supplier == 'ALL SUPPLIERS':
        display_overview_dashboard(predictions, supplier_risk, event_types, show_anomalies_only)
    else:
        display_supplier_dashboard(predictions, supplier_risk, selected_supplier, event_types, show_anomalies_only)


def display_smart_contracts_tab(predictions, supplier_risk, selected_supplier):
    """Display the smart contracts tab with supplier filtering"""
    st.header("📜 Smart Contract Management")
    
    if selected_supplier != 'ALL SUPPLIERS':
        st.markdown(f"### Contract Details for: **{selected_supplier}**")
    else:
        st.markdown("### Automated Compliance Monitoring & Financial Settlement")
    
    # Initialize contract manager
    contract_manager = ContractManager()
    
    # Create contracts for each supplier
    suppliers = predictions['supplier_id'].unique()
    
    # Filter suppliers if specific one selected
    if selected_supplier != 'ALL SUPPLIERS':
        suppliers = [selected_supplier]
    
    # Create contracts with different strictness levels based on risk
    for supplier in supplier_risk['supplier_id'].unique():
        supplier_data = supplier_risk[supplier_risk['supplier_id'] == supplier].iloc[0]
        risk_label = supplier_data['risk_label']
        
        # Assign contract type based on risk
        if risk_label == 'Green':
            contract_terms = STANDARD_TERMS['LENIENT']
            contract_type = "LENIENT"
        elif risk_label == 'Amber':
            contract_terms = STANDARD_TERMS['MODERATE']
            contract_type = "MODERATE"
        else:
            contract_terms = STANDARD_TERMS['STRICT']
            contract_type = "STRICT"
        
        contract_id = contract_manager.create_contract(supplier, contract_terms)
    
    # Evaluate shipments (filter by selected supplier if applicable)
    if selected_supplier != 'ALL SUPPLIERS':
        shipments_to_evaluate = predictions[predictions['supplier_id'] == selected_supplier][
            ['shipment_id', 'supplier_id', 'delay_days', 'route_deviation']
        ].to_dict('records')
    else:
        shipments_to_evaluate = predictions[['shipment_id', 'supplier_id', 'delay_days', 'route_deviation']].to_dict('records')
    
    contract_results = contract_manager.evaluate_shipments(shipments_to_evaluate)
    
    # Contract Parameters Section
    st.subheader("📋 Contract Parameters & Compliance Rules")
    
    if selected_supplier != 'ALL SUPPLIERS':
        # Show specific contract for selected supplier
        supplier_data = supplier_risk[supplier_risk['supplier_id'] == selected_supplier].iloc[0]
        risk_label = supplier_data['risk_label']
        
        if risk_label == 'Green':
            terms = STANDARD_TERMS['LENIENT']
            contract_type = "LENIENT"
        elif risk_label == 'Amber':
            terms = STANDARD_TERMS['MODERATE']
            contract_type = "MODERATE"
        else:
            terms = STANDARD_TERMS['STRICT']
            contract_type = "STRICT"
        
        st.info(f"**Contract Type**: {contract_type} (assigned based on {risk_label} risk level)")
        
        # Display parameters in organized columns
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 🚚 Delivery & Route Parameters")
            st.markdown(f"""
            **1. Delivery SLA Violations**
            - Maximum allowed delay: **{terms['max_delay_days']} days**
            - Penalty per excess day: **${terms['delay_penalty_per_day']:.2f}**
            - Current violations: {len([r for r in contract_results if any(v['type'] == 'DELIVERY_SLA_VIOLATION' for v in r['violations'])])}
            
            **2. Route Integrity Violations**
            - Maximum route deviation: **{terms['max_route_deviation']:.2f}** (0-1 scale)
            - Penalty for violation: **${terms['route_deviation_penalty']:.2f}**
            - Current violations: {len([r for r in contract_results if any(v['type'] == 'ROUTE_INTEGRITY_VIOLATION' for v in r['violations'])])}
            """)
        
        with col2:
            st.markdown("#### 📦 Process & Priority Parameters")
            st.markdown(f"""
            **3. Lifecycle Completeness**
            - Required sequence: **created → dispatched → in_transit → delivered**
            - Penalty for incomplete: **${terms.get('lifecycle_penalty', 200.0):.2f}**
            - Monitors: Missing events, out-of-sequence transitions
            
            **4. Cargo Priority Compliance**
            - Rule: High-priority shipments processed first
            - Penalty for violation: **${terms.get('priority_penalty', 150.0):.2f}**
            - Monitors: Service level adherence, weight-based prioritization
            """)
        
        st.markdown("---")
        st.markdown(f"""
        #### 💰 Rewards
        - **Perfect Compliance Reward**: ${terms['on_time_reward']:.2f} per shipment
        - Awarded when ALL parameters are met (no violations)
        """)
        
    else:
        # Show general overview for all suppliers
        st.markdown("""
        Smart contracts monitor the following parameters for **ALL suppliers**:
        
        #### 1. Delivery SLA Violations ⏰
        - Monitors actual delivery time vs. contracted Service Level Agreement
        - Penalty increases with delay severity
        - Different thresholds based on supplier risk level
        
        #### 2. Route Integrity Violations 🛣️
        - Tracks unauthorized route deviations
        - Deviation score: 0 (perfect) to 1 (major deviation)
        - Protects against unauthorized stops, detours, or route changes
        
        #### 3. Lifecycle Completeness 🔄
        - Ensures all shipments follow complete lifecycle: **created → dispatched → in_transit → delivered**
        - Flags missing events or out-of-sequence transitions
        - Critical for supply chain visibility
        
        #### 4. Cargo Priority Compliance 📊
        - Verifies high-priority cargo is processed appropriately
        - Based on service level (Express, Priority, Standard)
        - Ensures weight-based handling rules are followed
        
        #### 5. Daily Plant Capacity Constraints 🏭
        - Monitors whether plant exceeds daily production capacity
        - Prevents overloading and quality issues
        - *Note: Currently monitored but penalties under review*
        """)
    
    st.markdown("---")
    
    # Display contract performance summary
    st.subheader("💰 Financial Settlement Summary")
    
    # Calculate statistics (filtered if supplier selected)
    total_penalties = sum(r['penalty'] for r in contract_results)
    total_rewards = sum(r['reward'] for r in contract_results)
    net_impact = total_rewards - total_penalties
    total_violations = sum(1 for r in contract_results if not r['compliant'])
    total_shipments = len(contract_results)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Shipments", f"{total_shipments:,}")
    with col2:
        st.metric("Total Penalties", f"${total_penalties:,.2f}", delta=None)
    with col3:
        st.metric("Total Rewards", f"${total_rewards:,.2f}", delta=None)
    with col4:
        delta_color = "normal" if net_impact >= 0 else "inverse"
        st.metric("Net Impact", f"${net_impact:,.2f}", delta=f"{'Profit' if net_impact >= 0 else 'Loss'}")
    
    st.markdown("---")
    
    # Violation Breakdown
    if selected_supplier != 'ALL SUPPLIERS':
        st.subheader("🚨 Violation Breakdown")
        
        violation_types = {
            'Delivery SLA': len([r for r in contract_results if any(v['type'] == 'DELIVERY_SLA_VIOLATION' for v in r['violations'])]),
            'Route Integrity': len([r for r in contract_results if any(v['type'] == 'ROUTE_INTEGRITY_VIOLATION' for v in r['violations'])]),
            'Lifecycle': len([r for r in contract_results if any(v['type'] == 'LIFECYCLE_COMPLETENESS_VIOLATION' for v in r['violations'])]),
            'Cargo Priority': len([r for r in contract_results if any(v['type'] == 'CARGO_PRIORITY_VIOLATION' for v in r['violations'])]),
        }
        
        col1, col2, col3, col4 = st.columns(4)
        cols = [col1, col2, col3, col4]
        
        for idx, (violation_type, count) in enumerate(violation_types.items()):
            with cols[idx]:
                st.metric(violation_type, count)
    
    # Supplier-level contract performance
    if selected_supplier == 'ALL SUPPLIERS':
        st.subheader("🏭 Supplier Contract Performance")
        
        supplier_summaries = []
        for supplier in supplier_risk['supplier_id'].unique():
            summary = contract_manager.get_supplier_summary(supplier)
            if 'error' not in summary:
                supplier_summaries.append(summary)
        
        if supplier_summaries:
            summary_df = pd.DataFrame(supplier_summaries)
            
            # Create visualization
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                name='Penalties',
                x=summary_df['supplier_id'],
                y=summary_df['total_penalties'],
                marker_color='#dc3545'
            ))
            
            fig.add_trace(go.Bar(
                name='Rewards',
                x=summary_df['supplier_id'],
                y=summary_df['total_rewards'],
                marker_color='#28a745'
            ))
            
            fig.update_layout(
                title='Penalties vs Rewards by Supplier',
                xaxis_title='Supplier',
                yaxis_title='Amount ($)',
                barmode='group',
                font=dict(size=14),
                title_font=dict(size=20, family='Arial Black'),
                xaxis=dict(title_font=dict(size=16), tickfont=dict(size=14)),
                yaxis=dict(title_font=dict(size=16), tickfont=dict(size=14))
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Detailed table
            st.subheader("📊 Detailed Contract Metrics")
            
            display_df = summary_df[[
                'supplier_id',
                'total_shipments',
                'compliant_shipments',
                'compliance_rate',
                'total_violations',
                'total_penalties',
                'total_rewards',
                'net_financial_impact'
            ]].copy()
            
            display_df.columns = [
                'Supplier',
                'Total Shipments',
                'Compliant',
                'Compliance Rate',
                'Violations',
                'Penalties ($)',
                'Rewards ($)',
                'Net Impact ($)'
            ]
            
            # Format the dataframe
            display_df['Compliance Rate'] = display_df['Compliance Rate'].apply(lambda x: f"{x*100:.1f}%")
            display_df['Penalties ($)'] = display_df['Penalties ($)'].apply(lambda x: f"${x:,.2f}")
            display_df['Rewards ($)'] = display_df['Rewards ($)'].apply(lambda x: f"${x:,.2f}")
            display_df['Net Impact ($)'] = display_df['Net Impact ($)'].apply(lambda x: f"${x:,.2f}")
            
            st.dataframe(display_df, use_container_width=True)


def display_executive_summary_tab(predictions, supplier_risk, exec_summary, selected_supplier):
    """Display executive summary with optional supplier filtering"""
    
    if selected_supplier != 'ALL SUPPLIERS':
        st.header(f"📄 Executive Summary: {selected_supplier}")
        
        # Filter data for selected supplier
        supplier_data = supplier_risk[supplier_risk['supplier_id'] == selected_supplier].iloc[0]
        supplier_predictions = predictions[predictions['supplier_id'] == selected_supplier]
        
        # Generate supplier-specific summary
        st.markdown("---")
        st.subheader("Supplier Performance Overview")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Risk Level",
                supplier_data['risk_label'],
                delta=None
            )
        
        with col2:
            st.metric(
                "Total Shipments",
                f"{int(supplier_data['is_anomaly_count']):,}"
            )
        
        with col3:
            st.metric(
                "Violations",
                f"{int(supplier_data['is_anomaly_sum']):,}",
                delta=f"{supplier_data['is_anomaly_mean']*100:.1f}% rate"
            )
        
        st.markdown("---")
        
        # Key Metrics
        st.subheader("Key Performance Indicators")
        
        avg_delay = supplier_predictions['delay_days'].mean()
        max_delay = supplier_predictions['delay_days'].max()
        avg_route_dev = supplier_predictions['route_deviation'].mean()
        anomaly_rate = supplier_predictions['is_anomaly'].mean() * 100
        
        st.markdown(f"""
        **Delivery Performance:**
        - Average Delay: **{avg_delay:.1f} days**
        - Maximum Delay: **{max_delay:.0f} days**
        - On-time Deliveries: **{100 - anomaly_rate:.1f}%**
        
        **Route Performance:**
        - Average Route Deviation: **{avg_route_dev:.3f}**
        - Route Compliance: **{(1 - avg_route_dev)*100:.1f}%**
        
        **Overall Assessment:**
        - Total Violations: **{int(supplier_data['is_anomaly_sum'])}**
        - Risk Classification: **{supplier_data['risk_label']}**
        - Overall Risk Score: **{supplier_data['overall_risk_score']:.3f}**
        """)
        
        st.markdown("---")
        
        # Recommendations
        st.subheader("Recommendations")
        
        if supplier_data['risk_label'] == 'Red':
            st.error(f"""
            **HIGH RISK SUPPLIER - Immediate Action Required:**
            
            {selected_supplier} has exceeded acceptable risk thresholds with {int(supplier_data['is_anomaly_sum'])} violations.
            
            **Required Actions:**
            1. Immediate supplier audit and performance review
            2. Implement enhanced monitoring for all shipments
            3. Review and renegotiate contract terms
            4. Consider alternative suppliers for critical shipments
            5. Establish weekly performance review meetings
            6. Implement penalty structure from smart contract
            
            **Timeline:** Begin within 48 hours
            """)
        
        elif supplier_data['risk_label'] == 'Amber':
            st.warning(f"""
            **MEDIUM RISK SUPPLIER - Enhanced Monitoring:**
            
            {selected_supplier} shows concerning trends with {int(supplier_data['is_anomaly_sum'])} violations.
            
            **Recommended Actions:**
            1. Schedule quarterly performance review
            2. Monitor for trend deterioration
            3. Request improvement plan within 30 days
            4. Increase inspection frequency
            5. Apply smart contract penalties as agreed
            
            **Timeline:** Implement within 2 weeks
            """)
        
        else:
            st.success(f"""
            **LOW RISK SUPPLIER - Maintain Standards:**
            
            {selected_supplier} demonstrates excellent performance with {int(supplier_data['is_anomaly_sum'])} violations (zero violations).
            
            **Recommended Actions:**
            1. Continue regular monitoring
            2. Annual performance review sufficient
            3. Consider as preferred supplier for critical shipments
            4. Share best practices across supplier network
            5. Maintain current contract terms with rewards
            
            **Status:** No immediate action required
            """)
        
    else:
        st.header("📄 Overall Executive Summary")
        st.text(exec_summary)


# Original functions with updates


def display_overview_dashboard(predictions, supplier_risk, event_types, show_anomalies_only):
    """Display overall supply chain overview"""
    
    st.header("📊 Overall Supply Chain Overview")
    
    # Filter data
    df = predictions[predictions['event_type'].isin(event_types)].copy()
    if show_anomalies_only:
        df = df[df['is_anomaly'] == 1]
    
    # Key Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Events",
            value=f"{len(predictions):,}",
            delta=None
        )
    
    with col2:
        anomaly_rate = predictions['is_anomaly'].mean() * 100
        st.metric(
            label="Anomaly Rate",
            value=f"{anomaly_rate:.1f}%",
            delta=None
        )
    
    with col3:
        avg_delay = predictions['delay_days'].mean()
        st.metric(
            label="Avg Delay",
            value=f"{avg_delay:.1f} days",
            delta=None
        )
    
    with col4:
        total_suppliers = predictions['supplier_id'].nunique()
        st.metric(
            label="Total Suppliers",
            value=total_suppliers,
            delta=None
        )
    
    st.markdown("---")
    
    # Supplier Risk Matrix
    st.subheader("🎯 Supplier Risk Matrix")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Risk distribution chart with larger fonts
        risk_counts = supplier_risk['risk_label'].value_counts()
        fig = px.bar(
            x=risk_counts.index,
            y=risk_counts.values,
            labels={'x': 'Risk Level', 'y': 'Number of Suppliers'},
            title='Supplier Risk Distribution',
            color=risk_counts.index,
            color_discrete_map={'Green': '#28a745', 'Amber': '#ffc107', 'Red': '#dc3545'}
        )
        fig.update_layout(
            showlegend=False,
            font=dict(size=16),
            title_font=dict(size=22, family='Arial Black'),
            xaxis=dict(title_font=dict(size=18), tickfont=dict(size=16)),
            yaxis=dict(title_font=dict(size=18), tickfont=dict(size=16))
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### Risk Summary (Click to View)")
        for risk_level in ['Red', 'Amber', 'Green']:
            risk_suppliers = supplier_risk[supplier_risk['risk_label'] == risk_level]
            count = len(risk_suppliers)
            pct = count / len(supplier_risk) * 100 if len(supplier_risk) > 0 else 0
            
            # Create expandable section for each risk level
            with st.expander(f"{risk_level} Risk - {count} suppliers ({pct:.0f}%)", expanded=False):
                if count > 0:
                    for _, supplier_row in risk_suppliers.iterrows():
                        supplier_id = supplier_row['supplier_id']
                        violations = int(supplier_row['is_anomaly_sum'])
                        risk_score = supplier_row['overall_risk_score']
                        
                        # Create clickable button for each supplier
                        if st.button(
                            f"📍 {supplier_id} - {violations} violations (Score: {risk_score:.3f})",
                            key=f"risk_{risk_level}_{supplier_id}"
                        ):
                            st.session_state.selected_supplier = supplier_id
                            st.rerun()
                else:
                    st.info(f"No suppliers in {risk_level} risk category")
    
    # Supplier Risk Table
    st.subheader("📋 Supplier Risk Scores")
    
    # Prepare display dataframe
    display_df = supplier_risk[[
        'supplier_id',
        'overall_risk_score',
        'is_anomaly_mean',
        'is_anomaly_count',
        'delay_days_mean',
        'risk_label'
    ]].copy()
    
    display_df.columns = [
        'Supplier',
        'Risk Score',
        'Anomaly Rate',
        'Total Events',
        'Avg Delay (days)',
        'Risk Level'
    ]
    
    display_df = display_df.sort_values('Risk Score', ascending=False)
    
    st.dataframe(
        display_df,
        use_container_width=True,
        height=400
    )
    
    # Anomaly Timeline
    st.subheader("📈 Anomaly Timeline")
    
    anomalies = predictions[predictions['is_anomaly'] == 1].copy()
    if len(anomalies) > 0:
        anomalies_by_supplier = anomalies.groupby(['timestamp', 'supplier_id']).size().reset_index(name='count')
        
        fig = px.scatter(
            anomalies_by_supplier,
            x='timestamp',
            y='supplier_id',
            size='count',
            color='supplier_id',
            title='Anomaly Detection Timeline by Supplier',
            labels={'timestamp': 'Date', 'supplier_id': 'Supplier', 'count': 'Anomalies'}
        )
        fig.update_layout(
            font=dict(size=16),
            title_font=dict(size=22, family='Arial Black'),
            xaxis=dict(title_font=dict(size=18), tickfont=dict(size=14)),
            yaxis=dict(title_font=dict(size=18), tickfont=dict(size=14))
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No anomalies detected in the current view")

def display_supplier_dashboard(predictions, supplier_risk, supplier_id, event_types, show_anomalies_only):
    """Display detailed dashboard for specific supplier"""
    
    st.header(f"🏭 Supplier Analysis: {supplier_id}")
    
    # Filter data for supplier
    df = predictions[
        (predictions['supplier_id'] == supplier_id) & 
        (predictions['event_type'].isin(event_types))
    ].copy()
    
    if show_anomalies_only:
        df = df[df['is_anomaly'] == 1]
    
    if len(df) == 0:
        st.warning("No data available for selected filters")
        return
    
    # Get supplier risk info
    supplier_info = supplier_risk[supplier_risk['supplier_id'] == supplier_id].iloc[0]
    
    # Risk Badge
    st.markdown(display_risk_badge(supplier_info['risk_label']), unsafe_allow_html=True)
    st.markdown("---")
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Shipments",
            value=f"{len(df):,}"
        )
    
    with col2:
        anomaly_count = int(df['is_anomaly'].sum())
        anomaly_rate = df['is_anomaly'].mean() * 100
        st.metric(
            label="Anomalies Detected",
            value=f"{anomaly_count}",
            delta=f"{anomaly_rate:.1f}% rate"
        )
    
    with col3:
        avg_delay = df['delay_days'].mean()
        max_delay = df['delay_days'].max()
        st.metric(
            label="Average Delay",
            value=f"{avg_delay:.1f} days",
            delta=f"Max: {max_delay:.0f}"
        )
    
    with col4:
        risk_score = supplier_info['overall_risk_score']
        st.metric(
            label="Risk Score",
            value=f"{risk_score:.3f}"
        )
    
    st.markdown("---")
    
    # Charts Row 1
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Delay Distribution")
        fig = px.histogram(
            df,
            x='delay_days',
            nbins=20,
            title='Shipment Delay Distribution',
            labels={'delay_days': 'Delay (days)'},
            color_discrete_sequence=['#3498db']
        )
        fig.update_layout(
            font=dict(size=14),
            title_font=dict(size=20, family='Arial Black'),
            xaxis=dict(title_font=dict(size=16), tickfont=dict(size=14)),
            yaxis=dict(title_font=dict(size=16), tickfont=dict(size=14))
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Anomaly Score Distribution")
        fig = px.histogram(
            df,
            x='anomaly_score',
            nbins=30,
            title='Anomaly Score Distribution',
            labels={'anomaly_score': 'Anomaly Score'},
            color_discrete_sequence=['#e74c3c']
        )
        fig.update_layout(
            font=dict(size=14),
            title_font=dict(size=20, family='Arial Black'),
            xaxis=dict(title_font=dict(size=16), tickfont=dict(size=14)),
            yaxis=dict(title_font=dict(size=16), tickfont=dict(size=14))
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Charts Row 2
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🛣️ Route Deviation Analysis")
        fig = px.scatter(
            df,
            x='route_deviation',
            y='delay_days',
            color='is_anomaly',
            title='Route Deviation vs Delay',
            labels={
                'route_deviation': 'Route Deviation Score',
                'delay_days': 'Delay (days)',
                'is_anomaly': 'Anomaly'
            },
            color_discrete_map={0: '#2ecc71', 1: '#e74c3c'}
        )
        fig.update_layout(
            font=dict(size=14),
            title_font=dict(size=20, family='Arial Black'),
            xaxis=dict(title_font=dict(size=16), tickfont=dict(size=14)),
            yaxis=dict(title_font=dict(size=16), tickfont=dict(size=14)),
            legend=dict(font=dict(size=14))
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📦 Event Lifecycle Distribution")
        
        # Show COUNTS not percentages, with better explanation
        event_counts = df['event_type'].value_counts()
        total_shipments = len(df) / 4  # Since each shipment has 4 events
        
        fig = px.pie(
            values=event_counts.values,
            names=event_counts.index,
            title=f'Event Distribution (Total Unique Shipments: {int(total_shipments):,})',
            hole=0.4  # Donut chart
        )
        
        # Update to show counts AND percentages
        fig.update_traces(
            textposition='inside',
            textinfo='label+value+percent',
            textfont_size=14,
            marker=dict(line=dict(color='white', width=2))
        )
        
        fig.update_layout(
            font=dict(size=14),
            title_font=dict(size=18, family='Arial Black'),
            legend=dict(font=dict(size=14)),
            annotations=[dict(
                text=f'{int(total_shipments):,}<br>Shipments',
                x=0.5, y=0.5,
                font_size=18,
                showarrow=False
            )]
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.info(f"ℹ️ Each shipment goes through 4 lifecycle events: Created → Dispatched → In-Transit → Delivered. This supplier has {int(total_shipments):,} unique shipments tracked through all stages.")
    
    # Recent Anomalies Table
    st.subheader("🚨 Recent Anomalous Shipments")
    
    anomalies = df[df['is_anomaly'] == 1].sort_values('timestamp', ascending=False).head(10)
    
    if len(anomalies) > 0:
        display_anomalies = anomalies[[
            'shipment_id',
            'timestamp',
            'event_type',
            'delay_days',
            'route_deviation',
            'anomaly_score'
        ]].copy()
        
        display_anomalies.columns = [
            'Shipment ID',
            'Timestamp',
            'Event Type',
            'Delay (days)',
            'Route Deviation',
            'Anomaly Score'
        ]
        
        st.dataframe(display_anomalies, use_container_width=True)
    else:
        st.success("✓ No anomalies detected for this supplier")
    
    # Recommendations
    st.subheader("💡 Recommendations")
    
    if supplier_info['risk_label'] == 'Red':
        st.error("""
        **HIGH RISK SUPPLIER - Immediate Action Required:**
        - Conduct urgent supplier audit
        - Review contract terms and SLAs
        - Consider alternative suppliers for critical shipments
        - Implement enhanced monitoring
        """)
    elif supplier_info['risk_label'] == 'Amber':
        st.warning("""
        **MEDIUM RISK SUPPLIER - Enhanced Monitoring:**
        - Schedule quarterly performance review
        - Monitor for trend deterioration
        - Request improvement plan
        - Increase inspection frequency
        """)
    else:
        st.success("""
        **LOW RISK SUPPLIER - Maintain Standards:**
        - Continue regular monitoring
        - Annual performance review sufficient
        - Consider as preferred supplier
        - Share best practices across network
        """)

if __name__ == "__main__":
    main()