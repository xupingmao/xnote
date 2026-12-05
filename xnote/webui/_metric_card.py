# -*- coding:utf-8 -*-
"""指标卡组件（MetricCard）。

用于展示单个核心指标：标题 + 数值 + 单位，可选图标、趋势、说明文字和跳转链接。
趋势方向由数值符号自动推导，渲染结果带 data-trend 属性（up/down/flat），
便于调用方做断言或后续接入前端交互。

用法:
    card = MetricCard(title="今日订单", value=1280, unit="单",
                      trend=12.5, icon="fa fa-shopping-cart")
"""
from typing import Optional, Union

from xnote.core import xtemplate
from .base import BaseComponent


class MetricCard(BaseComponent):
    """单个指标的展示卡片。

    参数:
        title:       指标名称
        value:       指标数值，允许传数字或已格式化的字符串（如 "1,280"）
        unit:        数值后面的单位
        trend:       变化值（百分比数值），正数=up，负数=down，0=flat
        trend_text:  自定义趋势文案，覆盖由 trend 生成的默认文案
        description: 补充说明
        icon:        font-awesome 图标 class，如 "fa fa-line-chart"
        tone:        强调色，可选 primary/success/warn/danger/purple，传空串则不强调
        href:        详情链接，传了才渲染底部的链接
        link_text:   详情链接文案，默认 "查看详情"
        css_class:   追加到根节点的 class
        id:          根节点 id
    """

    VALID_TONES = ("primary", "success", "warn", "danger", "purple")

    _template = xtemplate.compile_template("""<div class="{{item.full_css_class}}"{% if item.id %} id="{{item.id}}"{% end %}{% if item.trend_direction %} data-trend="{{item.trend_direction}}"{% end %}>
    {% if item.icon %}<span class="metric-icon"><i class="{{item.icon}}"></i></span>{% end %}
    <div class="metric-body">
        <div class="metric-title">{{item.title}}</div>
        <div class="metric-value-row">
            <span class="metric-value">{{item.value}}</span>
            {% if item.unit %}<span class="metric-unit">{{item.unit}}</span>{% end %}
        </div>
        {% if item.trend_label or item.description or item.href %}
        <div class="metric-footer">
            {% if item.trend_label %}
            <span class="metric-trend metric-trend-{{item.trend_direction}}">
                {% if item.trend_arrow %}<span class="metric-trend-arrow">{{item.trend_arrow}}</span>{% end %}
                <span>{{item.trend_label}}</span>
            </span>
            {% end %}
            {% if item.description %}<span class="metric-description">{{item.description}}</span>{% end %}
            {% if item.href %}<a class="metric-link" href="{{item.href}}">{{item.link_label}}</a>{% end %}
        </div>
        {% end %}
    </div>
</div>""", name="xnote.webui.metric_card")

    def __init__(self, title="", value: Union[str, int, float] = "", unit="",
                 trend: Optional[float] = None, trend_text="", description="",
                 icon="", tone="primary", href="", link_text="",
                 css_class="", id=""):
        self.title = str(title)
        self.value = "" if value is None else str(value)
        self.unit = unit
        self.trend = trend
        self._trend_text = trend_text
        self.description = description
        self.icon = icon
        self.tone = tone if (not tone or tone in self.VALID_TONES) else "primary"
        self.href = href
        self.link_text = link_text
        self.css_class = css_class
        self.id = id

    @property
    def trend_direction(self) -> str:
        """趋势方向：up / down / flat，未传 trend 时为空串"""
        if self.trend is None:
            return ""
        if self.trend > 0:
            return "up"
        if self.trend < 0:
            return "down"
        return "flat"

    @property
    def trend_label(self) -> str:
        """趋势文案：显式传入优先，否则按 trend 生成，如 +12.5%"""
        if self._trend_text:
            return self._trend_text
        if self.trend is None:
            return ""
        value = float(self.trend)
        if value > 0:
            return f"+{value:.1f}%"
        return f"{value:.1f}%"

    @property
    def trend_arrow(self) -> str:
        arrows = {"up": "↑", "down": "↓", "flat": "→"}
        return arrows.get(self.trend_direction, "")

    @property
    def link_label(self) -> str:
        return self.link_text or "查看详情"

    @property
    def full_css_class(self) -> str:
        parts = ["x-metric-card", "p-4"]
        if self.tone:
            parts.append(f"metric-tone-{self.tone}")
        if self.css_class:
            parts.append(self.css_class)
        return " ".join(parts)

    def render(self) -> bytes:
        return self._template.generate(item=self)
