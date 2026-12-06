# encoding=utf-8
"""指标卡栅格容器测试"""
from . import test_base
from xnote.webui import MetricCard, MetricCardLite, MetricGrid

app = test_base.init()
BaseTestCase = test_base.BaseTestCase


def _to_str(html):
    if isinstance(html, bytes):
        return html.decode("utf-8")
    return html


class TestMetricGrid(BaseTestCase):

    def test_basic_grid(self):
        """普通栅格：根节点 metric-grid，每张卡包一层 metric-grid-col"""
        grid = MetricGrid()
        grid.add_card(MetricCard(title="A", value=1))
        grid.add_card(MetricCard(title="B", value=2))
        html = _to_str(grid.render())
        assert html.startswith('<div class="metric-grid"')
        assert html.count('class="metric-grid-col"') == 2
        assert ">A<" in html and ">B<" in html
        assert "metric-lite" not in html

    def test_add_cards_chain(self):
        """add_cards 返回 self，可链式调用"""
        grid = MetricGrid().add_cards([
            MetricCard(title="A", value=1),
            MetricCard(title="B", value=2),
        ])
        assert isinstance(grid, MetricGrid)
        html = _to_str(grid.render())
        assert html.count('class="metric-grid-col"') == 2

    def test_lite_grid(self):
        """简洁版栅格：metric-lite-grid / metric-lite-col"""
        grid = MetricGrid(lite=True).add_card(MetricCardLite(title="C", value=3))
        html = _to_str(grid.render())
        assert html.startswith('<div class="metric-lite-grid"')
        assert 'class="metric-lite-col"' in html
        assert "x-metric-lite" in html
        assert "metric-grid-col" not in html

    def test_id_and_custom_class(self):
        """id 与自定义 class 渲染到根节点"""
        grid = MetricGrid(css_class="my-grid", id="g1")
        html = _to_str(grid.render())
        assert 'class="metric-grid my-grid"' in html
        assert 'id="g1"' in html

    def test_empty_grid(self):
        """空栅格只渲染根节点，无列元素"""
        html = _to_str(MetricGrid().render())
        assert html.startswith('<div class="metric-grid"')
        assert "metric-grid-col" not in html
