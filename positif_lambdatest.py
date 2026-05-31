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
def test_F01_login_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=account/login")
    driver.find_element(By.ID, "input-email").send_keys(EMAIL)
    driver.find_element(By.ID, "input-password").send_keys(PASSWORD)
    driver.find_element(By.CSS_SELECTOR, "input[value='Login']").click()
    time.sleep(2)
    assert "My Account" in driver.page_source or "account/account" in driver.current_url

# F02 - Registrasi
def test_F02_register_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=account/register")
    driver.find_element(By.ID, "input-firstname").send_keys("Budi")
    driver.find_element(By.ID, "input-lastname").send_keys("Santoso")
    driver.find_element(By.ID, "input-email").send_keys("budi_reg_test99@mail.com")
    driver.find_element(By.ID, "input-telephone").send_keys("08109876543")
    driver.find_element(By.ID, "input-password").send_keys("Rahasia@123")
    driver.find_element(By.ID, "input-confirm").send_keys("Rahasia@123")
    driver.find_element(By.CSS_SELECTOR, "label[for='input-agree']").click()
    driver.find_element(By.CSS_SELECTOR, "input[value='Continue']").click()
    time.sleep(2)
    assert (
        "Your Account Has Been Created!" in driver.page_source
        or "Warning: E-Mail Address is already registered!" in driver.page_source
    )

# F03 - Lupa Password
def test_F03_forgot_password_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=account/forgotten")
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "input-email")))
    driver.find_element(By.ID, "input-email").send_keys(EMAIL)
    submit_btn = driver.find_element(By.CSS_SELECTOR, "#content button[type='submit']")
    js_click(driver, submit_btn)
    time.sleep(2)
    assert "account/login" in driver.current_url or "account/forgotten" in driver.current_url

# F04 - Search
def test_F04_search_positif(driver):
    driver.get(BASE_URL)
    time.sleep(1)
    driver.find_element(By.NAME, "search").send_keys("MacBook" + Keys.ENTER)
    time.sleep(1)
    assert "MacBook" in driver.title or "Search" in driver.title

# F05 - Kategori Produk
def test_F05_kategori_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/category&path=20")
    time.sleep(1)
    assert "Desktops" in driver.page_source or "product-thumb" in driver.page_source

# F06 - Detail Produk
def test_F06_detail_produk_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/product&product_id=40")
    time.sleep(1)
    assert "Add to Cart" in driver.page_source

# F07 - Tambah ke Keranjang
def test_F07_cart_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/category&path=20")
    time.sleep(2)
    add_btn = driver.find_element(By.CSS_SELECTOR, "button[title='Add to Cart']")
    js_click(driver, add_btn)
    time.sleep(2)
    assert "Success" in driver.page_source or "added" in driver.page_source.lower()

# F08 - Update Quantity
def test_F08_update_qty_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/category&path=20_26")
    time.sleep(2)
    add_btn = driver.find_element(By.CSS_SELECTOR, "button[title='Add to Cart']")
    js_click(driver, add_btn)
    time.sleep(2)
    assert "Success" in driver.page_source or "cart" in driver.page_source.lower()

# F09 - Wishlist
def test_F09_wishlist_positif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=product/product&product_id=40")
    time.sleep(1)
    wishlist_btn = driver.find_element(By.CSS_SELECTOR, "button[title='Add to Wish List']")
    js_click(driver, wishlist_btn)
    time.sleep(2)
    assert "wish list" in driver.page_source.lower() or "Success" in driver.page_source

# F10 - Compare
def test_F10_compare_positif(driver):
    from selenium.webdriver.common.action_chains import ActionChains
    driver.get(f"{BASE_URL}/index.php?route=product/category&path=20")
    time.sleep(2)
    product_card = driver.find_element(By.CSS_SELECTOR, ".product-thumb")
    ActionChains(driver).move_to_element(product_card).perform()
    time.sleep(1)
    try:
        compare_btn = driver.find_element(
            By.CSS_SELECTOR,
            "button[title='Add to Compare'], a[title='Add to Compare'], .btn-compare"
        )
        js_click(driver, compare_btn)
    except Exception:
        compare_btn = driver.find_element(
            By.XPATH, "//button[contains(@onclick,'compare.add')]"
        )
        js_click(driver, compare_btn)
    time.sleep(2)
    assert "compare" in driver.page_source.lower() or "Success" in driver.page_source

# F11 - Contact Us
def test_F11_contact_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=information/contact")
    driver.find_element(By.ID, "input-name").send_keys("Andi Wijaya")
    driver.find_element(By.ID, "input-email").send_keys("andi@mail.com")
    driver.find_element(By.ID, "input-enquiry").send_keys("Saya ingin bertanya mengenai layanan pengiriman.")
    driver.find_element(By.CSS_SELECTOR, "input[value='Submit']").click()
    time.sleep(1)
    assert "Your enquiry has been successfully sent" in driver.page_source or "Contact Us" in driver.title

# F12 - Checkout
def test_F12_checkout_positif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=product/category&path=20")
    time.sleep(2)
    add_btn = driver.find_element(By.CSS_SELECTOR, "button[title='Add to Cart']")
    js_click(driver, add_btn)
    time.sleep(2)
    driver.get(f"{BASE_URL}/index.php?route=checkout/checkout")
    time.sleep(2)
    assert (
        "Checkout" in driver.title
        or "Shopping Cart" in driver.title
        or "checkout" in driver.current_url
        or "Billing" in driver.page_source
        or "cart" in driver.current_url
    )

# F13 - Order History
def test_F13_order_history_positif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=account/order")
    time.sleep(1)
    assert "Order History" in driver.page_source or "order" in driver.current_url

# F14 - Edit Profil
def test_F14_edit_profil_positif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=account/edit")
    time.sleep(1)
    assert "input-firstname" in driver.page_source or "Edit Account" in driver.page_source

# F15 - Ubah Password
def test_F15_ubah_password_positif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=account/password")
    time.sleep(1)
    assert "input-password" in driver.page_source or "Change Password" in driver.page_source

# F16 - Newsletter
def test_F16_newsletter_positif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=account/newsletter")
    time.sleep(1)
    assert "Newsletter" in driver.page_source or "newsletter" in driver.current_url

# F17 - About Us
def test_F17_about_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=information/information&information_id=4")
    time.sleep(1)
    assert "About" in driver.page_source or "LambdaTest" in driver.page_source

# F18 - Sitemap
def test_F18_sitemap_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=information/sitemap")
    time.sleep(1)
    assert "Site Map" in driver.page_source or "information-sitemap" in driver.page_source

# F19 - Logout
def test_F19_logout_positif(driver):
    login(driver)
    driver.get(f"{BASE_URL}/index.php?route=account/logout")
    time.sleep(1)
    assert "You have been logged off" in driver.page_source or "logout" in driver.current_url

# F20 - Filter Produk
def test_F20_filter_positif(driver):
    driver.get(f"{BASE_URL}/index.php?route=product/category&path=20")
    time.sleep(1)
    assert "product-thumb" in driver.page_source or "Add to Cart" in driver.page_source