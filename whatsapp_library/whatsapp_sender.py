import os
import time
import pickle
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from .logs import logs


class WhatsAppSender:
    def __init__(self, project_dir=None, user_data_dir='User_Data', cookie_path='whatsapp_cookies.pkl'):
        # Use library's directory if no custom project_dir is provided
        self.project_dir = project_dir or os.path.dirname(os.path.abspath(__file__))
        self.cookie_path = os.path.join(self.project_dir, cookie_path)
        self.user_data_dir = os.path.join(self.project_dir, user_data_dir)
        self.driver = None
        self._headless = True  # Default to headless mode
        
        # Ensure user_data_dir exists
        os.makedirs(self.user_data_dir, exist_ok=True)
        
        # Check if user_data directory is empty (first time setup)
        try:
            if not os.listdir(self.user_data_dir):
                logs("User data directory is empty — starting visible browser for initial login.")
                self._headless = False
        except Exception as e:
            logs(f"Could not check user data directory: {e}")
        
        # Initialize driver and open WhatsApp
        self.init_driver(headless=self._headless)
        self.open_whatsapp()

    def build_options(self, headless=True):
        """Build Chrome options with or without headless mode."""
        options = Options()
        options.add_argument(f'--user-data-dir={self.user_data_dir}')
        options.add_argument('--start-maximized')
        
        if headless:
            options.add_argument('--headless=new')  # Chrome's new headless mode
        
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--no-sandbox')
        
        return options

    def init_driver(self, headless=True):
        """
        Initialize the Chrome WebDriver.
        If headless mode fails, retry with visible browser.
        """
        self._headless = headless
        try:
            options = self.build_options(headless=headless)
            self.driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()), 
                options=options
            )
            logs(f"Chrome driver started successfully (headless={headless}).")
        except WebDriverException as e:
            logs(f"Failed to start Chrome driver with headless={headless}: {e}")
            if headless:
                logs("Retrying with visible browser (headless=False)...")
                options = self.build_options(headless=False)
                self.driver = webdriver.Chrome(
                    service=Service(ChromeDriverManager().install()), 
                    options=options
                )
                self._headless = False
                logs("Chrome driver started successfully (visible mode).")
            else:
                # If visible mode also failed, re-raise the exception
                raise

    def save_cookies(self):
        """Save cookies to file for session persistence."""
        try:
            with open(self.cookie_path, 'wb') as filehandler:
                pickle.dump(self.driver.get_cookies(), filehandler)
            logs(f"Cookies saved to {self.cookie_path}.")
        except Exception as e:
            logs(f"Failed to save cookies: {e}")

    def load_cookies(self):
        """Load cookies from file if they exist."""
        if os.path.exists(self.cookie_path):
            try:
                with open(self.cookie_path, 'rb') as cookiesfile:
                    cookies = pickle.load(cookiesfile)
                    for cookie in cookies:
                        try:
                            self.driver.add_cookie(cookie)
                        except Exception:
                            # Skip invalid cookies
                            continue
                logs("Cookies loaded successfully from file.")
            except Exception as e:
                logs(f"Failed to load cookies: {e}")
        else:
            logs("No cookie file found.")

    def open_whatsapp(self, allow_visible_retry=True):
        """
        Open WhatsApp Web and handle login if necessary.
        
        Behavior:
        - If not logged in and driver is headless, restart in visible mode for QR scanning
        - If no cookies exist and visible mode is active, wait for manual login
        - Save cookies after successful login
        """
        self.driver.get('https://web.whatsapp.com')
        logs("Navigated to WhatsApp Web.")
        
        wait = WebDriverWait(self.driver, 15)
        
        try:
            # Try to detect the search bar (indicates user is logged in)
            wait.until(EC.presence_of_element_located((
                By.XPATH, '//*[@id="side"]/div[1]/div/div[2]/div/div/div[1]/p'
            )))
            logs("WhatsApp Web UI detected — successfully logged in.")
            
            # If cookies exist, try to load them to ensure session persistence
            if os.path.exists(self.cookie_path):
                try:
                    self.load_cookies()
                    self.driver.refresh()
                    time.sleep(2)
                except Exception as e:
                    logs(f"Loading cookies failed: {e}")
            
        except TimeoutException:
            # WhatsApp UI not detected - user is not logged in
            logs("WhatsApp Web UI not detected — user is not logged in.")
            
            # If we're in headless mode, restart with visible browser for QR scanning
            if allow_visible_retry and self._headless:
                logs("Restarting browser in visible mode for QR code scanning...")
                try:
                    self.driver.quit()
                except Exception:
                    pass
                
                # Reinitialize with visible browser
                self.init_driver(headless=False)
                # Retry opening WhatsApp (but don't allow another retry to avoid loops)
                self.open_whatsapp(allow_visible_retry=False)
                return
            else:
                # Already in visible mode or retry not allowed
                logs("Please log in manually to WhatsApp Web by scanning the QR code.")
                logs("Waiting 180 seconds for manual login...")
                time.sleep(180)
                
                # Try to save cookies after manual login
                try:
                    self.save_cookies()
                    logs("Login completed. Cookies saved for future sessions.")
                except Exception as e:
                    logs(f"Could not save cookies after manual login: {e}")

    def send_msg(self, name, msg, is_gif=False, gif=None, speed='slow'):
        """
        Send a message to a WhatsApp contact or group.
        
        Parameters:
        - name: Exact contact or group name
        - msg: Message text
        - is_gif: Whether to send an image/GIF
        - gif: Full path to image/GIF file
        - speed: 'slow' (10s), 'medium' (5s), or 'fast' (2s)
        """
        msg = f"{msg}\n"
        
        # Define sleep profiles based on speed
        sleep_profiles = {
            'slow': 10,
            'medium': 5,
            'fast': 2
        }
        sleep_time = sleep_profiles.get(speed, 10)
        
        wait = WebDriverWait(self.driver, 30)
        logs("Starting message send process...")
        
        # Find and click on search bar
        try:
            search = wait.until(EC.presence_of_element_located((
                By.XPATH, '//*[@id="side"]/div[1]/div/div[2]/div/div/div[1]/p'
            )))
            logs(f"Entering contact name '{name}' in search bar...")
            search.clear()
            search.send_keys(name)
        except Exception:
            # Try alternative search element
            logs("Primary search element not found, trying alternative...")
            search = wait.until(EC.presence_of_element_located((
                By.CSS_SELECTOR, 'div[title="Search input textbox"]'
            )))
            search.clear()
            search.send_keys(name)
        
        time.sleep(sleep_time)
        
        # Click on the contact/group
        contact = wait.until(EC.presence_of_element_located((
            By.CSS_SELECTOR, f"span[title='{name}']"
        )))
        contact.click()
        logs(f"Opened chat with '{name}'.")
        time.sleep(sleep_time)
        
        # Enter message in text input
        text_input = wait.until(EC.presence_of_element_located((
            By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]'
        )))
        logs("Typing message...")
        text_input.send_keys(msg)
        time.sleep(sleep_time)
        
        # Attach image/GIF if requested
        if is_gif and gif:
            self.get_gif(gif, sleep_time)
        
        # Click send button
        send_button = wait.until(EC.presence_of_element_located((
            By.XPATH, '//*[@id="main"]/footer/div[1]/div/span/div/div[2]/div/div[4]/button/span'
        )))
        send_button.click()
        logs(f"Message sent successfully to '{name}'!")
        time.sleep(sleep_time)

    def get_gif(self, gif_link, sleep_time):
        """
        Attach an image or GIF to the message.
        
        Parameters:
        - gif_link: Full path to the image/GIF file
        - sleep_time: Wait time between actions
        """
        wait = WebDriverWait(self.driver, 30)
        
        # Click attachment button
        attachment_box = wait.until(EC.presence_of_element_located((
            By.XPATH, '//*[@id="main"]/footer/div[1]/div/span/div/div[1]/div[2]/div/div/div/span'
        )))
        attachment_box.click()
        logs('Clicked on attachment box.')
        time.sleep(sleep_time)
        
        # Select file
        image_box = wait.until(EC.presence_of_element_located((
            By.XPATH, '//input[@accept="image/*,video/mp4,video/3gpp,video/quicktime"]'
        )))
        image_box.send_keys(gif_link)
        logs(f'Selected image/GIF: {gif_link}')
        time.sleep(sleep_time)

    def close(self):
        """Close the browser and clean up resources."""
        try:
            if self.driver:
                self.driver.quit()
                logs("Browser closed successfully.")
        except Exception as e:
            logs(f"Error while closing browser: {e}")