import os
import sys
import subprocess

def test_workflow_execution():
    """Test if the workflow can be executed from the frontend directory"""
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
            print("ERROR: main.py not found!")
            return False
        
        # Set up environment variables
        env = os.environ.copy()
        env['PYTHONPATH'] = parent_dir + os.pathsep + env.get('PYTHONPATH', '')
        
        print(f"Running: {sys.executable} {main_py_path}")
        print(f"Working directory: {parent_dir}")
        print(f"Python path: {env['PYTHONPATH']}")
        
        # Run with a longer timeout for testing
        result = subprocess.run([
            sys.executable, main_py_path
        ], capture_output=True, text=True, cwd=parent_dir, timeout=300, env=env)  # 5 minutes
        
        print(f"Return code: {result.returncode}")
        print(f"Stdout: {result.stdout}")
        print(f"Stderr: {result.stderr}")
        
        if result.returncode != 0:
            print("ERROR: Workflow failed!")
            return False
        
        print("SUCCESS: Workflow completed!")
        return True
        
    except Exception as e:
        print(f"ERROR: Exception: {str(e)}")
        return False

if __name__ == "__main__":
    test_workflow_execution() 