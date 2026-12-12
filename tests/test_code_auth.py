# encoding=utf-8
"""代码浏览区权限回归测试。

回归背景：曾存在未授权任意文件读漏洞，游客可通过 /code/preview 与 /code/search
读取服务端进程可读的任意文件（含应用数据库）。

权限约定：
- /code/search、/code/analyze：整站分析能力，需 admin 登录。
- /code/preview、/code/wiki：公开文档（README.md、docs/ 目录）游客可读，
  其余任意路径需 admin 登录，防止读数据库等敏感文件。
"""
import os

import xutils

from xnote.core import xauth
from xnote.core import xconfig

try:
    from tests import test_base
except ImportError:
    import test_base  # type: ignore

BaseTestCase = test_base.BaseTestCase
login_test_user = test_base.login_test_user
logout_test_user = test_base.logout_test_user

app = test_base.init()

MARKER = "CODE_AUTH_TEST_MARKER_9F3A"
PROBE_FILENAME = "code_auth_probe.txt"


class TestCodeAuth(BaseTestCase):

    def setUp(self):
        self.probe_path = os.path.join("./testdata", PROBE_FILENAME)
        xutils.savetofile(self.probe_path, MARKER)

    def tearDown(self):
        if os.path.exists(self.probe_path):
            xutils.remove(self.probe_path)
        # 确保登录态还原为 admin，避免影响其它测试
        login_test_user("admin")

    def get_preview_url(self):
        return "/code/preview?path=" + xutils.quote(self.probe_path)

    def get_search_url(self):
        return "/code/search?path=./testdata&key=" + xutils.quote(MARKER) + "&recursive=off"

    def assert_no_leak(self, url):
        """响应不能是 200，且正文不能泄露探针内容"""
        response = self.request_app(url)
        self.assertNotEqual("200 OK", response.status)
        body = response.data.decode("utf-8", errors="replace") if response.data else ""
        self.assertNotIn(MARKER, body)

    def test_preview_public_doc_is_readable_by_guest(self):
        """公开文档（README.md、docs/）游客可读"""
        try:
            logout_test_user()
            self.check_200("/code/preview?path=./README.md")
            self.check_200("/code/wiki/README.md")
            self.check_200("/code/preview?path=./docs/architecture.md")
        finally:
            login_test_user("admin")

    def test_preview_arbitrary_path_requires_admin(self):
        """非公开路径：游客/普通用户被拒，admin 可读"""
        url = self.get_preview_url()
        try:
            logout_test_user()
            self.assert_no_leak(url)
            # 普通登录用户同样被拒（防止读数据库里的 session 提权）
            login_test_user("test")
            self.assert_no_leak(url)
            # admin 可正常访问自己的文件
            login_test_user("admin")
            self.check_200(url)
        finally:
            login_test_user("admin")

    def test_wiki_arbitrary_path_requires_admin(self):
        """wiki 路由与 preview 走同一 handler，同样限制任意路径"""
        url = "/code/wiki/" + xutils.quote(PROBE_FILENAME)
        try:
            logout_test_user()
            self.assert_no_leak(url)
        finally:
            login_test_user("admin")

    def test_search_requires_admin(self):
        url = self.get_search_url()
        try:
            logout_test_user()
            self.assert_no_leak(url)
            login_test_user("test")
            self.assert_no_leak(url)
            login_test_user("admin")
            self.check_200(url)
        finally:
            login_test_user("admin")
