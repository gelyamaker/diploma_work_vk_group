import allure
import pytest
from selenium.webdriver.chrome.webdriver import WebDriver
from pages.main_story_page import MainStoryPage
from testdata.data_provider import DataProvider
from tests.ui.helpers_ui import (check_display_on_screen, check_end_of_url,
                                 check_main_info_on_content,
                                 check_display_on_content)


@pytest.mark.ui
@pytest.mark.positive
@allure.story("Истории сообщества")
@allure.title("Удаление истории, состоящей из фона")
def test_delete_story_with_background(browser: WebDriver,
                                      test_data: DataProvider):
    """
    Тест проверяет процесс поиска постов по тексту в сообществе.

    :param browser: WebDriver —
        объект драйвера с авторизованным пользователем, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    """
    short_name = test_data.get("short_name")
    title = test_data.get("title")
    main_page = MainStoryPage(browser)
    main_page.open()

    # Предусловия
    main_page.click_community_avatar()
    main_page.get_story_ring()
    main_page.click_new_story()
    main_page.click_choose_background()
    main_page.click_publish_button()
    main_page.refresh()
    main_page.get_story_ring()

    # Шаги
    dropdown_menu = main_page.click_community_avatar()
    check_display_on_screen(dropdown_menu, 'выпадающее меню')

    story_watcher = main_page.click_watch_story()
    check_display_on_screen(story_watcher, 'окно просмотра истории')

    story_info = main_page.get_story_info(short_name)
    content_type = 'истории'
    check_display_on_content(story_info["story_content"], content_type,
                             'блок с содержимым истории')
    check_main_info_on_content(story_info, content_type, title, short_name)

    progress_bar_start = story_info["progress_bar_start"]
    progress_bar_finish = story_info["progress_bar_finish"]
    with allure.step("Убедиться, что индикаторы прогресса не пусты"):
        assert (progress_bar_start is not None and
                progress_bar_finish is not None), (
            "Есть пустой индикатор прогресса")
    if progress_bar_start is not None and progress_bar_finish is not None:
        with allure.step("Убедиться, что индикатор прогресса заполняется"):
            assert progress_bar_start < progress_bar_finish, (
                "Индикатор прогресса не заполняется")

    check_display_on_content(story_info["more_options"], content_type,
                             "кнопка '...'")
    check_display_on_content(story_info["watch_stats"], content_type,
                             "кнопка 'Посмотреть статистику'")
    check_display_on_content(story_info["add_to_moment"], content_type,
                             "кнопка 'Добавить в момент'")
    check_display_on_content(story_info["share"], content_type,
                             "кнопка 'Поделиться'")

    dropdown_menu = main_page.click_more_options()
    check_display_on_screen(dropdown_menu, 'выпадающее меню')

    modal_delete_story = main_page.click_delete_story()
    check_display_on_screen(modal_delete_story, 'окно удаления истории')

    main_page.confirm_delete_story()
    main_page.refresh()
    check_end_of_url(main_page, short_name)
    story_ring = main_page.get_story_ring()
    with allure.step("Убедиться, что кольцо истории "
                     "не отображается вокруг аватара"):
        assert story_ring is None, "Кольцо истории отображается вокруг аватара"
