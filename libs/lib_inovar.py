import gzip
import json
import os
import time
import random
import re
import brotli

from seleniumwire import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service

# from utils import transform_events_data


# def get_inovar_events(inovar_school_id, inovar_user, inovar_password):
def get_inovar_events():
    print("Starting Inovar scraping...")

    inovar_school_id = os.getenv("INOVAR_SCHOOL_ID")
    inovar_user = os.getenv("INOVAR_USER")
    inovar_password = os.getenv("INOVAR_PASSWORD")

    # Setup ChromeDriver options
    options = Options()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-dev-tools")
    options.add_argument("--disable-infobars")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920x1080")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    )

    if (os.getenv("ENVIRONMENT") or "ENVIRONMENT" in os.environ) and os.environ.get("ENVIRONMENT").lower() == "local":
        driver = webdriver.Chrome(options=options)
    elif (os.getenv("ENVIRONMENT") or "ENVIRONMENT" in os.environ) and os.environ.get("ENVIRONMENT").lower() == "devcontainer":
        service = Service("/usr/local/bin/chromedriver")
        # Set the binary location for Chrome (Chrome Testing)
        options.binary_location = "/usr/local/bin/chrome"
        options.add_argument(
            "--headless=new"
        )
        seleniumwire_options = {
            "addr": "0.0.0.0",
            "port": 0,  # let it pick a free port
            "verify_ssl": False,
            "disable_encoding": True,
        }
        driver = webdriver.Chrome(
            service=service, options=options, seleniumwire_options=seleniumwire_options
        )
    else:
        service = Service("/usr/bin/chromedriver")
        # Set the binary location for Chromium
        options.binary_location = "/usr/bin/chromium"
        options.add_argument(
            "--headless=new"
        )
        seleniumwire_options = {
            "addr": "0.0.0.0",
            "port": 0,  # let it pick a free port
            "verify_ssl": False,
            "disable_encoding": True,
        }
        driver = webdriver.Chrome(
            service=service, options=options, seleniumwire_options=seleniumwire_options
        )

    # options.add_argument("--profile-directory=Default")
    # options.add_argument("--user-data-dir=/tmp")

    # driver = webdriver.Chrome(options=options)
    # driver = webdriver.Chrome(service=service, options=options, seleniumwire_options=seleniumwire_options)

    print("Navigating to Inovar login page...")

    # Open the base URL once to handle cookie consent
    driver.get(
        "https://" + inovar_school_id + ".inovarmais.com/consulta/app/index.html#/login"
    )
    # time.sleep(random.uniform(3, 7))  # Allow the page to load
    time.sleep(30)  # Allow the page to load

    # Find username and password inputs
    loginInput = driver.find_element(By.XPATH, "//input[@data-ng-model='userName']")
    passwordInput = driver.find_element(
        By.XPATH, "//input[@data-ng-model='userPassword']"
    )

    loginInput.send_keys(inovar_user)
    passwordInput.send_keys(inovar_password)

    try:
        # Find Login button
        loginButton = driver.find_element(
            By.XPATH, "//button[@data-ng-click='logar()']"
        )
        # print(loginButton)

        # Scroll to the login button (make sure it's in view)
        driver.execute_script("arguments[0].scrollIntoView(true);", loginButton)

        # Use JavaScript to click the login button (bypass overlay issues)
        driver.execute_script("arguments[0].click();", loginButton)

        # Add a short delay to wait for the page to load
        # time.sleep(3)
        time.sleep(15)

        print("Logged in, navigating to agenda page...")

        # Next page: Agenda
        # https://${INOVAR_SCHOOL_ID}.inovarmais.com/consulta/app/index.html#horarios
        agendaItem = driver.find_element(By.CSS_SELECTOR, "a[href='#horarios']")
        # print(agendaItem)

        # Scroll to the agenda button (make sure it's in view)
        driver.execute_script("arguments[0].scrollIntoView(true);", agendaItem)

        # Use JavaScript to click the agenda button (bypass overlay issues)
        driver.execute_script("arguments[0].click();", agendaItem)

        # time.sleep(random.uniform(3, 7))  # Allow the page to load
        time.sleep(30)  # Allow the page to load

        # Lets load them all
        loadMore = driver.find_element(
            By.XPATH, "//button[@data-ng-click='AddMoreEvents()']"
        )
        # print(loadMore)

        print("Loading events...")

        # Lets click the button 4 times
        for i in range(1, 5):
            # Scroll to the loadMore button (make sure it's in view)
            driver.execute_script("arguments[0].scrollIntoView(true);", loadMore)
            # Use JavaScript to click the loadMore button (bypass overlay issues)
            driver.execute_script("arguments[0].click();", loadMore)
            # sleep = random.uniform(2, 4)
            sleep = 30
            # print("Sleeping " + str(sleep) + " seconds...")
            time.sleep(sleep)  # Allow the page to load

        requestsCount = len(driver.requests)
        print("Number of requests: " + str(requestsCount))

        # time.sleep(10)  # Allow any final requests to complete
        time.sleep(30)  # Allow any final requests to complete

        # --- STEP 1: find first agendaProf request (class ID) ---
        initial_class_request = next((
            r for r in driver.requests
            if r.response and "/consulta/api/agendaProf/" in r.path
        ), None)

        if not initial_class_request:
            raise Exception("No agendaProf request found — cannot detect class ID")

        # --- STEP 2: extract the numeric class ID ---
        match = re.search(r"/consulta/api/agendaProf/(\d+)/", initial_class_request.path)
        if not match:
            raise Exception("Could not extract class ID from path: " + initial_class_request.path)

        class_id = match.group(1)
        print("Detected class_id:", class_id)

        # --- STEP 3: use class_id in your final JSON query ---
        json_requests = [
            r for r in driver.requests
            if r.response and f"/consulta/api/agendaProf/{class_id}/1/75" in r.path
        ]

        if not json_requests:
            raise Exception("No JSON event requests found for class_id " + class_id)

        request = json_requests[-1]

        print("Decompressing and parsing data...")
        encoding = request.response.headers.get("Content-Encoding", "")
        print(encoding)
        body = request.response.body
        if encoding == "br":
            decoded_string = brotli.decompress(body)
        elif encoding == "gzip":
            decoded_string = gzip.decompress(body)
        else:
            decoded_string = body

        # decoded_string = brotli.decompress(data)
        json_data = json.loads(decoded_string)
        # print(json_data)
        transformed_data = transform_events_data(json_data)
        # print(transformed_data)
        print("Finished Inovar scraping.")
        return transformed_data

    except Exception as e:
        print(f"Error: ", e)
        # break  # Exit the loop if there's an issue with the next button


def transform_events_data(events):
    transformed = []
    for event in events:
        # Extract date and time details
        date_match = re.match(
            r"(\d{2}-\d{2}-\d{4}) \((\d{2}:\d{2})-(\d{2}:\d{2})\)", event["PrettyDate"]
        )
        if not date_match:
            continue

        date, start_time, end_time = date_match.groups()
        # Ensure the 'Date' field is in the correct format (yyyy-mm-dd)
        formatted_date = "-".join(reversed(date.split("-")))

        # Simplify event description
        event_description = event["Evento"]
        simplified_event = re.sub(r",.*$", "", event_description)

        transformed.append(
            {
                "Date": formatted_date,
                "StartTime": "".join(start_time.split()),
                "EndTime": "".join(end_time.split()),
                "Professor": event["Professor"],
                "Disciplina": event["Disciplina"],
                "Evento": simplified_event.strip(),
            }
        )

    return transformed
