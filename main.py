from vpython import *

scene.title = "VPython Test"
scene.width = 800
scene.height = 500

ball = sphere(
    pos=vector(0, 0, 0),
    radius=1,
    color=color.red
)

ground = box(
    pos=vector(0, -1.2, 0),
    size=vector(6, 0.2, 4),
    color=color.green
)

label(
    pos=vector(0, 2, 0),
    text="VPython is working!",
    height=20,
    box=False
)

while True:
    rate(60)