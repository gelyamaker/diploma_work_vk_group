import requests
import allure
from datetime import datetime
from requests import Response
from pathlib import Path
from configuration.paths import VIDEO_STORY_PATH


class VkApi:
    @allure.step("URL: {base_url}")
    def __init__(self, base_url: str, token: str) -> None:
        """
        Конструктор класса VkApi.

        :param base_url: str — ссылка на API VK.
        :param token: str — токен для работы с API VK.
        """
        self.base_url = base_url
        if token:
            self.headers = {
                "Authorization": f"Bearer {token}"
            }
        else:
            self.headers = {}
        self.method = '/method/'
        self.version = {
            "v": "5.199"
        }

    @allure.step("Получение статистики группы за текущий год")
    def get_stats_for_the_year(self, owner_id: int) -> Response:
        """
        Получает статистику группы (сообщество, посты, клипы) за текущий год.

        :param owner_id: int — идентификатор сообщества (со знаком -).

        :return: Response — Тело ответа в формате requests.models.Response.
        """
        my_method = self.method + "partnerStats.getGeneralStatsByPeriod"

        now = datetime.now()
        start_of_year = datetime(now.year, 1, 1)
        timestamp_from = int(start_of_year.timestamp())
        timestamp_to = int(now.timestamp())

        my_params = self.version | {
            "owner_id": owner_id,
            "timestamp_from": timestamp_from,
            "timestamp_to": timestamp_to,
            "filters": "owner,post,clip",
            "interval": "month"
        }
        resp = requests.get(self.base_url + my_method,
                            params=my_params, headers=self.headers)
        return resp

    @allure.step("Получение адреса для отправки видеоистории")
    def get_video_upload_server(self) -> Response:
        """
        Получает адрес сервера для загрузки видео в историю.

        :return: Response — Тело ответа в формате Response.
        """
        my_method = self.method + "stories.getVideoUploadServer"

        payload = self.version | {
            "add_to_news": 1
        }
        resp = requests.post(self.base_url + my_method,
                             data=payload, headers=self.headers)
        return resp

    @allure.step("Передача файла (видео) в историю")
    def transfer_video_file(self, upload_url: str) -> Response:
        """
        Передает видеофайл в историю.

        :param upload_url: str — Адрес, по которому нужно загрузить видео.

        :return: Response — Тело ответа в формате Response.
        """
        with open(VIDEO_STORY_PATH, "rb") as f:
            my_files = {
                "video_file": (Path(VIDEO_STORY_PATH).name, f, "video/mp4")
            }
            resp = requests.post(upload_url, files=my_files)
        return resp

    @allure.step("Сохранение истории в профиле")
    def save_story(self, upload_results: str) -> Response:
        """
        Добавляет видео в профиль.

        :param upload_results: str — История в формате multipart/form-data.

        :return: Response — Тело ответа в формате Response.
        """
        my_method = self.method + "stories.save"

        payload = self.version | {
            "upload_results": upload_results
        }
        resp = requests.post(self.base_url + my_method,
                             data=payload, headers=self.headers)

        return resp

    @allure.step("Просмотр информации об истории")
    def get_story_by_id(self, owner_id: int, story_id: int) -> Response:
        """
        Возвращает информацию об истории сообщества.

        :param owner_id: int — идентификатор сообщества (со знаком -).
        :param story_id: int — идентификатор истории.

        :return: Response — Тело ответа в формате Response.
        """
        my_method = self.method + "stories.getById"

        my_params = self.version | {
            "stories": f"{owner_id}_{story_id}",
        }
        resp = requests.get(self.base_url + my_method,
                            params=my_params, headers=self.headers)
        return resp

    @allure.step("Создание альбома")
    def create_album(self, group_id: int) -> Response:
        """
        Создает пустой альбом для фотографий.

        :param group_id: int — идентификатор сообщества (без знака -).

        :return: Response — Тело ответа в формате Response.
        """
        my_method = self.method + "photos.createAlbum"

        payload = self.version | {
            "title": "Test",
            "group_id": group_id,
            "upload_by_admins_only": 1,
            "comments_disabled": 0
        }
        resp = requests.post(self.base_url + my_method,
                             data=payload, headers=self.headers)
        return resp

    @allure.step("Получение информации о группе")
    def get_group_by_id(self, group_id: str) -> Response:
        """
        Возвращает информацию о группе

        :param group_id: str —
            идентификатор (без знака -) или короткое имя сообщества.

        :return: Response — Тело ответа в формате Response
        """
        my_method = self.method + "groups.getById"

        my_params = self.version | {
            "group_id": group_id
        }
        resp = requests.get(self.base_url + my_method,
                            params=my_params, headers=self.headers)
        return resp

    @allure.step("Получение списка пользователей, просмотревших историю")
    def get_viewers_of_story(self, owner_id: int, story_id: int) -> Response:
        """
        Возвращает список пользователей, просмотревших историю.

        :param owner_id: int — идентификатор сообщества (со знаком -).
        :param story_id: int — идентификатор истории.

        :return: Response — Тело ответа в формате Response.
        """
        my_method = self.method + "stories.getViewers"

        my_params = self.version | {
            "owner_id": owner_id,
            "story_id": story_id
        }
        resp = requests.get(self.base_url + my_method,
                            params=my_params, headers=self.headers)
        return resp

    @allure.step("Удаление истории")
    def delete_story(self, owner_id: int, story_id: int) -> Response:
        """
        Удаляет историю.

        :param owner_id: int — идентификатор сообщества (со знаком -).
        :param story_id: int — идентификатор истории.

        :return: Response — Тело ответа в формате Response.
        """
        my_method = self.method + "stories.delete"

        payload = self.version | {
            "owner_id": owner_id,
            "story_id": story_id
        }
        resp = requests.post(self.base_url + my_method,
                             data=payload, headers=self.headers)
        return resp
