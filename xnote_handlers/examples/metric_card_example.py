# encoding=utf-8
# 指标卡组件(MetricCard)示例，对应 /examples/metric_card
from xutils import Storage
from xnote.core import xauth
from xnote.core import xmanager
from xnote.core import xtemplate
from xnote.webui import MetricCard
from xnote_handlers.config import LinkConfig
from .example_nav import get_example_tab


CODE_BASIC = """from xnote.webui import MetricCard

card = MetricCard(title="今日订单", value=1280, unit="单",
                  description="统计口径：已支付订单")
# 页面模板里用: {% render card %}
"""

CODE_TREND = """# trend 传百分比数值，正负自动决定 up/down；trend_text 可覆盖文案
MetricCard(title="本月收入", value="¥ 86,420", trend=12.5,
           icon="fa fa-line-chart", tone="success")
MetricCard(title="退款率", value=1.8, unit="%", trend=-0.6,
           icon="fa fa-arrow-down", tone="danger")
MetricCard(title="在售商品", value=356, unit="件", trend=0,
           icon="fa fa-cube", tone="purple")
"""

CODE_LINK = """MetricCard(title="库存预警", value=12, unit="个 SKU", trend=8,
           tone="warn", icon="fa fa-exclamation-triangle",
           href="/examples/metric_card", link_text="查看明细")
"""


class MetricCardExampleHandler:
    """指标卡组件示例页：展示基础用法、趋势颜色、链接与自定义样式"""

    def GET(self):
        user_name = xauth.current_name_str()
        xmanager.add_visit_log(user_name, "/examples/metric_card")

        kw = Storage()
        kw.title = "指标卡组件"
        kw.parent_link = LinkConfig.develop_index
        kw.example_tab = get_example_tab(tab_default="metric_card")

        kw.card_basic = MetricCard(
            title="今日订单", value=1280, unit="单",
            description="统计口径：已支付订单")

        kw.card_income = MetricCard(
            title="本月收入", value="¥ 86,420", trend=12.5,
            trend_text="较上月 +12.5%", icon="fa fa-line-chart", tone="success")

        kw.card_refund = MetricCard(
            title="退款率", value=1.8, unit="%", trend=-0.6,
            trend_text="较上月 -0.6%", icon="fa fa-arrow-down", tone="danger")

        kw.card_product = MetricCard(
            title="在售商品", value=356, unit="件", trend=0,
            icon="fa fa-cube", tone="purple")

        kw.card_warn = MetricCard(
            title="库存预警", value=12, unit="个 SKU", trend=8,
            tone="warn", icon="fa fa-exclamation-triangle",
            href="/examples/metric_card", link_text="查看明细")

        kw.card_plain = MetricCard(
            title="服务可用率", value=99.9, unit="%", tone="",
            icon="fa fa-heartbeat", description="最近 30 天")

        kw.code_basic = CODE_BASIC
        kw.code_trend = CODE_TREND
        kw.code_link = CODE_LINK
        return xtemplate.render("examples/page/example_metric_card.html", **kw)


xurls = (
    r"/examples/metric_card", MetricCardExampleHandler,
)
