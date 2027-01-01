# FactoryFlow Optimizer 🚀
### Factory Reallocation & Shipping Optimization Recommendation System

## 📌 Project Overview

FactoryFlow Optimizer is a Python-based decision-support system designed to improve factory allocation and shipping operations for Nassau Candy Distributor.

The system analyzes historical order data to identify shipping inefficiencies, evaluate factory performance, compare factory allocation scenarios, and recommend better factory assignments.

It helps businesses reduce shipping distances, improve delivery efficiency, optimize factory capacity, and make data-driven operational decisions through an interactive dashboard.

## 🎯 Problem Statement

Companies often face challenges such as:

- High transportation and shipping costs.
- Long delivery distances and lead times.
- Uneven workload across manufacturing factories.
- Inefficient product-to-factory allocation.
- Difficulty comparing alternative factory allocation strategies.
- Limited visibility into operational performance and potential savings.

## 💡 Proposed Solution

FactoryFlow Optimizer analyzes order and shipping data to identify operational problems and recommend improved factory allocation strategies.

It provides an interactive dashboard where users can explore shipping performance, adjust business scenarios, compare recommendations, and evaluate potential cost savings.

## ⭐ Key Features

### 1. Interactive Operations Dashboard
- View total orders, average lead time, average shipping distance, and units.
- Analyze factory-wise operational performance.
- Visualize data using interactive charts and tables.

### 2. Factory Reallocation Recommendations
- Identify potential factory reassignment opportunities.
- Compare current and recommended factory allocations.
- Analyze potential delivery-time improvements.

### 3. Shipping Map Visualization
- Visualize actual factory-to-customer shipping routes.
- Display factory and customer city locations.
- Show recommended factory movement routes.
- Filter map data by city and adjust zoom.

### 4. Scenario Comparison
- Compare current operations with recommended moves.
- Select custom destination factories.
- Calculate days saved per order.
- Compare total days saved and moving costs.

### 5. Factory Capacity Management
- Configure monthly factory capacities.
- Manage Pune, Delhi, and Chennai factory capacities.
- Evaluate projected factory workload.

### 6. Cost and ROI Analysis
- Configure product-wise moving costs.
- Calculate potential financial benefits.
- Evaluate return on investment (ROI).
- Estimate investment payback periods.

### 7. Data Filtering and Export
- Filter orders by date, city, and product.
- View filtered order details.
- Download filtered orders in CSV and Excel formats.
- Export recommendations for further analysis.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Interactive web dashboard |
| Pandas | Data processing and analysis |
| NumPy | Numerical calculations |
| Scikit-learn | Machine learning support |
| Plotly | Data visualization |
| Pydeck | Interactive shipping map |
| Excel / CSV | Data storage and export |
| Visual Studio Code | Development environment |
| Git & GitHub | Version control |

## 📊 Dataset Information

The project dashboard uses order and shipping data.

**Dataset Overview:**
- Total Orders: 2,996
- Factories: 3
- Customer Cities: 6
- Products: 5

**Factories:**
- Pune
- Delhi
- Chennai

**Products:**
- Product A
- Product B
- Product C
- Product D
- Product E

**Important Dataset Fields:**
- Order Date
- Ship Date
- Ship Mode
- Customer ID
- City
- Product
- Factory
- Units
- Sales
- Cost
- Lead Days
- Distance (KM)

## 📁 Project Structure

```text
factoryflow-optimizer/
│
├── data/
│   └── orders.csv
│
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── other project modules
```

*Update this structure to match your actual project files.*

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/factoryflow-optimizer.git
```

### Step 2: Open Project Folder

```bash
cd factoryflow-optimizer
```

### Step 3: Create Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Dashboard

```bash
python -m streamlit run main.py
```

### Step 7: Open in Browser

```text
http://localhost:8501
```

## 📈 Expected Business Benefits

- Better factory allocation decisions.
- Reduced shipping distances.
- Improved delivery efficiency.
- More effective factory capacity utilization.
- Better visibility into shipping costs.
- Data-driven operational planning.
- Improved business profitability.

*Actual savings depend on the selected scenario, factory capacity, moving costs, and operational feasibility.*

## 🔮 Future Enhancements

- Real-time shipping and transportation tracking.
- Integration with live factory inventory systems.
- Advanced demand forecasting.
- More sophisticated route optimization.
- Automated factory allocation recommendations.
- Cloud deployment and user authentication.
- Integration with ERP and supply chain management systems.

## 👨‍💻 Developer

**Project Name:** Factory Reallocation & Shipping Optimization Recommendation System

**Project Type:** Data Analytics & Decision Support System

**Domain:** Supply Chain Management and Factory Optimization

**Developed Using:** Python and Streamlit

## 🏁 Conclusion

FactoryFlow Optimizer provides an interactive approach to understanding factory operations and shipping performance. By combining data analysis, scenario comparison, factory capacity planning, and shipping visualization, the system supports smarter factory reallocation and supply chain decisions.

---

⭐ If you find this project useful, feel free to explore the repository and share your feedback!
