import allure
import pytest
from selenium.webdriver.chrome.webdriver import WebDriver
from pages.manage_page import ManagePage
from pages.no_auth_page import NoAuthPage
from testdata.data_provider import DataProvider
from tests.ui.helpers_ui import (
    check_end_of_url, check_menu_text, check_section_is_selected,
    check_is_section_visible, check_general_info_in_header,
    check_subscribe_button_text, go_to_manage_page_and_check,
    check_add_info_in_content, check_display_on_content)


@pytest.mark.ui
@pytest.mark.positive
@allure.story("Управление сообществом")
@allure.title("Изменение списка отображаемых разделов сообщества")
def test_change_sections_list(browser: WebDriver,
                              test_data: DataProvider):
    """
    Тест проверяет отображение изменений разделов сообщества через настройки
    сообщества.

    :param browser: WebDriver —
        объект драйвера с авторизованным пользователем, переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    """
    short_name = test_data.get("short_name")
    main_page = ManagePage(browser)
    main_page.open()

    # Шаги
    go_to_manage_page_and_check(main_page)

    main_page.click_sections_in_manage()
    check_end_of_url(main_page, "settings/sections")
    current_menu_text = main_page.get_text_active_manage_menu()
    check_menu_text(current_menu_text, 'Разделы')

    section_name1 = 'Обсуждения'
    section_checkbox = main_page.click_section(section_name1)
    check_section_is_selected(section_name1, section_checkbox, "true")

    section_name2 = 'Музыка'
    section_checkbox = main_page.click_section(section_name2)
    check_section_is_selected(section_name2, section_checkbox, "false")
    sections_in_settings = main_page.get_checked_sections_list()

    main_page.back_to_main_page(short_name)
    main_page.refresh()
    check_end_of_url(main_page, short_name)

    sections_in_main_page = main_page.get_sections_list()
    with allure.step("Проверить, что первые 8 выбранных разделов в настройках "
                     "отображаются на главной странице"):
        assert sections_in_settings[:8] == sections_in_main_page, (
            f"Разделы в настройках (до 8): '{sections_in_settings[:8]}', "
            f"Разделы на главной странице: '{sections_in_main_page}'")

    main_page.click_sections_in_main_page()
    modal_window_label = main_page.get_label_additional_info()
    # Название окна часто меняется, оставлено оба варианта
    exp_label = ['О сообществе', 'Подробная информация']
    with allure.step(f"Проверить, что открыто модальное окно '{exp_label}'"):
        assert modal_window_label in exp_label, (
            f"Ожидаемый результат '{exp_label}', "
            f"фактический результат: '{modal_window_label}'")

    main_page.watch_all_sections(sections_in_settings)
    sections_in_add_info = main_page.get_sections_in_add_info()
    with allure.step("Проверить, что изменения в настройках "
                     "отображаются в подробной информации"):
        assert sections_in_settings == sections_in_add_info, (
            f"Разделы в настройках: '{sections_in_settings}', "
            f"Разделы в подробной информации: '{sections_in_add_info}'")
    check_is_section_visible(sections_in_add_info, section_name1, True)
    check_is_section_visible(sections_in_add_info, section_name2, False)

    main_page.close_modal_window()
    check_end_of_url(main_page, short_name)

    # Постусловия
    main_page.click_manage_button()
    main_page.click_sections_in_manage()
    main_page.click_section(section_name1)
    main_page.click_section(section_name2)
    sections_in_settings = main_page.get_checked_sections_list()
    main_page.back_to_main_page(short_name)
    main_page.refresh()
    main_page.click_sections_in_main_page()
    main_page.watch_all_sections(sections_in_settings)
    main_page.close_modal_window()


@pytest.mark.ui
@pytest.mark.positive
@pytest.mark.split_view
@allure.story("Управление сообществом")
@allure.title("Изменение типа сообщества на закрытое")
def test_close_community(browser: WebDriver, browser_incognito: WebDriver,
                         test_data: DataProvider):
    """
    Тест проверяет отображение открытого и закрытого сообщества для
    неавторизованного пользователя.

    :param browser: WebDriver —
        объект драйвера с авторизованным пользователем, переданный фикстурой.
    :param browser_incognito: WebDriver —
        объект драйвера во вкладке инкогнито с неавторизованным пользователем,
        переданный фикстурой.
    :param test_data: DataProvider — словарь с тестовыми данными.
    """
    short_name = test_data.get("short_name")
    exp_title = test_data.get("title")
    exp_subscribers = test_data.get("subscribers")
    owner_id = test_data.getint("owner_id")
    post_id = test_data.getint("post_id")
    post_date = test_data.get("post_date")
    main_page_with_auth = ManagePage(browser)
    main_page_with_auth.open()

    # Предусловия
    main_page_with_auth.click_manage_button()
    main_page_with_auth.click_actual_type_of_community()
    main_page_with_auth.select_community_type("Открытое")
    main_page_with_auth.click_save_main_info()
    main_page_with_auth.back_to_main_page(short_name)

    # Шаги
    main_page_no_auth = NoAuthPage(browser_incognito)
    main_page_no_auth.open_no_auth()
    check_end_of_url(main_page_no_auth, short_name)
    check_general_info_in_header(main_page_no_auth, exp_title, exp_subscribers)
    exp_button_text = "Подписаться"
    check_subscribe_button_text(main_page_no_auth, exp_button_text)
    community_posts, search_button = main_page_no_auth.get_info_in_posts_area()
    with allure.step("Проверить, что отображается блок 'Посты сообщества'"):
        assert community_posts == "Посты сообщества", (
            "Ожидаемый результат: 'Посты сообщества', "
            f"фактический результат: '{community_posts}'")
    with allure.step("Проверить, что отображается кнопка поиска"):
        assert search_button.is_displayed(), (
            "Кнопка поиска не отображается в блоке постов")
    likes, reposts, date, comments = (
        main_page_no_auth.get_post_info_in_content(owner_id, post_id))
    content_type = "посте"
    check_display_on_content(likes, content_type, "блок лайков")
    check_display_on_content(reposts, content_type, "блок репостов")
    with allure.step("Проверить, что дата создания поста соответствует "
                     "ожидаемой"):
        assert date == post_date, (f"Ожидаемый результат '{post_date}', "
                                   f"фактический результат: '{date}'")
    if comments is not None:
        check_display_on_content(comments, content_type, "блок комментариев")
    check_add_info_in_content(main_page_no_auth)

    go_to_manage_page_and_check(main_page_with_auth)

    expected_types = ["Открытое", "Закрытое", "Частное"]
    actual_types = main_page_with_auth.click_actual_type_of_community()
    with allure.step("Проверить, что список типов сообществ соответствует "
                     "ожидаемому"):
        assert actual_types == expected_types, (
            f"Ожидаемый результат: '{expected_types}', "
            f"фактический результат: '{actual_types}'")

    community_type = "Закрытое"
    main_page_with_auth.select_community_type(community_type)
    selected_type = main_page_with_auth.get_selected_type_of_community()
    with allure.step(f"Убедиться, что выбран тип сообщества "
                     f"'{community_type}'"):
        assert selected_type == community_type, (
            f"Ожидаемый результат: '{community_type}', "
            f"фактический результат: '{selected_type}'")

    message_text = ("Изменения сохранены\n"
                    "Основная информация и настройки сообщества сохранены.")
    actual_message = main_page_with_auth.click_save_main_info()
    with allure.step(f"Убедиться, что отобразилось сообщение с текстом "
                     f"'{message_text}'"):
        assert actual_message == message_text, (
            f"Ожидаемый результат: '{actual_message}', "
            f"фактический результат: '{message_text}'")

    main_page_with_auth.back_to_main_page(short_name)
    main_page_with_auth.refresh()
    check_end_of_url(main_page_with_auth, short_name)
    exp_section_text = "Закрытое сообщество"
    act_section_text = (
        main_page_with_auth.get_community_type_in_main_page(exp_section_text))
    with allure.step(f"Убедиться, что отобразился тип '{exp_section_text}'"):
        assert act_section_text == exp_section_text, (
            f"Ожидаемый результат: '{exp_section_text}', "
            f"фактический результат: '{act_section_text}'")

    main_page_no_auth.refresh()
    check_end_of_url(main_page_no_auth, short_name)
    check_general_info_in_header(main_page_no_auth, exp_title, exp_subscribers)
    exp_button_text = "Подать заявку"
    check_subscribe_button_text(main_page_no_auth, exp_button_text)
    closed_posts_text = ["Это закрытое сообщество", "Информация недоступна"]
    act_closed_posts_text = main_page_no_auth.get_closed_posts_text()
    with allure.step("Проверить, что текст о недоступности постов "
                     "соответствует ожидаемому"):
        assert act_closed_posts_text == closed_posts_text, (
            f"Ожидаемый результат: '{closed_posts_text}', "
            f"фактический результат: '{act_closed_posts_text}'")
    check_add_info_in_content(main_page_no_auth)

    # Постусловия
    main_page_with_auth.click_manage_button()
    main_page_with_auth.click_actual_type_of_community()
    main_page_with_auth.select_community_type("Открытое")
    main_page_with_auth.click_save_main_info()
    main_page_with_auth.back_to_main_page(short_name)
    main_page_no_auth.refresh()
