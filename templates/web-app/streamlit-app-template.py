"""
Streamlit Application Template
Template for creating data-driven web applications
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===========================================
# CONFIGURATION
# ===========================================

st.set_page_config(
    page_title="[PROJECT_NAME]",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

# ===========================================
# DATA LOADING FUNCTIONS
# ===========================================

@st.cache_data(ttl=3600)  # Cache for 1 hour
def load_data(data_source: str) -> pd.DataFrame:
    """
    Load data from specified source with caching.
    
    Args:
        data_source: Path or connection string to data source
        
    Returns:
        DataFrame: Loaded data
    """
    try:
        # Replace with your actual data loading logic
        if data_source.endswith('.csv'):
            df = pd.read_csv(data_source)
        elif data_source.endswith('.parquet'):
            df = pd.read_parquet(data_source)
        else:
            # Database connection example
            # df = pd.read_sql(query, connection)
            df = generate_sample_data()  # Placeholder
        
        logger.info(f"Successfully loaded {len(df)} records")
        return df
    
    except Exception as e:
        logger.error(f"Error loading data: {str(e)}")
        st.error(f"Failed to load data: {str(e)}")
        return pd.DataFrame()

def generate_sample_data() -> pd.DataFrame:
    """Generate sample data for template demonstration."""
    np.random.seed(42)
    n_records = 1000
    
    data = {
        'date': pd.date_range(start='2023-01-01', periods=n_records, freq='D'),
        'category': np.random.choice(['A', 'B', 'C', 'D'], n_records),
        'value': np.random.normal(100, 20, n_records),
        'quantity': np.random.poisson(10, n_records),
        'region': np.random.choice(['North', 'South', 'East', 'West'], n_records)
    }
    
    return pd.DataFrame(data)

# ===========================================
# ANALYSIS FUNCTIONS
# ===========================================

def calculate_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate key performance indicators."""
    if df.empty:
        return {}
    
    kpis = {
        'total_value': df['value'].sum(),
        'avg_value': df['value'].mean(),
        'total_quantity': df['quantity'].sum(),
        'record_count': len(df)
    }
    
    return kpis

def create_trend_analysis(df: pd.DataFrame, date_col: str, value_col: str) -> go.Figure:
    """Create trend analysis visualization."""
    if df.empty:
        return go.Figure()
    
    daily_trend = df.groupby(date_col)[value_col].sum().reset_index()
    
    fig = px.line(
        daily_trend,
        x=date_col,
        y=value_col,
        title=f"{value_col.title()} Trend Over Time",
        template="plotly_white"
    )
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title=value_col.title(),
        hovermode='x unified'
    )
    
    return fig

def create_category_analysis(df: pd.DataFrame, category_col: str, value_col: str) -> go.Figure:
    """Create category analysis visualization."""
    if df.empty:
        return go.Figure()
    
    category_summary = df.groupby(category_col)[value_col].sum().reset_index()
    
    fig = px.bar(
        category_summary,
        x=category_col,
        y=value_col,
        title=f"{value_col.title()} by {category_col.title()}",
        template="plotly_white",
        color=value_col,
        color_continuous_scale="viridis"
    )
    
    fig.update_layout(
        xaxis_title=category_col.title(),
        yaxis_title=value_col.title(),
        showlegend=False
    )
    
    return fig

# ===========================================
# UI COMPONENTS
# ===========================================

def render_sidebar() -> Dict:
    """Render sidebar with filters and controls."""
    st.sidebar.markdown("## 📊 Controls")
    
    # Date range selector
    st.sidebar.markdown("### Date Range")
    date_range = st.sidebar.date_input(
        "Select Date Range",
        value=(datetime.now() - timedelta(days=30), datetime.now()),
        key="date_range"
    )
    
    # Category filter
    st.sidebar.markdown("### Filters")
    categories = st.sidebar.multiselect(
        "Select Categories",
        options=['A', 'B', 'C', 'D'],
        default=['A', 'B', 'C', 'D'],
        key="categories"
    )
    
    # Region filter
    regions = st.sidebar.multiselect(
        "Select Regions",
        options=['North', 'South', 'East', 'West'],
        default=['North', 'South', 'East', 'West'],
        key="regions"
    )
    
    # Analysis options
    st.sidebar.markdown("### Analysis Options")
    show_trend = st.sidebar.checkbox("Show Trend Analysis", value=True)
    show_category = st.sidebar.checkbox("Show Category Analysis", value=True)
    show_data_table = st.sidebar.checkbox("Show Data Table", value=False)
    
    return {
        'date_range': date_range,
        'categories': categories,
        'regions': regions,
        'show_trend': show_trend,
        'show_category': show_category,
        'show_data_table': show_data_table
    }

def render_kpi_metrics(kpis: Dict[str, float]) -> None:
    """Render KPI metrics in columns."""
    if not kpis:
        st.warning("No data available for KPI calculation")
        return
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Value",
            value=f"${kpis['total_value']:,.0f}",
            delta=None
        )
    
    with col2:
        st.metric(
            label="Average Value",
            value=f"${kpis['avg_value']:,.2f}",
            delta=None
        )
    
    with col3:
        st.metric(
            label="Total Quantity",
            value=f"{kpis['total_quantity']:,}",
            delta=None
        )
    
    with col4:
        st.metric(
            label="Record Count",
            value=f"{kpis['record_count']:,}",
            delta=None
        )

# ===========================================
# DATA PROCESSING
# ===========================================

def filter_data(df: pd.DataFrame, filters: Dict) -> pd.DataFrame:
    """Apply filters to the dataframe."""
    if df.empty:
        return df
    
    filtered_df = df.copy()
    
    # Date filter
    if len(filters['date_range']) == 2:
        start_date, end_date = filters['date_range']
        filtered_df = filtered_df[
            (filtered_df['date'] >= pd.to_datetime(start_date)) &
            (filtered_df['date'] <= pd.to_datetime(end_date))
        ]
    
    # Category filter
    if filters['categories']:
        filtered_df = filtered_df[filtered_df['category'].isin(filters['categories'])]
    
    # Region filter
    if filters['regions']:
        filtered_df = filtered_df[filtered_df['region'].isin(filters['regions'])]
    
    return filtered_df

# ===========================================
# MAIN APPLICATION
# ===========================================

def main():
    """Main application function."""
    
    # Header
    st.markdown('<h1 class="main-header">[PROJECT_NAME] Dashboard</h1>', unsafe_allow_html=True)
    
    # Sidebar
    filters = render_sidebar()
    
    # Data loading
    with st.spinner("Loading data..."):
        df = load_data("sample_data")  # Replace with your data source
    
    if df.empty:
        st.error("No data available. Please check your data source.")
        return
    
    # Apply filters
    filtered_df = filter_data(df, filters)
    
    if filtered_df.empty:
        st.warning("No data matches the selected filters.")
        return
    
    # KPI Section
    st.markdown("## 📈 Key Performance Indicators")
    kpis = calculate_kpis(filtered_df)
    render_kpi_metrics(kpis)
    
    # Analysis Section
    st.markdown("## 📊 Analysis")
    
    # Trend Analysis
    if filters['show_trend']:
        st.markdown("### Trend Analysis")
        trend_fig = create_trend_analysis(filtered_df, 'date', 'value')
        st.plotly_chart(trend_fig, use_container_width=True)
    
    # Category Analysis
    if filters['show_category']:
        st.markdown("### Category Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            category_fig = create_category_analysis(filtered_df, 'category', 'value')
            st.plotly_chart(category_fig, use_container_width=True)
        
        with col2:
            region_fig = create_category_analysis(filtered_df, 'region', 'quantity')
            st.plotly_chart(region_fig, use_container_width=True)
    
    # Data Table
    if filters['show_data_table']:
        st.markdown("### Data Table")
        st.dataframe(
            filtered_df.head(1000),  # Limit rows for performance
            use_container_width=True
        )
    
    # Footer
    st.markdown("---")
    st.markdown(
        f"**Data as of:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
        f"**Records shown:** {len(filtered_df):,} | "
        f"**Total records:** {len(df):,}"
    )

# ===========================================
# APPLICATION ENTRY POINT
# ===========================================

if __name__ == "__main__":
    main()

# ===========================================
# CUSTOMIZATION NOTES
# ===========================================

"""
CUSTOMIZATION INSTRUCTIONS:

1. REPLACE PLACEHOLDERS:
   - [PROJECT_NAME] → Your actual project name
   - Update page configuration and styling
   - Modify sample data generation

2. CUSTOMIZE DATA LOADING:
   - Update load_data() function for your data source
   - Add database connections or API calls
   - Configure appropriate caching strategies

3. ADAPT ANALYSIS FUNCTIONS:
   - Modify KPI calculations for your metrics
   - Update visualization functions for your data
   - Add domain-specific analysis functions

4. ENHANCE UI COMPONENTS:
   - Customize sidebar filters for your data
   - Add more visualization types
   - Implement user authentication if needed

5. PERFORMANCE OPTIMIZATION:
   - Implement efficient data loading
   - Use appropriate caching strategies
   - Optimize visualizations for large datasets

6. DEPLOYMENT CONSIDERATIONS:
   - Add environment-specific configuration
   - Implement proper error handling
   - Add monitoring and logging
"""