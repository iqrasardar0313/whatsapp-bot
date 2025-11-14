"""
whatsapp_random_animals_final.py
Run: python whatsapp_random_animals_final.py
This bot opens Chrome, asks for a contact, waits for QR scan, and sends
10 random animal messages directly to contact inbox (not search bar).
"""

import time
import random
import pyperclip
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementClickInterceptedException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# --- Animal list ---
ANIMALS = [
    "dog", "cat", "buffalo", "lion", "tiger", "elephant", "rabbit", "fox",
    "wolf", "horse", "donkey", "monkey", "giraffe", "zebra", "panda",
    "kangaroo", "sheep", "goat", "bear", "hamster", "parrot", "duck"
]

# --- Message templates ---
MESSAGE_TEMPLATES = [
    "You are a {}.",
    "U r a {}!",
    "Guess what — you're a {}.",
    "Hi — you're a {} today.",
    "Just saying: you're a {}."
]

def main():
    contact = input("Enter exact contact name (as shown in WhatsApp): ").strip()
    if not contact:
        print("Contact name required. Exiting.")
        return

    # Pick 10 unique animals
    if len(ANIMALS) >= 10:
        chosen_animals = random.sample(ANIMALS, 10)
    else:
        chosen_animals = [random.choice(ANIMALS) for _ in range(10)]

    print("Launching Chrome and opening WhatsApp Web...")
    options = webdriver.ChromeOptions()
    # Optional: keep login saved
    # options.add_argument(r"user-data-dir=C:\Users\<YourUser>\AppData\Local\Google\Chrome\User Data\WHATSAPP_PROFILE")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.get("https://web.whatsapp.com")
    wait = WebDriverWait(driver, 60)

    print("Please scan the QR code in the opened browser (if not already logged in).")

    # Wait until WhatsApp Web loads
    try:
        wait.until(EC.presence_of_element_located(
            (By.XPATH, "//div[@contenteditable='true'][@data-tab='3']")  # search bar
        ))
    except TimeoutException:
        print("Timeout waiting for WhatsApp Web. Make sure you scanned QR and have internet.")
        driver.quit()
        return

    # --- Search and select contact ---
    try:
        search_box = driver.find_element(By.XPATH, "//div[@contenteditable='true'][@data-tab='3']")
        search_box.click()
        time.sleep(1.5)
        search_box.clear()
        search_box.send_keys(contact)
        time.sleep(1.5)

        contact_xpath = f"//span[@title='{contact}']"
        chat = wait.until(EC.element_to_be_clickable((By.XPATH, contact_xpath)))
        chat.click()
    except Exception:
        print(f"Could not find contact named '{contact}'. Make sure the name matches exactly.")
        driver.quit()
        return

    # Wait a bit for chat to fully load
    time.sleep(2)

    # --- Locate message input box inside chat footer ---
    try:
        input_xpath = "//footer//div[@contenteditable='true' and (@data-tab='6' or @data-tab='10')]"
        input_box = wait.until(EC.element_to_be_clickable((By.XPATH, input_xpath)))
    except TimeoutException:
        print("Message input box not found in chat.")
        driver.quit()
        return

    print(f"Sending 10 messages to {contact}...")

    # --- Send messages ---
    for i, animal in enumerate(chosen_animals, start=1):
        template = random.choice(MESSAGE_TEMPLATES)
        message = template.format(animal)
        try:
            # Always re-find input box
            input_box = driver.find_element(By.XPATH, input_xpath)
            input_box.click()
            time.sleep(0.2)

            # Clipboard paste method
            pyperclip.copy(message)
            input_box.send_keys(Keys.CONTROL, 'v')
            time.sleep(0.2)
            input_box.send_keys(Keys.ENTER)

            print(f"[{i}/10] Sent: {message}")
        except Exception as e:
            print(f"⚠️ Could not send message #{i}: {e}")

        time.sleep(random.uniform(1.2, 3.0))

    print("Done — 10 messages sent.")
    time.sleep(3)
    driver.quit()


if __name__ == "__main__":
    main()
