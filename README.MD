# WhatsApp Sender Library

A Python library for automating WhatsApp Web message sending using Selenium.

## 📁 Folder Structure

```
your_project/
├── whatsapp_library/
│   ├── __init__.py          # (optional but recommended)
│   ├── whatsapp_sender.py   # Main library file
│   ├── logs.py              # Logging utility
│   └── logs.txt             # Log file (auto-created)
└── your_script.py           # Your code using the library
```

## 🚀 Installation

### Prerequisites

```bash
pip install selenium webdriver-manager
```

### Setup

1. Create the `whatsapp_library` folder in your project
2. Place `whatsapp_sender.py` and `logs.py` inside it
3. Create an empty `__init__.py` file in the folder (optional but recommended)

## 📖 Usage Guide

### Basic Import

```python
from whatsapp_library.whatsapp_sender import WhatsAppSender
```

---

## 🔧 Class: `WhatsAppSender`

### Constructor Parameters

#### `__init__(project_dir=None, user_data_dir='User_Data', cookie_path='whatsapp_cookies.pkl')`

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `project_dir` | str | `None` | Directory where user data and cookies will be stored. If `None`, uses the library's directory. |
| `user_data_dir` | str | `'User_Data'` | Folder name for Chrome's user data (session persistence). |
| `cookie_path` | str | `'whatsapp_cookies.pkl'` | File name for storing WhatsApp cookies. |

**Example:**
```python
# Default usage (stores data in library folder)
sender = WhatsAppSender()

# Custom project directory
sender = WhatsAppSender(project_dir='/path/to/your/project')

# Custom folder names
sender = WhatsAppSender(
    user_data_dir='my_chrome_data',
    cookie_path='my_cookies.pkl'
)
```

---

### Method: `send_msg()`

#### `send_msg(name, msg, is_gif=False, gif=None, speed='slow')`

Sends a message to a WhatsApp contact or group.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | *Required* | **Exact** contact or group name as it appears in WhatsApp. |
| `msg` | str | *Required* | Message text to send. |
| `is_gif` | bool | `False` | Set to `True` if you want to send an image/GIF. |
| `gif` | str | `None` | Full file path to the image/GIF file. Required if `is_gif=True`. |
| `speed` | str | `'slow'` | Speed of automation. Options: `'slow'` (10s), `'medium'` (5s), `'fast'` (2s). |

**Example 1: Simple Text Message**
```python
from whatsapp_library.whatsapp_sender import WhatsAppSender

sender = WhatsAppSender()
sender.send_msg(
    name="John Doe",
    msg="Hello! This is an automated message."
)
sender.close()
```

**Example 2: Message with Image/GIF**
```python
sender = WhatsAppSender()
sender.send_msg(
    name="Family Group",
    msg="Check out this meme!",
    is_gif=True,
    gif="/home/user/pictures/funny_meme.jpg"
)
sender.close()
```

**Example 3: Fast Speed**
```python
sender = WhatsAppSender()
sender.send_msg(
    name="Work Chat",
    msg="Quick update: Task completed.",
    speed='fast'  # Waits only 2 seconds between actions
)
sender.close()
```

---

### Method: `close()`

#### `close()`

Closes the browser and cleans up resources.

**Example:**
```python
sender = WhatsAppSender()
try:
    sender.send_msg("Alice", "Hello!")
finally:
    sender.close()  # Always close to free resources
```

---

## 🎯 Complete Example

```python
from whatsapp_library.whatsapp_sender import WhatsAppSender

def send_whatsapp_message():
    # Initialize the sender
    sender = WhatsAppSender()
    
    try:
        # Send a text message
        sender.send_msg(
            name="Mom",
            msg="Hi Mom! Just checking in.",
            speed='medium'
        )
        
        # Send an image with caption
        sender.send_msg(
            name="Friends Group",
            msg="Look at this cool picture!",
            is_gif=True,
            gif="/home/user/Downloads/vacation.jpg",
            speed='slow'
        )
        
        print("Messages sent successfully!")
        
    except Exception as e:
        print(f"Error occurred: {e}")
        
    finally:
        # Always close the browser
        sender.close()

if __name__ == "__main__":
    send_whatsapp_message()
```

---

## ⚙️ How It Works

### First Run (No Login)
1. Browser opens in **visible mode** (you'll see the window)
2. Scan the QR code with your phone
3. Cookies are saved automatically
4. Browser can be used in **headless mode** on next runs

### Subsequent Runs
1. Browser may run in **headless mode** (background)
2. Uses saved cookies/session
3. No QR scanning needed

---

## 📝 Important Notes

### Contact Names
- Use the **exact name** as it appears in your WhatsApp
- Case-sensitive: `"John Doe"` ≠ `"john doe"`
- For groups, use the full group name

### Speed Parameter
- **`slow`**: 10 seconds between actions (safest, recommended for first use)
- **`medium`**: 5 seconds between actions (balanced)
- **`fast`**: 2 seconds between actions (may fail if connection is slow)

### File Paths
- Use **absolute paths** for images: `"/home/user/pic.jpg"` ✅
- Relative paths may not work: `"./pic.jpg"` ❌
- Windows users: `"C:\\Users\\Name\\pic.jpg"` or `r"C:\Users\Name\pic.jpg"`

### Logs
- All actions are logged to `whatsapp_library/logs.txt`
- Check this file to debug issues
- Logs include timestamps for each action

---

## 🐛 Troubleshooting

### "Chrome driver failed to start"
- Make sure Chrome browser is installed
- Run: `pip install --upgrade selenium webdriver-manager`

### "WhatsApp UI not detected"
- Let the browser stay open for 2-3 minutes on first run
- Make sure you scan the QR code
- Check `logs.txt` for detailed error messages

### "Contact not found"
- Verify the contact name is **exactly** as shown in WhatsApp
- Try opening WhatsApp Web manually and copy the name

### Browser keeps opening
- This is normal on first run (for QR scanning)
- After login, it should run in headless mode
- Delete `User_Data` folder to reset session

---

## 📦 Dependencies

```txt
selenium>=4.0.0
webdriver-manager>=3.8.0
```

Install all at once:
```bash
pip install selenium webdriver-manager
```

---

## ⚠️ Disclaimer

This library is for **personal automation** and **educational purposes** only. 

- Do not use for spam or unsolicited messages
- Respect WhatsApp's Terms of Service
- Use responsibly and ethically
- The authors are not responsible for misuse

---

## 📄 License

Free to use and modify for personal projects.

---

## 🤝 Support

If you encounter issues:
1. Check `whatsapp_library/logs.txt` for error details
2. Ensure contact names are exact matches
3. Try with `speed='slow'` first
4. Make sure you're logged into WhatsApp Web