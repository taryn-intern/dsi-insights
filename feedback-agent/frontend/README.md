# DSI Feedback Dashboard Frontend

A simple web-based dashboard to visualize and analyze customer feedback data from the DSI (Data Security Investigations) product.

## Features

- **Interactive Table**: Displays feedback data with all columns including Priority and Priority Reasoning
- **Visual Indicators**: Color-coded priorities and category badges
- **Statistics Dashboard**: Shows key metrics like total feedback, unique customers, and priority counts
- **File Upload**: Load JSON files directly from your computer
- **API Integration**: Automatically load the latest data from your backend exports
- **Run Workflow**: Execute the entire backend workflow directly from the frontend
- **Responsive Design**: Works on desktop and mobile devices

## How to Use

### Option 1: Run with Flask Server (Recommended)

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the server**:
   ```bash
   python server.py
   ```

3. **Open your browser** and go to: `http://localhost:5000`

4. **Load data** using any of these methods:
   - Click **"Run Workflow"** to execute the full backend workflow and automatically load the results
   - Click **"Load Latest Data"** to fetch the most recent JSON file
   - Click **"Choose File"** to select a specific JSON file from your computer

### Option 2: Open HTML File Directly

1. Simply open `index.html` in your web browser
2. Use the "Choose File" button to load JSON files
3. Note: The "Load Latest Data" and "Run Workflow" features won't work without the server

## Run Workflow Feature

The **"Run Workflow"** button allows you to execute the entire backend workflow directly from the frontend:

1. **One-click execution**: Runs the complete workflow (Kusto data pull → AI analysis → Export → Teams notification)
2. **Real-time status**: Shows progress with spinning animation and completion status
3. **Auto-refresh**: Automatically loads the latest results after workflow completion
4. **Error handling**: Displays detailed error messages if something goes wrong

The workflow includes:
- Pulling fresh data from Kusto
- AI-powered feedback analysis with priority assignment
- Export to CSV and JSON files
- Teams notification with results
- Automatic table update with new data

## Data Format

The dashboard expects JSON data in this format:
```json
[
  {
    "Category": "Feature Request",
    "Feedback": "Add export functionality",
    "Count": 3,
    "Customer": "Customer A",
    "Priority": "P1",
    "Priority Reasoning": "High impact on user workflow",
    "Rationale": "Multiple customers have requested this feature..."
  }
]
```

## Features Explained

### Priority Levels
- **P0 (Red)**: Critical issues affecting security, compliance, or major business impact
- **P1 (Orange)**: Important features or improvements that significantly impact user experience
- **P2 (Green)**: Nice-to-have features or minor improvements
- **P3 (Purple)**: Minor suggestions or low-impact requests

### Category Badges
- **Feature Request**: Blue badge
- **UX Improvement**: Purple badge
- **Bug Report**: Red badge
- **Uncategorized**: Gray badge

### Statistics Panel
- **Total Feedback Items**: Number of unique feedback entries
- **Unique Customers**: Number of different customers providing feedback
- **P0 Count**: Number of critical priority items
- **P1 Count**: Number of high priority items

## API Endpoints

When running the Flask server, these endpoints are available:

- `GET /api/latest-data` - Get the most recent JSON file
- `GET /api/files` - List all available JSON files
- `GET /api/file/<filename>` - Get a specific JSON file
- `POST /api/run-workflow` - Execute the backend workflow

## Troubleshooting

- **"No JSON files found"**: Make sure your backend has exported JSON files to the PowerBIExports directory
- **"Error parsing JSON"**: Check that your JSON file is valid and contains the expected data structure
- **"Workflow failed"**: Check the server console for detailed error messages. Common issues include missing environment variables or authentication problems
- **Server won't start**: Make sure Flask is installed and port 5000 is available
- **Unicode errors**: The system now handles Unicode characters properly, but some special characters may display as "?" in the console output

## Technical Notes

- **Unicode Support**: The backend now properly handles Unicode characters (including Japanese text) in the console output
- **Environment Variables**: The server automatically loads .env files from the parent directory
- **Timeout**: Workflow execution has a 5-minute timeout to prevent hanging
- **Error Logging**: Detailed error messages are logged to help with debugging

## Customization

You can modify the styling by editing the CSS in the `<style>` section of `index.html`. The dashboard uses a Microsoft Fluent Design-inspired theme with blue accent colors. 