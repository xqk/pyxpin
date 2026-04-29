import json
import os
import requests
import mimetypes
import requests.cookies
from requests_toolbelt import MultipartEncoder
from bs4 import BeautifulSoup
from pyxpin.BookmarkManager import BookmarkManager
from pyxpin.Registry import Registry
from pyxpin.RequestBuilder import RequestBuilder
from requests.structures import CaseInsensitiveDict
from selenium import webdriver
from selenium.webdriver import ChromeOptions
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.proxy import Proxy, ProxyType
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By


AGENT_STRING = (
    "Mozilla/5.0 (Windows NT 6.1; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/61.0.3163.100 Safari/537.36"
)

# Pinterest 接口
HOME_PAGE = "https://www.pinterest.com/"
LOGIN_PAGE = "https://www.pinterest.com/login/?referrer=home_page"
CREATE_USER_SESSION = "https://www.pinterest.com/resource/UserSessionResource/create/"
DELETE_USER_SESSION = "https://www.pinterest.com/resource/UserSessionResource/delete/"
USER_RESOURCE = "https://www.pinterest.com/resource/UserResource/get/"
BOARD_PICKER_RESOURCE = (
    "https://www.pinterest.com/resource/BoardPickerBoardsResource/get/"
)
BOARDS_RESOURCE = "https://www.pinterest.com/resource/BoardsResource/get/"
CREATE_BOARD_RESOURCE = "https://www.pinterest.com/resource/BoardResource/create/"
FOLLOW_BOARD_RESOURCE = "https://www.pinterest.com/resource/ApiResource/update/"
UNFOLLOW_BOARD_RESOURCE = "https://www.pinterest.com/resource/ApiResource/delete/"
FOLLOW_USER_RESOURCE = "https://www.pinterest.com/resource/UserFollowResource/create/"
UNFOLLOW_USER_RESOURCE = "https://www.pinterest.com/resource/UserFollowResource/delete/"
USER_FOLLOWING_RESOURCE = (
    "https://www.pinterest.com/resource/UserFollowingResource/get/"
)
USER_FOLLOWERS_RESOURCE = (
    "https://www.pinterest.com/resource/UserFollowersResource/get/"
)
PIN_RESOURCE_CREATE = "https://www.pinterest.com/resource/PinResource/create/"
REPIN_RESOURCE_CREATE = "https://www.pinterest.com/resource/RepinResource/create/"
PIN_LIKE_RESOURCE = "https://www.pinterest.com/resource/PinLikeResource/create/"
PIN_UNLIKE_RESOURCE = "https://www.pinterest.com/resource/PinLikeResource/delete/"
DELETE_PIN_RESOURCE = "https://www.pinterest.com/resource/PinResource/delete/"
PIN_COMMENT_RESOURCE = "https://www.pinterest.com/resource/PinCommentResource/create/"
VISUAL_LIVE_SEARCH_RESOURCE = (
    "https://www.pinterest.com/resource/VisualLiveSearchResource/get/"
)
SEARCH_RESOURCE = "https://www.pinterest.com/resource/SearchResource/get/"
TYPE_AHEAD_RESOURCE = (
    "https://www.pinterest.com/resource/AdvancedTypeaheadResource/get/"
)
BOARD_RECOMMEND_RESOURCE = (
    "https://www.pinterest.com/resource/BoardContentRecommendationResource/get/"
)
PINNABLE_IMAGES_RESOURCE = (
    "https://www.pinterest.com/resource/FindPinImagesResource/get/"
)
BOARD_FEED_RESOURCE = "https://www.pinterest.com/resource/BoardFeedResource/get/"
USER_HOME_FEED_RESOURCE = (
    "https://www.pinterest.com/resource/UserHomefeedResource/get/"
)
USER_PIN_RESOURCE = "https://www.pinterest.com/resource/UserPinsResource/get/"
BASE_SEARCH_RESOURCE = "https://www.pinterest.com/resource/BaseSearchResource/get/"
BOARD_INVITES_RESOURCE = (
    "https://www.pinterest.com/resource/BoardInvitesResource/get/"
)
CREATE_COMMENT_RESOURCE = (
    "https://www.pinterest.com/resource/AggregatedCommentResource/create/"
)
GET_PIN_COMMENTS_RESOURCE = (
    "https://www.pinterest.com/resource/AggregatedCommentFeedResource/get/"
)
LOAD_PIN_URL_FORMAT = "https://www.pinterest.com/pin/{}/"
PIN_RESOURCE_GET = "https://www.pinterest.com/resource/PinResource/get/"
DELETE_COMMENT = (
    "https://www.pinterest.com/resource/AggregatedCommentResource/delete/"
)
CONVERSATION_RESOURCE = "https://www.pinterest.com/resource/ConversationsResource/get/"
CONVERSATION_RESOURCE_CREATE = (
    "https://www.pinterest.com/resource/ConversationsResource/create/"
)
LOAD_CONVERSATION = (
    "https://www.pinterest.com/resource/ConversationMessagesResource/get/"
)
SEND_MESSAGE = "https://www.pinterest.com/resource/ConversationMessagesResource/create/"
BOARD_SECTION_RESOURCE = (
    "https://www.pinterest.com/resource/BoardSectionResource/create/"
)
GET_BOARD_SECTIONS = "https://www.pinterest.com/resource/BoardSectionsResource/get/"
BOARD_SECTION_EDIT_RESOURCE = (
    "https://www.pinterest.com/resource/BoardSectionEditResource/delete/"
)
GET_BOARD_SECTION_PINS = (
    "https://www.pinterest.com/resource/BoardSectionPinsResource/get/"
)
UPLOAD_IMAGE = "https://www.pinterest.com/upload-image/"


class Pinterest:
    def __init__(
        self,
        password="",
        proxies=None,
        username="",
        email="",
        cred_root="data",
        user_agent=None,
        remove_cred_file=True
    ):
        self.email = email
        self.username = username
        self.password = password
        self.req_builder = RequestBuilder()
        self.bookmark_manager = BookmarkManager()
        self.http = requests.session()
        self.proxies = proxies
        self.user_agent = user_agent

        self.registry = Registry(cred_root, email, remove_cred_file)

        cookies = self.registry.get_all()
        for key in cookies.keys():
            self.http.cookies.set(key, cookies[key])

        if self.user_agent is None:
            self.user_agent = AGENT_STRING

    def request(self, method, url, data=None, files=None, extra_headers=None):
        headers = CaseInsensitiveDict(
            [
                ("Referer", HOME_PAGE),
                ("X-Requested-With", "XMLHttpRequest"),
                ("Accept", "application/json"),
                ("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8"),
                ("User-Agent", self.user_agent),
            ]
        )
        csrftoken = self.http.cookies.get("csrftoken")
        if csrftoken:
            headers.update([("X-CSRFToken", csrftoken)])

        if extra_headers is not None:
            for h in extra_headers:
                headers.update([(h, extra_headers[h])])

        response = self.http.request(
            method, url, data=data, headers=headers, files=files, proxies=self.proxies
        )
        response.raise_for_status()

        return response

    def get(self, url, headers=None):
        if headers is None:
            headers = {}
        if "X-Pinterest-PWS-Handler" not in headers:
            headers["X-Pinterest-PWS-Handler"] = "www/[username].js"
        return self.request("GET", url=url, extra_headers=headers)

    def post(self, url, data=None, files=None, headers=None):
        return self.request(
            "POST", url=url, data=data, files=files, extra_headers=headers
        )

    def login(
        self,
        headless=True,
        wait_time=15,
        proxy=None,
        lang="en",
        raspberry=False,
        chrome_binary=None,
    ):
        """
        使用提供的账号凭据登录用户。
        用户会话会保存到 `cred_root` 文件夹中，
        并在后续复用，因此无需每次都重新登录。
        Pinterest 的会话有效期大约为 15 天，
        理想情况下每月最多调用此方法 3-4 次即可。

        :param headless: 若为 True，则以无头模式运行 Chrome（无 GUI）。默认 True。
        :param wait_time: 等待页面元素加载的最长时间。默认 15 秒。
        :param proxy: 要使用的代理服务器地址。默认 None。
        :param lang: Pinterest 界面语言。默认 "en"。
        :param raspberry: 若为 True，则为树莓派环境进行配置。默认 False。
        :param chrome_binary: Chrome/Chromium 可执行文件路径。默认 None（将尝试从环境变量或常见路径自动探测）。
        :return: 描述 Pinterest 响应的 Python dict 对象。
        """
        chrome_options = ChromeOptions()
        chrome_options.add_experimental_option('prefs', {'intl.accept_languages': lang})
        if headless:
            # "new" headless mode is more stable on recent Chrome versions.
            chrome_options.add_argument("--headless=new")
            # Common requirements for headless Chrome on Linux/CI/containers.
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")

        # Some environments have Chrome installed but not on PATH.
        # Allow explicit configuration via parameter or env var.
        if chrome_binary is None:
            chrome_binary = (
                os.environ.get("CHROME_BINARY")
                or os.environ.get("GOOGLE_CHROME_BIN")
                or os.environ.get("CHROME_BIN")
            )
        if chrome_binary is None:
            for p in (
                "/usr/bin/google-chrome",
                "/usr/bin/google-chrome-stable",
                "/usr/bin/chromium",
                "/usr/bin/chromium-browser",
                "/snap/bin/chromium"
            ):
                if os.path.exists(p):
                    chrome_binary = p
                    break
        if chrome_binary is not None:
            chrome_options.binary_location = chrome_binary

        if proxy is not None:
            http_proxy = Proxy()
            http_proxy.proxy_type = ProxyType.MANUAL
            http_proxy.http_proxy = proxy
            http_proxy.socks_proxy = proxy
            http_proxy.ssl_proxy = proxy
            http_proxy.add_to_capabilities(chrome_options)

        # 对于其他系统，我们假设 ChromeDriver 安装在特定位置。
        if raspberry == False:
            service = Service(ChromeDriverManager().install())
        # 对于树莓派，使用本地安装的 ChromeDriver
        else:
            chrome_options.add_argument("--remote-debugging-port=9222")
            service = Service("/usr/bin/chromedriver")
            
        driver = webdriver.Chrome(service=service,options=chrome_options)
        driver.get("https://pinterest.com/login")

        try:
            WebDriverWait(driver, wait_time).until(
                EC.element_to_be_clickable((By.ID, "email"))
            )

            driver.find_element(by = By.ID, value='email').send_keys(self.email)
            driver.find_element(by= By.ID, value="password").send_keys(self.password)

            logins = driver.find_elements(by=By.XPATH, value="//*[contains(text(), 'Log in')]")

            for login in logins:
                if login.is_displayed():
                    login.click()

            WebDriverWait(driver, wait_time).until(
                # EC.invisibility_of_element((By.ID, "__PWS_DATA__"))
                # 找出编号为__PWS_DATA__的元素，且这个元素包含self.email
                EC.invisibility_of_element((By.XPATH, f"//*[@id='__PWS_DATA__' and contains(text(), '{self.email}')]"))
            )

            cookies = driver.get_cookies()

            self.http.cookies.clear()
            for cookie in cookies:
                self.http.cookies.set(cookie["name"], cookie["value"])

            self.registry.update_all(self.http.cookies.get_dict())

            print("Successfully logged in with account " + self.email)
        except Exception as e:
            print("Failed to login", e)

        driver.close()

    def logout(self):
        """
        登出当前用户。
        Pinterest 端的会话失效需要几秒钟时间。
        """
        options = {"disable_auth_failure_redirect": True}

        data = self.req_builder.buildPost(options=options)
        return self.post(url=DELETE_USER_SESSION, data=data)


    def get_user_overview(self, username=None):
        """
        :param username: 目标用户名；若为空则默认使用当前用户
        :return: 描述 Pinterest 用户资料响应的 Python dict 对象。
        """
        if username is None:
            username = self.username

        options = {
            "isPrefetch": "false",
            "username": username,
            "field_set_key": "profile",
        }
        url = self.req_builder.buildGet(url=USER_RESOURCE, options=options)
        result = self.get(url=url).json()

        return result["resource_response"]["data"]

    def boards(self, username=None, page_size=50, reset_bookmark=False):
        """
        返回的数据是分块（chunked）的，这来自 Pinterest 的 REST API。
        此方法为分批获取；若要获取全部画板（boards），
        你需要持续调用该方法，直到返回空列表为止。
        :param username: 目标用户名；若留空则默认使用当前用户
        :param page_size: 控制每次请求的批量大小
        :return: 描述用户所有画板的 Python dict 对象。
        """
        if username is None:
            username = self.username

        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="boards", secondary=username
        )

        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="boards", secondary=username
                )
            return []

        options = {
            "page_size": page_size,
            "privacy_filter": "all",
            "sort": "custom",
            "username": username,
            "isPrefetch": False,
            "include_archived": True,
            "field_set_key": "profile_grid_item",
            "group_by": "visibility",
            "redux_normalize_feed": True,
            "bookmarks": [next_bookmark],
        }
        source_url = "/{}/boards/".format(username)
        url = self.req_builder.buildGet(
            url=BOARDS_RESOURCE, options=options, source_url=source_url
        )

        result = self.get(url=url).json()
        bookmark = result["resource"]["options"]["bookmarks"][0]

        self.bookmark_manager.add_bookmark(
            primary="boards", secondary=username, bookmark=bookmark
        )
        return result["resource_response"]["data"]

    def boards_all(self, username=None):
        """
        获取某个用户的全部画板（boards）。
        注意：部分用户的画板数量可能非常多。
        在这种情况下，为避免内存问题，建议使用支持分批返回的 `boards` 方法。
        :param username: 目标用户名；若留空则默认使用当前用户
        :return: 该用户的全部画板列表
        """
        boards = []
        board_batch = self.boards(username=username)
        while len(board_batch) > 0:
            boards += board_batch
            board_batch = self.boards(username=username)

        return boards

    def get_user_pins(self, username=None, page_size=250, reset_bookmark=False):
        """
        获取某个用户的所有 Pin。
        此方法为分批获取；若要获取全部 Pin，
        你需要持续调用该方法，直到返回空列表为止。
        :param username: 目标用户名；若留空则默认使用当前用户
        :return: “全部 Pin（All pins）”板块下的 Pin 列表
        """
        if username is None:
            username = self.username
            own_profile = True
        else:
            own_profile = False

        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="pins", secondary=username
        )

        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(primary="pins", secondary=username)
            return []

        options = {
            "username": username,
            "is_own_profile_pins": own_profile,
            "field_set_key": "grid_item",
            "pin_filter": None,
            "bookmarks": [next_bookmark],
            "page_size": page_size,
        }
        url = self.req_builder.buildGet(url=USER_PIN_RESOURCE, options=options)

        response = self.get(url=url).json()
        bookmark = response["resource"]["options"]["bookmarks"][0]
        self.bookmark_manager.add_bookmark(
            primary="pins", secondary=username, bookmark=bookmark
        )

        return response["resource_response"]["data"]

    def create_board(
        self, name, description="", category="other", privacy="public", layout="default"
    ):
        """
        创建一个新的画板（board），并返回 Pinterest 的响应。
        :param name: 画板名称（建议对同一用户唯一）
        :param description: 画板描述
        :param category: 画板分类（若你设置了分类；对外部用户通常不可见）
        :param privacy: 可为 public 或 private
        :param layout: 看起来是遗留参数但为必填（可保持默认值）
        """
        options = {
            "name": name,
            "description": description,
            "category": category,
            "privacy": privacy,
            "layout": layout,
            "collab_board_email": "true",
            "collaborator_invites_enabled": "true",
        }

        source_url = "/{}/boards/".format(self.email)
        data = self.req_builder.buildPost(options=options, source_url=source_url)
        return self.post(url=CREATE_BOARD_RESOURCE, data=data)

    def follow_board(self, board_id):
        """
        使用当前用户关注一个画板。
        :param board_id: 要关注的画板 ID
        :return: 包含 Pinterest 响应的 Python dict 对象
        """
        options = {"url": "/v3/boards/{}/follow/".format(board_id)}
        data = self.req_builder.buildPost(options=options)
        return self.post(url=FOLLOW_BOARD_RESOURCE, data=data)

    def unfollow_board(self, board_id):
        """
        使用当前用户取消关注一个画板。
        :param board_id: 要取消关注的画板 ID
        :return: 包含 Pinterest 响应的 Python dict 对象
        """
        options = {"url": "/v3/boards/{}/follow/".format(board_id)}
        data = self.req_builder.buildPost(options=options)
        return self.post(url=UNFOLLOW_BOARD_RESOURCE, data=data)

    def follow_user(self, user_id):
        """
        使用当前用户关注某个用户。
        :param user_id: 要关注的用户 ID
        :return: 包含 Pinterest 响应的 Python dict 对象
        """
        options = {"user_id": user_id}
        data = self.req_builder.buildPost(options=options)
        return self.post(url=FOLLOW_USER_RESOURCE, data=data)

    def unfollow_user(self, user_id):
        """
        使用当前用户取消关注某个用户。
        :param user_id: 要取消关注的用户 ID
        :return: 包含 Pinterest 响应的 Python dict 对象
        """
        options = {"user_id": user_id}
        data = self.req_builder.buildPost(options=options)
        return self.post(url=UNFOLLOW_USER_RESOURCE, data=data)

    def get_following(self, username=None, page_size=250, reset_bookmark=False):
        """
        获取某个用户正在关注（following）的用户列表。
        此方法为分批获取；若要获取全部关注用户，
        你需要持续调用该方法，直到返回空列表为止。
        :param username: 目标用户名；若留空则默认使用当前用户
        :param page_size: 每次请求的批量大小
        :return: 描述“following”列表的 Python dict 对象
        """
        if username is None:
            username = self.username

        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="following", secondary=username
        )

        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="following", secondary=username
                )
            return []

        source_url = "/{}/_following/".format(self.email)
        options = {
            "isPrefetch": "false",
            "hide_find_friends_rep": "false",
            "username": username,
            "page_size": page_size,
            "bookmarks": [next_bookmark],
        }

        url = self.req_builder.buildGet(
            url=USER_FOLLOWING_RESOURCE, options=options, source_url=source_url
        )

        result = self.get(url=url).json()
        result = result["resource_response"]

        bookmark = "-end-"
        if "bookmark" in result:
            bookmark = result["bookmark"]

        self.bookmark_manager.add_bookmark(
            primary="following", secondary=username, bookmark=bookmark
        )

        return result["data"]

    def get_following_all(self, username=None):
        """
        获取指定用户关注（following）的全部用户列表。
        注意：部分用户的关注列表可能非常大。
        在这种情况下，建议优先使用支持分批返回的 `get_following`，以避免内存问题。
        :param username: 目标用户名
        :return: 全部关注用户列表
        """
        following = []
        following_batch = self.get_following(username=username)
        while len(following_batch) > 0:
            following += following_batch
            following_batch = self.get_following(username=username)

        return following

    def get_user_followers(self, username=None, page_size=250, reset_bookmark=False):
        """
        获取某个用户的粉丝（followers）列表。
        此方法为分批获取；若要获取全部粉丝，
        你需要持续调用该方法，直到返回空列表为止。
        :param username: 目标用户名；若留空则默认使用当前用户
        :param page_size: 每次请求的批量大小
        :return: 描述粉丝列表的 Python dict 对象
        """
        if username is None:
            username = self.username

        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="followers", secondary=username
        )

        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="followers", secondary=username
                )
            return []

        options = {
            "isPrefetch": False,
            "hide_find_friends_rep": True,
            "username": username,
            "page_size": page_size,
            "bookmarks": [next_bookmark],
        }
        source_url = "/{}/_followers/".format(self.username)

        url = self.req_builder.buildGet(
            url=USER_FOLLOWERS_RESOURCE, options=options, source_url=source_url
        )
        result = self.get(url=url).json()
        result = result["resource_response"]

        bookmark = "-end-"

        if "bookmark" in result:
            bookmark = result["bookmark"]

        self.bookmark_manager.add_bookmark(
            primary="followers", secondary=username, bookmark=bookmark
        )

        return result["data"]

    def get_user_followers_all(self, username=None):
        """
        获取某个用户的全部粉丝（followers）列表。
        注意：部分用户的粉丝列表可能非常大。
        在这种情况下，为避免内存错误，建议使用支持分批返回的 `get_user_followers`。
        :param username: 目标用户名；若留空则默认使用当前用户
        :return: 粉丝对象列表
        """
        followers = []
        followers_batch = self.get_user_followers(username=username)
        while len(followers_batch) > 0:
            followers += followers_batch
            followers_batch = self.get_user_followers(username=username)

        return followers

    def pin(
        self,
        board_id,
        image_url,
        description="",
        link="",
        title="",
        alt_text="",
        section_id=None,
    ):
        """
        创建一个 Pin（使用图片 URL）。
        若要上传本地图片，请使用 `upload_pin`。
        :param board_id: 目标画板 ID（当前用户需要有权限向该画板添加 Pin）
        :param image_url: 图片的网络 URL（非本地文件）
        :param description: Pin 描述（可选）
        :param link: 要附带的链接（可选）
        :param title: 标题（可为空）
        :param section_id: 画板分区（board section）ID，需要预先创建（可选）
        :return: 描述 Pinterest 响应的 Python dict 对象
        """
        options = {
            "board_id": board_id,
            "image_url": image_url,
            "description": description,
            "link": link if link else image_url,
            "scrape_metric": {"source": "www_url_scrape"},
            "method": "uploaded",
            "title": title,
            "alt_text": alt_text,
            "section": section_id,
        }
        source_url = "/pin/find/?url={}".format(self.req_builder.url_encode(image_url))
        data = self.req_builder.buildPost(options=options, source_url=source_url)

        return self.post(url=PIN_RESOURCE_CREATE, data=data)

    def upload_pin(
        self, board_id, image_file, description="", link="", title="", alt_text = "", section_id=None
    ):
        """
        与 `pin` 类似，但 Pin 的图片来源为本地文件。
        """
        image_url = self._upload_image(image_file=image_file).json()["image_url"]
        return self.pin(
            board_id=board_id,
            description=description,
            image_url=image_url,
            link=link,
            title=title,
            alt_text=alt_text,
            section_id=section_id,
        )

    def repin(self, board_id, pin_id, section_id=None):
        """
        转存/保存（Repin/Save）操作。
        :param board_id: 目标画板 ID（当前用户需要有权限向该画板添加 Pin）
        :param pin_id: 要转存的 Pin ID
        :param section_id: 画板分区（board section）ID，需要预先创建（可选）
        :return: 描述 Pinterest 响应的 Python dict 对象
        """
        options = {
            "board_id": board_id,
            "pin_id": pin_id,
            "section": section_id,
            "is_buyable_pin": False,
        }
        source_url = "/pin/{}/".format(pin_id)
        data = self.req_builder.buildPost(options=options, source_url=source_url)
        return self.post(url=REPIN_RESOURCE_CREATE, data=data)

    def _upload_image(self, image_file):
        file_name = os.path.basename(image_file)
        mime_type = mimetypes.guess_type(image_file)[0]

        form_data = MultipartEncoder(
            fields={"img": ("%s" % file_name, open(image_file, "rb"), mime_type)}
        )

        headers = {
            "Content-Length": "%s" % form_data.len,
            "Content-Type": form_data.content_type,
            "X-UPLOAD-SOURCE": "pinner_uploader",
        }

        return self.post(url=UPLOAD_IMAGE, data=form_data, headers=headers)

    def delete_pin(self, pin_id):
        """
        删除当前用户拥有的一个 Pin。
        :param pin_id: 要删除的 Pin ID
        :return: 描述 Pinterest 响应的 Python dict 对象
        """
        options = {"id": pin_id}
        source_url = "/{}/".format(self.username)
        data = self.req_builder.buildPost(options=options, source_url=source_url)
        return self.post(url=DELETE_PIN_RESOURCE, data=data)

    def comment(self, pin_id, text):
        """
        在指定 Pin 下发表评论。
        :param pin_id: 要评论的 Pin ID
        :param text: 评论内容
        :return: 描述 Pinterest 响应的 Python dict 对象
        """
        pin_data = self.load_pin(pin_id=pin_id)
        options = {
            "objectId": pin_data["aggregated_pin_data"]["id"],
            "pinId": pin_id,
            "tags": "[]",
            "text": text,
        }
        data = self.req_builder.buildPost(options=options, source_url=pin_id)

        return self.post(url=CREATE_COMMENT_RESOURCE, data=data)

    def load_pin(self, pin_id):
        """
        加载某个 Pin 的完整信息。
        :param pin_id: 要加载的 Pin ID
        :return: 描述 Pinterest 响应的 Python dict 对象
        """
        options = {
            "id": pin_id,
            "field_set_key": "auth_web_main_pin",
            "add_fields": "pin.gen_ai_topics",
            "noCache": True,
            "fetch_visual_search_objects": True,
            "get_page_metadata": False,
        }
        source_url = "/pin/{}/".format(pin_id)
        url = self.req_builder.buildGet(
            url=PIN_RESOURCE_GET, options=options, source_url=source_url
        )
        resp = self.get(url=url).json()
        return resp["resource_response"]["data"]

    def get_comments(self, pin_id, page_size=50, reset_bookmark=False):
        """
        获取某个 Pin 下的评论列表。
        此方法为分批获取；若要获取全部评论，
        你需要持续调用该方法，直到返回空列表为止。
        :param pin_id: 目标 Pin ID
        :param page_size: 每次请求的批量大小
        :return: 评论对象列表
        """
        pin_data = self.load_pin(pin_id=pin_id)

        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="pin_comments", secondary=pin_id
        )

        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="pin_comments", secondary=pin_id
                )
            return []

        options = {
            "isPrefetch": False,
            "objectId": pin_data["aggregated_pin_data"]["id"],
            "page_size": page_size,
            "redux_normalize_feed": True,
            "bookmarks": [next_bookmark],
        }
        source_url = "/pin/{}/".format(pin_id)
        url = self.req_builder.buildGet(
            url=GET_PIN_COMMENTS_RESOURCE, options=options, source_url=source_url
        )
        resp = self.get(url=url).json()
        resp = resp["resource_response"]

        bookmark = "-end-"
        if "bookmark" in resp:
            bookmark = resp["bookmark"]

        self.bookmark_manager.add_bookmark(
            primary="pin_comments", secondary=pin_id, bookmark=bookmark
        )

        return resp["data"]

    def get_comments_all(self, pin_id):
        """
        获取某个 Pin 的全部评论。
        注意：如果评论数量过多，可能会导致内存占用过大。
        在这种情况下，建议使用支持分批返回的 `get_comments`。
        :param pin_id: 目标 Pin ID
        :return: 评论对象列表
        """
        results = []
        search_batch = self.get_comments(pin_id=pin_id)
        while len(search_batch) > 0:
            results += search_batch
            search_batch = self.get_comments(pin_id=pin_id)

        return results

    def delete_comment(self, pin_id, comment_id):
        """
        删除一条评论。
        :param pin_id: 评论所在的 Pin ID
        :param comment_id: 要删除的评论 ID
        :return: 描述 Pinterest 响应的 Python dict 对象
        """
        options = {"commentId": comment_id}
        source_url = "/pin/{}/".format(pin_id)
        data = self.req_builder.buildPost(options=options, source_url=source_url)
        return self.post(url=DELETE_COMMENT, data=data)


    def get_board_invites(self, board_id, page_size=100):
        """
        获取被邀请加入指定画板的用户列表。
        此方法为分批获取；若要获取全部邀请列表，
        你需要持续调用该方法，直到返回空列表为止。
        :param board_id: 目标画板 ID
        :param page_size: 每次请求的批量大小
        :return: 邀请对象列表
        """
        options = {
            "isPrefetch": False,
            "board_id": board_id,
            "sort": "viewer_first",
            "field_set_key": "boardEdit",
            "status_filters": "new,accepted,contact_request_not_approved,pending_approval",
            "include_inactive": True,
            "page_size": page_size,
        }
        url = self.req_builder.buildGet(url=BOARD_INVITES_RESOURCE, options=options)

        resp = self.get(url=url).json()

        return resp["resource_response"]["data"]

    def get_board_invites_all(self, board_id):
        """
        获取某个画板的全部邀请记录。
        注意：如果邀请数量过多，可能会导致内存占用过大。
        在这种情况下，建议使用支持分批返回的 `get_board_invites`。
        :param board_id: 目标画板 ID
        :return: 邀请对象列表
        """
        results = []
        search_batch = self.get_board_invites(board_id=board_id)
        while len(search_batch) > 0:
            results += search_batch
            search_batch = self.get_board_invites(board_id=board_id)

        return results


    def visual_search(
        self, pin_data, x=None, y=None, w=None, h=None, padding=10, reset_bookmark=False
    ):
        """
        访问 Pinterest 的视觉搜索 API。
        此方法为分批获取；若要获取全部搜索结果，
        你需要持续调用该方法，直到返回空列表为止。
        :param pin_data: Pin 数据
        :param x: 用于搜索的裁剪区域左上角 x 坐标
        :param y: 用于搜索的裁剪区域左上角 y 坐标
        :param w: 用于搜索的裁剪区域宽度
        :param h: 用于搜索的裁剪区域高度
        :param padding: 裁剪图片的默认边距（padding）

        :return: 描述 Pinterest 响应的 Python dict 对象
        """

        orig = pin_data["images"]["orig"]
        width = orig["width"]
        height = orig["height"]
        image_signature = pin_data["image_signature"]
        pin_id = pin_data["id"]

        x = padding if x is None else x
        y = padding if y is None else y
        w = width - padding * 2 if w is None else w
        h = height - padding * 2 if h is None else h

        source_url = "/pin/{}/visual-search/?x={}&y={}&w={}&h={}".format(
            pin_id, x, y, w, h
        )

        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="visual_search", secondary=source_url
        )
        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="visual_search", secondary=source_url
                )
            return []

        options = {
            "isPrefetch": False,
            "pin_id": pin_id,
            "image_signature": image_signature,
            "crop": {"x": x / width, "y": y / height, "w": w / width, "h": h / height},
            "bookmarks": [next_bookmark],
            "no_fetch_context_on_resource": False,
        }
        url = self.req_builder.buildGet(
            url=VISUAL_LIVE_SEARCH_RESOURCE, options=options, source_url=source_url
        )
        resp = self.get(url=url).json()

        bookmark = resp["resource"]["options"]["bookmarks"][0]

        self.bookmark_manager.add_bookmark(
            primary="visual_search", secondary=source_url, bookmark=bookmark
        )

        return resp["resource_response"]["data"]["results"]

    def native_visual_search(
        self, pin_data, x=None, y=None, w=None, h=None, padding=10, reset_bookmark=False
    ):
        """
        访问 Pinterest 的视觉搜索 API。
        此方法为分批获取；若要获取全部搜索结果，
        你需要持续调用该方法，直到返回空列表为止。
        :param pin_data: Pin 数据
        :param x: 用于搜索的裁剪区域左上角 x 坐标
        :param y: 用于搜索的裁剪区域左上角 y 坐标
        :param w: 用于搜索的裁剪区域宽度
        :param h: 用于搜索的裁剪区域高度
        :param padding: 裁剪图片的默认边距（padding）

        :return: 描述 Pinterest 响应的 Python dict 对象
        """

        orig = pin_data["images"]["orig"]
        width = orig["width"]
        height = orig["height"]
        image_signature = pin_data["image_signature"]
        pin_id = pin_data["id"]

        x = padding if x is None else x
        y = padding if y is None else y
        w = width - padding * 2 if w is None else w
        h = height - padding * 2 if h is None else h

        source_url = "/pin/{}/visual-search/?x={}&y={}&w={}&h={}".format(
            pin_id, x, y, w, h
        )

        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="visual_search", secondary=source_url
        )
        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="visual_search", secondary=source_url
                )
            return {}

        options = {
            "isPrefetch": False,
            "pin_id": pin_id,
            "image_signature": image_signature,
            "crop": {"x": x / width, "y": y / height, "w": w / width, "h": h / height},
            "bookmarks": [next_bookmark],
            "no_fetch_context_on_resource": False,
        }
        url = self.req_builder.buildGet(
            url=VISUAL_LIVE_SEARCH_RESOURCE, options=options, source_url=source_url
        )
        resp = self.get(url=url).json()

        bookmarks = resp.get("resource", {}).get("options", {}).get("bookmarks", [])
        if len(bookmarks) > 0:
            bookmark = bookmarks[0]
        else:
            bookmark = "-end-"

        self.bookmark_manager.add_bookmark(
            primary="visual_search", secondary=source_url, bookmark=bookmark
        )

        return resp

    def search(self, scope, query, page_size=250, reset_bookmark=False):
        """
        访问 Pinterest 的搜索 API。
        此方法为分批获取；若要获取全部搜索结果，
        你需要持续调用该方法，直到返回空列表为止。
        注意：Pinterest 对结果数量有上限（最多约 1000 条）。
        :param scope: 可选 pins、buyable_pins、my_pins、videos 或 boards
        :param query: 搜索关键词/短语
        :param page_size: 每次请求的批量大小
        :return: 搜索结果列表
        """

        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="search", secondary=query
        )

        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(primary="search", secondary=query)
            return []

        terms = query.split(" ")
        escaped_query = "%20".join(terms)
        term_meta_arr = []
        for t in terms:
            term_meta_arr.append("term_meta[]=" + t)
        term_arg = "%7Ctyped&".join(term_meta_arr)
        source_url = "/search/{}/?q={}&rs=typed&{}%7Ctyped".format(
            scope, escaped_query, term_arg
        )
        options = {
            "isPrefetch": False,
            "auto_correction_disabled": False,
            "query": query,
            "redux_normalize_feed": True,
            "rs": "typed",
            "scope": scope,
            "page_size": page_size,
            "bookmarks": [next_bookmark],
        }
        url = self.req_builder.buildGet(
            url=BASE_SEARCH_RESOURCE, options=options, source_url=source_url
        )
        resp = self.get(url=url).json()

        bookmark = resp["resource"]["options"]["bookmarks"][0]

        self.bookmark_manager.add_bookmark(
            primary="search", secondary=query, bookmark=bookmark
        )
        return resp["resource_response"]["data"]["results"]

    def board_recommendations(self, board_id="", page_size=50, reset_bookmark=False):
        """
        获取画板的推荐内容：打开某个画板并点击 “More Ideas” 时看到的 Pin 列表。
        此方法为分批获取；若要获取全部推荐内容，
        你需要持续调用该方法，直到返回空列表为止。
        :param board_id: 目标画板 ID
        :param page_size: 每次请求的批量大小
        :return: 画板推荐列表
        """
        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="boards", secondary=board_id
        )

        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="boards", secondary=board_id
                )
            return []

        options = {
            "isPrefetch": False,
            "type": "board",
            "id": board_id,
            "page_size": page_size,
            "bookmarks": [next_bookmark],
        }
        url = self.req_builder.buildGet(url=BOARD_RECOMMEND_RESOURCE, options=options)

        response = self.get(url=url).json()
        bookmark = response["resource"]["options"]["bookmarks"][0]
        self.bookmark_manager.add_bookmark(
            primary="boards", secondary=board_id, bookmark=bookmark
        )

        return response["resource_response"]["data"]

    def get_pinnable_images(self, url):
        """
        Pinterest 用于从网页中提取/推荐可 Pin 图片的简单接口。
        """
        options = {
            "isPrefetch": "false",
            "url": url,
            "source": "pin_create",
            "appendItems": "false",
            "followRedirects": "true",
        }
        url = self.req_builder.buildGet(
            url=PINNABLE_IMAGES_RESOURCE, source_url="/pin-builder/", options=options
        )

        res = self.get(url=url).json()
        res = res["resource_response"]["data"]["items"]
        urls = []
        for item in res:
            if "url" in item:
                urls.append(item["url"])
        return urls

    def home_feed(self, page_size=100, reset_bookmark=False):
        """
        获取 Pinterest 首页（home feed）展示的 Pin 列表。
        此方法为分批获取；若要获取全部首页内容，
        你需要持续调用该方法，直到返回空列表为止。
        :param page_size: 每次请求的批量大小
        :return: 描述首页 feed 响应的 Python dict 对象
        """
        next_bookmark = self.bookmark_manager.get_bookmark(primary="home_feed")
        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(primary="home_feed")
            return []

        options = {
            "bookmarks": [next_bookmark],
            "isPrefetch": False,
            "field_set_key": "hf_grid_partner",
            "in_nux": False,
            "prependPartner": True,
            "prependUserNews": False,
            "static_feed": False,
            "page_size": page_size,
        }
        url = self.req_builder.buildGet(url=USER_HOME_FEED_RESOURCE, options=options)

        response = self.get(url=url).json()

        bookmark = "-end-"

        if "bookmark" in response["resource_response"]:
            bookmark = response["resource_response"]["bookmark"]

        self.bookmark_manager.add_bookmark(primary="home_feed", bookmark=bookmark)

        return response["resource_response"]["data"]

    def board_feed(self, board_id="", page_size=250, reset_bookmark=False):
        """
        获取某个画板内的 Pin 列表。
        此方法为分批获取；若要获取画板内全部 Pin，
        你需要持续调用该方法，直到返回空列表为止。
        """
        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="board_feed", secondary=board_id
        )

        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="board_feed", secondary=board_id
                )
            return []

        options = {
            "isPrefetch": False,
            "board_id": board_id,
            "field_set_key": "partner_react_grid_pin",
            "filter_section_pins": True,
            "layout": "default",
            "page_size": page_size,
            "redux_normalize_feed": True,
            "bookmarks": [next_bookmark],
        }

        url = self.req_builder.buildGet(url=BOARD_FEED_RESOURCE, options=options)
        response = self.get(url=url, headers={'X-Pinterest-PWS-Handler':'www/[username].js'}).json()
        bookmark = response["resource"]["options"]["bookmarks"][0]
        self.bookmark_manager.add_bookmark(
            primary="board_feed", secondary=board_id, bookmark=bookmark
        )

        return response["resource_response"]["data"]

    def initiate_conversation(self, user_ids):
        """
        与一个或多个用户发起新的会话（conversation）。
        :return: 描述 Pinterest 响应的 Python dict 对象
        """
        options = {"user_ids": user_ids, "emails": []}
        data = self.req_builder.buildPost(options=options)
        return self.post(url=CONVERSATION_RESOURCE_CREATE, data=data)

    def send_message(self, message="", conversation_id="", pin_id=""):
        """
        向已发起的会话发送一条新消息。
        """
        options = {
            "conversation_id": conversation_id,
            "text": message,
            "field_set_key": ["default_with_reactions"],
        }
        if pin_id:
            options["pin"] = pin_id

        data = self.req_builder.buildPost(options=options)
        return self.post(url=SEND_MESSAGE, data=data)

    def load_conversation(self, conversation_id=""):
        """
        加载某个会话中的全部消息列表。
        """
        messages = []

        message_batch = self._load_conversation_batch(conversation_id=conversation_id)
        while len(message_batch) > 0:
            messages += message_batch
            message_batch = self._load_conversation_batch(
                conversation_id=conversation_id
            )

        return messages

    def _load_conversation_batch(self, conversation_id="", page_size=25):
        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="conversation_messages", secondary=conversation_id
        )

        if next_bookmark == "-end-":
            return []

        options = {
            "isPrefetch": False,
            "page_size": page_size,
            "conversation_id": conversation_id,
            "bookmarks": [next_bookmark],
        }

        url = self.req_builder.buildGet(url=LOAD_CONVERSATION, options=options)
        response = self.get(url=url).json()

        bookmark = response["resource"]["options"]["bookmarks"][0]
        self.bookmark_manager.add_bookmark(
            primary="conversation_messages", secondary=conversation_id, bookmark=bookmark
        )

        return response["resource_response"]["data"]

    def get_conversations(self):
        """
        加载当前用户的全部会话列表。
        """
        conversations = []
        conv_batch = self._get_conversation_batch()
        while len(conv_batch) > 0:
            conversations += conv_batch
            conv_batch = self._get_conversation_batch()

        return conversations

    def _get_conversation_batch(self):
        next_bookmark = self.bookmark_manager.get_bookmark(primary="conversations")

        if next_bookmark == "-end-":
            return []

        options = {
            "isPrefetch": False,
            "field_set_key": "default",
            "bookmarks": [next_bookmark],
        }

        url = self.req_builder.buildGet(url=CONVERSATION_RESOURCE, options=options)
        response = self.get(url=url).json()
        next_bookmark = response["resource"]["options"]["bookmarks"][0]
        self.bookmark_manager.add_bookmark(
            primary="conversations", bookmark=next_bookmark
        )

        return response["resource_response"]["data"]

    def create_board_section(self, board_id="", section_name=""):
        """
        在当前用户拥有的画板中创建一个新的分区（section）。
        """
        options = {
            "board_id": board_id,
            "initial_pins": [],
            "name": section_name,
            "name_source": 0,
        }

        data = self.req_builder.buildPost(options=options)
        return self.post(url=BOARD_SECTION_RESOURCE, data=data)

    def get_board_sections(self, board_id="", reset_bookmark=False):
        """
        获取某个画板下的全部分区（section）列表。
        """
        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="board_sections", secondary=board_id
        )
        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="board_sections", secondary=board_id
                )
            return []

        options = {
            "isPrefetch": False,
            "board_id": board_id,
            "redux_normalize_feed": True,
            "bookmarks": [next_bookmark],
        }

        url = self.req_builder.buildGet(url=GET_BOARD_SECTIONS, options=options)
        response = self.get(url=url).json()
        bookmark = response["resource"]["options"]["bookmarks"][0]
        self.bookmark_manager.add_bookmark(
            primary="board_sections", secondary=board_id, bookmark=bookmark
        )

        return response["resource_response"]["data"]

    def get_section_pins(self, section_id="", page_size=25, reset_bookmark=False):
        """
        获取某个画板分区（section）内的 Pin 列表。
        此方法为分批获取；若要获取分区内全部 Pin，
        你需要持续调用该方法，直到返回空列表为止。
        """
        next_bookmark = self.bookmark_manager.get_bookmark(
            primary="section_pins", secondary=section_id
        )
        if next_bookmark == "-end-":
            if reset_bookmark:
                self.bookmark_manager.reset_bookmark(
                    primary="section_pins", secondary=section_id
                )
            return []

        options = {
            "currentFilter": -1,
            "field_set_key": "react_grid_pin",
            "is_own_profile_pins": True,
            "page_size": page_size,
            "redux_normalize_feed": True,
            "section_id": section_id,
            "orbac_subject_id": "",
            "bookmarks": [next_bookmark],
        }

        url = self.req_builder.buildGet(url=GET_BOARD_SECTION_PINS, options=options)
        response = self.get(url=url).json()
        bookmark = response["resource"]["options"]["bookmarks"][0]
        self.bookmark_manager.add_bookmark(
            primary="section_pins", secondary=section_id, bookmark=bookmark
        )

        pins = [d for d in response["resource_response"]["data"] if "pinner" in d]
        return pins

    def delete_board_section(self, section_id=""):
        """
        根据分区 ID 删除一个画板分区（section）。
        """
        options = {"section_id": section_id}
        data = self.req_builder.buildPost(options=options)
        return self.post(url=BOARD_SECTION_EDIT_RESOURCE, data=data)

    def type_ahead(self, scope="pins", count=5, term=""):
        """
        返回 Pinterest 针对输入词的联想/预测结果（type-ahead）。
        响应中可能包含用户资料。
        例如 term 为 "dada" 时，可能返回 ["dadaism", "dada art"] 等。
        :param scope: 固定为 "pins"
        :param count: 最大联想数量
        :param term: 需要进行联想的输入词
        :return: 响应条目列表
        """

        source_url = "/"
        options = {
            "pin_scope": scope,
            "count": count,
            "term": term,
            "no_fetch_context_on_resource": False,
        }
        url = self.req_builder.buildGet(TYPE_AHEAD_RESOURCE, options, source_url)

        resp = self.get(url=url).json()
        return resp["resource_response"]["data"]["items"]

