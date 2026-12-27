from selenium.webdriver.common.by import By

def test_homepage_title(browser):
    assert browser.title.strip(), "Homepage title is empty"

def test_homepage_body_visible(browser):
    body = browser.find_element(By.TAG_NAME, "body")
    assert body.is_displayed()
    assert len(body.text.strip()) > 0

def test_repository_content(browser):
    assert "repository" in browser.page_source.lower()
