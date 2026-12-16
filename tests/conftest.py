import allure
import pytest
from selenium import webdriver
from configuration.config_provider import ConfigProvider
from testdata.data_provider import DataProvider
from api.vk_api import VkApi


@pytest.fixture
def browser(request: pytest.FixtureRequest):
    """
    Фикстура для инициализации и завершения работы браузера с авторизацией
    пользователя.

    :param request: pytest.FixtureRequest —
        паспорт текущего теста с доступом к внутренностям pytest.
    """
    with allure.step("Открыть и настроить браузер с авторизацией "
                     "пользователя"):
        auth_options = webdriver.ChromeOptions()
        auth_options.add_argument(
            r"--user-data-dir="
            r"C:\Users\Admin\Desktop\diploma_work_vk_group\selenium_profile")

        # Убираем экраны первого запуска и синхронизации
        auth_options.add_argument("--no-first-run")
        auth_options.add_argument("--disable-sync")

        # Скрываем маркер автоматизации (важно для VK)
        auth_options.add_argument("--disable-blink-features=AutomationControlled")
        auth_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        auth_options.add_experimental_option("useAutomationExtension", False)

        browser = webdriver.Chrome(options=auth_options)

        if request.node.get_closest_marker("split_view"):
            w = browser.execute_script("return window.screen.availWidth")
            h = browser.execute_script("return window.screen.availHeight")
            browser.set_window_rect(x=0, y=0, width=w // 2, height=h)
        else:
            browser.maximize_window()

        yield browser

    with allure.step("Закрыть браузер"):
        browser.quit()


@pytest.fixture
def browser_incognito(request: pytest.FixtureRequest):
    """
    Фикстура для инициализации и завершения работы браузера в режиме инкогнито.

    :param request: pytest.FixtureRequest —
        паспорт текущего теста с доступом к внутренностям pytest.
    """
    with allure.step("Открыть и настроить браузер в режиме инкогнито"):

        incognito_options = webdriver.ChromeOptions()
        incognito_options.add_argument("--incognito")
        browser = webdriver.Chrome(options=incognito_options)

        if request.node.get_closest_marker("split_view"):
            w = browser.execute_script("return window.screen.availWidth")
            h = browser.execute_script("return window.screen.availHeight")
            browser.set_window_rect(x=w // 2, y=0, width=w // 2, height=h)
        else:
            browser.maximize_window()

        yield browser

    with allure.step("Закрыть браузер в режиме инкогнито"):
        browser.quit()


@pytest.fixture
def api_client() -> VkApi:
    """
    Фикстура для инициализации работы API-клиента с токеном сообщества.

    :return: VkApi — объект апи-клиента с токеном.
    """
    base_url = ConfigProvider().get("api", "base_url")
    token = DataProvider().get("token")
    return VkApi(base_url, token)


@pytest.fixture
def api_client_no_auth() -> VkApi:
    """
    Фикстура для инициализации работы API-клиента с пустым токеном.

    :return: VkApi — объект апи-клиента с пустым токеном.
    """
    base_url = ConfigProvider().get("api", "base_url")
    return VkApi(base_url, "")


@pytest.fixture
def test_data():
    """
    Фикстура для инициализации работы с тестовыми данными.
    """
    return DataProvider()


@pytest.fixture
def get_video_story_id() -> int:
    """
    Фикстура для предварительного создания видеоистории. Возвращает id истории.

    :return: int — Идентификатор истории.
    """
    with allure.step("Предварительно создать историю"):
        base_url = ConfigProvider().get("api", "base_url")
        token = DataProvider().get("token")
        api_with_auth = VkApi(base_url, token)
        api_no_auth = VkApi(base_url, "")

        resp = api_with_auth.get_video_upload_server()

        upload_url = resp.json()["response"]["upload_url"]
        resp = api_no_auth.transfer_video_file(upload_url)

        upload_results = resp.json()["response"]["upload_result"]
        resp = api_with_auth.save_story(upload_results)

    return resp.json()["response"]["items"][0]["id"]


@pytest.fixture
def delete_story():
    """
    Фикстура для удаления истории.
    """
    dictionary = {
        "owner_id": None,
        "story_id": None
    }
    yield dictionary

    owner_id = dictionary.get("owner_id")
    story_id = dictionary.get("story_id")

    if isinstance(owner_id, int) and isinstance(story_id, int):
        base_url = ConfigProvider().get("api", "base_url")
        token = DataProvider().get("token")
        api = VkApi(base_url, token)
        api.delete_story(owner_id, story_id)
