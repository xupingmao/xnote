# -*- coding:utf-8 -*-
"""简洁版指标卡（MetricCardLite）。

只展示标题 + 指标值，用于移动端一行展示 4 个的场景。
整卡可点击：传 href 时渲染为 <a> 跳转，传 onclick 时渲染为带 onclick 的 <div>。
组件自身不设置外边距，布局与间距由调用方决定。

用法:
    card = MetricCardLite(title="今日订单", value=1280, href="/note/create")
    card = MetricCardLite(title="刷新", value=42, onclick="xnote.alert('hi')")
"""
from typing import Optional, Union

from xnote.core import xtemplate
from .base import BaseComponent


class MetricCardLite(BaseComponent):
    """简洁指标卡：标题 + 数值，整卡可点击。

    参数:
        title:     指标名称
        value:     指标数值，允许传数字或已格式化的字符串（如 "1,280"）
        href:      跳转地址，传了则整卡渲染为 <a>
        onclick:   点击回调（JS 代码字符串），传了则整卡渲染为带 onclick 的 <div>
                   href 与 onclick 同时传时以 href 优先
        tone:      强调色，可选 primary/success/warn/danger/purple，传空串则不强调
        css_class: 追加到根节点的 class
        id:        根节点 id
    """

    VALID_TONES = ("primary", "success", "warn", "danger", "purple")

    _template = xtemplate.compile_template("""{% if item.href %}<a class="{{item.full_css_class}}" href="{{item.href}}"{% if item.id %} id="{{item.id}}"{% end %}>{% else %}<div class="{{item.full_css_class}}"{% if item.id %} id="{{item.id}}"{% end %}{% if item.onclick %} onclick="{{item.onclick}}"{% end %}>{% end %}
    <span class="metric-lite-title">{{item.title}}</span>
    <span class="metric-lite-value">{{item.value}}</span>
{% if item.href %}</a>{% else %}</div>{% end %}""", name="xnote.webui.metric_card_lite")

    def __init__(self, title="", value: Union[str, int, float] = "",
                 href: Optional[str] = None, onclick: Optional[str] = None,
                 tone="primary", css_class="", id=""):
        self.title = str(title)
        self.value = "" if value is None else str(value)
        self.href = href or ""
        self.onclick = onclick or ""
        self.tone = tone if (not tone or tone in self.VALID_TONES) else "primary"
        self.css_class = css_class
        self.id = id

    @property
    def is_clickable(self) -> bool:
        return bool(self.href or self.onclick)

    @property
    def full_css_class(self) -> str:
        parts = ["x-metric-lite"]
        if self.tone:
            parts.append(f"metric-tone-{self.tone}")
        if self.is_clickable:
            parts.append("metric-lite-clickable")
        if self.css_class:
            parts.append(self.css_class)
        return " ".join(parts)

    def render(self) -> bytes:
        return self._template.generate(item=self)
