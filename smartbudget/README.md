# SmartBudget

An AI-powered expense tracking application with budget prediction capabilities.

## Project Overview

SmartBudget is a full-stack web application that allows users to track their expenses and receive AI-powered predictions about their budget. The application uses a multi-agent system built with LangChain and LangGraph to analyze spending patterns and provide proactive alerts.

### Core Functionality

- Users enter expenses through a web UI (amount, category, description, date)
- Multi-agent AI system processes expenses and predicts budget overruns
- System provides alerts like "At current spending rate, you'll exceed budget by 20th of month"
- Real-time dashboard with charts and predictions

### Tech Stack

- **Backend**: FastAPI (Python 3.11+)
- **Database**: SQLite with SQLAlchemy ORM
- **AI Framework**: LangChain + LangGraph for multi-agent system
- **LLM**: DeepSeek R1 0528 Qwen3 8B (free)
- **Frontend**: HTML/CSS/JavaScript (simple approach)
- **No Redis, PostgreSQL, or complex infrastructure**

## Architecture

### Multi-Agent System (LangGraph)

1. **Data Collection Agent** - Validates input, AI categorization
2. **Analysis Agent** - Calculates spending patterns, daily rates
3. **Prediction Agent** - Forecasts budget overruns with specific dates
4. **Alert Agent** - Generates proactive warnings and recommendations

## Project Structure

```
smartbudget/
├── backend/
│   ├── api/              # FastAPI routers
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── agents/           # Multi-agent system
│   ├── ai/               # AI service implementation
│   ├── database.py       # Database setup
│   ├── main.py           # FastAPI app
│   └── requirements.txt  # Python dependencies
└── frontend/
    ├── css/              # Stylesheets
    ├── js/               # JavaScript files
    └── index.html        # Main HTML file
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js (for development tools, optional)

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd smartbudget
   ```

2. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. Set up DeepSeek API key (optional):
   ```bash
   export DEEPSEEK_API_KEY="your-api-key-here"
   ```
   
   To get your API key:
   - Visit [DeepSeek API](https://platform.deepseek.com/)
   - Sign up for an account
   - Navigate to the API keys section
   - Create a new API key
   - Copy the key and set it as the DEEPSEEK_API_KEY environment variable
   
   Note: The application will work with rule-based logic even without an API key.

4. Start the backend server:
   ```bash
   python app.py
   ```

5. Open `frontend/index.html` in your browser to access the application.

## API Endpoints

- `POST /api/expenses/` - Create a new expense
- `GET /api/expenses/{id}` - Get an expense by ID
- `GET /api/expenses/` - Get all expenses
- `PUT /api/expenses/{id}` - Update an expense
- `DELETE /api/expenses/{id}` - Delete an expense

- `POST /api/budgets/` - Create a new budget
- `GET /api/budgets/{id}` - Get a budget by ID
- `GET /api/budgets/` - Get all budgets
- `PUT /api/budgets/{id}` - Update a budget
- `DELETE /api/budgets/{id}` - Delete a budget

- `GET /api/analysis/dashboard` - Get dashboard data with AI-powered analysis

## Development

### Backend

The backend is built with FastAPI and follows the MVC pattern:

- `main.py` - Entry point and app initialization
- `database.py` - Database setup and session management
- `models/` - SQLAlchemy models
- `schemas/` - Pydantic schemas for validation
- `api/` - FastAPI routers
- `agents/` - Multi-agent system implementation
- `ai/` - AI service implementation with DeepSeek R1 0528 Qwen3 8B

### Frontend

The frontend is a simple HTML/CSS/JavaScript application:

- `index.html` - Main page
- `css/style.css` - Styles
- `js/main.js` - Application logic

## Multi-Agent System

The AI-powered features are implemented using a multi-agent system:

1. **DataCollectionAgent** - Validates and categorizes expenses using DeepSeek AI or rule-based logic
2. **AnalysisAgent** - Analyzes spending patterns
3. **PredictionAgent** - Predicts budget overruns using DeepSeek AI or rule-based logic
4. **AlertAgent** - Generates alerts and recommendations using DeepSeek AI or rule-based logic

## AI Model

This application uses the DeepSeek R1 0528 Qwen3 8B model, which is a free and powerful language model for financial analysis and budget predictions.

To use the AI features, you need to:

1. Get an API key from DeepSeek:
   - Visit [DeepSeek API](https://platform.deepseek.com/)
   - Sign up for an account
   - Navigate to the API keys section
   - Create a new API key
2. Set the `DEEPSEEK_API_KEY` environment variable:
   ```bash
   export DEEPSEEK_API_KEY="your-api-key-here"
   ```

Note: The application includes robust fallback mechanisms that allow it to function with rule-based logic when the AI service is not available.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a pull request

## License

This project is licensed under the MIT License.