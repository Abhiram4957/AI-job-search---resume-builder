import sys
import subprocess
import os

# Ensure the output uses UTF-8 if the console supports it, or fallback to plain text
def install_and_run():
    print("--- AI Job Agent Launcher ---")
    
    # 2. Check if other requirements are met
    required_packages = [
        "groq",
        "pdfplumber", 
        "python-docx", 
        "pandas", 
        "openpyxl", 
        "python-dotenv", 
        "requests", 
        "beautifulsoup4", 
        "lxml"
    ]
    
    for pkg in required_packages:
        try:
            import_name = pkg.replace("-", "_")
            if pkg == "python-docx": import_name = "docx"
            if pkg == "beautifulsoup4": import_name = "bs4"
            __import__(import_name)
        except ImportError:
            print(f"Installing missing package: {pkg}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

    # 3. Create necessary folders
    os.makedirs("data/tailored_resumes", exist_ok=True)
    os.makedirs("logs", exist_ok=True)

    # 4. Run the main script
    print("\nStarting main.py...\n")
    subprocess.call([sys.executable, "main.py"])

if __name__ == "__main__":
    if sys.platform == 'win32':
        # Force UTF-8 encoding for Windows console to handle any accidental special chars
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    install_and_run()
