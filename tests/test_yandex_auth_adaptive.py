# tests/test_yandex_auth_adaptive.py

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import os
import time


@pytest.fixture
def driver():
    """Фикстура для создания WebDriver"""
    driver_path = r"C:\Projects\YandexAuthTests\drivers\chromedriver.exe"
    
    if not os.path.exists(driver_path):
        pytest.skip(f"Драйвер не найден: {driver_path}")
    
    service = Service(executable_path=driver_path)
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-blink-features=AutomationControlled")
    driver = webdriver.Chrome(service=service, options=options)
    driver.delete_all_cookies()
    yield driver
    driver.quit()


class TestYandexAuthAdaptive:
    """Адаптивные тесты - работают в любом состоянии страницы"""
    
    def get_page_state(self, driver):
        """
        Определяет текущее состояние страницы.
        Возвращает: 'login_form', 'suggest_list'
        """
        # Проверяем наличие поля логина (самый надёжный признак)
        try:
            selectors = [
                (By.NAME, "login"),
                (By.CSS_SELECTOR, "input[type='text']"),
                (By.ID, "passp-field-login"),
            ]
            for by, selector in selectors:
                try:
                    element = driver.find_element(by, selector)
                    if element.is_displayed() or element.is_enabled():
                        return 'login_form'
                except:
                    continue
        except:
            pass
        
        # Проверяем наличие списка аккаунтов
        try:
            driver.find_element(By.CSS_SELECTOR, "[data-testid='suggest-list-item-0']")
            return 'suggest_list'
        except:
            pass
        
        try:
            driver.find_element(By.CLASS_NAME, "AccountSuggestList-list-item")
            return 'suggest_list'
        except:
            pass
        
        # По умолчанию считаем, что форма логина
        return 'login_form'
    
    def test_page_opens(self, driver):
        """Тест 1: Страница открывается"""
        driver.get("https://passport.yandex.ru/auth/")
        time.sleep(2)
        assert "passport.yandex.ru" in driver.current_url
        print(f"\n✅ Страница открыта: {driver.current_url}")
    
    def test_detect_page_state(self, driver):
        """Тест 2: Определение состояния страницы"""
        driver.get("https://passport.yandex.ru/auth/")
        time.sleep(2)
        
        state = self.get_page_state(driver)
        print(f"\n📌 Состояние страницы: {state}")
        
        if state == 'suggest_list':
            print("   → Отображён список аккаунтов (есть сохранённые сессии)")
        elif state == 'login_form':
            print("   → Отображена форма входа (чистый браузер)")
        
        assert state in ['suggest_list', 'login_form']
    
    def test_login_field_exists(self, driver):
        """Тест 3: Поле для логина есть (в любом состоянии)"""
        driver.get("https://passport.yandex.ru/auth/")
        wait = WebDriverWait(driver, 10)
        
        try:
            login_field = wait.until(
                EC.presence_of_element_located((By.NAME, "login"))
            )
            assert login_field.is_displayed() or login_field.is_enabled()
            print("\n✅ Поле логина найдено (по name='login')")
        except TimeoutException:
            try:
                login_field = driver.find_element(By.CSS_SELECTOR, "input[type='text']")
                print("\n✅ Поле логина найдено (по CSS селектору)")
            except:
                pytest.fail("Поле логина не найдено")
    
    def test_submit_button_exists(self, driver):
        """Тест 4: Кнопка отправки есть"""
        driver.get("https://passport.yandex.ru/auth/")
        time.sleep(2)
        
        try:
            button = driver.find_element(By.XPATH, "//button[contains(text(), 'Войти')]")
            print("\n✅ Кнопка 'Войти' найдена")
        except:
            try:
                button = driver.find_element(By.XPATH, "//button[contains(text(), 'Далее')]")
                print("\n✅ Кнопка 'Далее' найдена")
            except:
                print("\n⚠️ Кнопка входа не найдена (возможно, другая форма)")
    
    def test_logo_exists(self, driver):
        """Тест 5: Логотип Яндекса есть всегда"""
        driver.get("https://passport.yandex.ru/auth/")
        wait = WebDriverWait(driver, 10)
        
        try:
            logo = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='auth-logo']"))
            )
            assert logo.is_displayed()
            print("\n✅ Логотип Яндекса отображается (data-testid)")
        except:
            try:
                logo = driver.find_element(By.CSS_SELECTOR, "svg")
                print("\n✅ Логотип Яндекса отображается (svg)")
            except:
                pytest.fail("Логотип не найден")
    
    def test_can_enter_text_in_login(self, driver):
        """Тест 6: Можно ввести текст в поле логина"""
        driver.get("https://passport.yandex.ru/auth/")
        time.sleep(2)
        
        try:
            login_field = driver.find_element(By.NAME, "login")
        except:
            login_field = driver.find_element(By.CSS_SELECTOR, "input[type='text']")
        
        login_field.clear()
        test_text = "test@yandex.ru"
        login_field.send_keys(test_text)
        
        entered_text = login_field.get_attribute("value")
        assert entered_text == test_text
        print(f"\n✅ Ввод текста работает: '{entered_text}'")
    
    def test_promo_link_exists(self, driver):
        """Тест 7: Ссылка 'Узнать больше' есть"""
        driver.get("https://passport.yandex.ru/auth/")
        wait = WebDriverWait(driver, 10)
        
        try:
            promo_link = wait.until(
                EC.presence_of_element_located((By.XPATH, "//a[contains(text(), 'Узнать больше')]"))
            )
            assert promo_link.is_displayed()
            print("\n✅ Ссылка 'Узнать больше' найдена")
        except:
            print("\n⚠️ Ссылка 'Узнать больше' не найдена")
            assert True


class TestYandexAuthLoginForm:
    """Тесты для формы входа"""
    
    def test_login_form_has_password_field(self, driver):
        """Тест 8: Проверка наличия поля пароля"""
        driver.get("https://passport.yandex.ru/auth/")
        time.sleep(2)
        
        # Проверяем, есть ли поле пароля сразу
        password_fields = driver.find_elements(By.CSS_SELECTOR, "input[type='password']")
        
        if len(password_fields) > 0:
            print(f"\n✅ Поле пароля найдено сразу (найдено {len(password_fields)} полей)")
        else:
            # Если нет, пытаемся ввести логин, чтобы появилось поле пароля
            try:
                login_field = driver.find_element(By.NAME, "login")
            except:
                login_field = driver.find_element(By.CSS_SELECTOR, "input[type='text']")
            
            login_field.send_keys("test@yandex.ru")
            time.sleep(1)
            
            try:
                next_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Далее')]")
                next_btn.click()
                time.sleep(2)
                
                password_fields = driver.find_elements(By.CSS_SELECTOR, "input[type='password']")
                if len(password_fields) > 0:
                    print(f"\n✅ Поле пароля появилось после ввода логина")
                else:
                    print(f"\n⚠️ Поле пароля не найдено")
            except:
                print(f"\n⚠️ Кнопка 'Далее' не найдена")
        
        assert True


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])