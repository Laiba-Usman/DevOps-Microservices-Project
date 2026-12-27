import os
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    setattr(item, "rep_" + outcome.get_result().when, outcome.get_result())

@pytest.fixture
def browser(request):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Remote(
        command_executor=os.getenv("SELENIUM_URL", "http://127.0.0.1:4444"),
        options=options
    )
    driver.set_page_load_timeout(30)
    driver.get(os.getenv("APP_URL", "http://172.31.9.228:5000/"))

    yield driver

    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        os.makedirs("functional-tests/screenshots", exist_ok=True)
        driver.save_screenshot(
            "functional-tests/screenshots/" + request.node.name + ".png"
        )

    driver.quit()
