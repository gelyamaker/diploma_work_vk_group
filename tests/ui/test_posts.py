import allure
import pytest
from selenium.webdriver.chrome.webdriver import WebDriver
from pages.main_post_page import MainPostPage
from testdata.data_provider import DataProvider
from tests.ui.helpers_ui import (
    check_display_on_screen, check_field_text_input, check_end_of_url,
    check_display_on_content, check_main_info_on_content,
    check_zero_reaction_on_post)
from common.helpers_common import tokenize_text, normalize_special_text


@pytest.mark.ui
@pytest.mark.positive
@allure.story("Посты сообщества")
@allure.title("Создание текстового поста в сообществе")
def test_create_text_post(browser: WebDriver,
                          test_data: DataProvider):
    """
    Тест проверяет процесс создания текстового поста в сообществе.

    :param browser: WebDriver —
        объект драйвера с авторизованным пользователем, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    """
    short_name = test_data.get("short_name")
    owner_id = test_data.getint("owner_id")
    title = test_data.get("title")
    main_page = MainPostPage(browser)
    main_page.open()

    dropdown_menu = main_page.click_create_button()
    check_display_on_screen(dropdown_menu, "выпадающее меню")

    posting_modal_box = main_page.click_create_post_button()
    check_display_on_screen(posting_modal_box, "окно создания поста")

    text_to_write = "Это тестовый пост"
    text_of_post = main_page.write_text_to_post(text_to_write)
    check_field_text_input(text_to_write, text_of_post)

    settings_modal_box = main_page.click_next_button()
    check_display_on_screen(settings_modal_box, "окно настроек поста")

    main_page.off_post_to_story()
    main_page.click_publish_button(text_to_write)
    check_end_of_url(main_page, short_name)
    created_post_id = main_page.get_created_post_id(owner_id)
    first_post_id = main_page.get_first_unpinned_post_id(owner_id)
    with allure.step("Проверить, что созданный пост отображается первым в "
                     "списке постов"):
        assert created_post_id == first_post_id, (
            "Созданный пост не отображается первым в списке постов")

    post_info = main_page.get_post_info(created_post_id)
    content_type = "посте"
    check_display_on_content(post_info["post_content"], content_type,
                             "блок с содержимым поста")
    check_main_info_on_content(post_info, content_type, title, short_name)

    check_display_on_content(post_info["likes"], content_type, "иконка лайка")
    check_zero_reaction_on_post(
        created_post_id, post_info["has_likes"], "лайк")
    check_display_on_content(
        post_info["reposts"], content_type, "иконка репоста")
    check_zero_reaction_on_post(
        created_post_id, post_info["has_reposts"], "репост")
    with allure.step("Проверить, что относительная временная метка "
                     "отображается в посте сообщества"):
        assert post_info["date"], (
            "Относительная временная метка не отображается в посте сообщества")
    check_display_on_content(
            post_info["comments"], content_type, "иконка комментария")
    check_zero_reaction_on_post(
        created_post_id, post_info["has_comments"], "комментарий")
    if post_info["has_comments"]:
        check_display_on_content(post_info["comments_block"], content_type,
                                 "блок комментариев")

    # Постусловия
    main_page.click_post_context_menu_toggle(created_post_id)
    main_page.click_delete_post_button()
    main_page.refresh()


@pytest.mark.ui
@pytest.mark.positive
@allure.story("Посты сообщества")
@allure.title("Поиск поста по тексту в сообществе")
def test_search_post_by_text_of_created_post(browser: WebDriver,
                                             test_data: DataProvider):
    """
    Тест проверяет процесс поиска постов по тексту в сообществе.

    :param browser: WebDriver —
        объект драйвера с авторизованным пользователем, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    """
    owner_id = test_data.getint("owner_id")
    main_page = MainPostPage(browser)
    main_page.open()

    # Предусловия
    main_page.click_create_button()
    main_page.click_create_post_button()
    text_to_write = "Это тестовый пост"
    main_page.write_text_to_post(text_to_write)
    main_page.click_next_button()
    main_page.off_post_to_story()
    main_page.click_publish_button(text_to_write)
    created_post_id = main_page.get_created_post_id(owner_id)
    len_posts = len(main_page.get_no_scroll_post_ids(owner_id))

    # Шаги
    search_input = main_page.click_search_post_button()
    check_display_on_screen(search_input, "поле для поиска текста в посте")

    text_to_search = main_page.write_text_to_search_post(text_to_write)
    check_field_text_input(text_to_write, text_to_search)

    main_page.click_enter()
    text_to_check = tokenize_text(text_to_search)
    special_text_to_check = normalize_special_text(text_to_search)
    data = main_page.get_no_scroll_post_ids_and_text(owner_id)
    len_filtered_posts = len(data.keys())
    with allure.step("Убедиться, что число отфильтрованных постов не больше "
                     "числа всех постов"):
        assert len_filtered_posts <= len_posts, (
            "Число отфильтрованных постов больше числа всех постов")
    if len_filtered_posts > 0:
        with allure.step(f"Убедиться, что в каждом найденном посте есть текст "
                         f"'{text_to_search}'"):
            for post_id, full_text in data.items():
                post_text = full_text["post_text"]
                special_text = full_text["special_text"]
                if text_to_check:
                    assert text_to_check.issubset(post_text), (
                        f"Не все токены запроса {text_to_check} найдены в "
                        f"посте {post_id}. Токены поста: {post_text}.")
                else:
                    assert special_text_to_check, (
                        f"Поисковый запрос '{text_to_search}' "
                        "не содержит значимых символов")
                    assert special_text_to_check.issubset(special_text), (
                        f"Блоки запроса {special_text_to_check} не найдены в "
                        f"посте {post_id}. Блоки поста: {special_text}.")

    main_page.click_close_search_post()
    len_posts_after_search = len(main_page.get_no_scroll_post_ids(owner_id))
    with allure.step("Убедиться, что число постов после закрытия поиска равно "
                     "числу всех постов"):
        assert len_posts_after_search == len_posts, (
            f"Количество постов: '{len_posts}', "
            f"количество постов после поиска: '{len_posts_after_search}'")

    # Постусловия
    main_page.click_post_context_menu_toggle(created_post_id)
    main_page.click_delete_post_button()
    main_page.refresh()
    main_page.click_search_post_button()
    main_page.write_text_to_search_post(text_to_write)
    main_page.click_enter()
    main_page.click_close_search_post()
