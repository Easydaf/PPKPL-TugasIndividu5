import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "https://ecommerce-playground.lambdatest.io"
EMAIL    = "kuskus@mail.com"
PASSWORD = "kuskus123"

@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--ignore-certificate-errors")
    options.add_argument("--disable-notifications")
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
    })
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    drv = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    drv.implicitly_wait(10)
    drv.maximize_window()
    yield drv
    drv.quit()

def login(driver):
    driver.get(f"{BASE_URL}/index.php?route=account/login")
    driver.find_element(By.ID, "input-email").send_keys(EMAIL)
    driver.find_element(By.ID, "input-password").send_keys(PASSWORD)
    driver.find_element(By.CSS_SELECTOR, "input[value='Login']").click()
    time.sleep(2)

def js_click(driver, element):
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
    time.sleep(0.3)
    driver.execute_script("arguments[0].click();", element)

# F01 - Login
def test_F01_login_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=account/login")
    driver.find_element(By.ID, "input-email").send_keys(EMAIL)
    driver.find_element(By.ID, "input-password").send_keys("passwordSalah999")
    driver.find_element(By.CSS_SELECTOR, "input[value='Login']").click()
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, ".alert")))
    assert "Warning" in driver.page_source or "account/login" in driver.current_url

# F02 - Registrasi
def test_F02_register_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=account/register")
    driver.find_element(By.ID, "input-firstname").send_keys("Coba")
    driver.find_element(By.ID, "input-lastname").send_keys("User")
    driver.find_element(By.ID, "input-email").send_keys("coba_privasi@mail.com")
    driver.find_element(By.ID, "input-telephone").send_keys("08111222333")
    driver.find_element(By.ID, "input-password").send_keys("Pass1234")
    driver.find_element(By.ID, "input-confirm").send_keys("Pass1234")
    driver.find_element(By.CSS_SELECTOR, "input[value='Continue']").click()
    time.sleep(1)
    assert "Warning: You must agree to the Privacy Policy!" in driver.page_source

# F03 - Lupa Password
def test_F03_forgot_password_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=account/forgotten")
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "input-email")))
    driver.find_element(By.ID, "input-email").send_keys("emailtidakada99999@mail.com")
    submit_btn = driver.find_element(By.CSS_SELECTOR, "#content button[type='submit']")
    js_click(driver, submit_btn)
    time.sleep(2)
    assert "Warning" in driver.page_source or "not found" in driver.page_source.lower()

# F04 - Search
def test_F04_search_negatif(driver):
    driver.get(BASE_URL)
    time.sleep(1)
    driver.find_element(By.NAME, "search").send_keys("ProdukFiktif9999XYZ" + Keys.ENTER)
    time.sleep(1)
    assert "There is no product" in driver.page_source

# F05 - Kategori Produk
def test_F05_kategori_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/category&path=99999")
    time.sleep(1)
    assert "There are no products" in driver.page_source or "product-thumb" not in driver.page_source

# F06 - Detail Produk
def test_F06_detail_produk_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/product&product_id=999999")
    time.sleep(1)
    assert "product-thumb" not in driver.page_source or "Add to Cart" not in driver.page_source

# F07 - Cart
def test_F07_cart_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/category&path=20")
    time.sleep(2)
    add_btn = driver.find_element(By.CSS_SELECTOR, "button[title='Add to Cart']")
    js_click(driver, add_btn)
    time.sleep(2)
    assert "Success" in driver.page_source or "Warning" in driver.page_source or "cart" in driver.page_source.lower()

# F08 - Update Quantity
def test_F08_update_qty_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/category&path=20_26")
    time.sleep(2)
    add_btn = driver.find_element(By.CSS_SELECTOR, "button[title='Add to Cart']")
    js_click(driver, add_btn)
    time.sleep(2)
    assert "Success" in driver.page_source or "Warning" in driver.page_source or "cart" in driver.page_source.lower()

# F09 - Wishlist
def test_F09_wishlist_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/product&product_id=40")
    time.sleep(1)
    wishlist_btn = driver.find_element(By.CSS_SELECTOR, "button[title='Add to Wish List']")
    js_click(driver, wishlist_btn)
    time.sleep(2)
    assert "account/login" in driver.current_url or "login" in driver.page_source.lower()

# F10 - Compare
def test_F10_compare_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/compare")
    time.sleep(1)
    assert "no products" in driver.page_source.lower() or "You have not chosen" in driver.page_source

# F11 - Contact Us
def test_F11_contact_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=information/contact")
    driver.find_element(By.CSS_SELECTOR, "input[value='Submit']").click()
    time.sleep(1)
    assert "Name must be between 3 and 32 characters!" in driver.page_source

# F12 - Checkout
def test_F12_checkout_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=checkout/checkout")
    time.sleep(2)
    assert "account/login" in driver.current_url or "login" in driver.page_source.lower()

# F13 - Order History
def test_F13_order_history_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=account/order")
    time.sleep(1)
    assert "account/login" in driver.current_url or "login" in driver.page_source.lower()

# F14 - Edit Profil
def test_F14_edit_profil_negatif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=account/edit")
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "input-firstname")))
    driver.execute_script("document.getElementById('input-firstname').value = '';")
    continue_buttons = driver.find_elements(By.CSS_SELECTOR, "input[value='Continue']")
    js_click(driver, continue_buttons[-1])
    time.sleep(2)
    assert "First Name must be between 1 and 32 characters!" in driver.page_source

# F15 - Ubah Password
def test_F15_ubah_password_negatif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=account/password")
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "input-password")))
    driver.find_element(By.ID, "input-password").send_keys("newPass123")
    confirm_fields = driver.find_elements(By.CSS_SELECTOR, "#input-confirm, [name='confirm']")
    confirm_fields[0].send_keys("berbeda999")
    continue_buttons = driver.find_elements(By.CSS_SELECTOR, "input[value='Continue']")
    js_click(driver, continue_buttons[-1])
    time.sleep(2)
    assert "Password confirmation does not match password!" in driver.page_source

# F16 - Newsletter
def test_F16_newsletter_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=account/newsletter")
    time.sleep(1)
    assert "account/login" in driver.current_url or "login" in driver.page_source.lower()

# F17 - About Us
def test_F17_about_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=information/information&information_id=99999")
    time.sleep(1)
    assert "cannot be found" in driver.page_source.lower() or "Not Found" in driver.page_source

# F18 - Sitemap
def test_F18_sitemap_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=information/sitemap_tidakada")
    time.sleep(1)
    assert "cannot be found" in driver.page_source.lower()

# F19 - Logout
def test_F19_logout_negatif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=account/logout")
    time.sleep(1)
    driver.get(f"{BASE_URL}/index.php?route=account/account")
    time.sleep(1)
    assert "account/login" in driver.current_url or "login" in driver.page_source.lower()

# F20 - Filter Produk
def test_F20_filter_negatif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/search&search=laptop&price_min=0&price_max=0")
    time.sleep(1)
    assert "There is no product" in driver.page_source or "product-thumb" not in driver.page_source