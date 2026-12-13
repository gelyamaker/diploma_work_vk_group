import allure
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class ManagePage(BasePage):
    """
    Класс ManagePage содержит методы для работы со страницей управления
    сообществом от администратора группы.
    Наследует все методы класса BasePage.
    """

    @allure.step("Нажать на кнопку 'Управление'")
    def click_manage_button(self) -> None:
        """
        Нажимает на кнопку "Управление" в правой части сообщества.
        """
        self.wait.until(EC.element_to_be_clickable(
            (By.ID, "manage_menu_manage"))).click()

    @allure.step("Получить текст элемента меню управления сообществом при "
                 "открытии")
    def get_text_open_manage(self) -> str:
        """
        Возвращает текст заголовка меню после нажатия на "Управление".

        :return: str — Текст заголовка меню после нажатия на "Управление".
        """
        elem = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[data-sublist-id]:not(.unshown)')))
        actual_tab = elem.get_attribute('data-sublist-id')

        selector = f'[href$="act={actual_tab}"] .ui_rmenu_label-text'
        return self.__driver.find_element(By.CSS_SELECTOR, selector).text

    @allure.step("Нажать на кнопку 'Разделы'")
    def click_sections_in_manage(self) -> None:
        """
        Нажимает на кнопку "Разделы" в настройках сообщества.
        """
        self.wait.until(EC.element_to_be_clickable(
            (By.ID, "ui_rmenu_sections"))).click()

    @allure.step("Получить текст активного элемента меню настроек "
                 "после нажатия")
    def get_text_active_settings_menu(self) -> str:
        """
        Возвращает текст активного элемента меню настроек после нажатия на
        элемент.

        :return: str — Текст активного элемента меню настроек.
        """
        elem = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[aria-current="page"]')))
        return elem.text

    def click_section(self, section: str) -> bool:
        """
        Нажимает на один из переключателей и возвращает его статус
        (True - включен или False - выключен).

        :param section: str — Название раздела, который нужно переключить.

        :return: bool —
            Значение измененного раздела (True - включен или False - выключен).
        """
        with allure.step(f"Нажать на раздел '{section}'"):
            selector = ('//*[@role="listitem"]'
                        f'[.//*[contains(text(), "{section}")]]'
                        '//*[@role="switch"]')
            elem = self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, selector)))
            elem.click()
        return elem.is_selected()

    @allure.step("Получить список выбранных разделов в Настройках без "
                 "Контактов и Материалов")
    def get_checked_sections_list(self) -> list[str]:
        """
        Возвращает список выбранных разделов в настройках (без Материалов и
        Конактов, так как они отображаются в другой секции).

        :return: list[str] —
            Список выбранных разделов (без Материалов и Конактов).
        """
        checked_sections = []
        selector = '[role="listitem"]:has([aria-checked="true"])'
        list_of_sections = self.wait.until(
            EC.visibility_of_all_elements_located((By.CSS_SELECTOR, selector)))

        for section in list_of_sections:
            section_text = section.find_element(
                By.CLASS_NAME, 'vkuiTypography__normalize').text
            norm_text = BasePage.tokenize_text(section_text)
            if norm_text not in ['Контакты', 'Материалы']:
                checked_sections.append(norm_text)
        return checked_sections

    @allure.step("Вернуться на главную страницу сообщества")
    def back_to_main_page(self, short_name: str) -> None:
        """
        Нажимает на кнопку "вернуться к странице" в настройках сообщества.

        :param short_name: str — Короткое имя сообщества.
        """
        self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, f'section [href="/{short_name}"]'))).click()

    @allure.step("Получить список разделов на главной странице сообщества")
    def get_sections_list(self) -> list[str]:
        """
        Возвращает список разделов, отображаемых на главной странице
        сообщества (не более 8 разделов).

        :return: list[str] — Список разделов на главной странице сообщества.
        """
        main_page_sections = []
        selector = '//section[.//*[contains(., "Разделы")]]//a[@href]'
        list_of_sections = self.wait.until(
            EC.visibility_of_all_elements_located((By.XPATH, selector)))
        for section in list_of_sections:
            text = section.find_element(
                By.CLASS_NAME, 'vkuiTypography__normalize').text
            main_page_sections.append(text)
        return main_page_sections

    @allure.step("Нажать на кнопку 'Разделы' на главной странице сообщества")
    def click_sections_in_main_page(self) -> None:
        """
        Нажимает на кнопку "Разделы" на главной странице сообщества для
        просмотра всех выбранных разделов.
        """
        section = self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, '//section[contains(., "Разделы")]')))
        selector = '[role="button"] > span:not([aria-hidden])'
        section.find_element(By.CSS_SELECTOR, selector).click()

    @allure.step("Получить текст модального окна")
    def get_label_additional_info(self) -> str:
        """
        Возвращает название заголовка открытого модального окна после нажатия
        на "Разделы" на главной странице сообщества.

        :return: str — Название заголовка открытого модального окна.
        """
        elem = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, '[role="dialog"][aria-label]')
        ))
        return elem.get_attribute('aria-label')

    @allure.step("Кликнуть на кнопку для просмотра всех разделов")
    def watch_all_sections(self, sections_list: list[str]) -> None:
        """
        Наводит на разделы и нажимает на кнопку ">" для просмотра всех разделов
        сообщества. Действия выполняются, если после вызова метода
        get_checked_sections_list() вернулся список с количеством элементов
        больше 6.

        :param sections_list: list[str] —
            Список выбранных разделов, полученный после вызова метода
            get_checked_sections_list().
        """
        if len(sections_list) > 6:
            selector = '[role="dialog"] .vkuiHorizontalScroll__host > button'
            hover_elem = self.wait.until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))
            ActionChains(self.__driver).move_to_element(hover_elem).perform()
            self.wait.until(EC.element_to_be_clickable(
                (By.CSS_SELECTOR, selector))).click()

    @allure.step("Получить список разделов в подробной информации")
    def get_sections_in_add_info(self) -> list[str]:
        """
        Возвращает список разделов, отображаемых в подробной информации
        сообщества.

        :return: list[str] — Список разделов в подробной информации сообщества.
        """
        add_info_sections = []
        selector = '[role="dialog"] .vkuiHorizontalScroll__inWrapper'
        parent_elem = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))
        list_of_sections = parent_elem.find_elements(
            By.CLASS_NAME, 'vkuiTypography__host')
        for section in list_of_sections:
            add_info_sections.append(section.text)
        return add_info_sections

    @allure.step("Закрыть модальное окно")
    def close_modal_window(self) -> None:
        """
        Закрывает модальное окно нажатием на кнопку "Закрыть".
        """
        selector = '//*[@role="button"][.//span[text()="Закрыть"]]'
        self.wait.until(
            EC.element_to_be_clickable((By.XPATH, selector))).click()

    @allure.step("Нажать на актуальный тип сообщества")
    def click_actual_type_of_community(self) -> list[str]:
        """
        Нажимает на актуальный тип сообщества и возвращает список с названиями
        типов сообщества.

        :return: list[str] — Список с названиями типов сообщества.
        """
        self.wait.until(EC.element_to_be_clickable(
            (By.CLASS_NAME, 'idd_selected_value'))).click()
        types_of_groups = []
        elems = self.wait.until(EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, '.idd_popup .idd_item_name')))
        for elem in elems:
            types_of_groups.append(elem.text)
        return types_of_groups

    def select_community_type(self, community_type: str) -> None:
        """
        Нажимает на кнопку типа сообщества, который нужно выбрать.

        :param community_type: str —
            Название типа сообщества, который нужно выбрать.
        """
        with (allure.step(f"Выбрать тип сообщества '{community_type}'")):
            selector = (
                f'//div[@class="idd_item_name"][text()="{community_type}"]')
            self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, selector))).click()

    @allure.step("Получить выбранный тип сообщества")
    def get_selected_type_of_community(self) -> str:
        """
        Возвращает выбранный тип сообщества.

        :return: str — Название выбранного типа сообщества.
        """
        actual_type = self.wait.until(EC.element_to_be_clickable(
            (By.CLASS_NAME, 'idd_selected_value'))).click()
        return actual_type.text

    @allure.step("Нажать на кнопку 'Сохранить' в основной информации "
                 "сообщества")
    def click_save_main_info(self) -> str:
        """
        Нажимает на кнопку "Сохранить" для сохранения основной информации.
        Возвращает текст сообщения об успешном сохранении изменений.

        :return: str — Текст сообщения об успешном сохранении изменений.
        """
        parent_selector = '//div[@class="page_block"]' \
                          '[.//*[contains(text(), "Основная информация")]]'
        parent = self.wait.until(
            EC.visibility_of_element_located((By.XPATH, parent_selector)))

        parent_driver = WebDriverWait(parent, 10)
        parent_driver.until(EC.element_to_be_clickable(
            (By.CLASS_NAME, "FlatButton"))).click()

        elem = parent_driver.until(
            EC.visibility_of_element_located((By.CLASS_NAME, 'msg_text')))
        return elem.text

    @allure.step("Получить текст из секции, информирующей о типе сообщества")
    def get_community_type_in_main_page(self, community_type: str) -> str:
        """
        Возвращает текст из секции, информирующей о типе сообщества.

        :param community_type: str — Текст с указанием типа сообщества.

        :return: str — Текст из секции, информирующей о типе сообщества.
        """
        section_selector = (
            f'//section[.//*[contains(text(), "{community_type}")]]')
        section = self.wait.until(
            EC.visibility_of_element_located((By.XPATH, section_selector)))
        section_text = section.find_element(By.TAG_NAME, 'span').text
        return BasePage.tokenize_text(section_text)
