import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException


class TestPhotoTechWorld:

    @pytest.fixture(autouse=True)
    def setup(self):

        # Initialize Chrome WebDriver
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.driver.implicitly_wait(10)
        self.wait = WebDriverWait(self.driver, 10)

        # Load the application
        self.driver.get("file:///C:/ws/Test/index.html")

        yield
        self.driver.quit()

    def login(self, username="admin", password="@Dm1n"):

        username_field = self.driver.find_element(By.ID, "username")
        password_field = self.driver.find_element(By.ID, "password")
        login_button = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Login')]")

        username_field.clear()
        username_field.send_keys(username)
        password_field.clear()
        password_field.send_keys(password)
        login_button.click()

        # Wait for app to be visible after login
        WebDriverWait(self.driver, 5).until(
            EC.presence_of_element_located((By.ID, "app"))
        )

    def is_element_visible(self, element_id):
        try:
            element = self.driver.find_element(By.ID, element_id)
            return element.is_displayed()
        except:
            return False

    def test_01_login_successful(self):

        # Verify login page is displayed initially
        assert self.is_element_visible("loginPage"), "Login page should be visible initially"

        # Perform login
        self.login("admin", "@Dm1n")

        # Verify main app is visible after successful login
        assert self.is_element_visible("app"), "Main app should be visible after login"

        # Verify user initials are displayed
        user_initials = self.driver.find_element(By.ID, "userInitials")
        assert user_initials.is_displayed(), "User initials should be displayed"
        assert user_initials.text == "AD", "User initials should be 'AD' for admin"

    def test_02_login_invalid_credentials(self):

        # Try to login with invalid credentials
        self.login("wronguser", "wrongpass")

        # Verify error message is displayed
        error_element = self.driver.find_element(By.ID, "loginError")
        assert error_element.is_displayed(), "Error message should be displayed"
        assert error_element.text == "Invalid credentials", "Error message text is incorrect"

        # Verify main app is still hidden
        app_element = self.driver.find_element(By.ID, "app")
        assert "hidden" in app_element.get_attribute("class"), "Main app should remain hidden"

    def test_03_navigation_between_tabs(self):

        self.login("admin", "@Dm1n")

        # Define tabs and their corresponding page IDs
        tabs = [
            ("Cameras", "cameras"),
            ("Lenses", "lenses"),
            ("Contact", "contact")
        ]

        for tab_name, page_id in tabs:
            # Click the tab button
            tab_button = self.driver.find_element(By.XPATH, f"//button[contains(text(), '{tab_name}')]")
            tab_button.click()
            time.sleep(0.5)

            # Verify the correct page is displayed
            page = self.driver.find_element(By.ID, page_id)
            assert "hidden" not in page.get_attribute("class"), f"{tab_name} page should be visible"

            # Verify other pages are hidden
            for other_tab, other_page_id in tabs:
                if other_page_id != page_id:
                    other_page = self.driver.find_element(By.ID, other_page_id)
                    assert "hidden" in other_page.get_attribute("class"), f"{other_tab} page should be hidden"

            print(f"✓ Navigation to {tab_name} verified")

    def test_04_contact_form_validation_name_field(self):

        # Login and navigate to Contact page
        self.login("admin", "@Dm1n")
        contact_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Contact')]")
        contact_tab.click()
        time.sleep(0.5)

        # Test empty name submission
        name_field = self.driver.find_element(By.ID, "name")
        name_field.clear()
        name_field.send_keys("")  # Empty name

        email_field = self.driver.find_element(By.ID, "email")
        email_field.clear()
        email_field.send_keys("test@example.com")

        phone_field = self.driver.find_element(By.ID, "phone")
        phone_field.clear()
        phone_field.send_keys("1234567890")

        # Submit form
        submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_button.click()

        # Verify name error message
        name_error = self.driver.find_element(By.ID, "nameError")
        assert name_error.is_displayed(), "Name error should be displayed"
        assert name_error.text == "Name is required", "Name error message is incorrect"

        # Test with valid name
        name_field.clear()
        name_field.send_keys("John Doe")
        submit_button.click()

        assert name_error.text == "", "Name error should disappear when name is provided"

    def test_05_contact_form_validation_email_field(self):

        self.login("admin", "@Dm1n")
        contact_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Contact')]")
        contact_tab.click()
        time.sleep(0.5)

        name_field = self.driver.find_element(By.ID, "name")
        name_field.clear()
        name_field.send_keys("John Doe")

        email_field = self.driver.find_element(By.ID, "email")
        phone_field = self.driver.find_element(By.ID, "phone")
        phone_field.clear()
        phone_field.send_keys("1234567890")

        # Test various invalid email formats
        invalid_emails = [
            ("invalid", "Email must follow example@mail.com"),
            ("missing@domain", "Email must follow example@mail.com"),
            ("@missing.com", "Email must follow example@mail.com"),
            ("user@.com", "Email must follow example@mail.com"),
            ("", "Email is required")
        ]

        for invalid_email, expected_error in invalid_emails:
            email_field.clear()
            email_field.send_keys(invalid_email)

            # Trigger validation by blur or form submission
            submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            submit_button.click()

            # Verify email error message
            email_error = self.driver.find_element(By.ID, "emailError")
            assert email_error.is_displayed(), f"Email error should be displayed for '{invalid_email}'"
            assert email_error.text == expected_error, f"Error message incorrect for '{invalid_email}'"

        # Test with valid email
        valid_email = "john.doe@example.com"
        email_field.clear()
        email_field.send_keys(valid_email)
        submit_button.click()

        email_error = self.driver.find_element(By.ID, "emailError")
        assert email_error.text == "", "No error should be displayed for valid email"

    def test_06_contact_form_validation_phone_field(self):

        self.login("admin", "@Dm1n")
        contact_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Contact')]")
        contact_tab.click()
        time.sleep(0.5)

        name_field = self.driver.find_element(By.ID, "name")
        name_field.clear()
        name_field.send_keys("John Doe")

        email_field = self.driver.find_element(By.ID, "email")
        email_field.clear()
        email_field.send_keys("john@example.com")

        phone_field = self.driver.find_element(By.ID, "phone")

        # Test various invalid phone numbers
        invalid_phones = [
            ("", "Phone is required"),
            ("123", "Phone must contain 7-15 digits"),
            ("123456", "Phone must contain 7-15 digits"),
            ("1234567890123456", "Phone must contain 7-15 digits"),
            ("abc123456", "Phone must contain 7-15 digits")
        ]

        for invalid_phone, expected_error in invalid_phones:
            phone_field.clear()
            phone_field.send_keys(invalid_phone)

            # Trigger validation
            submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            submit_button.click()

            # Verify phone error message
            phone_error = self.driver.find_element(By.ID, "phoneError")
            assert phone_error.is_displayed(), f"Phone error should be displayed for '{invalid_phone}'"
            assert phone_error.text == expected_error, f"Error message incorrect for '{invalid_phone}'"

        # Test with valid phone numbers
        valid_phones = ["1234567890", "+1234567890", "12345678901", "1234567890123"]

        for valid_phone in valid_phones:
            phone_field.clear()
            phone_field.send_keys(valid_phone)
            submit_button.click()

            phone_error = self.driver.find_element(By.ID, "phoneError")
            assert phone_error.text == "", f"No error should be displayed for valid phone '{valid_phone}'"

    def test_07_send_message_button(self):

        self.login("admin", "@Dm1n")
        contact_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Contact')]")
        contact_tab.click()
        time.sleep(0.5)

        # Fill form with valid data
        name_field = self.driver.find_element(By.ID, "name")
        name_field.clear()
        name_field.send_keys("Test User")

        email_field = self.driver.find_element(By.ID, "email")
        email_field.clear()
        email_field.send_keys("test@gmail.com")

        phone_field = self.driver.find_element(By.ID, "phone")
        phone_field.clear()
        phone_field.send_keys("1234567890")

        message_field = self.driver.find_element(By.ID, "message")
        message_field.clear()
        message_field.send_keys("This is a test message for Photo Tech World.")

        # Click Send Message button
        submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_button.click()

        # Verify success message appears
        success_message = self.driver.find_element(By.ID, "formSuccess")
        assert success_message.is_displayed(), "Success message should be displayed"
        assert success_message.text == "Message sent successfully!", "Success message text is incorrect"

    def test_08_send_message_empty_form(self):

        self.login("admin", "@Dm1n")
        contact_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Contact')]")
        contact_tab.click()
        time.sleep(0.5)

        # Clear all fields
        name_field = self.driver.find_element(By.ID, "name")
        name_field.clear()

        email_field = self.driver.find_element(By.ID, "email")
        email_field.clear()

        phone_field = self.driver.find_element(By.ID, "phone")
        phone_field.clear()

        message_field = self.driver.find_element(By.ID, "message")
        message_field.clear()

        # Click Send Message button
        submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_button.click()

        # Verify error messages appear
        name_error = self.driver.find_element(By.ID, "nameError")
        email_error = self.driver.find_element(By.ID, "emailError")
        phone_error = self.driver.find_element(By.ID, "phoneError")

        assert name_error.text == "Name is required", "Name error should be displayed"
        assert email_error.text == "Email is required", "Email error should be displayed"
        assert phone_error.text == "Phone is required", "Phone error should be displayed"

        # Verify no success message
        success_message = self.driver.find_element(By.ID, "formSuccess")
        assert success_message.text == "", "Success message should not be displayed"

    def test_09_logout_button(self):

        self.login("admin", "@Dm1n")

        # Verify main app is visible
        assert self.is_element_visible("app"), "Main app should be visible after login"

        # Click logout button
        logout_button = self.driver.find_element(By.CLASS_NAME, "logout")
        logout_button.click()

        time.sleep(1)

        assert self.is_element_visible("loginPage"), "Login page should be visible after logout"

        # Verify main app is hidden
        try:
            app_element = self.driver.find_element(By.ID, "app")
            assert "hidden" in app_element.get_attribute("class") or not app_element.is_displayed(), \
                "Main app should be hidden after logout"
        except:
            pass

    def test_10_complete_workflow(self):

        # Step 1: Login
        self.login("admin", "@Dm1n")
        print("✓ Step 1: Login successful")

        # Step 2: Navigate through all tabs
        tabs = ["Cameras", "Lenses", "Contact"]
        for tab_name in tabs:
            tab_button = self.driver.find_element(By.XPATH, f"//button[contains(text(), '{tab_name}')]")
            tab_button.click()
            time.sleep(0.5)
            print(f"✓ Step 2: Navigated to {tab_name}")

        # Step 3: Fill contact form
        contact_tab = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Contact')]")
        contact_tab.click()

        name_field = self.driver.find_element(By.ID, "name")
        name_field.send_keys("Workflow Test User")

        email_field = self.driver.find_element(By.ID, "email")
        email_field.send_keys("workflow@test.com")

        phone_field = self.driver.find_element(By.ID, "phone")
        phone_field.send_keys("9876543210")

        message_field = self.driver.find_element(By.ID, "message")
        message_field.send_keys("Testing complete user workflow")

        submit_button = self.driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_button.click()

        success_message = self.driver.find_element(By.ID, "formSuccess")
        assert success_message.text == "Message sent successfully!", "Form submission should succeed"
        print("✓ Step 3: Form submitted successfully")

        # Step 4: Logout
        logout_button = self.driver.find_element(By.CLASS_NAME, "logout")
        logout_button.click()
        time.sleep(1)

        assert self.is_element_visible("loginPage"), "Should return to login page after logout"
        print("✓ Step 4: Logout successful")

if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])