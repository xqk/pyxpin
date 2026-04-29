"""认证 / 会话管理相关测试。"""
import os


def test_login(pinterest):
    """登录测试。"""
    pinterest.login()
    # assert os.path.exists(pinterest.registry._get_cred_file_path()), "Cookie 文件未找到 at " + pinterest.registry._get_cred_file_path()


def test_session_has_cookies(pinterest):
    """登录后，会话中应至少包含 csrftoken 等 cookie。"""
    cookies = pinterest.http.cookies.get_dict()
    print(cookies)
    assert len(cookies) > 0, "登录后预期的Cookie"


def test_cookies_persisted_to_disk(pinterest):
    """Registry 应将 cookie 会话写入磁盘。"""
    cred_path = os.path.join("data", os.environ["PINTEREST_EMAIL"])
    assert os.path.exists(cred_path), f"Cookie 文件未找到 at {cred_path}"