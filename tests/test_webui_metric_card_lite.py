# encoding=utf-8
"""简洁版指标卡组件测试"""
from . import test_base
from xnote.webui import MetricCardLite

app = test_base.init()
BaseTestCase = test_base.BaseTestCase


def _to_str(html):
    if isinstance(html, bytes):
        return html.decode("utf-8")
    return html


class TestMetricCardLite(BaseTestCase):

    def test_basic_render(self):
        """标题与数值渲染，未传点击参数时不可点击"""
        html = _to_str(MetricCardLite(title="今日订单", value=1280).render())
        assert "<div" in html and "x-metric-lite" in html
        assert "metric-lite-title" in html and "今日订单" in html
        assert "metric-lite-value" in html and ">1280<" in html
        assert "metric-lite-clickable" not in html

    def test_render_with_href(self):
        """传 href 时整卡渲染为 <a>，可带 id"""
        card = MetricCardLite(title="今日订单", value=1280, href="/note/create", id="order-card")
        html = _to_str(card.render())
        assert html.startswith("<a ")
        assert 'href="/note/create"' in html
        assert 'id="order-card"' in html
        assert "metric-lite-clickable" in html
        assert "</a>" in html

    def test_render_with_onclick(self):
        """传 onclick 时整卡渲染为带 onclick 的 div"""
        card = MetricCardLite(title="点击", value=42, onclick="xnote.alert(42)")
        html = _to_str(card.render())
        assert html.startswith("<div ")
        assert "onclick=\"xnote.alert(42)\"" in html
        assert "metric-lite-clickable" in html
        assert card.is_clickable is True

    def test_href_takes_priority_over_onclick(self):
        """href 与 onclick 同时传时以 href 为准，不渲染 onclick"""
        card = MetricCardLite(title="跳转", value=1, href="/foo", onclick="xnote.alert(1)")
        html = _to_str(card.render())
        assert html.startswith("<a ")
        assert 'href="/foo"' in html
        assert "onclick" not in html

    def test_tone_and_custom_class(self):
        """强调色与自定义 class 生效"""
        card = MetricCardLite(title="警告", value=9, tone="warn", css_class="my-card")
        html = _to_str(card.render())
        assert "metric-tone-warn" in html
        assert "my-card" in html

    def test_text_escaped(self):
        """标题与数值都经过 HTML 转义"""
        html = _to_str(MetricCardLite(title="<script>x</script>", value="<b>1</b>").render())
        assert "&lt;script&gt;" in html
        assert "&lt;b&gt;" in html
        assert "<script>" not in html
