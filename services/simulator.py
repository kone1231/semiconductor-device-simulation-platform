# services/simulator.py
# 仿真服务：生成曲线数据，并使用 Plotly 绘制交互式图表
# 这里不使用 numpy，避免环境安装问题，使用 Python 原生列表生成数据

import plotly.graph_objects as go
from plotly.io import to_html
from models.mosfet_model import DeviceParameter, MOSFETModel


def linspace(start, stop, num):
    """用 Python 原生代码生成等间隔数据，作用类似 numpy.linspace。"""
    if num <= 1:
        return [start]
    step = (stop - start) / (num - 1)
    return [start + i * step for i in range(num)]


class SimulationEngine:
    """根据模型生成 Id-Vds、Id-Vgs 以及对比曲线。"""

    def __init__(self, model: MOSFETModel):
        self.model = model

    def generate_id_vds_data(self):
        """生成 Id-Vds 输出特性数据。"""
        vds_values = linspace(0, 3.3, 80)
        ids_values = [
            self.model.drain_current(vgs=self.model.param.vgs, vds=vds) * 1000
            for vds in vds_values
        ]

        return {
            "vds": [round(float(x), 4) for x in vds_values],
            "ids_ma": [round(float(y), 6) for y in ids_values]
        }

    def generate_id_vgs_data(self):
        """生成 Id-Vgs 转移特性数据。"""
        vgs_values = linspace(0, 3.3, 80)
        ids_values = [
            self.model.drain_current(vgs=vgs, vds=self.model.param.vds) * 1000
            for vgs in vgs_values
        ]

        return {
            "vgs": [round(float(x), 4) for x in vgs_values],
            "ids_ma": [round(float(y), 6) for y in ids_values]
        }

    def make_id_vds_chart(self):
        data = self.generate_id_vds_data()
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=data["vds"],
            y=data["ids_ma"],
            mode="lines",
            name="Id-Vds"
        ))
        fig.update_layout(
            title="Id-Vds 输出特性曲线",
            xaxis_title="Vds / V",
            yaxis_title="Id / mA",
            template="plotly_white",
            height=360
        )
        return to_html(fig, full_html=False)

    def make_id_vgs_chart(self):
        data = self.generate_id_vgs_data()
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=data["vgs"],
            y=data["ids_ma"],
            mode="lines",
            name="Id-Vgs"
        ))
        fig.update_layout(
            title="Id-Vgs 转移特性曲线",
            xaxis_title="Vgs / V",
            yaxis_title="Id / mA",
            template="plotly_white",
            height=360
        )
        return to_html(fig, full_html=False)

    def make_corner_compare_chart(self, base_param: DeviceParameter):
        """生成 TT、FF、SS 工艺角对比曲线。"""
        fig = go.Figure()

        for corner in ["TT", "FF", "SS"]:
            p = DeviceParameter(**base_param.to_dict())
            p.corner = corner
            model = MOSFETModel(p)

            vds_values = linspace(0, 3.3, 80)
            ids_values = [
                model.drain_current(vgs=p.vgs, vds=vds) * 1000
                for vds in vds_values
            ]

            fig.add_trace(go.Scatter(
                x=vds_values,
                y=ids_values,
                mode="lines",
                name=corner
            ))

        fig.update_layout(
            title="不同工艺角下的 Id-Vds 曲线对比",
            xaxis_title="Vds / V",
            yaxis_title="Id / mA",
            template="plotly_white",
            height=380
        )
        return to_html(fig, full_html=False)

    def make_temperature_compare_chart(self, base_param: DeviceParameter):
        """生成不同温度下的 Id-Vds 曲线。"""
        fig = go.Figure()

        for temp in [-40, 25, 85, 125]:
            p = DeviceParameter(**base_param.to_dict())
            p.temperature = temp
            model = MOSFETModel(p)

            vds_values = linspace(0, 3.3, 80)
            ids_values = [
                model.drain_current(vgs=p.vgs, vds=vds) * 1000
                for vds in vds_values
            ]

            fig.add_trace(go.Scatter(
                x=vds_values,
                y=ids_values,
                mode="lines",
                name=f"{temp}℃"
            ))

        fig.update_layout(
            title="不同温度下的 Id-Vds 曲线对比",
            xaxis_title="Vds / V",
            yaxis_title="Id / mA",
            template="plotly_white",
            height=380
        )
        return to_html(fig, full_html=False)
