import datetime
import os

def logs(msg):
    """Logs a message with a timestamp to a file in the whatsapp_library folder."""
    current_time = datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    # Get the directory where this logs.py file is located
    current_dir = os.path.dirname(os.path.abspath(__file__))
    log_file_path = os.path.join(current_dir, 'logs.txt')
    
    try:
        with open(log_file_path, 'a', encoding='utf-8') as file:
            file.write(f'\n{msg} - {current_time}')
    except Exception as e:
        # Fallback: print to console if file writing fails
        print(f"[LOG ERROR] Could not write to log file: {e}")
        print(f"[LOG] {msg} - {current_time}")