"""ゴミ箱の蓋（ドーナツ形の板、レーザー）。加工エリアに入らないので半分ずつ切って、パズルの形の継ぎ目でつなぐ。

半分（trash_lid_half）は、片方の端に丸い凸（つまみ）、もう片方の端に同じ形の凹がある。
同じものを2枚切って、1枚を180°回すとぴったりはまる（＝データは1種類でよい）。

裏リング（trash_lid_ring_half）は、蓋の裏に貼ってゴミ箱の口の内側に落とす輪。蓋がずれなくなる。同じ作りで半分ずつ。
"""

from math import sqrt

from build123d import Align, Circle, Pos, Rectangle, Rot

from alucad import flat
from alucad.registry import Geometry, Param, component

STEM = 3.0  # つまみの首のまっすぐな部分の長さ


@component(
    "trash_lid_half",
    label="ゴミ箱の蓋（半分）",
    category="plate",
    params=[
        Param("outer_d", float, 236.0, min=20, max=290, label="外径"),
        Param("inner_d", float, 120.0, min=0, max=280, label="内径（穴）"),
        Param("knob_d", float, 16.0, min=4, max=60, label="継ぎ目のつまみの直径"),
        Param("neck", float, 10.0, min=2, max=58, label="つまみの首の幅"),
        Param("fit", float, 0.0, min=-0.5, max=1.0, label="継ぎ目のすき間（合計）"),
        flat.MAT,
    ],
)
def build_half(outer_d, inner_d, knob_d, neck, fit, mat) -> Geometry:
    """ドーナツ形の蓋の半分。原点はドーナツの中心・下面。+Y 側の半分で、+X の端に凸、-X の端に凹。
    同じものをもう1枚、Z まわりに180°回して置くと1枚の輪になる。"""
    return _half_ring("trash_lid_half", outer_d, inner_d, knob_d, neck, fit, mat)


@component(
    "trash_lid_ring_half",
    label="ゴミ箱の蓋の裏リング（半分）",
    category="plate",
    params=[
        Param("outer_d", float, 227.0, min=20, max=290, label="外径（ゴミ箱の口の内側に入る径）"),
        Param("inner_d", float, 197.0, min=0, max=280, label="内径"),
        Param("knob_d", float, 7.0, min=4, max=60, label="継ぎ目のつまみの直径"),
        Param("neck", float, 4.4, min=2, max=58, label="つまみの首の幅"),
        Param("fit", float, 0.0, min=-0.5, max=1.0, label="継ぎ目のすき間（合計）"),
        flat.MAT,
    ],
)
def build_ring_half(outer_d, inner_d, knob_d, neck, fit, mat) -> Geometry:
    """蓋の裏に貼って、蓋がずれないようにするリングの半分。ゴミ箱の口の内側に落ちる。形の作りは蓋の半分と同じ。
    蓋の継ぎ目と90°ずらして貼ると、蓋の継ぎ目の補強にもなる。"""
    return _half_ring("trash_lid_ring_half", outer_d, inner_d, knob_d, neck, fit, mat)


def _half_ring(name, outer_d, inner_d, knob_d, neck, fit, mat) -> Geometry:
    """輪の +Y 側の半分。+X の端に凸、-X の端に凹。原点は輪の中心・下面。"""
    ro, ri, rk = outer_d / 2, inner_d / 2, knob_d / 2
    width = ro - ri  # 輪の幅
    if width < 10:
        raise ValueError(f"{name}: 内径を小さくして、輪の幅（(外径−内径)÷2）を 10mm 以上にしてください")
    if neck >= knob_d:
        raise ValueError(f"{name}: 首の幅はつまみの直径より小さくしてください（引っかかりがなくなります）")
    if knob_d + 8 > width:
        raise ValueError(f"{name}: つまみの直径は {width - 8:.0f}mm 以下にしてください（輪の幅に対して大きすぎます）")

    xm = (ro + ri) / 2  # 継ぎ目の真ん中
    # つまみ＝まっすぐな首（長さ STEM）＋丸。首があるので、凹の口の角が直角になり、とがった薄い部分ができない
    c = STEM + sqrt(rk**2 - (neck / 2) ** 2)  # 継ぎ目の線から丸の中心までの距離

    def knob(grow: float):
        stem = Rectangle(neck + 2 * grow, c + 0.5, align=(Align.CENTER, Align.MIN))
        return Pos(0, -0.5) * stem + Pos(0, c) * Circle(rk + grow)

    ring = Circle(ro) - Circle(ri) if ri > 0 else Circle(ro)
    half = ring & Rectangle(outer_d + 2, ro + 1, align=(Align.CENTER, Align.MIN))
    tab = Rot(0, 0, 180) * knob(0)  # +X の端から -Y へ出る凸
    outline = half + Pos(xm, 0) * tab - Pos(-xm, 0) * knob(fit / 2)
    return flat.flat_geometry(outline, mat, name=name)
