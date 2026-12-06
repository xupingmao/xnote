# -*- coding:utf-8 -*-
"""指标卡栅格容器（MetricGrid）。

把 MetricCard / MetricCardLite 列表渲染成栅格，省去调用方手写包裹 div。
组件自身不设置外边距，布局与间距由调用方决定。

用法:
    grid = MetricGrid()
    grid.add_card(MetricCard(title="今日订单", value=1280))
    grid.add_cards([MetricCard(title="本月收入", value=86420)])

    # 简洁版栅格（移动端一行 4 张）
    lite_grid = MetricGrid(lite=True)
"""
from typing import Sequence, Union

from xnote.core import xtemplate
from ._metric_card import MetricCard
from ._metric_card_lite import MetricCardLite
from .base import BaseContainer


class MetricGrid(BaseContainer):
    """指标卡栅格容器。

    参数:
        lite:      True 时使用简洁版栅格（.metric-lite-grid / .metric-lite-col），
                   False 时使用普通栅格（.metric-grid / .metric-grid-col）
        css_class: 追加到根节点的 class
        id:        根节点 id
    """

    _template = xtemplate.compile_template("""<div class="{{item.css_class}}"{% if item.id %} id="{{item.id}}"{% end %}>
{% for card in item.children %}
    <div class="{{item.col_class}}">{% render card %}</div>
{% end %}
</div>""", name="xnote.webui.metric_grid")

    def __init__(self, lite: bool = False, css_class: str = "", id: str = "") -> None:
        root_class = "metric-lite-grid" if lite else "metric-grid"
        self.col_class = "metric-lite-col" if lite else "metric-grid-col"
        full_class = f"{root_class} {css_class}".strip()
        super().__init__(css_class=full_class, id=id)

    def add_card(self, card: Union[MetricCard, MetricCardLite]) -> "MetricGrid":
        self.add(card)
        return self

    def add_cards(self, cards: Sequence[Union[MetricCard, MetricCardLite]]) -> "MetricGrid":
        for card in cards:
            self.add(card)
        return self

    def render(self) -> str:
        return self._template.generate(item=self).decode("utf-8")
