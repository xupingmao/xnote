# -*- coding: utf-8 -*-
"""MetricCard 指标卡组件的渲染逻辑测试"""
from . import test_base
from xnote.webui import MetricCard

app = test_base.init()
BaseTestCase = test_base.BaseTestCase


def _to_str(html):
    if isinstance(html, bytes):
        return html.decode("utf-8")
    return html


class TestMetricCard(BaseTestCase):

    def test_basic_content(self):
        """标题、数值、单位、说明都渲染，未传趋势时不带 trend 标记"""
        html = _to_str(MetricCard(
            title="今日订单", value=1280, unit="单",
            description="统计口径：已支付订单").render())
        assert "今日订单" in html
        assert ">1280<" in html
        assert ">单<" in html
        assert "统计口径：已支付订单" in html
        assert "data-trend" not in html

    def test_trend_direction(self):
        """trend 的正负零对应 up/down/flat，并生成默认百分比文案"""
        html = _to_str(MetricCard(title="收入", value=100, trend=12.5).render())
        assert 'data-trend="up"' in html
        assert "+12.5%" in html

        html = _to_str(MetricCard(title="退款", value=1, trend=-0.6).render())
        assert 'data-trend="down"' in html
        assert "-0.6%" in html

        html = _to_str(MetricCard(title="持平", value=1, trend=0).render())
        assert 'data-trend="flat"' in html

    def test_custom_trend_text(self):
        """显式传入的 trend_text 覆盖默认文案，方向仍由 trend 决定"""
        html = _to_str(MetricCard(
            title="收入", value=100, trend=3, trend_text="较昨日上升").render())
        assert 'data-trend="up"' in html
        assert "较昨日上升" in html
        assert "+3.0%" not in html

    def test_link(self):
        """传 href 才渲染链接，未传 link_text 时用默认文案"""
        html = _to_str(MetricCard(
            title="预警", value=12, href="/note/list", link_text="去看").render())
        assert 'href="/note/list"' in html
        assert "去看" in html

        html = _to_str(MetricCard(title="预警", value=12, href="/note/list").render())
        assert "查看详情" in html

        html = _to_str(MetricCard(title="预警", value=12).render())
        assert "查看详情" not in html

    def test_tone_validation(self):
        """非法 tone 回退到 primary，空串表示不强调"""
        assert MetricCard(title="x", value=1, tone="unknown").tone == "primary"
        assert MetricCard(title="x", value=1, tone="").tone == ""

    def test_text_escaped(self):
        """标题、数值、说明需要转义，避免 XSS"""
        html = _to_str(MetricCard(
            title="<script>", value="<b>", description="a&b").render())
        assert "<script>" not in html
        assert "&lt;script&gt;" in html
        assert "&lt;b&gt;" in html
        assert "a&amp;b" in html
