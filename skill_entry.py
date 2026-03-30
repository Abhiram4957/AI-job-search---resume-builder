
import sys
import os
import argparse
import json
import logging
from main import main as run_main

# Set up logging to a string buffer or just use standard logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("skill_entry")

def get_stats():
    """Returns basic stats about the project state."""
    stats = {"jobs_found": 0, "resumes_tailored": 0, "applications_logged": 0}
    
    # Check resumes
    resume_dir = "data/tailored_resumes"
    if os.path.exists(resume_dir):
        stats["resumes_tailored"] = len([f for f in os.listdir(resume_dir) if f.endswith(".docx")])
        
    # Check applications.xlsx
    excel_path = "data/applications.xlsx"
    if os.path.exists(excel_path):
        import pandas as pd
        try:
            df = pd.read_excel(excel_path)
            stats["applications_logged"] = len(df)
        except:
            pass
            
    return stats

def run_command(command):
    """Executes the project logic based on the command."""
    if command == "status":
        print(json.dumps(get_stats(), indent=2))
        return

    # For other commands, we just run the main logic for now
    # In a more advanced version, we could pass args to main()
    try:
        run_main()
        print("\n[SUCCESS] Operation completed.")
    except Exception as e:
        print(f"\n[ERROR] Operation failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OpenClaw Skill Entry for Resume Builder")
    parser.add_argument("command", choices=["search", "tailor", "full", "status"], help="Command to run")
    args = parser.parse_args()
    
    run_command(args.command)
