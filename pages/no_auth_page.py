import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class NoAuthPage(BasePage):
    """
    Класс NoAuthPage содержит методы для работы с главной страницей сообщества
    от неавторизованного пользователя.
    Наследует все методы класса BasePage.
    """

    @allure.step("Получить шапку сообщества")
    def get_header(self) -> WebElement:
        """
        Получает веб-элемент шапки сообщества.

        :return: WebElement — Веб-элемент шапки сообщества.
        """
        selector = '[data-testid="group-header"]'
        header = self.wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
        return header

    @allure.step("Получить ссылку на аватар сообщества или "
                 "десктопное изображение в шапке сообщества")
    def get_avatar_in_header(self) -> str:
        """
        Получает ссылку на аватар сообщества (фотографии или десктопоного
        изображения).

        :return: str — Ссылка на аватар сообщества.
        """
        header_wait = WebDriverWait(self.get_header(), 10)
        selector = '[id^="community_avatar"] > img'

        avatar = header_wait.until(EC.presence_of_element_located(
            (By.CSS_SELECTOR, selector)))
        return avatar.get_attribute('src') or ''

    @allure.step("Получить область обложки сообщества")
    def get_cover_photo_area_in_header(self) -> WebElement:
        """
        Получает веб-элемент области для обложки сообщества (при отсутствии
        обложки фон под цвет аватара замещает фото обложки).

        :return: WebElement — Веб-элемент области для обложки сообщества.
        """
        header_wait = WebDriverWait(self.get_header(), 10)
        selector = '[data-testid="communityheader_cover"]'
        cover_photo_area = header_wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))
        return cover_photo_area

    @allure.step("Получить название в шапке сообщества")
    def get_title_in_header(self) -> str:
        """
        Получает название сообщества в шапке сообщества.

        :return: str — Название сообщества.
        """
        header_wait = WebDriverWait(self.get_header(), 10)
        selector = '[data-testid="group-name"]'
        title = header_wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, selector)))
        return title.text

    @allure.step("Получить количество подписчиков в шапке сообщества")
    def get_subscribers_in_header(self) -> str:
        """
        Получает количество подписчиков в шапке сообщества.

        :return: str — Количество подписчиков.
        """
        header_wait = WebDriverWait(self.get_header(), 10)
        selector = '.vkui-padding-block-start'
        subscribers = header_wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, selector)))
        return subscribers.text

    def get_subscribe_button_in_header(self, btn_text: str) -> str:
        """
        Получает текст кнопки для подписки на сообщество в шапке сообщества.

        :param btn_text: str —
            Ожидаемый текст кнопки (для открытого сообщества - 'Подписаться',
            для закрытого - 'Подать заявку' )

        :return: str — Текст кнопки для подписки на сообщество.
        """
        with allure.step(f"Получить кнопку '{btn_text}' в шапке сообщества"):
            header_wait = WebDriverWait(self.get_header(), 10)
            selector = '.vkuiButton__in'
            subscribe_btn = header_wait.until(EC.visibility_of_element_located(
                (By.CSS_SELECTOR, selector)))
        return subscribe_btn.text

    @allure.step("Получить основную часть сообщества")
    def get_content(self) -> WebElement:
        """
        Получает веб-элемент основной части сообщества.

        :return: WebElement — Веб-элемент основной части сообщества.
        """
        content_selector = 'div:has(> [data-testid="group-header"]) + div'
        content = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, content_selector)))
        return content

    @allure.step("Получить область постов сообщества слева в основной части "
                 "сообщества")
    def get_posts_area_in_content(self) -> WebElement:
        """
        Получает веб-элемент области постов в основной части сообщества.

        :return: WebElement —
            Веб-элемент области постов в основной части сообщества.
        """
        content_wait = WebDriverWait(self.get_content(), 10)
        selector = 'group_wall'
        elements = content_wait.until(
            EC.visibility_of_all_elements_located((By.ID, selector)))
        posts_area = elements[0]
        return posts_area

    @allure.step("Получить информацию об отображении в области постов текста "
                 "ссылки на посты сообщества и кнопки поиска постов")
    def get_info_in_posts_area(self) -> list:
        """
        Получает список, состоящий из текста ссылки на посты сообщества и
        кнопки поиска постов.

        :return: list —
            Список полученных элементов (текст ссылки на посты сообщества и
            кнопка поиска постов).
        """
        posts_area = self.get_posts_area_in_content()
        posts_area_wait = WebDriverWait(posts_area, 10)
        posts_title_selector = '[data-testid="tab_content_own"]'
        posts_title_elem = posts_area_wait.until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, posts_title_selector)))
        posts_title = posts_title_elem.text
        search_button = posts_area_wait.until(
            EC.visibility_of_element_located(
                (By.CLASS_NAME, 'ui_tab_search_icon')))
        return [posts_title, search_button]

    @allure.step("Получить информацию о посте: отображение лайков, "
                 "комментариев, даты публикации и блока комментариев")
    def get_post_info_in_content(self, owner_id: int, post_id: int) -> list:
        """
        Получает список, состоящий из блока лайков, блока репостов, текста даты
        публикации и блока комментариев.

        :param owner_id: int — Идентификатор сообщества (со знаком -).
        :param post_id: int — Идентификатор поста.

        :return: list —
            Список полученных элементов (блок лайков, блок репостов, текст
            даты публикации и блок комментариев).
        """
        posts_area_wait = WebDriverWait(self.get_posts_area_in_content(), 10)

        my_post = posts_area_wait.until(EC.visibility_of_element_located(
            (By.ID, f'post{owner_id}_{post_id}')))
        likes_selector = '[aria-label="Отправить реакцию «Лайк»"]'
        likes = my_post.find_element(By.CSS_SELECTOR, likes_selector)
        reposts_selector = '[title="Поделиться"]'
        reposts = my_post.find_element(By.CSS_SELECTOR, reposts_selector)
        date_selector = '[data-testid="post_date_block_preview"]'
        date = my_post.find_element(By.CSS_SELECTOR, date_selector).text
        comments_selector = 'replies_list'
        comments = my_post.find_element(By.CLASS_NAME, comments_selector)
        return [likes, reposts, date, comments]

    @allure.step("Получить подробную информацию о сообществе справа в "
                 "основной части сообщества")
    def get_add_info_in_content(self) -> WebElement:
        """
        Получает веб-элемент блока подробной информации в основной части
        сообщества.

        :return: WebElement — Веб-элемент блока подробной информации в основной
        части сообщества.
        """
        content_wait = WebDriverWait(self.get_content(), 10)
        selector = '.vkuiSplitCol__host'
        elements = content_wait.until(
            EC.visibility_of_all_elements_located((By.CSS_SELECTOR, selector)))
        main_info = elements[1]
        add_info = main_info.find_element(
            By.CSS_SELECTOR, '[data-testid="group-info-more-info"]')
        return add_info

    @allure.step("Получить тексты о невидимости постов в закрытом сообществе")
    def get_closed_posts_text(self) -> list[str]:
        """
        Получает список, состоящий из строк, появляющихся в блоке постов
        закрытого сообщества.

        :return: list[str] —
            Список полученных элементов (строки, появляющиеся в блоке постов
            закрытого сообщества).
        """
        selector = '[data-testid="closed-group-block"'
        posts_section = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, selector)))
        text1 = posts_section.find_element(
            By.XPATH, '//span[contains(text(), "закрытое сообщество")]').text
        text2 = posts_section.find_element(
            By.CSS_SELECTOR, '[data-testid="placeholder_description"]').text
        return [text1, text2]
