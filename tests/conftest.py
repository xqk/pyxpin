import os
import pytest
from dotenv import load_dotenv
from pyxpin.Pinterest import Pinterest

load_dotenv()

PINTEREST_EMAIL = os.environ["PINTEREST_EMAIL"]
PINTEREST_PASSWORD = os.environ["PINTEREST_PASSWORD"]
PINTEREST_USERNAME = os.environ["PINTEREST_USERNAME"]


@pytest.fixture(scope="session")
def pinterest():
    """
    会话级（session scope）的 Pinterest 客户端。
    仅在没有缓存的 cookies 时才会触发登录（例如首次运行或 cookies 过期）。
    登录后，cookies 会由 Registry 持久化写入磁盘，因此后续测试运行可复用，
    避免每次都重新走登录流程。
    """
    client = Pinterest(
        email=PINTEREST_EMAIL,
        password=PINTEREST_PASSWORD,
        username=PINTEREST_USERNAME,
        cred_root="data",
        remove_cred_file=False
    )

    # 仅当当前没有有效会话时才登录。
    # 通过一次轻量级接口调用判断；若失败则执行一次登录。
    if not _has_valid_session(client):
        print("\n[conftest] 未发现有效会话，正在通过 Selenium 登录...")
        client.login()
    else:
        print("\n[conftest] 复用已有会话 cookies。")

    return client


def _has_valid_session(client):
    """检查当前 cookies 是否对应一个有效会话。"""
    try:
        result = client.get_user_overview(username=PINTEREST_USERNAME)
        return result is not None and "username" in result
    except Exception:
        return False
