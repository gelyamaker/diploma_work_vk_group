import allure
import pytest
from helpers_api import (checks_for_positive_requests,
                         checks_for_negative_requests,
                         check_has_upload_url_in_response, check_error_info,
                         add_data_for_deleting_story)
from api.vk_api import VkApi
from testdata.data_provider import DataProvider


@pytest.mark.api
@pytest.mark.positive
@allure.story("Управление сообществом")
@allure.title("Получение статистики (сообщество, посты, клипы) за текущий год")
def test_get_stats_for_the_year(api_client: VkApi, test_data: DataProvider):
    """
    Тест проверяет работу вывода статистики группы (сообщество, посты, клипы)
    за текущий год.

    :param api_client: VkApi —
        объект апи-клиента с токеном, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    """
    owner_id = test_data.getint("owner_id")
    resp = api_client.get_stats_for_the_year(owner_id)
    checks_for_positive_requests(resp)


@pytest.mark.api
@pytest.mark.positive
@allure.story("Истории сообщества")
@allure.title("Добавление видео в истории сообщества")
def test_add_video_to_stories(api_client: VkApi, api_client_no_auth: VkApi,
                              test_data: DataProvider, delete_story: dict):
    """
    Тест проверяет работу вывода видеоистории.

    :param api_client: VkApi —
        объект апи-клиента с токеном, переданный фикстурой.
    :param api_client_no_auth: VkApi —
        объект апи-клиента без токена, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    :param delete_story: dict — данные для удаления истории после тестирования.
    """
    resp = api_client.get_video_upload_server()
    json_data = checks_for_positive_requests(resp)
    check_has_upload_url_in_response(json_data)

    upload_url = json_data["response"]["upload_url"]
    resp = api_client_no_auth.transfer_video_file(upload_url)
    json_data = checks_for_positive_requests(resp)
    with allure.step("Проверить наличие ключа 'upload_result' внутри "
                     "'response'"):
        assert "upload_result" in json_data["response"], (
            "Внутри 'response' нет 'upload_result'.")

    upload_results = json_data["response"]["upload_result"]
    resp = api_client.save_story(upload_results)
    json_data = checks_for_positive_requests(resp)
    story_id = json_data["response"]["items"][0]["id"]

    # Удалить историю (через API)
    owner_id = test_data.getint("owner_id")
    add_data_for_deleting_story(owner_id, story_id, delete_story)


@pytest.mark.api
@pytest.mark.positive
@allure.story("Истории сообщества")
@allure.title("Просмотр информации об истории")
def test_get_story_by_id(api_client: VkApi, test_data: DataProvider,
                         get_video_story_id: int, delete_story: dict):
    """
    Тест проверяет работу вывода информации об истории.

    :param api_client: VkApi —
        объект апи-клиента с токеном, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    :param get_video_story_id: int — идентификатор созданной истории.
    :param delete_story: dict — данные для удаления истории после тестирования.
    """
    owner_id = test_data.getint("owner_id")
    story_id = get_video_story_id

    resp = api_client.get_story_by_id(owner_id, story_id)
    checks_for_positive_requests(resp)

    # Удалить историю (через API)
    add_data_for_deleting_story(owner_id, story_id, delete_story)


@pytest.mark.api
@pytest.mark.negative
@allure.story("Управление сообществом")
@allure.title("Создание пустого альбома с недопустимым токеном")
def test_create_album_with_community_token(api_client: VkApi,
                                           test_data: DataProvider):
    """
    Тест проверяет вывод ошибки при создании альбома с токеном сообщества
    (для данного метода нужен токен пользователя).

    :param api_client: VkApi —
        объект апи-клиента с токеном, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    """
    group_id = test_data.getint("group_id")
    resp = api_client.create_album(group_id)
    json_data = checks_for_negative_requests(resp)

    error = json_data["error"]
    code = 27
    msg = "Group authorization failed: method is unavailable with group auth."
    check_error_info(error, code, msg)


@pytest.mark.api
@pytest.mark.negative
@allure.story("Управление сообществом")
@allure.title("Получение информации о группе с неверным id группы")
def test_group_info_with_admin_id(api_client: VkApi, test_data: DataProvider):
    """
    Тест проверяет вывод ошибки при выводе данных о группе с неверным id
    (взят id администратора группы).

    :param api_client: VkApi —
        объект апи-клиента с токеном, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    """
    admin_id = test_data.get("admin_id")
    resp = api_client.get_group_by_id(admin_id)
    json_data = checks_for_negative_requests(resp)

    error = json_data["error"]
    code = 100
    msg = "One of the parameters specified was missing or invalid"
    check_error_info(error, code, msg)


@pytest.mark.api
@pytest.mark.negative
@allure.story("Истории сообщества")
@allure.title("Получение списка просмотревших историю без токена")
def test_viewers_of_story_no_auth(
        api_client_no_auth: VkApi, test_data: DataProvider,
        get_video_story_id: int, delete_story: dict):
    """
    Тест проверяет вывод ошибки при попытке получить список пользователей,
    просмотревших историю, без токена.

    :param api_client_no_auth: VkApi —
        объект апи-клиента без токена, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    :param get_video_story_id: int — идентификатор созданной истории.
    :param delete_story: dict — данные для удаления истории после тестирования.
    """
    owner_id = test_data.getint("owner_id")
    story_id = get_video_story_id

    resp = api_client_no_auth.get_viewers_of_story(owner_id, story_id)
    json_data = checks_for_negative_requests(resp)

    error = json_data["error"]
    code = 5
    msg = "User authorization failed"
    check_error_info(error, code, msg)

    descr = "token required"
    with allure.step(f"Проверить что описание ошибки равно '{descr}'"):
        assert error["descr"] == descr, (
            f"Текст ошибки не равен {descr}, получен текст {error["descr"]}.")

    # Удалить историю (через API)
    owner_id = test_data.getint("owner_id")
    add_data_for_deleting_story(owner_id, story_id, delete_story)
