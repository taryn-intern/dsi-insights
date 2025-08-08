# DSI Feedback Agent

A comprehensive feedback analysis system for the Data Security Investigations (DSI) product that automatically processes customer feedback, categorizes it using AI, and provides a web-based dashboard for visualization.

## 🏗️ Architecture Overview

The system consists of two main components:

1. **Backend** - Python-based data processing and AI analysis pipeline
2. **Frontend** - Web-based dashboard for visualizing and interacting with feedback data

### System Flow

```
Kusto Database → Backend Processing → AI Analysis → Export → Teams Notification → Frontend Dashboard
     ↓                ↓                    ↓           ↓           ↓                ↓
Customer Feedback → Data Extraction → Summarization → CSV/JSON → Teams Alert → Interactive Table
```

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- Azure OpenAI access
- Microsoft Teams webhook URL
- Kusto database access
- OneDrive/SharePoint access for file exports

### 1. Environment Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd feedback-agent
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   # Install backend dependencies
   pip install -r requirements.txt
   
   # Install frontend dependencies
   cd frontend
   pip install -r requirements.txt
   cd ..
   ```

4. **Configure environment variables**:
   Create a `.env` file in the root directory:
   ```env
   # Azure OpenAI Configuration
   AZURE_OPENAI_ENDPOINT=your_azure_openai_endpoint
   AZURE_OPENAI_API_KEY=your_azure_openai_api_key
   AZURE_OPENAI_DEPLOYMENT_NAME=your_deployment_name
   
   # Kusto Configuration
   KUSTO_CLUSTER=https://cxedataplatformcluster.westus2.kusto.windows.net
   KUSTO_DATABASE=cxedata
   KUSTO_FEEDBACK_QUERY=your_kusto_query_here
   
   # Teams Configuration
   TEAMS_WEBHOOK_URL=your_teams_webhook_url
   
   # Power BI Dashboard
   POWERBI_DASHBOARD_URL=your_powerbi_dashboard_url
   ```

### 2. Running the Backend

The backend can be run in several ways:

#### Option A: Run the Complete Workflow
```bash
python main.py
```

This executes the full end-to-end workflow:
1. Pulls data from Kusto
2. Runs AI-powered analysis and categorization
3. Exports results to CSV and JSON
4. Sends Teams notification with results

#### Option B: Run Individual Components
```bash
# Test the agent workflow
python test_agent.py

# Test the notifier
python test_notifier.py

# Run the summarizer directly
python -c "
import asyncio
from src.summarizer import Summarizer
summarizer = Summarizer()
# Add your test data here
"
```

### 3. Running the Frontend

#### Option A: Flask Server (Recommended)
```bash
cd frontend
python server.py
```

Then open your browser to: `http://localhost:5000`

#### Option B: Direct HTML File
Simply open `frontend/index.html` in your web browser (limited functionality).

## 📊 How It Works

### Backend Processing Pipeline

1. **Data Extraction** (`src/kusto_client.py`)
   - Connects to Kusto database using interactive authentication
   - Executes predefined queries to fetch customer feedback
   - Returns structured data as pandas DataFrame

2. **AI Analysis** (`src/summarizer.py`)
   - Uses Azure OpenAI with Semantic Kernel
   - Categorizes feedback into: Feature Request, UX Improvement, Bug Report, Uncategorized
   - Assigns priority levels (P0-P3) based on impact and urgency
   - Groups similar feedback across customers
   - Provides reasoning for priority assignments

3. **Data Export** (`src/exporter.py`)
   - Exports results to CSV and JSON formats
   - Saves files to OneDrive/SharePoint synced folder for Power BI integration
   - Timestamps files for version control

4. **Notifications** (`src/notifier.py`)
   - Sends Teams notifications with feedback summary
   - Includes formatted table and dashboard links
   - Uses Microsoft Teams webhook integration

### Frontend Dashboard Features

- **Interactive Table**: Displays feedback with color-coded priorities and category badges
- **Statistics Panel**: Shows key metrics (total feedback, unique customers, priority counts)
- **File Management**: Load latest data, choose specific files, or run workflow
- **Real-time Updates**: Automatic refresh after workflow execution
- **Responsive Design**: Works on desktop and mobile devices

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `AZURE_OPENAI_ENDPOINT` | Azure OpenAI service endpoint | Yes |
| `AZURE_OPENAI_API_KEY` | Azure OpenAI API key | Yes |
| `AZURE_OPENAI_DEPLOYMENT_NAME` | Azure OpenAI deployment name | Yes |
| `KUSTO_CLUSTER` | Kusto cluster URL | Yes |
| `KUSTO_DATABASE` | Kusto database name | Yes |
| `KUSTO_FEEDBACK_QUERY` | Custom Kusto query (optional) | No |
| `TEAMS_WEBHOOK_URL` | Teams webhook URL for notifications | Yes |
| `POWERBI_DASHBOARD_URL` | Power BI dashboard URL | No |

### Customization

#### Modify Kusto Queries
Edit the query in `src/kusto_client.py`:
```python
CUSTOMER_PRODUCT_ENGAGEMENT_QUERY = """
your_custom_query_here
"""
```

#### Adjust AI Analysis
Modify the prompt in `src/summarizer.py` to change categorization logic or priority assignment.

#### Change Export Location
Update the export directory in `src/exporter.py`:
```python
export_dir = r"your_custom_path"
```

## 📁 Project Structure

```
feedback-agent/
├── main.py                 # Main entry point for backend workflow
├── requirements.txt        # Backend dependencies
├── .env                    # Environment variables (create this)
├── src/
│   ├── agent.py           # Main workflow orchestrator
│   ├── kusto_client.py    # Kusto database integration
│   ├── summarizer.py      # AI-powered feedback analysis
│   ├── exporter.py        # Data export functionality
│   └── notifier.py        # Teams notification system
├── frontend/
│   ├── server.py          # Flask web server
│   ├── index.html         # Dashboard interface
│   ├── requirements.txt   # Frontend dependencies
│   └── README.md          # Frontend-specific documentation
├── data/
│   └── exports/           # Generated export files
└── tests/                 # Test files
```

## 🧪 Testing

### Backend Tests
```bash
# Test the agent workflow
python test_agent.py

# Test the notifier
python test_notifier.py

# Test individual components
python test.py
```

### Frontend Tests
1. Start the Flask server: `cd frontend && python server.py`
2. Open `http://localhost:5000` in your browser
3. Test the "Run Workflow" button
4. Test file loading functionality

## 🐛 Troubleshooting

### Common Issues

1. **Authentication Errors**
   - Ensure Azure OpenAI credentials are correct
   - Check Kusto cluster access permissions
   - Verify Teams webhook URL is valid

2. **Import Errors**
   - Make sure virtual environment is activated
   - Install all dependencies: `pip install -r requirements.txt`
   - Check Python path configuration

3. **Data Loading Issues**
   - Verify Kusto query returns expected data
   - Check export directory permissions
   - Ensure OneDrive/SharePoint sync is working

4. **Frontend Issues**
   - Check if port 5000 is available
   - Verify Flask is installed: `pip install flask`
   - Check browser console for JavaScript errors

### Debug Mode

Enable debug logging by setting environment variables:
```env
DEBUG=true
LOG_LEVEL=DEBUG
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review the frontend-specific README in `frontend/README.md`
3. Check the logs for detailed error messages
4. Contact the development team
