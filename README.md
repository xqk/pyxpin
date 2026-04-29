# pyxpin

`pyxpin` 是一个非官方的 Pinterest REST API Python 客户端。  
它通过模拟浏览器请求与 Pinterest 内部接口交互，不依赖官方开放 API Key。

> 说明：本项目基于 Pinterest 的内部接口实现，接口行为可能随 Pinterest 变更而失效，请谨慎用于生产环境。

## 项目特点

- 基于 `requests.Session`，模拟浏览器请求头访问 Pinterest 资源接口
- 使用 Selenium + ChromeDriver 完成登录流程，并提取登录后的 cookies
- 通过 `Registry` 将 cookies 持久化到本地，减少重复登录
- 内置分页游标（bookmark）管理，支持持续拉取下一页数据
- 提供常见能力：用户信息、画板、Pin、评论、关注关系、搜索、视觉搜索、消息会话等

## 目录结构

```text
pyxpin/
  Pinterest.py        # 核心客户端，主要 API 方法都在这里
  RequestBuilder.py   # 构建 Pinterest 接口需要的 GET/POST 参数结构
  BookmarkManager.py  # 管理分页 bookmark（游标）
  Registry.py         # 将会话 cookies 持久化到本地 JSON 文件
  __version__.py      # 版本号
tests/                # 测试用例
main.py               # FastAPI 示例入口
requirements.txt      # 依赖列表
```

## 环境要求

- Python 3.8+（项目依赖可在更高版本 Python 运行）
- 可用的 Chrome 或 Chromium 浏览器
- 对应版本的 ChromeDriver（由 `webdriver-manager` 自动处理）

## 安装

```bash
pip install -r requirements.txt
```

`requirements.txt` 中的核心依赖：

- `beautifulsoup4`
- `requests-toolbelt`
- `selenium>=4.6.0`
- `webdriver-manager`

## 配置

推荐使用 `.env` 文件管理账号信息：

```env
PINTEREST_EMAIL=your_email@example.com
PINTEREST_PASSWORD=your_password
PINTEREST_USERNAME=your_username
```

如在 Linux/服务器环境运行 Selenium，可按需设置：

```bash
export CHROME_BINARY=/usr/bin/google-chrome
```

## 快速开始

```python
import os
from dotenv import load_dotenv
from pyxpin.Pinterest import Pinterest

load_dotenv()

client = Pinterest(
    email=os.getenv("PINTEREST_EMAIL"),
    password=os.getenv("PINTEREST_PASSWORD"),
    username=os.getenv("PINTEREST_USERNAME"),
    cred_root="data",
    remove_cred_file=False,
)

# 首次或会话失效时登录（会写入本地 cookies）
client.login()

# 获取用户信息
profile = client.get_user_overview()
print(profile.get("username"))

# 搜索 pins
pins = client.search(scope="pins", query="python", reset_bookmark=True)
print(len(pins))
```

## 登录与会话机制

- `login()` 会通过 Selenium 打开 Pinterest 登录页并提交账号密码
- 登录成功后会提取 cookies，写入 `Registry` 管理的凭据文件（默认在 `cred_root/<username>`）
- 后续实例化客户端时会尝试读取本地 cookies，减少重复登录

## 分页机制（Bookmark）

Pinterest 多数列表接口是分页返回的。  
项目通过 `BookmarkManager` 按资源维度维护游标：

- 首次调用可设置 `reset_bookmark=True` 重置游标
- 连续调用同一方法会自动读取并推进 bookmark，拿到下一页数据
- 当返回空列表时，通常表示分页已结束

## 运行测试

```bash
pytest -v
```

仅运行某个测试：

```bash
pytest tests/test_login.py::test_login -v
```

## FastAPI 示例

项目根目录的 `main.py` 提供了一个简单示例接口：

- `GET /login`：触发登录
- `GET /pin/{pin_id}/visual-search`：对指定 pin 做视觉搜索

可本地启动后调试使用。

## 注意事项

- 本项目调用 Pinterest 内部接口，可能存在不稳定性与兼容性变化
- 高频调用可能触发风控或限流，请控制请求频率
- 请妥善保护账号凭据与本地 cookies 文件，避免泄露

## 发布说明

如果你维护自己的发布流程，可参考：

```bash
pip install twine
python setup.py upload
```

---

如果你需要，我可以继续帮你补一版「面向 PyPI 的 README」（包含徽章、API 列表表格、FAQ、以及最小可运行示例）。  
