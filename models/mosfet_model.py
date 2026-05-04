# models/mosfet_model.py
# MOSFET 简化 Level-1 模型
# 该模型用于课程项目展示，重点是理解器件工作区和参数变化趋势

from dataclasses import dataclass


@dataclass
class DeviceParameter:
    """保存 MOSFET 器件参数。"""
    vgs: float = 1.8
    vds: float = 1.8
    vth: float = 0.7
    w_l: float = 10
    mu: float = 450          # cm^2 / V·s
    cox: float = 0.345       # uF / cm^2
    lam: float = 0.02
    temperature: float = 25
    corner: str = "TT"

    def to_dict(self):
        return {
            "vgs": self.vgs,
            "vds": self.vds,
            "vth": self.vth,
            "w_l": self.w_l,
            "mu": self.mu,
            "cox": self.cox,
            "lam": self.lam,
            "temperature": self.temperature,
            "corner": self.corner
        }


class MOSFETModel:
    """负责 MOSFET 工作区判断和漏极电流计算。"""

    def __init__(self, param: DeviceParameter):
        self.param = self.apply_corner_and_temperature(param)

    def apply_corner_and_temperature(self, param):
        """根据工艺角和温度修正迁移率、阈值电压。"""
        p = DeviceParameter(**param.to_dict())

        # 工艺角修正
        if p.corner == "FF":
            p.mu *= 1.25
            p.vth -= 0.05
        elif p.corner == "SS":
            p.mu *= 0.75
            p.vth += 0.05

        # 温度修正：温度升高，载流子迁移率下降
        temp_k = p.temperature + 273.15
        p.mu = p.mu * (298.15 / temp_k) ** 1.5

        return p

    def transconductance_k(self):
        """
        计算 k = μ * Cox * W/L
        单位换算：
        μ: cm^2/Vs -> m^2/Vs，需要乘 1e-4
        Cox: μF/cm^2 -> F/m^2，需要乘 1e-2
        """
        mu_si = self.param.mu * 1e-4
        cox_si = self.param.cox * 1e-2
        return mu_si * cox_si * self.param.w_l

    def judge_region(self, vgs=None, vds=None):
        """判断 MOSFET 当前工作区。"""
        vgs = self.param.vgs if vgs is None else vgs
        vds = self.param.vds if vds is None else vds
        vth = self.param.vth

        if vgs <= vth:
            return "截止区"
        elif vds < vgs - vth:
            return "线性区"
        else:
            return "饱和区"

    def drain_current(self, vgs=None, vds=None):
        """根据简化 Level-1 公式计算漏极电流，返回单位为 A。"""
        vgs = self.param.vgs if vgs is None else vgs
        vds = self.param.vds if vds is None else vds
        vth = self.param.vth
        lam = self.param.lam
        k = self.transconductance_k()

        if vgs <= vth:
            return 0.0

        if vds < vgs - vth:
            # 线性区公式
            ids = k * ((vgs - vth) * vds - 0.5 * vds ** 2) * (1 + lam * vds)
        else:
            # 饱和区公式
            ids = 0.5 * k * (vgs - vth) ** 2 * (1 + lam * vds)

        return max(ids, 0.0)

    def calculate_point(self):
        """计算当前输入点的工作区和电流。"""
        ids_a = self.drain_current()
        return {
            "region": self.judge_region(),
            "ids_a": ids_a,
            "ids_ma": ids_a * 1000,
            "effective_mu": self.param.mu,
            "effective_vth": self.param.vth
        }
