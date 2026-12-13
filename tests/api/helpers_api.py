import allure
from requests import Response


def check_200_ok_and_get_json(response: Response, expected_status=200) -> dict:
    """
    Функция-хелпер. Возвращает тело ответа в формате JSON.

    :param response: Response — Тело ответа в формате Response.
    :param expected_status: int — Ожидаемый статус-код ответа.

    :return: dict — Тело ответа в формате JSON.
    """
    actual_status = response.status_code
    with allure.step(f"Проверить статус-код {expected_status}"):
        assert actual_status == expected_status, \
            f"Ожидался статус {expected_status}, получен {actual_status}."
    return response.json()


def check_key_error(json_data: dict, expect_error: bool) -> None:
    """
    Функция-хелпер. Выполняет проверку на наличие или отсутствие ключа 'error'
    в теле ответа.

    :param json_data: dict — Тело ответа в формате JSON.
    :param expect_error: bool — Ожидание ошибки в теле ответа.
    """
    if expect_error:
        with allure.step("Проверить наличие ключа 'error'"):
            assert "error" in json_data, "В теле ответа нет ошибки."
    else:
        with allure.step("Проверить отсутствие ключа 'error'"):
            assert "error" not in json_data, "В теле ответа есть ошибка."


def checks_for_positive_requests(resp: Response) -> dict:
    """
    Функция-хелпер. Выполняет общие проверки для позитивных запросов.

    :param resp: Response — Тело ответа в формате Response.

    :return: dict — Тело ответа в формате JSON.
    """
    json_data = check_200_ok_and_get_json(resp)
    check_key_error(json_data, False)

    return json_data


def checks_for_negative_requests(resp: Response) -> dict:
    """
    Функция-хелпер. Выполняет общие проверки для негативных запросов.

    :param resp: Response — Тело ответа в формате Response.

    :return: dict — Тело ответа в формате JSON.
    """
    json_data = check_200_ok_and_get_json(resp)
    check_key_error(json_data, True)

    return json_data


def check_has_upload_url_in_response(json_data: dict) -> None:
    """
    Функция-хелпер. Выполняет проверку наличия ключа 'upload_url' внутри
    'response'."

    :param json_data: dict — Тело ответа в формате JSON.
    """
    with allure.step("Проверить наличие ключа 'upload_url' внутри 'response'"):
        assert "upload_url" in json_data["response"], \
            "Внутри 'response' нет 'upload_url'."


def add_data_for_deleting_story(story_id: int, owner_id: int,
                                delete_story: dict) -> None:
    """
    Функция-хелпер. Заполняет данные для удаления истории.

    :param owner_id: int — идентификатор сообщества (со знаком -).
    :param story_id: int — идентификатор истории.
    :param delete_story: dict — данные для удаления истории после тестирования.
    """
    delete_story["story_id"] = story_id
    delete_story["owner_id"] = owner_id


def check_error_info(error: dict, code: int, msg: str) -> None:
    """
    Функция-хелпер. Выполняет проверку кода ошибки и сообщения ошибки.

    :param error: dict — Тело ответа ошибки в формате JSON.
    :param code: int — Код ошибки.
    :param msg: str — Описание ошибки.
    """
    with (allure.step(f"Проверить код ошибки {code} и что сообщение ошибки "
                      f"содержит '{msg}'")):
        assert error["error_code"] == code, \
            f"Ожидался код ошибки {code}, получен {error["error_code"]}."
        assert msg in error["error_msg"], (
            f"Сообщение об ошибке не содержит '{msg}', получено сообщение "
            f"'{error["error_msg"]}'.")
