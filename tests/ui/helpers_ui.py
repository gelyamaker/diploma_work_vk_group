import allure
from selenium.webdriver.remote.webelement import WebElement
from pages.main_post_page import MainPostPage
from pages.main_story_page import MainStoryPage
from pages.manage_page import ManagePage
from pages.no_auth_page import NoAuthPage


def check_end_of_url(
        main_page: ManagePage | NoAuthPage | MainPostPage | MainStoryPage,
        end_of_url: str) -> None:
    """
    Проверяет конец полученного URL с ожидаемым.

    :param main_page: ManagePage | NoAuthPage | MainPostPage | MainStoryPage —
        Элемент страницы соответствующего класса:
        ManagePage - для работы с функцией управления сообществом,
        NoAuthPage - для работы с главной страницей от неавторизованного
        пользователя,
        MainPostPage - для работы с постами сообщества,
        MainStoryPage - для работы с историями сообщества.
    :param end_of_url: str — Ожидаемый конец URL.
    """
    current_url = main_page.get_current_url()
    with (allure.step(f"Проверить, что URL '{current_url}'"
                      f"заканчивается на '{end_of_url}'")):
        assert current_url.endswith(end_of_url), (
            f"{current_url} не заканчивается на '{end_of_url}'")


def check_menu_text(menu_text: str, expected_menu_text: str) -> None:
    """
    Сравнивает название вкладки после нажатия на "Управление" с ожидаемым.

    :param menu_text: str — Название вкладки после нажатия на "Управление".
    :param expected_menu_text: str —
        Ожидаемое название вкладки после нажатия на "Управление".
    """
    with allure.step(f"Проверить, что открыта вкладка '{expected_menu_text}'"):
        assert menu_text == expected_menu_text, (
            f"Ожидаемый результат '{expected_menu_text}', "
            f"фактический результат: '{menu_text}'")


def go_to_manage_page_and_check(main_page: ManagePage) -> None:
    """
    Выполняет следующие действия: Нажимает на кнопку "Управление", проверяет
    конец полученного URL с ожидаемым, получает текст заголовка вкладки и
    сравнивает текст с ожидаемым ('Настройки').
    """
    main_page.click_manage_button()
    current_menu_text = main_page.get_text_active_manage_menu()
    check_menu_text(current_menu_text, 'Настройки')


def check_section_is_selected(section_name: str, act_checkbox: str,
                              exp_checkbox: str) -> None:
    """
    Сравнивает фактическое состояние выбранного раздела с ожидаемым.

    :param section_name: str — Название проверяемого раздела.
    :param act_checkbox: str — Фактическое значение включения раздела.
    :param exp_checkbox: str — Ожидаемое значение включения раздела.
    """
    is_checked = 'выбран' if exp_checkbox else 'не выбран'
    error_text = f"Ожидаемый результат '{exp_checkbox}', " \
                 f"фактический результат: '{act_checkbox}'"
    with allure.step(f"Проверить, что раздел '{section_name}' {is_checked}"):
        if exp_checkbox:
            assert act_checkbox, error_text
        else:
            assert not act_checkbox, error_text


def check_is_section_visible(add_info_sections: list, section_name: str,
                             is_visible: bool) -> None:
    """
    Сравнивает фактическое отображение выбранного раздела в подробной
    информации с ожидаемым.

    :param add_info_sections: list — Список отображаемых разделов.
    :param section_name: str — Название проверяемого раздела.
    :param is_visible: bool — Ожидаемое значение отображения раздела.
    """
    is_checked = 'отображается' if is_visible else 'не отображается'
    error_text = [
        f"Раздел '{section_name}'",
        f"отображается в списке разделов '{add_info_sections}'"]
    with allure.step(f"Проверить, что раздел '{section_name}' {is_checked}"):
        if is_visible:
            assert section_name in add_info_sections, (
                    error_text[0] + 'не' + error_text[1])
        else:
            assert section_name not in add_info_sections, (
                    error_text[0] + error_text[1])


def check_general_info_in_header(main_page: NoAuthPage, title: str,
                                 subscribers: str) -> None:
    """
    Получает общие элементы шапки сообщества (аватар, обложка, название,
    количество подписчиков) у неавторизованного пользователя и проверяет их
    отображение или соответствие значений ожидаемым.

    :param main_page: NoAuthPage —
        Элемент главной страницы страницы сообщества от неавторизованного
        пользователя.
    :param title: str — Ожидаемое название сообщества.
    :param subscribers: str — Ожидаемое количество подписчиков в сообществе.
    """
    avatar = main_page.get_avatar_in_header()
    with allure.step("Проверить, что ссылка на аватар "
                     "отображается в шапке сообщества"):
        assert avatar, "Ссылка на аватар не отображается в шапке сообщества"
    cover_photo_area = main_page.get_cover_photo_area_in_header()
    with allure.step("Проверить, что обложка или десктопный фон "
                     "отображается в шапке сообщества"):
        assert cover_photo_area.is_displayed(), (
            "Обложка или десктопный фон не отображается в шапке сообщества")
    act_title = main_page.get_title_in_header()
    with allure.step(
            "Проверить, что название отображается в шапке сообщества"):
        assert act_title == title, (f"Ожидаемый результат '{title}', "
                                    f"фактический результат: '{act_title}'")
    act_subscribers = main_page.get_subscribers_in_header()
    with allure.step("Проверить, что количество подписчиков "
                     "отображается в шапке сообщества"):
        assert act_subscribers == subscribers, (
            f"Ожидаемый результат '{subscribers}', "
            f"фактический результат: '{act_subscribers}'")


def check_subscribe_button_text(main_page: NoAuthPage,
                                exp_button_text: str) -> None:
    """
    Получает текст кнопки подписки на сообщество в шапке сообщества у
    неавторизованного пользователя и сравнивает его с ожидаемым.

    :param main_page: NoAuthPage —
        Элемент главной страницы страницы сообщества от неавторизованного
        пользователя.
    :param exp_button_text: str —
        Ожидаемое название кнопки подписки на сообщество.
    """
    button_text = main_page.get_subscribe_button_in_header(exp_button_text)
    with allure.step(f"Проверить, что название кнопки - '{exp_button_text}'"):
        assert button_text == exp_button_text, (
            f"Ожидаемый результат '{exp_button_text}', "
            f"фактический результат: '{button_text}'")


def check_add_info_in_content(main_page: NoAuthPage) -> None:
    """
    Проверяет наличие блока "Подробная информация" в правой части основного
    содержимого сообщества у неавторизованного пользователя.

    :param main_page: NoAuthPage —
        Элемент главной страницы страницы сообщества от неавторизованного
        пользователя.
    """
    add_info = main_page.get_add_info_in_content()
    with allure.step("Проверить, что блок с подробной информацией "
                     "отображается в правой части сообщества"):
        assert add_info.is_displayed(), (
            "Блок с подробной информацией не отображается в правой части "
            "сообщества")


def check_display_on_screen(elem: WebElement, elem_descr: str) -> None:
    """
    Проверяет отображение веб-элемента на экране.

    :param elem: WebElement — Элемент, проверяемый на отображение.
    :param elem_descr: str — Вид элемента, проверяемого на отображение.
    """
    with allure.step(f"Проверить, что {elem_descr} отображается на экране"):
        assert elem.is_displayed(), (
            f"{elem_descr.capitalize()} не отображается на экране")


def check_display_on_content(
        elem: WebElement, content_type: str, elem_descr: str) -> None:
    """
    Проверяет отображение веб-элемента в посте  сообщества.

    :param elem: WebElement — Элемент, проверяемый на отображение.
    :param content_type: str — Слово "посте" или "истории" для текста проверки.
    :param elem_descr: str — Вид элемента, проверяемого на отображение.
    """
    with allure.step(f"Проверить, что в {content_type} отображается "
                     f"{elem_descr}"):
        assert elem.is_displayed(), (
            f"{elem_descr.capitalize()} не отображается в "
            f"{content_type} сообщества")


def check_main_info_on_content(
        info: dict, content_type: str, title: str, short_name: str) -> None:
    """
    Проверяет общие элементы, отображающиеся в постах и историях (аватар и
    название сообщества, ссылка на сообщество).

    :param info: dict — Словарь с данными поста или истории.
    :param content_type: str — Слово "посте" или "истории" для текста проверки.
    :param title: str — Название сообщества.
    :param short_name: str — Короткое имя сообщества.
    """
    with allure.step("Проверить, что ссылка на аватар "
                     f"отображается в {content_type} сообщества"):
        assert info["avatar_link"], (
            f"Ссылка на аватар не отображается в {content_type} сообщества")
    act_title = info["title"]
    with allure.step(f"Проверить, что название отображается в {content_type} "
                     f"сообщества"):
        assert act_title == title, (
            f"Ожидаемый результат '{title}', "
            f"фактический результат: '{act_title}'")
    title_link = info["title_link"]
    with allure.step("Проверить, что ссылка названия сообщества "
                     f"содержит '{short_name}'"):
        assert short_name in title_link, (
            f"Ссылка названия сообщества не содержит '{short_name}'")


def check_zero_reaction_on_post(
        post_id: int, is_reacted: bool, elem_descr: str) -> None:
    """
    Проверяет, что в только что созданном посте сообщества нет реакции.

    :param post_id: int — Идентификатор поста.
    :param is_reacted: bool — Значение наличия или отсутствия реакции в посте.
    :param elem_descr: str — Вид элемента, проверяемого на отображение.
    """
    with allure.step(f"Проверить, что в только что созданном посте {post_id} "
                     f"возле знака '{elem_descr}' нет числа"):
        assert not is_reacted, (
            f"В только что созданном посте {post_id} есть {elem_descr}.")


def check_field_text_input(exp_text: str, act_text: str) -> None:
    """
    Проверяет, что текст, введенный в поле для ввода, отображается на экране.

    :param exp_text: str — Ожидаемый текст после ввода в текстовое поле.
    :param act_text: str — Фактический текст после ввода в текстовое поле.
    """
    with allure.step("Проверить, что в текстовом поле отображается текст "
                     f"'{exp_text}'"):
        assert act_text == exp_text, (
            f"Ожидаемый результат '{exp_text}', "
            f"фактический результат: '{act_text}'")
