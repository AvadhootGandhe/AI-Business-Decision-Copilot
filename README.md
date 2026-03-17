# 🚀 AI Business Decision Copilot

**A Multi-Agent AI System** that helps businesses make **data-driven strategic decisions** by analyzing sales, inventory, and marketing data. Built with **LangChain**, **Gemini**, and **Python**.

---

## 📌 Overview

Businesses often struggle with questions like:

- *Which products should we restock?*
- *Which items are underperforming?*
- *What pricing strategy should we use?*
- *When should we run marketing campaigns?*

This project builds an **AI-powered business intelligence assistant** that automatically analyzes business data from SQLite databases and generates **strategic recommendations** for inventory, pricing, and marketing.

---

## ✨ Features

| Feature | Description |
|--------|-------------|
| **Multi-Agent Architecture** | Five specialized AI agents collaborate in a pipeline |
| **Automated Data Analysis** | Cleans, aggregates, and preprocesses raw business data |
| **Market Trend Detection** | Identifies demand shifts, seasonality, and growth patterns |
| **Demand Forecasting** | Time-series regression to predict future product demand |
| **Strategy Generation** | AI-generated pricing, inventory, and marketing recommendations |
| **REST API** | FastAPI backend for programmatic access |
| **React Dashboard** | Modern UI to select databases and view insights |

---

## 🛠 Tech Stack

| Layer | Technologies |
|-------|--------------|
| **AI / LLM** | LangChain Core, Google Gemini (`gemini-2.0-flash`), `google-generativeai` |
| **ML** | scikit-learn (Linear Regression), NumPy |
| **Data** | pandas, SQLite |
| **Backend** | Python, FastAPI, Uvicorn |
| **Frontend** | React, TypeScript, Vite, Axios |
| **Config** | python-dotenv |

---

## 🧠 Multi-Agent Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  User selects   │────▶│  Data Analyst    │────▶│  Market Trend       │
│  SQLite DB      │     │  Agent           │     │  Agent (LangChain)  │
└─────────────────┘     └──────────────────┘     └──────────┬──────────┘
                                                             │
                                                             ▼
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
│  Business       │◀────│  Report          │◀────│  Strategy           │
│  Insights       │     │  Generator       │     │  Agent (LangChain)  │
└─────────────────┘     └────────▲─────────┘     └──────────┬──────────┘
                                 │                           │
                                 │              ┌────────────┴────────────┐
                                 │              │  Demand Forecast Agent  │
                                 │              │  (scikit-learn)         │
                                 │              └─────────────────────────┘
```

### Agent Responsibilities

| Agent | Role | Tech |
|-------|------|------|
| **Data Analyst** | Cleans data, handles missing values, computes per-product metrics | pandas, NumPy |
| **Market Trend** | Detects trends, seasonality, high/low-growth products | LangChain, Gemini |
| **Demand Forecast** | Predicts future units sold per product | scikit-learn |
| **Strategy** | Generates inventory, pricing, and marketing recommendations | LangChain, Gemini |
| **Report Generator** | Produces human-readable report and structured JSON | tabulate |

---

## 📂 Project Structure

```
project2/
├── api.py                 # FastAPI REST API
├── config.py              # Environment & API keys
├── data_loader.py         # SQLite → pandas loader
├── llm_factory.py         # Gemini client wrapper
├── main.py                # CLI pipeline
├── agents_data_analyst.py # Data cleaning agent
├── agents_market_trend.py # Market trend agent (LangChain)
├── agents_demand_forecast.py
├── agents_strategy.py     # Strategy agent (LangChain)
├── agents_report.py       # Report generator
├── data/                  # SQLite databases (.db)
├── frontend/              # React + Vite app
│   ├── src/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── styles.css
│   └── package.json
├── requirements.txt
├── .env                   # API keys (create this)
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone & Install

```bash
cd project2
pip install -r requirements.txt
```

### 2. Environment Variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

*(Optional: `HUGGINGFACEHUB_API_TOKEN`, `BUSINESS_DB_PATH`)*

### 3. Add Your Data

Place SQLite databases (`.db`) in the `data/` folder. Each DB should have tables: `products`, `sales`, `inventory`.

If you need sample data, run:

```bash
python data.py
```

*(Ensure `data.py` creates `data/business1.db` or adjust paths.)*

### 4. Start the Backend

```bash
uvicorn api:app --reload --port 8000
```

### 5. Start the React Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/databases` | List all `.db` files in `data/` |
| `POST` | `/analyze` | Run full pipeline on selected DB |

**Example:**

```bash
# List databases
curl http://localhost:8000/databases

# Run analysis
curl -X POST http://localhost:8000/analyze -H "Content-Type: application/json" -d '{"db_name":"business1.db"}'
```

---

## 📊 Database Schema

Expected SQLite schema:

- **products**: `product_id`, `product_name`, `category`, `price`
- **sales**: `sale_id`, `product_id`, `month`, `region`, `units_sold`, `revenue`, `marketing_spend`, `discount`
- **inventory**: `inventory_id`, `product_id`, `stock_level`, `reorder_point`, `warehouse_location`

---

## 📈 Example Output

**Executive Summary (AI-generated):**

> Increase inventory of **T-shirts** due to consistent demand growth. Run a **seasonal promotion campaign for Jackets**. Optimal reorder point for T-shirts: **300 units**. Best marketing period: **Early February**.

---

## 👨‍💻 Author

**Avadhoot Gandhe**  
AI & Data Science Student – MITWPU

*Interested in AI agents, business intelligence, and real-world ML applications.*

---

## 📄 License

This project is for educational and portfolio purposes.
