# Web Demand Planning System

AI-powered demand forecasting and inventory optimization for multi-channel tea retail operations.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Azure](https://img.shields.io/badge/Azure-0078D4?logo=microsoft-azure&logoColor=white)](https://azure.microsoft.com)

---

## Overview

This system provides intelligent demand planning for a tea manufacturing and retail company with 18 stores, B2B operations, and e-commerce channels. It integrates with Xentral ERP for inventory and production data, combined with MS Fabric for sales analytics, to generate accurate forecasts and actionable recommendations.

### Key Capabilities

- **Multi-Channel Forecasting**: Separate models for Retail, B2B, and E-commerce
- **Multi-Location Optimization**: Inventory balancing across 18 stores
- **Production Planning**: BOM-based demand explosion and manufacturing order recommendations
- **Shelf-Life Aware**: Minimize waste for perishable tea products
- **Automated Recommendations**: Purchase orders, transfer orders, and manufacturing orders

---

## Quick Start

### Prerequisites

- Python 3.11 or higher
- Azure account with SQL Database and Functions
- Xentral ERP with API access (Personal Access Token)
- MS Fabric with sales data export capability

### Installation

```bash
# Clone repository
git clone <repository-url>
cd CC_Web_Demand_Planning

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your credentials
```

### Configuration

Edit `.env` with your credentials:

```env
# Xentral API
XENTRAL_BASE_URL=https://your-company.xentral.biz/api/v1
XENTRAL_API_TOKEN=your_personal_access_token

# Azure
AZURE_SQL_CONNECTION_STRING=your_connection_string
AZURE_STORAGE_CONNECTION_STRING=your_storage_connection_string

# MS Fabric
FABRIC_WORKSPACE_ID=your_workspace_id
FABRIC_API_TOKEN=your_fabric_token
```

### Run Application

```bash
# Start Streamlit dashboard
streamlit run src/app.py

# Run ETL pipeline manually
python src/etl/run_pipeline.py
```

---

## Documentation

**Start Here:** [.agent/README.md](.agent/README.md)

**Comprehensive Proposal:** [.agent/Tasks/Xentral_Demand_Planning_Proposal.md](.agent/Tasks/Xentral_Demand_Planning_Proposal.md)

### Documentation Structure

```
.agent/
├── README.md                              # Project overview & getting started
├── Tasks/
│   └── Xentral_Demand_Planning_Proposal.md  # Complete technical proposal
├── System/                                 # (Future) Architecture docs
└── SOP/                                    # (Future) Operations guides
```

---

## Features

### Current Status: Proposal Phase

The project is currently in the proposal and planning phase. The comprehensive proposal document outlines:

- ✅ Xentral API analysis and integration approach
- ✅ Forecasting methodology for tea/perishable goods
- ✅ Multi-channel demand planning strategy
- ✅ System architecture and technology stack
- ✅ Implementation roadmap (20-week phased approach)
- ✅ Expected outcomes and ROI analysis

### Planned Features (MVP - Phase 1)

- [ ] Xentral API integration (inventory, purchase orders, products)
- [ ] MS Fabric sales data pipeline
- [ ] Baseline forecasting models (SARIMA, Prophet)
- [ ] Streamlit dashboard with forecast visualization
- [ ] Inventory optimization recommendations
- [ ] Export functionality (CSV/Excel)

### Future Enhancements (Phase 2-3)

- [ ] Advanced multi-channel forecasting (XGBoost models)
- [ ] Production planning with BOM integration
- [ ] Transfer order optimization
- [ ] What-if scenario analysis
- [ ] Automated order generation (API push to Xentral)
- [ ] Alerts and notifications (email, Teams)
- [ ] Model performance monitoring

---

## Architecture

### High-Level Design

```
┌──────────────┐        ┌──────────────┐        ┌──────────────┐
│   Xentral    │        │  MS Fabric   │        │    Azure     │
│     ERP      │───────▶│   (Sales)    │───────▶│  Functions   │
│              │  API   │              │  API   │   (ETL)      │
└──────────────┘        └──────────────┘        └──────────────┘
                                                        │
                                                        ▼
                                                 ┌──────────────┐
                                                 │    Azure     │
                                                 │   SQL DB     │
                                                 │  (Data Mart) │
                                                 └──────────────┘
                                                        │
                                                        ▼
                                          ┌──────────────────────┐
                                          │  Forecasting Engine  │
                                          │  (Python ML Models)  │
                                          └──────────────────────┘
                                                        │
                                                        ▼
                                          ┌──────────────────────┐
                                          │ Streamlit Dashboard  │
                                          │  (User Interface)    │
                                          └──────────────────────┘
```

### Technology Stack

- **Frontend**: Streamlit (interactive dashboards)
- **Backend**: Python 3.11+ (data processing & ML)
- **Database**: Azure SQL Database (data warehouse)
- **ETL**: Azure Functions (scheduled data extraction)
- **Forecasting**: Prophet, SARIMA, XGBoost
- **Cloud**: Microsoft Azure
- **ERP**: Xentral API v1
- **Analytics**: MS Fabric

---

## Forecasting Methodology

### Multi-Level Approach

1. **Hierarchical Forecasting**: Company → Channel → Store → SKU
2. **Time-Series Models**: SARIMA (seasonality), Prophet (trends)
3. **Machine Learning**: XGBoost (complex feature interactions)
4. **Shelf-Life Optimization**: Minimize waste for perishable goods
5. **Multi-Channel Specificity**: Custom models for Retail, B2B, E-commerce

### Tea-Specific Considerations

- **Seasonality**: Winter (hot tea) vs. Summer (iced tea)
- **Perishability**: 12-24 month shelf-life
- **Multi-Location**: 18 stores with varying demand patterns
- **Promotional Impact**: Campaign and event-driven demand
- **Weather Sensitivity**: Temperature correlation with tea consumption

---

## Expected Outcomes

| Metric | Current (Est.) | Target | Improvement |
|--------|---------------|--------|-------------|
| Forecast Accuracy (MAPE) | 30-40% | 15-20% | ~50% |
| Stockout Rate | 8-10% | <5% | 50%+ |
| Inventory Waste | 5-8% | <3% | 60%+ |
| Planning Time | 15-20 hrs/week | 5-8 hrs/week | 60%+ |
| Inventory Turnover | 6-8x/year | 10-12x/year | 50%+ |

**Estimated Annual Benefit:** €435K/year
**Implementation Cost:** €100K (one-time) + €20K/year (ongoing)
**ROI:** ~300% in Year 1

---

## Implementation Roadmap

### Phase 1: Foundation (8 weeks)
- Week 1-2: Data discovery & API testing
- Week 3-4: ETL pipeline development
- Week 5-6: Baseline forecasting models
- Week 7-8: MVP Streamlit dashboard

### Phase 2: Enhancement (8 weeks)
- Multi-channel forecasting
- Production planning with BOM
- Transfer order optimization
- Advanced dashboard features

### Phase 3: Automation (4 weeks)
- Automated order generation
- Alerts and monitoring
- Continuous improvement framework

**Total Estimated Duration:** 20 weeks

---

## Project Status

- ✅ **Proposal Completed**: Comprehensive analysis and recommendations
- 🔲 **Stakeholder Approval**: Pending review
- 🔲 **Azure Setup**: Infrastructure provisioning
- 🔲 **Xentral API Access**: Credential setup and testing
- 🔲 **Development Kickoff**: Phase 1 start

---

## Xentral API Integration

### Available Endpoints (v1)

The system uses the following Xentral API endpoints:

**Inventory & Warehouse:**
- `GET/POST /api/v1/warehouse`
- `GET/POST /api/v1/storage-location`
- `GET /api/v1/storage-item`
- `GET/POST /api/v1/inventory`

**Orders:**
- `GET/POST /api/v1/purchase-order`
- `GET/POST /api/v1/sales-order`
- `GET/POST /api/v1/goods-receipt`

**Products:**
- `GET/POST /api/v1/product`
- `GET/POST /api/v1/product-category`

**Production:**
- `GET/POST /api/v1/production`

### Known Limitations

- **Bill of Materials (BOM)**: Not directly available via API
  - Workaround: Manual CSV upload or custom endpoint request
- **Transfer Orders**: Not explicitly documented in v1 API
  - Workaround: Use warehouse operations or manual tracking

---

## Contributing

This is an internal project. For questions or suggestions:

1. Review the proposal document: [.agent/Tasks/Xentral_Demand_Planning_Proposal.md](.agent/Tasks/Xentral_Demand_Planning_Proposal.md)
2. Check existing documentation in `.agent/`
3. Contact the project lead

---

## Resources

- **Xentral API Documentation**: https://developer.xentral.com
- **Xentral API Spec (GitHub)**: https://github.com/xentral/api-spec-public
- **Azure Documentation**: https://docs.microsoft.com/azure
- **Streamlit Documentation**: https://docs.streamlit.io
- **Prophet Documentation**: https://facebook.github.io/prophet/

---

## License

Internal use only. All rights reserved.

---

## Contact

- **Project Lead**: [To be assigned]
- **Xentral Support**: api@xentral.com
- **Technical Issues**: [Contact information]

---

*Last Updated: January 2025*
