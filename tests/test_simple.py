from selenium import webdriver
from selenium.webdriver.chrome.service import Service
import os

def test_chrome_driver():
    """Простой тест для проверки работы драйвера"""
    
    # Путь к драйверу
    driver_path = r"C:\Projects\YandexAuthTests\drivers\chromedriver.exe"
    
    # Проверяем, что файл существует
    assert os.path.exists(driver_path), f"Драйвер не найден: {driver_path}"
    print(f"\n✅ Драйвер найден: {driver_path}")
    
    # Запускаем браузер
    service = Service(executable_path=driver_path)
    driver = webdriver.Chrome(service=service)
    
    try:
        driver.get("https://yandex.ru")
        assert "Яндекс" in driver.title
        print(f"✅ Успех! Заголовок страницы: {driver.title}")
    finally:
        driver.quit()
        print("✅ Браузер закрыт")


if __name__ == "__main__":
    test_chrome_driver()