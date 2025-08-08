from flask import Flask, render_template, send_from_directory, jsonify, request
import os
import json
from datetime import datetime
import glob
import subprocess
import sys

app = Flask(__name__)

# Serve static files
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

# API endpoint to get the most recent JSON file
@app.route('/api/latest-data')
def get_latest_data():
    try:
        # Look for JSON files in the PowerBIExports directory
        export_dir = r"C:\Users\t-woutaryn\OneDrive - Microsoft\PowerBIExports"
        json_files = glob.glob(os.path.join(export_dir, "feedback_changes_*.json"))
        
        if not json_files:
            return jsonify({"error": "No JSON files found"}), 404
        
        # Get the most recent file
        latest_file = max(json_files, key=os.path.getctime)
        
        with open(latest_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return jsonify({
            "data": data,
            "filename": os.path.basename(latest_file),
            "last_modified": datetime.fromtimestamp(os.path.getmtime(latest_file)).isoformat()
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# API endpoint to get list of available JSON files
@app.route('/api/files')
def get_files():
    try:
        export_dir = r"C:\Users\t-woutaryn\OneDrive - Microsoft\PowerBIExports"
        json_files = glob.glob(os.path.join(export_dir, "feedback_changes_*.json"))
        
        files = []
        for file_path in json_files:
            filename = os.path.basename(file_path)
            modified_time = datetime.fromtimestamp(os.path.getmtime(file_path))
            files.append({
                "filename": filename,
                "modified": modified_time.isoformat(),
                "size": os.path.getsize(file_path)
            })
        
        # Sort by modification time (newest first)
        files.sort(key=lambda x: x["modified"], reverse=True)
        
        return jsonify({"files": files})
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# API endpoint to get specific file
@app.route('/api/file/<filename>')
def get_file(filename):
    try:
        export_dir = r"C:\Users\t-woutaryn\OneDrive - Microsoft\PowerBIExports"
        file_path = os.path.join(export_dir, filename)
        
        if not os.path.exists(file_path):
            return jsonify({"error": "File not found"}), 404
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return jsonify({
            "data": data,
            "filename": filename,
            "last_modified": datetime.fromtimestamp(os.path.getmtime(file_path)).isoformat()
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# API endpoint to run the backend workflow
@app.route('/api/run-workflow', methods=['POST'])
def run_workflow():
    try:
        # Get the path to the main.py file in the parent directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        main_py_path = os.path.join(parent_dir, 'main.py')
        
        print(f"Current directory: {current_dir}")
        print(f"Parent directory: {parent_dir}")
        print(f"Main.py path: {main_py_path}")
        print(f"Main.py exists: {os.path.exists(main_py_path)}")
        
        if not os.path.exists(main_py_path):
            return jsonify({"error": f"main.py not found at {main_py_path}"}), 404
        
        # Set up environment variables
        env = os.environ.copy()
        env['PYTHONPATH'] = parent_dir + os.pathsep + env.get('PYTHONPATH', '')
        
        # Load .env file if it exists
        env_file = os.path.join(parent_dir, '.env')
        if os.path.exists(env_file):
            print(f"Loading .env file: {env_file}")
            with open(env_file, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        env[key] = value
        
        # Run the workflow in a subprocess
        print(f"Running: {sys.executable} {main_py_path}")
        print(f"Working directory: {parent_dir}")
        print(f"Python path: {env['PYTHONPATH']}")
        
        result = subprocess.run([
            sys.executable, main_py_path
        ], capture_output=True, text=True, cwd=parent_dir, timeout=300, env=env)  # 5 minute timeout
        
        print(f"Return code: {result.returncode}")
        print(f"Stdout: {result.stdout}")
        print(f"Stderr: {result.stderr}")
        
        if result.returncode != 0:
            return jsonify({
                "error": f"Workflow failed with return code {result.returncode}",
                "stderr": result.stderr,
                "stdout": result.stdout
            }), 500
        
        return jsonify({
            "message": "Workflow completed successfully",
            "stdout": result.stdout,
            "stderr": result.stderr
        })
    
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Workflow timed out after 5 minutes"}), 500
    except Exception as e:
        print(f"Exception in run_workflow: {str(e)}")
        return jsonify({"error": f"Exception: {str(e)}"}), 500

if __name__ == '__main__':
    print("Starting DSI Feedback Dashboard server...")
    print("Open your browser and go to: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000) 