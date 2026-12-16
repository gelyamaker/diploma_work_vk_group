import re
import allure
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from configuration.config_provider import ConfigProvider


class BasePage:
    """
    Класс BasePage содержит общие методы для работы со страницами.

    :ivar url: ссылка на сообщество VK.
    :vartype url: str
    :ivar driver: Объект драйвера Selenium.
    :vartype driver: WebDriver
    :ivar wait: Явное ожидание для элементов.
    :vartype wait: WebDriverWait
    """
    def __init__(self, driver: WebDriver) -> None:
        """
        Конструктор класса BasePage.

        :param driver: WebDriver — объект драйвера Selenium.
        """
        start_url = ConfigProvider().get("ui", "start_url")
        self.start_url = start_url
        base_url = ConfigProvider().get("ui", "base_url")
        self.url = base_url
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    @allure.step("Открытие страницы сообщества")
    def open(self):
        """
        Открывает страницу сообщества через главную страницу.
        """
        self.driver.get(self.start_url)
        self.wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, '[href="/groups"]')))
        self.driver.get(self.url)

    @allure.step("Обновление текущей страницы")
    def refresh(self):
        """
        Обновляет текущую страницу.
        """
        self.driver.refresh()

    @allure.step("Получить текущий URL")
    def get_current_url(self) -> str:
        """
        Получает текущий URL.

        :return: str — Текущий URL.
        """
        return self.driver.current_url

    @staticmethod
    @allure.step("Нормализовать полученный текст")
    def tokenize_text(text: str) -> str:
        """
        Заменяет любые небуквенные и нецифровые символы на обычный пробел, а
        затем убирает лишние пробелы.

        :param text: str — Исходный текст.

        :return: str  — Текст без неразрывных пробелов.
        """
        cleaned = re.sub(r"[^a-zA-Zа-яА-ЯёЁ0-9]+", " ", text.lower())
        return cleaned.strip()
