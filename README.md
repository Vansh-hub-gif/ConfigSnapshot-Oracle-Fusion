# ConfigSnapshot Prototype

## Overview

ConfigSnapshot is a Python-based prototype that extracts Oracle Fusion Inventory configuration data and generates a structured Excel workbook.

The project currently supports:

- Subinventories
- Locators

The generated workbook contains three sheets:

- Overview
- Subinventories
- Locators

---

# Project Structure

```
ConfigSnapshot/
│
├── config/
│     └── settings.py
│
├── connectors/
│     ├── connector.py
│     ├── mock_connector.py
│     └── oracle_connector.py
│
├── processors/
│     └── mapper.py
│
├── excel/
│     └── workbook_generator.py
│
├── data/
│     └── mock_oracle_response.json
│
├── output/
│
├── main.py
└── README.md
```

---

# Requirements

- Python 3.10 or later
- openpyxl
- requests

Install dependencies:

```bash
pip install openpyxl requests
```

---

# Configuration

Open:

```
config/settings.py
```

For mock testing:

```python
USE_MOCK = True
```

For Oracle Fusion:

```python
USE_MOCK = False

ORACLE_BASE_URL = "<Oracle URL>"
USERNAME = "<Username>"
PASSWORD = "<Password>"
```

---

# Running the Project

Execute:

```bash
python main.py
```

The workbook will be generated inside:

```
output/Configuration_Workbook.xlsx
```

---

# Features

- Oracle Fusion REST API integration
- Mock mode for development
- Automatic Excel workbook generation
- Auto-sized columns
- Styled headers
- Freeze panes
- Auto filters
- Status dashboard
- Error handling
- Modular project structure

---

# Current Objects

- Inventory Subinventories
- Inventory Locators

---

# Future Enhancements

- Organizations
- Item Categories
- Inventory Parameters
- Material Status
- Serial and Lot Configuration
- Additional Oracle Fusion Inventory objects