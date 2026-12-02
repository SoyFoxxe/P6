"""
ARCHIMEDES' PRINCIPLE: FLOATING AND SINKING SIMULATION
Physics 101 - Fluid Mechanics (Written and Practical Laboratory Examination)

Physics:
    Archimedes' Principle: the buoyant force on an object in a fluid equals the
    weight of the fluid it displaces.
        F_b = rho_fluid * V_submerged * g
    Weight of the object:      W = m g = rho_object * V * g
    Newton's 2nd law (vertical):  m a = F_b - W - drag
    Equilibrium results:
        rho_object < rho_fluid  -> FLOATS;  F_b = W; submerged fraction = rho_o / rho_f
        rho_object > rho_fluid  -> SINKS;   F_b < W; apparent weight = W - F_b
        rho_object = rho_fluid  -> NEUTRAL; the object hangs at any depth

Variables and units:
    rho_f fluid density (kg/m^3)    rho_o object density (kg/m^3)
    side  cube side length (m)      V = side^3 volume (m^3)     g = 9.80 m/s^2
    F_b buoyant force (N)           W weight (N)                 m mass (kg)

Assumptions: cube-shaped object in a tank large enough that the water level
does not change; a simple drag force models fluid resistance.

How to run:   pip install matplotlib numpy   then   python archimedes_buoyancy.py
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.patches import Rectangle

G = 9.80          # gravity (m/s^2)
LEVEL = 0.50      # water surface height in the tank (m)


# ---------------------------------------------------------------- PHYSICS
def static_results(rho_f, rho_o, side):
    """Equilibrium values from Archimedes' principle."""
    V = side ** 3
    m = rho_o * V
    W = m * G
    if abs(rho_o - rho_f) < 0.005 * rho_f:
        state, frac = "NEUTRAL (suspended)", 1.0
    elif rho_o < rho_f:
        state, frac = "FLOATS", rho_o / rho_f
    else:
        state, frac = "SINKS", 1.0
    V_sub = frac * V
    F_b = rho_f * V_sub * G
    return dict(V=V, m=m, W=W, state=state, frac=frac, V_sub=V_sub, F_b=F_b,
                apparent=W - F_b)


def equilibrium_y(rho_f, rho_o, side):
    """Height of the cube's bottom edge when it has settled."""
    r = static_results(rho_f, rho_o, side)
    return 0.0 if r["state"] == "SINKS" else LEVEL - r["frac"] * side


def step(y, v, rho_f, rho_o, side, dt):
    """One time step of Newton's 2nd law for the cube (y = bottom edge height)."""
    m = rho_o * side ** 3
    h = np.clip(LEVEL - y, 0.0, side)              # submerged height
    F_b = rho_f * G * side ** 2 * h                # buoyant force at this instant
    K = rho_f * G * side ** 2                      # spring-like restoring constant
    c = 1.4 * np.sqrt(K * m)                       # fluid drag coefficient
    drag = c * v if h > 0 else 0.0                 # drag acts only in the fluid
    a = (F_b - m * G - drag) / m                   # Newton's 2nd law (up = +)
    v += a * dt
    y += v * dt
    if y <= 0.0:                                   # tank floor
        y, v = 0.0, max(v, 0.0)
    return y, v, F_b


# ---------------------------------------------------------------- DRAWING
def draw_scene(ax, rho_f, rho_o, side, y, F_b):
    """Draw the tank, fluid, cube, and the two force arrows (W down, F_b up)."""
    ax.clear()
    ax.set_xlim(0, 1.2); ax.set_ylim(0, 1.05); ax.axis("off")
    ax.set_title("Floating and Sinking (Archimedes' Principle)", fontweight="bold")
    water = plt.cm.Blues(0.25 + 0.5 * (rho_f - 600) / 1000)   # denser = darker
    ax.add_patch(Rectangle((0.1, 0), 1.0, LEVEL, color=water))
    ax.plot([0.1, 0.1, 1.1, 1.1], [0.78, 0, 0, 0.78], "k", lw=3)
    ax.plot([0.1, 1.1], [LEVEL, LEVEL], color="navy", lw=1.5, ls="--")
    ax.text(1.12, LEVEL, "surface", va="center", fontsize=8, color="navy")
    x0 = 0.6 - side / 2
    sink = rho_o > rho_f
    ax.add_patch(Rectangle((x0, y), side, side, fc="#8d8d8d" if sink else "#c68b59",
                           ec="k", lw=2, zorder=3))
    ax.text(0.6, y + side / 2, f"{rho_o:.0f}\nkg/m3", ha="center", va="center",
            color="white", fontweight="bold", fontsize=8, zorder=4)
    # force arrows, scaled to the larger of the two forces
    W = rho_o * side ** 3 * G
    big = max(W, F_b, 1e-9)
    cx, cy = 0.6, y + side / 2
    ax.annotate("", xy=(cx - side / 2 - 0.1, cy - 0.28 * W / big), xytext=(cx - side / 2 - 0.1, cy),
                arrowprops=dict(arrowstyle="-|>", color="red", lw=3), zorder=5)
    ax.text(cx - side / 2 - 0.13, cy - 0.28 * W / big - 0.04, f"W = {W:.1f} N",
            color="red", ha="right", fontweight="bold", fontsize=9)
    ax.annotate("", xy=(cx + side / 2 + 0.1, cy + 0.28 * F_b / big), xytext=(cx + side / 2 + 0.1, cy),
                arrowprops=dict(arrowstyle="-|>", color="blue", lw=3), zorder=5)
    ax.text(cx + side / 2 + 0.13, cy + 0.28 * F_b / big + 0.02, f"F_b = {F_b:.1f} N",
            color="blue", ha="left", fontweight="bold", fontsize=9)


def draw_graph(ax, rho_f, rho_o, side):
    """F_b and W versus object density (same volume, same fluid)."""
    ax.clear()
    d = np.linspace(100, 3000, 300)
    V = side ** 3
    ax.plot(d, d * V * G, color="red", label="Weight W = rho_o V g")
    ax.plot(d, rho_f * V * G * np.minimum(1, d / rho_f), color="blue",
            label="Buoyant force F_b (at rest)")
    ax.axvline(rho_f, color="gray", ls=":", label="rho_o = rho_f")
    r = static_results(rho_f, rho_o, side)
    ax.plot([rho_o], [r["F_b"]], "bo"); ax.plot([rho_o], [r["W"]], "ro")
    ax.set_xlabel("Object density (kg/m3)"); ax.set_ylabel("Force (N)")
    ax.set_title("F_b = W while floating; F_b < W once it sinks", fontsize=10)
    ax.grid(alpha=0.3); ax.legend(fontsize=7, loc="upper left")


def draw_results(ax, rho_f, rho_o, side, F_live):
    """Numerical results panel."""
    ax.clear(); ax.axis("off")
    r = static_results(rho_f, rho_o, side)
    lines = [
        f"Result: {r['state']}",
        f"Volume V = {r['V']*1000:.2f} L    mass m = {r['m']:.2f} kg",
        f"Weight W = m g = {r['W']:.2f} N",
        f"Submerged fraction = {r['frac']*100:.0f} %   (rho_o/rho_f = {rho_o/rho_f:.2f})",
        f"Displaced volume = {r['V_sub']*1000:.2f} L",
        f"Buoyant force F_b = rho_f V_sub g = {r['F_b']:.2f} N",
        f"Apparent weight in fluid = W - F_b = {max(r['apparent'],0):.2f} N",
        f"Live buoyant force right now: {F_live:.2f} N",
    ]
    ax.text(0, 1, "\n".join(lines), va="top", family="monospace", fontsize=8.2,
            color={"FLOATS": "darkgreen", "SINKS": "darkred"}.get(r["state"], "darkorange"))


# ---------------------------------------------------------------- INTERFACE
def main():
    fig = plt.figure(figsize=(13, 7.5))
    fig.suptitle("Archimedes' Principle: Floating and Sinking Simulation",
                 fontsize=14, fontweight="bold")
    ax_scene = fig.add_axes([0.03, 0.27, 0.52, 0.65])
    ax_graph = fig.add_axes([0.63, 0.65, 0.33, 0.25])
    ax_text = fig.add_axes([0.58, 0.28, 0.40, 0.22])

    spec = [("Fluid density (kg/m3)", 600, 1600, 1000),
            ("Object density (kg/m3)", 100, 3000, 600),
            ("Cube side (cm)", 5, 30, 20)]
    sliders = []
    for i, (name, lo, hi, v0) in enumerate(spec):
        sliders.append(Slider(fig.add_axes([0.15, 0.19 - i * 0.045, 0.38, 0.028]),
                              name, lo, hi, valinit=v0))
    sF, sO, sS = sliders
    S = {"y": 0.0, "v": 0.0, "t": 0.0, "timer": None, "F": 0.0}

    def vals():
        return sF.val, sO.val, sS.val / 100.0     # side converted cm -> m

    def static_update(_=None):
        """Sliders changed: place the cube at its equilibrium position."""
        rf, ro, sd = vals()
        stop_timer()
        S["y"], S["v"] = equilibrium_y(rf, ro, sd), 0.0
        S["F"] = static_results(rf, ro, sd)["F_b"]
        draw_scene(ax_scene, rf, ro, sd, S["y"], S["F"])
        draw_graph(ax_graph, rf, ro, sd)
        draw_results(ax_text, rf, ro, sd, S["F"])
        fig.canvas.draw_idle()

    def tick():
        """Animation step: 15 small physics steps per frame (30 ms of real time)."""
        rf, ro, sd = vals()
        for _ in range(15):
            S["y"], S["v"], S["F"] = step(S["y"], S["v"], rf, ro, sd, 0.002)
        S["t"] += 0.03
        draw_scene(ax_scene, rf, ro, sd, S["y"], S["F"])
        draw_results(ax_text, rf, ro, sd, S["F"])
        fig.canvas.draw_idle()
        if S["t"] > 0.8 and abs(S["v"]) < 0.003:    # settled
            stop_timer()

    def stop_timer():
        if S["timer"] is not None:
            S["timer"].stop(); S["timer"] = None
            b_drop.label.set_text("Drop object")

    def drop(_):
        """Release the cube from above the surface and let physics decide."""
        stop_timer()
        rf, ro, sd = vals()
        S["y"], S["v"], S["t"] = LEVEL + 0.12, 0.0, 0.0
        S["timer"] = fig.canvas.new_timer(interval=30)
        S["timer"].add_callback(tick)
        S["timer"].start()
        b_drop.label.set_text("Dropping...")

    for s in sliders:
        s.on_changed(static_update)
    b_drop = Button(fig.add_axes([0.62, 0.10, 0.14, 0.06]), "Drop object")
    b_drop.on_clicked(drop)
    b_reset = Button(fig.add_axes([0.80, 0.10, 0.10, 0.06]), "Reset")
    b_reset.on_clicked(lambda _: [s.reset() for s in sliders])

    static_update()
    fig._keep = (sliders, b_drop, b_reset, S)
    return fig


if __name__ == "__main__":
    main()
    plt.show()