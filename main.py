import sys
import subprocess
import os
import importlib.util

missing_packages = []
if importlib.util.find_spec("mysql.connector") is None:
    missing_packages.append("mysql-connector-python")
if importlib.util.find_spec("PyQt6") is None:
    missing_packages.append("PyQt6")

if missing_packages:
    print(f"Missing packages found: {missing_packages}. Installing automatically...")
    for pkg in missing_packages:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])
    print("Installation complete! Restarting application...")
    os.execl(sys.executable, sys.executable, *sys.argv)

from PyQt6.QtWidgets import QApplication
from controllers.main_controller import MainController


def main():
    app = QApplication(sys.argv)
    
    # Global StyleSheet matching the Mockup
    app.setStyleSheet("""
        QMainWindow {
            background-color: #5B9BD5; /* Light blue main background */
        }
        
        /* Sidebar Styling */
        QFrame#sidebar {
            background-color: #2F5597; /* Dark blue sidebar */
            border-right: 1px solid #1E3A8A;
        }
        QPushButton.sidebar_btn {
            background-color: transparent;
            color: white;
            text-align: left;
            padding: 15px 20px;
            font-size: 12px;
            font-weight: bold;
            border: none;
            border-bottom: 1px solid #3B6BB3;
        }
        QPushButton.sidebar_btn:hover {
            background-color: #3B6BB3;
        }
        QPushButton.sidebar_btn:pressed {
            background-color: #4CAF50; /* Temporary press color */
        }
        QPushButton.sidebar_btn:checked {
            background-color: #4CAF50; /* Active selection color */
            border-left: 4px solid #FFD54F;
        }
        QLabel#sidebar_header {
            background-color: #1E3A8A;
            color: white;
            font-weight: bold;
            font-size: 14px;
            padding: 15px;
            border-radius: 5px;
            margin: 10px;
        }
        
        /* Topbar Styling */
        QFrame#topbar {
            background-color: #2F5597;
        }
        QLabel#topbar_title {
            background-color: #1E3A8A;
            color: white;
            font-weight: bold;
            font-size: 16px;
            padding: 10px 20px;
            border-radius: 4px;
        }
        QLabel#topbar_subtitle {
            color: white;
            font-size: 12px;
            font-style: italic;
        }
        QPushButton.topbar_btn {
            background-color: #8FAADC;
            color: white;
            border-radius: 4px;
            padding: 5px 15px;
            font-weight: bold;
        }
        
        /* Login Card Styling */
        QFrame#login_card {
            background-color: white;
            border-radius: 10px;
            border: 1px solid #1E3A8A;
        }
        QLabel#login_header {
            color: #1E3A8A;
            font-size: 18px;
            font-weight: bold;
            border: 2px solid #1E3A8A;
            border-radius: 15px;
            padding: 5px;
        }
        QLabel.form_label {
            color: #1E3A8A;
            font-weight: bold;
            font-size: 12px;
        }
        QLineEdit {
            border: 1px solid #A6A6A6;
            border-radius: 4px;
            padding: 8px;
            background-color: white;
            color: black;
        }
        QPushButton#login_submit_btn {
            background-color: #5B9BD5;
            color: white;
            font-weight: bold;
            border-radius: 5px;
            padding: 10px;
            border: 1px solid #2F5597;
        }
        QPushButton#login_submit_btn:hover {
            background-color: #2F5597;
        }
        QPushButton.link_btn {
            background-color: transparent;
            color: #2F5597;
            text-decoration: underline;
            border: none;
            font-size: 11px;
        }
    """)
    
    main_window = MainController()
    main_window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
