import allure
from selenium.common import TimeoutException
from selenium.webdriver import Keys, ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from pages.base_page import BasePage


class MainPostPage(BasePage):
    """
    Класс MainPostPage содержит методы для работы с постами от администратора
    группы.
    Наследует все методы класса BasePage.

    :cvar tokenize: Ссылка на статический метод BasePage.tokenize_text
        для нормализации текста веб-элементов.
    :vartype tokenize: Callable[[str], str]
    """
    tokenize = BasePage.tokenize_text

    @allure.step("Нажать кнопку 'Создать'")
    def click_create_button(self) -> WebElement:
        """
        Нажимает на кнопку 'Создать'. Получает веб-элемент выпадающего меню.

        :return: WebElement — Веб-элемент выпадающего меню.
        """
        create_button_selector = ('//*[@class="vkuiButton__in"]'
                                  '[.//span[text()="Создать"]]')
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, create_button_selector))).click()

        dropdown_menu_selector = ('//*[@role="dialog"][.//*[@role="button"]'
                                  '[.//span[contains(., "Пост")]]]')
        dropdown_menu = self.wait.until(EC.visibility_of_element_located(
            (By.XPATH, dropdown_menu_selector)))

        return dropdown_menu

    @allure.step("Кликнуть на кнопку 'Пост'")
    def click_create_post_button(self) -> WebElement:
        """
        Нажимает на кнопку 'Пост'. Получает веб-элемент окна создания поста.

        :return: WebElement — Веб-элемент окна создания поста.
        """
        create_post_selector = ('//*[@role="button"]'
                                '[.//span[normalize-space()="Пост"]]')
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, create_post_selector))).click()

        posting_modal_box_selector = '[data-testid="posting_modal_box"]'
        posting_modal_box = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, posting_modal_box_selector)))

        return posting_modal_box

    @allure.step("Ввести текст в поле создания поста")
    def write_text_to_post(self, all_post_text: str) -> str:
        """
        Вводит текст поста в текстовое поле.
        Получает содержимое из текстового поля.

        :param all_post_text: str — Текст поста, который нужно ввести.

        :return: str — Текст поста, отображаемый в текстовом поле.
        """
        field_selector = '[data-testid="posting_base_screen_input_message"]'
        text_field = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, field_selector)))
        text_field.click()
        text_field.send_keys(all_post_text)

        text_in_field = self.__driver.find_element(
            By.CSS_SELECTOR, field_selector).text
        return text_in_field

    @allure.step("Нажать кнопку 'Далее'")
    def click_next_button(self) -> WebElement:
        """
        Нажимает на кнопку 'Далее'. Получает веб-элемент окна настроек
        создаваемого поста.

        :return: WebElement — Веб-элемент окна настроек создаваемого поста.
        """
        next_button_selector = '[data-testid="posting_base_screen_next"]'
        self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, next_button_selector))).click()

        self.wait.until(EC.text_to_be_present_in_element(
            (By.CSS_SELECTOR, '[data-testid="modalheader"]'), 'Настройки'))
        posting_modal_box_selector = '[data-testid="posting_modal_box"]'
        posting_modal_box = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, posting_modal_box_selector)))
        return posting_modal_box

    @allure.step("Нажать кнопку 'Опубликовать'")
    def click_publish_button(self):
        """
        Нажимает на кнопку 'Опубликовать'.
        """
        publish_button_selector = '//button[.//span[text()="Опубликовать"]]'
        self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, publish_button_selector))).click()

    @allure.step("Получить идентификаторы всех постов с текстовым содержимым")
    def get_all_post_ids_and_text(self, owner_id: int) -> dict:
        """
        Получает список с идентификаторами всех постов (ключи) и полным
        текстовым содержимым постов (значения).

        :param owner_id: int — Идентификатор сообщества (со знаком -).

        :return: dict —
            Словарь с идентификаторами всех постов (ключи) и полным текстовым
            содержимым постов (значения).
        """
        return {}

    def get_one_scroll_post_ids_and_text(self, owner_id: int) -> dict:
        """
        Получает список с идентификаторами всех постов (ключи) и полным
        текстовым содержимым постов (значения).

        :param owner_id: int — Идентификатор сообщества (со знаком -).

        :return: dict —
            Словарь с идентификаторами всех постов (ключи) и полным текстовым
            содержимым постов (значения).
        """
        try:
            posts = WebDriverWait(self.__driver, 5).until(
                EC.visibility_of_all_elements_located(
                    (By.CSS_SELECTOR, f'div[data-post-id^="{owner_id}"]')))
        except TimeoutException:
            posts = None
        if posts is None:
            return {}
        post_ids_and_text = {}
        for my_post in posts:
            data_post_id = my_post.get_attribute('data-post-id')
            post_id = data_post_id.split('_')[1] if data_post_id else None
            all_post_text = ''

            clips = my_post.find_elements(By.TAG_NAME, 'video')
            if clips:
                my_post.find_element(By.CLASS_NAME, 'vkit-VPuXG4').click()
                content = self.wait.until(EC.visibility_of_element_located(
                    (By.ID, 'spa_layout_content')
                ))
                sidebar = content.find_element(
                    By.CSS_SELECTOR, '[class^="ClipSidebar__clipSidebar"]')
                text_selector = 'div:has([href$="group"])+div .vkit-w4UWAv'
                all_post_text = sidebar.find_element(
                    By.CSS_SELECTOR, text_selector).text
                close_selector = (
                    '.vkui__root > div > div:not([aria-label="Modal"])')
                content.find_element(By.CSS_SELECTOR, close_selector).click()
            else:
                # смотрим плейлисты в посте - текст у них не берется
                playlist_selector = '[aria-label="название плейлиста"]'
                playlist = my_post.find_element(
                    By.CSS_SELECTOR, playlist_selector)
                if not playlist:
                    one_track_selector = (
                        '//*[@aria-label="Воспроизвести"]'
                        '//span[contains(., " — ") and not(*)]')
                    span_one_track = self.wait.until(
                        EC.visibility_of_element_located(
                            (By.XPATH, one_track_selector)))
                    and_more_tracks_selector = (
                        '//*[@aria-label="название трека"]'
                        '//span[contains(., "и ещё")]')
                    and_more = self.__driver.find_element(
                        By.XPATH, and_more_tracks_selector)
                    if span_one_track:
                        # смотрим пост нового формата с 1 треком
                        track_name = self.tokenize(span_one_track.text)
                        all_post_text = all_post_text + track_name + ' '
                    elif and_more:
                        # смотрим пост нового формата с 2 и > треками
                        button_and_more_selector = (
                            '//*[@aria-label="название трека"]'
                            '//div[.//span[contains(., "и ещё")]]')
                        button_and_more = self.__driver.find_element(
                            By.XPATH, button_and_more_selector)
                        button_and_more.click()
                        artist_song_selector = (
                            'div:has('
                            '#attachment-audio-list-modal-header-title)+div '
                            'div:nth-child(2) span:not(:has(*))')
                        artist_song = self.wait.until(
                            EC.visibility_of_all_elements_located(
                                (By.CSS_SELECTOR, artist_song_selector)))
                        for elem in artist_song:
                            elem_text = self.tokenize(elem.text)
                            all_post_text = all_post_text + elem_text + ' '
                        self.__driver.find_element(By.ID, 'box_layer').click()
                    else:
                        # смотрим пост старого формата
                        show_more_selector = (
                            '//*[@role="button"] '
                            '//*[contains(., "Показать ещё ")]')
                        show_more = my_post.find_element(
                            By.XPATH, show_more_selector)
                        if show_more:
                            show_more.click()
                        elems = my_post.find_elements(
                            By.CSS_SELECTOR, '[aria-label^="Воспроизвести"]')
                        for elem in elems:
                            elem_aria_label = elem.get_attribute('aria-label')
                            track_name = elem_aria_label[14:] \
                                if elem_aria_label else ''
                            all_post_text = all_post_text + track_name + ' '
                text_selector = '[id^="text"] .vkit-0wZYbU'
                post_text = my_post.find_element(
                    By.CSS_SELECTOR, text_selector)
                if post_text:
                    norm_text = self.tokenize(post_text.text)
                    all_post_text = all_post_text + norm_text
                all_post_text = all_post_text.strip()

            if post_id is not None:
                post_ids_and_text[post_id] = all_post_text

        return post_ids_and_text

    @allure.step("Получить идентификатор созданного поста")
    def get_created_post_id(self, owner_id: int) -> int:
        """
        Получает идентификатор созданного поста в списке постов.
        Список постов выводится из одной прокрутки, так как расположены от
        самого свежего поста (за исключением закрепленного).
        Последний созданный пост имеет самый большой идентификатор поста.

        :param owner_id: int — Идентификатор сообщества (со знаком -).

        :return: int — Идентификатор созданного поста.
        """
        list_of_ids = []

        posts = self.wait.until(EC.visibility_of_all_elements_located(
            (By.CSS_SELECTOR, f'div[data-post-id^="{owner_id}"]')))

        for my_post in posts:
            data_post_id = my_post.get_attribute('data-post-id')
            post_id = int(data_post_id.split("_")[1])
            list_of_ids.append(post_id)
        return max(list_of_ids)

    @allure.step("Получить идентификатор первого не закрепленного поста")
    def get_first_unpinned_post_id(self, owner_id: int) -> int:
        """
        Получает идентификатор первого не закрепленного поста в списке постов.

        :param owner_id: int — Идентификатор сообщества (со знаком -).

        :return: int — Идентификатор первого не закрепленного поста.
        """
        posts = self.wait.until(EC.visibility_of_all_elements_located(
            (By.CSS_SELECTOR, f'div[data-post-id^="{owner_id}"]')))
        first_post = posts[0]
        second_post = posts[1]
        data_post_id = first_post.get_attribute('data-post-id')
        first_post_id = int(data_post_id.split("_")[1])
        data_post_id = second_post.get_attribute('data-post-id')
        second_post_id = int(data_post_id.split("_")[1])
        post_id = (first_post_id
                   if first_post_id > second_post_id
                   else second_post_id)

        return post_id

    @allure.step("Получить информацию о посте: отображение лайков, "
                 "комментариев, даты публикации и блока комментариев")
    def get_post_info(self, post_id: int) -> dict:
        """
        Получает словарь, состоящий из следующих элементов:
            - аватар и название сообщества;
            - ссылка на сообщество;
            - содержимое поста;
            - кнопка лайка, есть ли лайки;
            - кнопка репоста, есть ли репосты;
            - текст относительной временной метки публикации;
            - кнопка комментария, есть ли комментарии, блок комментариев.

        :param post_id: int — ID поста.

        :return: dict — Словарь с полученными элементами в значениях.
        """
        my_post = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, f'div[data-post-id$="{post_id}"]')))

        avatar_selector = 'a:not([href*="photo"]) img'
        avatar = my_post.find_element(By.CSS_SELECTOR, avatar_selector)
        avatar_link = avatar.get_attribute('src') or ''
        title_selector = 'a[title]'
        title_element = my_post.find_element(By.CSS_SELECTOR, title_selector)
        title = title_element.text
        title_link = title_element.get_attribute('href')

        post_content_selector = 'div[data-post-id$="297"] > div:nth-child(2)'
        post_content = self.__driver.find_element(
            By.CSS_SELECTOR, post_content_selector)

        likes_selector = '[aria-label$="реакцию «Лайк»"]'
        likes = my_post.find_element(By.CSS_SELECTOR, likes_selector)
        len_elems = len(likes.find_elements(By.TAG_NAME, 'span'))
        has_likes = True if len_elems == 2 else False
        reposts_selector = '[aria-label$="Поделиться"]'
        reposts = my_post.find_element(By.CSS_SELECTOR, reposts_selector)
        reposts_aria_label = reposts.get_attribute('aria-label')
        num_of_reposts = int(reposts_aria_label.split(' ')[0])
        has_reposts = True if num_of_reposts > 0 else False
        date = my_post.find_element(
            By.CSS_SELECTOR, f'[href$="{post_id}"]').text
        comments_selector = '[role="button"][aria-label*="комментари"]'
        comments = my_post.find_element(By.CLASS_NAME, comments_selector)
        num_of_comments = int(reposts_aria_label.split(' ')[0])
        has_comments = True if num_of_comments > 0 else False
        comments_block = None
        if has_comments:
            comments_block = my_post.find_element(
                By.CSS_SELECTOR, '[class^="CommentsContainer__container"]')

        info = {
            "avatar_link": avatar_link,
            "title": title,
            "title_link": title_link,
            "post_content": post_content,
            "likes": likes,
            "has_likes": has_likes,
            "reposts": reposts,
            "has_reposts": has_reposts,
            "date": date,
            "comments": comments,
            "has_comments": has_comments,
            "comments_block": comments_block
        }
        return info

    @allure.step("Нажать кнопку '...' в посте")
    def click_post_context_menu_toggle(self, post_id: int):
        """
        Нажимает на кнопку '...' для открытия выпадающего меню действий с
        постом.

        :param post_id: int — ID поста.
        """
        my_post = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, f'[data-post-id$="{post_id}"]')))

        context_menu = my_post.find_element(
            By.CSS_SELECTOR, '[data-testid="post_context_menu_toggle"]')
        context_menu.click()

    @allure.step("Нажать кнопку 'Удалить' в выпадающем меню")
    def click_delete_post_button(self):
        """
        Нажимает на кнопку 'Удалить' в выпадающем меню.
        """
        delete_post_selector = '[data-testid="post_context_menu_item_delete"]'
        self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, delete_post_selector))).click()

    @allure.step("Нажать на иконку лупы для поиска постов")
    def click_search_post_button(self) -> WebElement:
        """
        Нажимает на иконку лупы для поиска постов по тексту.

        :return: WebElement — Веб-элемент окна поиска постов по тексту.
        """
        search_selector = '[data-testid="community-tabs-search-button"] path'
        self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, search_selector))).click()

        search_input_selector = '[data-testid="community-tabs-search-input"]'
        search_input = self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, search_input_selector)))
        return search_input

    @allure.step("Ввести текст в поле для поиска поста")
    def write_text_to_search_post(self, all_post_text: str) -> str:
        """
        Вводит текст поста в текстовое поледля поиска поста по тексту.
        Получает содержимое из текстового поля.

        :param all_post_text: str — Текст поста, который нужно ввести.

        :return: str — Текст поста, отображаемый в текстовом поле.
        """
        field_selector = '[name="search"]'
        text_field = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, field_selector)))
        text_field.click()
        text_field.send_keys(all_post_text)

        text_in_field = self.__driver.find_element(
            By.CSS_SELECTOR, field_selector).text
        return text_in_field

    @allure.step("Нажать на кнопку 'Enter'")
    def click_enter(self) -> None:
        """
        Нажимает на кнопку 'Enter'.
        """
        field_selector = '[name="search"]'
        text_field = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, field_selector)))
        text_field.send_keys(Keys.ENTER)

    @allure.step("Нажать на иконку крестика для закрытия поля поиска")
    def click_close_search_post(self) -> None:
        """
        Нажимает на иконку крестика для закрытия поля поиска.
        """
        close_selector = (
            '[data-testid="community-tabs-search-input"] button svg')
        close_icon = self.wait.until(EC.element_to_be_clickable(
            (By.CSS_SELECTOR, close_selector)))
        ActionChains(self.__driver).move_to_element(
            close_icon).click().perform()
        search_selector = '[data-testid="community-tabs-search-button"] path'
        self.wait.until(EC.visibility_of_element_located(
            (By.CSS_SELECTOR, search_selector)))
