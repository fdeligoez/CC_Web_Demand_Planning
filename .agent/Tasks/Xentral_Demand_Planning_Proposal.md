# Xentral Demand Planning & Forecasting Solution Proposal
**Tea Company - Multi-Channel Demand Planning System**

*Date: January 2025*
*Version: 1.0*

---

## Executive Summary

This proposal outlines a comprehensive in-house demand planning solution for a tea manufacturing and retail company with 18 stores, B2B operations, and e-commerce channels. The solution leverages Xentral ERP's API for inventory and production data, combined with MS Fabric for sales analytics, to create an intelligent forecasting system.

**Key Recommendation:** Implement a Streamlit-based demand planning application with Azure backend integration, providing real-time visibility across the supply chain from raw materials to finished goods across all channels.

---

## 1. Current Situation Analysis

### Business Characteristics
- **18 Retail Stores** - Multi-location inventory management
- **B2B Channel** - Bulk orders, contractual relationships
- **E-commerce** - Direct-to-consumer sales
- **Production Facility** - In-house tea blending and packaging
- **Product Type** - Perishable goods with shelf-life considerations

### Data Sources
- **Xentral ERP**: Stock levels, POs, TOs, MOs, BOM, warehouse data
- **MS Fabric**: Sales history, customer analytics
- **Azure**: Cloud infrastructure available

### Key Challenges
1. **Multi-Channel Complexity**: Different demand patterns across retail, B2B, and e-commerce
2. **Perishability**: Tea has limited shelf-life; requires accurate forecasting to minimize waste
3. **Seasonality**: Tea consumption varies by season and type (hot vs. iced tea)
4. **Production Planning**: Coordinate raw material procurement with manufacturing schedules
5. **Multi-Location**: Optimize stock levels across 18 stores plus central warehouse
6. **Transfer Orders**: Efficient inter-store inventory movements

---

## 2. Xentral API Analysis

### ✅ Available & Current API Endpoints (v1)

Based on the latest Xentral API specification (2025), the following endpoints are **available and maintained**:

#### Inventory & Warehouse Management
```
GET/POST /api/v1/warehouse
GET      /api/v1/warehouse/{id}
GET/POST /api/v1/storage-location
GET      /api/v1/storage-item
GET/POST /api/v1/inventory
GET      /api/v1/inventory/{id}
```

#### Product & Article Management
```
GET/POST /api/v1/product
GET      /api/v1/product/{id}
GET/POST /api/v1/product-category
```

#### Supply Chain Operations
```
GET/POST /api/v1/purchase-order
GET      /api/v1/purchase-order/{id}
GET/POST /api/v1/sales-order
GET      /api/v1/sales-order/{id}
GET/POST /api/v1/goods-receipt
```

#### Production Management
```
GET/POST /api/v1/production
GET      /api/v1/production/{id}
```

### ⚠️ API Limitations Identified

1. **No Direct BOM Endpoint**: Bill of Materials not explicitly available in v1 API
   - **Workaround**: May be accessible through production endpoints or require custom queries

2. **Transfer Orders**: Not explicitly documented in v1 API
   - **Workaround**: May need to use warehouse operations or internal movement tracking

3. **REST API Deprecated**: Legacy REST API is in maintenance mode only
   - **Action**: Use only the new Xentral API (v1) for long-term stability

### Authentication
- **Method**: Personal Access Tokens (PAT)
- **Scope**: Configured per resource (inventory, products, orders, etc.)

---

## 3. Forecasting Methodology for Tea Company

### Recommended Forecasting Approaches

#### A. Multi-Level Forecasting Strategy

**1. Hierarchical Forecasting**
```
Total Company Demand
├── Channel Level (Retail / B2B / E-commerce)
│   ├── Store Level (Store 1-18)
│   │   └── SKU Level (Individual tea products)
│   ├── B2B Account Level
│   │   └── SKU Level
│   └── E-commerce
│       └── SKU Level
```

**Benefits for Tea Company:**
- Top-down constraints ensure realistic overall targets
- Bottom-up detail enables store-specific inventory optimization
- Reconciliation prevents over/under allocation across channels

#### B. Time-Series Forecasting Models

**Short-Term (1-4 weeks) - Operational Planning**
- **Method**: SARIMA (Seasonal ARIMA) or Prophet
- **Use Case**: Weekly purchase orders, production scheduling
- **Key Features**:
  - Captures weekly seasonality (weekday vs. weekend patterns)
  - Handles holidays and special events
  - Incorporates promotional calendars

**Medium-Term (1-3 months) - Tactical Planning**
- **Method**: XGBoost / LightGBM with feature engineering
- **Use Case**: Transfer order planning, raw material procurement
- **Features to Include**:
  - Historical sales by channel/store/SKU
  - Price changes and promotions
  - Weather data (temperature affects tea consumption)
  - Seasonal indicators (spring: green tea, winter: black tea)
  - Store demographics
  - B2B contract schedules

**Long-Term (3-12 months) - Strategic Planning**
- **Method**: Ensemble models combining multiple approaches
- **Use Case**: Capacity planning, new store openings, product launches
- **Considerations**:
  - Market trends (health tea trends, organic demand)
  - Competitive landscape
  - Economic indicators

#### C. Specialized Forecasting for Tea Business

**1. Shelf-Life Constraints**
```python
# Pseudocode for shelf-life aware forecasting
forecasted_demand = base_forecast(historical_sales)
optimal_order = minimize_waste(
    demand=forecasted_demand,
    shelf_life=product_shelf_life,
    lead_time=supplier_lead_time,
    safety_stock=service_level_target
)
```

**2. Seasonal Decomposition**
- **Peak Seasons**: Winter (hot tea), Summer (iced tea varieties)
- **Promotional Periods**: Holiday gift sets, health awareness months
- **Regional Variations**: Store-specific preferences (urban vs. suburban)

**3. New Product Introduction (NPI) Forecasting**
- Use analog method based on similar historical product launches
- Ramp-up curves for new tea blends

**4. Intermittent Demand Handling**
- For slow-moving SKUs (specialty teas, limited editions)
- Methods: Croston's method or Syntetos-Boylan approximation

#### D. Multi-Channel Specific Considerations

**Retail Stores**
- Store clustering based on demographic and sales patterns
- Cross-store demand correlation (substitute location fulfillment)
- Store-specific events and local marketing

**B2B Channel**
- Contract-based forecasting with known order schedules
- Account-level predictability (higher than retail)
- Volume discount impact on ordering patterns

**E-commerce**
- Higher volatility and promotional sensitivity
- Traffic and conversion rate forecasting
- Shipping logistics optimization

---

## 4. Proposed Solution Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Demand Planning Solution                  │
└─────────────────────────────────────────────────────────────┘

┌──────────────┐        ┌──────────────┐        ┌──────────────┐
│   Xentral    │        │  MS Fabric   │        │    Azure     │
│     ERP      │───────▶│   (Sales)    │───────▶│  Functions   │
│              │  API   │              │  API   │   (ETL)      │
└──────────────┘        └──────────────┘        └──────────────┘
      │                                                 │
      │                                                 │
      │                                                 ▼
      │                                          ┌──────────────┐
      │                                          │    Azure     │
      │                                          │   SQL DB     │
      │                                          │  (Data Mart) │
      │                                          └──────────────┘
      │                                                 │
      │                                                 │
      ▼                                                 ▼
┌──────────────────────────────────────────────────────────────┐
│              Forecasting Engine (Python)                      │
│  - SARIMA / Prophet (Time-series)                            │
│  - XGBoost / LightGBM (ML)                                   │
│  - Hierarchical reconciliation                               │
│  - Shelf-life optimization                                   │
└──────────────────────────────────────────────────────────────┘
                              │
                              │
                              ▼
┌──────────────────────────────────────────────────────────────┐
│            Streamlit Dashboard Application                    │
│                                                               │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────┐ │
│  │  Demand     │  │  Inventory   │  │   Production       │ │
│  │  Forecast   │  │  Optimization│  │   Planning         │ │
│  │  Views      │  │  (Safety     │  │   (MO/PO/TO)      │ │
│  │             │  │   Stock)     │  │                    │ │
│  └─────────────┘  └──────────────┘  └────────────────────┘ │
│                                                               │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────────┐ │
│  │  Multi-     │  │  What-if     │  │   Alerts &         │ │
│  │  Channel    │  │  Scenarios   │  │   Recommendations  │ │
│  │  Dashboard  │  │              │  │                    │ │
│  └─────────────┘  └──────────────┘  └────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
                              │
                              │
                              ▼
┌──────────────────────────────────────────────────────────────┐
│              Integration Layer (Push back)                    │
│  - Export forecasts to Excel/CSV                             │
│  - API endpoints for ERP integration (future)                │
│  - Alerts via email/Teams                                    │
└──────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Data Extraction (Daily/Hourly)**
   - Azure Functions pull data from Xentral API (inventory, POs, TOs, MOs, products)
   - MS Fabric connector extracts sales history and customer data
   - Weather API integration (OpenWeatherMap or similar)

2. **Data Transformation**
   - Clean and normalize data
   - Calculate derived metrics (stock coverage days, sell-through rate, etc.)
   - Store in Azure SQL Database

3. **Forecasting Pipeline (Daily/Weekly)**
   - Run forecasting models based on update schedule
   - Generate forecasts at multiple aggregation levels
   - Apply business rules and constraints
   - Calculate recommended orders (POs, TOs, MOs)

4. **User Interface (Real-time)**
   - Streamlit app provides interactive dashboards
   - Users can override forecasts and adjust parameters
   - What-if scenario analysis
   - Export recommendations

5. **Action & Monitoring**
   - Users review and approve recommendations
   - Export purchase/transfer/manufacturing orders
   - Track forecast accuracy and model performance

---

## 5. Technology Stack

### Core Technologies

| Component | Technology | Justification |
|-----------|-----------|---------------|
| **Frontend** | Streamlit | Rapid development, Python-native, interactive dashboards |
| **Backend** | Python 3.11+ | Rich data science ecosystem (pandas, scikit-learn) |
| **Database** | Azure SQL Database | Managed service, integration with Fabric and Azure |
| **ETL/Orchestration** | Azure Functions / Azure Data Factory | Serverless, scheduled data extraction |
| **Forecasting** | Prophet, statsmodels, scikit-learn, XGBoost | Industry-standard forecasting libraries |
| **Data Viz** | Plotly, Altair | Interactive charts within Streamlit |
| **Authentication** | Azure AD / Streamlit Auth | Secure user management |
| **Hosting** | Azure App Service | Easy Streamlit deployment |
| **API Integration** | requests, aiohttp | Async API calls to Xentral |

### Python Libraries

```python
# Data Processing
pandas
numpy
polars  # Fast alternative to pandas

# Forecasting
prophet  # Facebook's time-series forecasting
statsmodels  # SARIMA, ETS models
scikit-learn  # ML models, feature engineering
xgboost  # Gradient boosting
lightgbm  # Fast gradient boosting
pmdarima  # Auto ARIMA

# Optimization
scipy  # Optimization algorithms
pulp  # Linear programming for inventory optimization

# API & Integration
requests
aiohttp  # Async HTTP calls
pyodbc  # Database connectivity
azure-functions
azure-identity

# Visualization & UI
streamlit
plotly
altair
```

### Why Streamlit over MCP?

**Streamlit Advantages:**
1. **Full Control**: Complete UI customization for business users
2. **Interactive Dashboards**: Real-time filtering, what-if scenarios
3. **Visualization**: Rich charting for demand trends, inventory levels
4. **User Workflow**: Guided process for reviewing and approving forecasts
5. **Rapid Development**: Fast prototyping and iteration
6. **Business User Friendly**: No technical knowledge required

**MCP Considerations:**
- MCP is excellent for integrating AI assistants with external tools
- Less suitable for complex business dashboards requiring custom workflows
- Could be added later for conversational analytics ("What's the forecast for Store 5 next week?")

---

## 6. Feature Specifications

### Phase 1: Core Forecasting (MVP)

#### 1.1 Data Integration
- **Xentral API Connection**
  - Pull inventory levels by warehouse and storage location
  - Retrieve open purchase orders, transfer orders, production orders
  - Product master data with categories and attributes
  - Historical sales orders (if not available, skip and rely on Fabric)

- **MS Fabric Connection**
  - Sales history by SKU, store, channel (daily granularity)
  - Customer segments for B2B forecasting
  - Promotional calendar

- **Data Storage**
  - Centralized data warehouse in Azure SQL
  - Historical archive for model training (2+ years recommended)

#### 1.2 Baseline Forecasting Models
- **SKU-Location Level Forecasts**
  - Weekly forecasts for next 12 weeks
  - Monthly forecasts for next 6 months

- **Algorithms Implemented**
  - SARIMA for stable, seasonal products
  - Prophet for products with trend and multiple seasonality
  - Moving average with seasonal adjustment for new products

- **Forecast Accuracy Metrics**
  - MAPE (Mean Absolute Percentage Error)
  - RMSE (Root Mean Square Error)
  - Bias tracking

#### 1.3 Streamlit Dashboard (MVP)
- **Home Dashboard**
  - Overall demand forecast summary
  - Key metrics: forecast accuracy, out-of-stock risk, overstock alerts

- **Forecast Explorer**
  - Filter by channel, store, product category, SKU
  - Time-series chart with historical sales vs. forecast
  - Confidence intervals

- **Inventory Optimization**
  - Current stock levels vs. forecasted demand
  - Recommended order quantities
  - Days of inventory coverage

- **Export Functionality**
  - Download forecasts as CSV/Excel
  - Purchase order templates

### Phase 2: Advanced Features

#### 2.1 Multi-Channel Intelligence
- **Channel-Specific Models**
  - Retail: Store clustering and collaborative forecasting
  - B2B: Account-level predictive ordering
  - E-commerce: Traffic-based conversion forecasting

- **Cross-Channel Insights**
  - Cannibalization detection (e-commerce impact on stores)
  - Channel shift analysis

#### 2.2 Production Planning Integration
- **BOM-Based Demand Explosion**
  - Calculate raw material requirements based on finished goods forecast
  - Component-level demand aggregation

- **Manufacturing Order Recommendations**
  - Optimal production batch sizes
  - Capacity-constrained scheduling

- **Procurement Planning**
  - Supplier lead-time aware PO recommendations
  - EOQ (Economic Order Quantity) optimization

#### 2.3 Transfer Order Optimization
- **Inter-Store Balancing**
  - Identify overstocked vs. understocked locations
  - Minimize inter-store transfers while maintaining service levels

- **Cost-Aware Routing**
  - Transfer cost vs. stockout cost trade-off

#### 2.4 Advanced Analytics
- **What-If Scenarios**
  - Simulate promotional impact
  - New store opening demand impact
  - Price elasticity modeling

- **Shelf-Life Optimization**
  - FEFO (First Expired, First Out) aware forecasting
  - Waste minimization algorithms

- **ML-Based Demand Sensing**
  - Incorporate real-time signals (weather, social media trends)
  - Short-term forecast refinement

### Phase 3: Automation & Integration

#### 3.1 Automated Order Generation
- **API Push Back to Xentral**
  - Automatically create draft purchase orders
  - Generate transfer orders based on recommendations
  - Trigger manufacturing orders

- **Approval Workflows**
  - Review and approve orders within Streamlit
  - Integration with approval processes

#### 3.2 Alerts & Monitoring
- **Proactive Notifications**
  - Stockout risk alerts
  - Overstock warnings
  - Forecast accuracy degradation
  - Unusual demand patterns detected

- **Delivery Mechanisms**
  - Email notifications
  - Microsoft Teams integration
  - In-app notifications

#### 3.3 Self-Learning System
- **Automated Model Retraining**
  - Weekly/monthly model updates with new data
  - Hyperparameter tuning

- **Feedback Loop**
  - Track user overrides and learn from them
  - Incorporate domain expert knowledge

---

## 7. Implementation Roadmap

### Phase 1: Foundation (Weeks 1-8)

**Week 1-2: Project Setup & Data Discovery**
- Azure infrastructure provisioning
- Xentral API authentication and testing
- MS Fabric data exploration
- Data quality assessment

**Week 3-4: Data Pipeline Development**
- Azure Functions for data extraction
- ETL logic for Xentral API (inventory, POs, products)
- MS Fabric connector setup
- Azure SQL database schema design

**Week 5-6: Baseline Forecasting Models**
- Historical data preparation (2+ years)
- Implement SARIMA and Prophet models
- Model training and validation (80/20 split)
- Forecast accuracy benchmarking

**Week 7-8: MVP Streamlit Dashboard**
- Basic UI framework
- Forecast visualization (time-series charts)
- Inventory view (current stock + forecast)
- Export functionality (CSV)

**Deliverable**: Working MVP with basic forecasting for top 50-100 SKUs across all stores

---

### Phase 2: Enhancement (Weeks 9-16)

**Week 9-10: Multi-Channel Forecasting**
- Separate models for Retail, B2B, E-commerce
- Hierarchical forecast reconciliation
- Channel-specific feature engineering

**Week 11-12: Production Planning Module**
- BOM data integration (manual upload if API unavailable)
- Raw material demand calculation
- Manufacturing order recommendations

**Week 13-14: Transfer Order Optimization**
- Inter-store demand balancing algorithms
- Transfer cost modeling
- Optimization engine (linear programming)

**Week 15-16: Advanced Dashboard Features**
- What-if scenario analysis tool
- Drill-down capabilities (channel → store → SKU)
- User override interface
- Alerts and notifications setup

**Deliverable**: Full-featured demand planning system covering all SKUs and channels

---

### Phase 3: Automation (Weeks 17-20)

**Week 17-18: API Integration for Order Creation**
- Develop Xentral API POST endpoints integration
- Automated draft order generation (PO, TO, MO)
- Approval workflow implementation

**Week 19-20: Monitoring & Optimization**
- Forecast accuracy tracking dashboard
- Model performance monitoring
- A/B testing framework for model improvements
- Documentation and training materials

**Deliverable**: Fully automated system with continuous improvement capabilities

---

### Phase 4: Refinement & Scale (Ongoing)

- Expand to long-tail SKUs
- Incorporate external data sources (weather, economic indicators)
- Advanced ML techniques (deep learning for complex patterns)
- Mobile-responsive dashboard
- Role-based access control (store managers, buyers, executives)

---

## 8. Expected Outcomes & KPIs

### Business Impact

| Metric | Current State (Estimated) | Target (Post-Implementation) |
|--------|---------------------------|------------------------------|
| **Forecast Accuracy (MAPE)** | 30-40% (manual/intuition) | 15-20% (ML-driven) |
| **Stockout Rate** | 8-10% | <5% |
| **Overstock/Waste** | 5-8% of inventory | <3% |
| **Inventory Turnover** | 6-8x per year | 10-12x per year |
| **Days of Inventory** | 45-60 days | 30-40 days |
| **Time Spent on Planning** | 15-20 hours/week | 5-8 hours/week |

### Financial Benefits (Estimated Annual)

**Assumptions:**
- Annual revenue: €10M (example)
- Inventory carrying cost: 20% of inventory value
- Average inventory: €1.5M
- Waste/obsolescence: 5% of COGS

**Potential Savings:**
- **Reduced inventory holding**: 20% reduction in avg. inventory = €300K × 20% = **€60K/year**
- **Waste reduction**: 50% reduction in waste = 5% × €6M COGS × 50% = **€150K/year**
- **Stockout reduction**: Improved sales from better availability = 2% revenue increase = **€200K/year**
- **Labor efficiency**: 10 hours/week × 50 weeks × €50/hour = **€25K/year**

**Total Estimated Annual Benefit: €435K/year**

**Implementation Cost Estimate:**
- Development (20 weeks × €5K/week): €100K
- Azure infrastructure (annual): €10K/year
- Ongoing maintenance (10%): €10K/year

**ROI: ~300% in Year 1**

---

## 9. Risk Assessment & Mitigation

| Risk | Impact | Likelihood | Mitigation Strategy |
|------|--------|-----------|---------------------|
| **Xentral API limitations (BOM, TO)** | High | Medium | Manual data upload as fallback; engage Xentral support for custom endpoints |
| **Data quality issues** | High | Medium | Data validation layer; alerting for anomalies; manual review process |
| **User adoption resistance** | Medium | Medium | Training sessions; phased rollout; involve key stakeholders early |
| **Forecast accuracy below target** | Medium | Low | Ensemble models; continuous tuning; expert override capabilities |
| **Integration complexity** | Medium | Medium | Iterative development; start with read-only; robust error handling |
| **Scalability concerns** | Low | Low | Azure auto-scaling; optimize queries; data archival strategy |

---

## 10. Xentral API Integration Details

### 10.1 Data Extraction Strategy

#### Inventory & Stock Data
```python
# Pseudocode for inventory extraction
GET /api/v1/warehouse  # Get all warehouses (18 stores + central)
for warehouse in warehouses:
    GET /api/v1/storage-location?warehouse_id={warehouse.id}
    GET /api/v1/storage-item?warehouse_id={warehouse.id}

# Extract current stock by SKU and location
```

#### Purchase Orders
```python
GET /api/v1/purchase-order?status=open
GET /api/v1/purchase-order?status=in_transit

# Extract: PO number, supplier, SKU, quantity, expected delivery date
```

#### Sales Orders (if available in Xentral)
```python
GET /api/v1/sales-order?created_from={start_date}&created_to={end_date}

# Extract: Order date, channel, store, SKU, quantity
# Supplement with MS Fabric data if more comprehensive
```

#### Production Orders
```python
GET /api/v1/production?status=planned
GET /api/v1/production?status=in_progress

# Extract: Production schedule, SKU, quantity, estimated completion
```

#### Products & BOM
```python
GET /api/v1/product  # Get all products with attributes
GET /api/v1/product/{id}  # Get detailed product info

# BOM data: If not available via API, consider:
# 1. Manual CSV upload to system
# 2. Request custom API endpoint from Xentral
# 3. Direct database read if feasible
```

### 10.2 API Rate Limits & Optimization

- **Rate Limit Handling**: Implement exponential backoff and retry logic
- **Pagination**: Use offset/limit parameters for large datasets
- **Incremental Updates**: Use timestamp filters to fetch only changed records
- **Caching**: Cache product master data (changes infrequently)

### 10.3 Authentication Setup

```python
import requests

XENTRAL_BASE_URL = "https://{company}.xentral.biz/api/v1"
PERSONAL_ACCESS_TOKEN = "your_pat_here"

headers = {
    "Authorization": f"Bearer {PERSONAL_ACCESS_TOKEN}",
    "Content-Type": "application/json"
}

response = requests.get(f"{XENTRAL_BASE_URL}/product", headers=headers)
```

### 10.4 Missing API Endpoints - Workarounds

**Bill of Materials (BOM):**
- **Option 1**: Check if BOM data is embedded in production endpoint responses
- **Option 2**: Manual CSV export from Xentral UI → upload to system
- **Option 3**: Contact Xentral support (api@xentral.com) to request BOM endpoint

**Transfer Orders:**
- **Option 1**: Use warehouse/storage-location endpoints to infer transfers
- **Option 2**: Manual tracking in system until API available
- **Option 3**: Request custom endpoint from Xentral

---

## 11. MS Fabric Integration

### Sales Data Extraction

**Options:**
1. **Direct SQL Query** (if Fabric has SQL endpoint)
2. **Power BI REST API** (if data is in Power BI datasets)
3. **Azure Synapse Link** (if using Synapse Analytics)
4. **Export to Azure Data Lake** → read via Azure Functions

**Recommended Approach:**
- Set up scheduled export from Fabric to Azure Data Lake Storage
- Azure Function reads from Data Lake and loads into Azure SQL

**Data Required:**
- Daily sales by SKU, store, channel
- Customer segments (for B2B forecasting)
- Promotional calendar and campaign performance
- Returns/refunds data

---

## 12. Success Criteria

### Technical Success
- [ ] All Xentral API endpoints integrated successfully
- [ ] Daily automated data refresh (>99% uptime)
- [ ] Forecasts generated for 100% of active SKUs
- [ ] Dashboard load time <3 seconds
- [ ] Export functionality works reliably

### Business Success
- [ ] Forecast MAPE improves by 30% within 3 months
- [ ] Stockout incidents reduced by 40% within 6 months
- [ ] Inventory waste reduced by 50% within 6 months
- [ ] 80% user adoption among planners and buyers
- [ ] Positive ROI achieved within 12 months

### User Satisfaction
- [ ] User training completed for all stakeholders
- [ ] Average user satisfaction score >4/5
- [ ] <1 hour/week spent on system maintenance
- [ ] Users report time savings of 50%+ vs. manual process

---

## 13. Next Steps

### Immediate Actions (Week 1)

1. **Stakeholder Alignment**
   - Present proposal to leadership and key users
   - Gather feedback and refine requirements
   - Define success metrics and KPIs

2. **Technical Setup**
   - Provision Azure resources (subscription, resource group)
   - Obtain Xentral API credentials and test access
   - Set up MS Fabric data export pipeline

3. **Team Assembly**
   - Assign project lead (data scientist / analytics engineer)
   - Identify domain experts (tea buyer, production planner, store operations)
   - Plan training schedule

4. **Pilot Scope Definition**
   - Select 3-5 stores for pilot (diverse profiles)
   - Choose 50-100 SKUs representing different categories
   - Define pilot success criteria

### Project Kickoff (Week 2)

- Project charter and governance
- Weekly sprint planning (Agile methodology)
- Set up development environment
- Begin data discovery phase

---

## 14. Appendix

### A. Glossary

- **BOM**: Bill of Materials - recipe of components needed to produce finished goods
- **PO**: Purchase Order - order placed with supplier
- **TO**: Transfer Order - movement of inventory between locations
- **MO**: Manufacturing Order - production work order
- **SKU**: Stock Keeping Unit - unique product identifier
- **MAPE**: Mean Absolute Percentage Error - forecast accuracy metric
- **SARIMA**: Seasonal AutoRegressive Integrated Moving Average - time-series model
- **EOQ**: Economic Order Quantity - optimal order size to minimize costs

### B. References

- Xentral API Documentation: https://developer.xentral.com
- Xentral API Spec (GitHub): https://github.com/xentral/api-spec-public
- Forecasting Best Practices: Hyndman & Athanasopoulos, "Forecasting: Principles and Practice"
- Multi-Channel Retail Forecasting: Research on hybrid ML approaches (PMC9514716)

### C. Contact & Support

- **Xentral API Support**: api@xentral.com
- **Azure Support**: Azure Portal support tickets
- **Project Lead**: [To be assigned]

---

## Conclusion

**This demand planning solution is technically feasible and highly recommended.**

✅ **Xentral API** provides sufficient endpoints for core functionality (inventory, POs, production)
✅ **Workarounds exist** for missing endpoints (BOM, transfer orders)
✅ **MS Fabric integration** complements Xentral with sales analytics
✅ **Streamlit + Azure stack** offers rapid development and scalability
✅ **Tea-specific forecasting** methodology addresses seasonality, perishability, multi-channel complexity
✅ **Strong ROI potential** with estimated 300% return in Year 1

**Recommendation: Proceed with Phase 1 MVP (8 weeks) to validate approach and demonstrate value before full-scale implementation.**

---

*End of Proposal*
