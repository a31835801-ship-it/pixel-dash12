from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
from math import sin, cos
import random, os

# Metro City 3D — a lightweight first-person driving prototype.
# Built with Ursina (Panda3D underneath). No external asset downloads required.

app = Ursina(title='Metro City 3D', borderless=False)
window.color = color.rgb(145, 185, 205)
window.exit_button.visible = True
window.fps_counter.enabled = True

random.seed(12)
ASSET_DIR = 'generated_assets'
os.makedirs(ASSET_DIR, exist_ok=True)

# Generate small seamless-looking surface maps locally using Pillow.
def make_surface(filename, base, variation, count, linework=False):
    path = os.path.join(ASSET_DIR, filename)
    if os.path.exists(path):
        return load_texture(path)
    try:
        from PIL import Image, ImageDraw
        img = Image.new('RGB', (256, 256), base)
        draw = ImageDraw.Draw(img)
        for _ in range(count):
            x, y = random.randrange(256), random.randrange(256)
            delta = random.randint(-variation, variation)
            col = tuple(max(0, min(255, c + delta)) for c in base)
            r = random.choice([1, 1, 2, 3])
            draw.ellipse((x-r, y-r, x+r, y+r), fill=col)
        if linework:
            for _ in range(18):
                x, y = random.randrange(256), random.randrange(256)
                draw.line((x, y, x+random.randrange(-30, 30), y+random.randrange(5, 35)),
                          fill=(28, 29, 28), width=1)
        img.save(path)
        return load_texture(path)
    except Exception:
        return None

asphalt = make_surface('asphalt.png', (57, 59, 58), 24, 2400, True)
concrete = make_surface('concrete.png', (155, 151, 139), 18, 1200)
grass_tex = make_surface('grass.png', (67, 91, 57), 28, 1800)
wall_tex = make_surface('stucco.png', (155, 143, 121), 22, 1400)

# Lighting and atmosphere
Sky()
AmbientLight(color=color.rgba(125, 135, 150, 255))
sun = DirectionalLight()
sun.rotation = (48, -32, 25)
sun.color = color.rgb(255, 235, 205)
sun.shadows = False

# World ground and long road
ground = Entity(model='plane', scale=(260, 1, 1200), position=(0, -0.12, 450),
                texture=grass_tex, texture_scale=(100, 300), color=color.white)
road = Entity(model='plane', scale=(18, 1, 1200), position=(0, 0, 450),
              texture=asphalt, texture_scale=(5, 260), color=color.white)
# Road shoulders
for side in (-1, 1):
    Entity(model='cube', position=(side*10, -0.02, 450), scale=(2, .12, 1200),
           texture=concrete, texture_scale=(1, 180), color=color.white)
# Kerbs and dashed lane markings
for side in (-1, 1):
    Entity(model='cube', position=(side*8.8, .025, 450), scale=(.16, .05, 1200),
           color=color.rgb(225, 215, 184))
for z in range(-30, 1050, 18):
    Entity(model='cube', position=(0, .035, z), scale=(.16, .035, 8),
           color=color.rgb(235, 222, 180))

# Sidewalk strips and city blocks
for side in (-1, 1):
    Entity(model='plane', position=(side*13, .015, 450), scale=(7, 1, 1200),
           texture=concrete, texture_scale=(4, 240), color=color.white)

building_colors = [
    color.rgb(155, 145, 126), color.rgb(119, 132, 137),
    color.rgb(174, 164, 145), color.rgb(104, 116, 119),
    color.rgb(186, 177, 158)
]
for side in (-1, 1):
    for i, z in enumerate(range(-15, 1050, 38)):
        height = random.uniform(10, 28)
        width = random.uniform(9, 16)
        depth = random.uniform(13, 25)
        x = side * random.uniform(24, 34)
        b = Entity(model='cube', position=(x, height/2, z),
                   scale=(width, height, depth),
                   color=random.choice(building_colors), texture=wall_tex,
                   texture_scale=(2, 3), collider='box')
        # Recessed-looking window bands on the road-facing side
        face_x = x - side*(width/2 + .012)
        for floor in range(max(2, int(height/3))):
            for col in range(2):
                Entity(model='cube', position=(face_x, 2.0 + floor*2.7,
                    z - depth*.25 + col*depth*.48),
                    scale=(.035, 1.15, 1.45),
                    color=color.rgb(91, 129, 143))

# Palm-like roadside trees and street lamps
for side in (-1, 1):
    for z in range(-5, 1050, 27):
        x = side * random.uniform(15.5, 18.5)
        trunk_h = random.uniform(4.5, 6.5)
        Entity(model='cylinder', position=(x, trunk_h/2, z),
               scale=(.24, trunk_h, .24), color=color.rgb(105, 79, 53))
        for j in range(6):
            leaf = Entity(model='sphere', position=(x + random.uniform(-1.5, 1.5),
                trunk_h + random.uniform(-.2, .8), z + random.uniform(-1.5, 1.5)),
                scale=(random.uniform(1.2, 2.0), .22, .55),
                color=color.rgb(42, random.randint(95, 130), 57))
            leaf.rotation_z = random.uniform(-25, 25)
        Entity(model='cube', position=(side*11.2, 4.0, z+8),
               scale=(.12, 8, .12), color=color.rgb(75, 80, 80))
        Entity(model='cube', position=(side*11.2, 7.9, z+8.8),
               scale=(.9, .12, .12), color=color.rgb(75, 80, 80))
        Entity(model='sphere', position=(side*10.8, 7.8, z+8.8),
               scale=.32, color=color.rgb(255, 226, 165),
               unlit=True)

# Player car and cockpit details
car = Entity(position=(0, 0, 0))
# Hood, bonnet ridges, dashboard and mirrors
Entity(parent=car, model='cube', position=(0, .78, 3.3),
       scale=(2.15, .32, 3.0), color=color.rgb(38, 53, 62))
Entity(parent=car, model='cube', position=(0, .96, 4.1),
       scale=(1.5, .06, 1.0), color=color.rgb(58, 72, 78))
for x in (-.78, .78):
    Entity(parent=car, model='cube', position=(x, .94, 3.3),
           scale=(.045, .025, 2.1), color=color.rgb(110, 125, 128))
    Entity(parent=car, model='cube', position=(x*1.35, 1.35, .25),
           scale=(.42, .12, .24), color=color.rgb(30, 36, 40))
# Dashboard edge and steering wheel
Entity(parent=car, model='cube', position=(0, .65, -1.0),
       scale=(2.5, .28, .75), color=color.rgb(24, 30, 33))
steering = Entity(parent=car, model='torus', position=(0, .98, -.62),
                  scale=(.72, .72, .12), rotation_x=90,
                  color=color.rgb(20, 23, 24))
Entity(parent=car, model='cube', position=(0, .98, -.62),
       scale=(.12, .12, .12), color=color.rgb(100, 105, 105))

# Camera: seated driver's view over the hood
camera.parent = car
camera.position = (0, 2.0, -4.6)
camera.rotation = (4, 0, 0)
camera.fov = 88

# Traffic vehicles moving along the road
traffic = []
traffic_colors = [color.rgb(165, 54, 45), color.rgb(205, 198, 177),
                  color.rgb(49, 91, 116), color.rgb(174, 133, 57),
                  color.rgb(63, 91, 66)]
for i in range(12):
    x = random.choice([-1, 1]) * random.uniform(2.0, 6.2)
    z = random.uniform(35, 500)
    v = Entity(position=(x, 0, z))
    Entity(parent=v, model='cube', position=(0, .72, 0),
           scale=(1.8, .7, 3.5), color=traffic_colors[i % len(traffic_colors)])
    Entity(parent=v, model='cube', position=(0, 1.2, .25),
           scale=(1.35, .48, 1.45), color=color.rgb(103, 137, 145))
    for wx in (-.72, .72):
        for wz in (-1.05, 1.05):
            Entity(parent=v, model='cylinder', position=(wx, .35, wz),
                   rotation_z=90, scale=(.34, .16, .34),
                   color=color.rgb(22, 23, 24))
    traffic.append((v, random.uniform(8, 17)))

# Checkpoint marker
checkpoint = Entity(model='cube', position=(0, 4, 170),
                    scale=(14, .25, .25), color=color.rgb(255, 207, 92),
                    unlit=True)
for x in (-7, 7):
    Entity(model='cube', position=(x, 2, 170), scale=(.25, 4, .25),
           color=color.rgb(255, 207, 92), unlit=True)

speed = 0.0
cash = 0
checkpoints = 0
checkpoint_z = 170
hud = Text(text='', position=(-.86, .45), scale=1.1, background=True)
help_text = Text(text='WASD / ARROWS: DRIVE     SHIFT: BOOST     SPACE: BRAKE',
                 position=(-.48, -.46), scale=.8, background=True)
toast = Text(text='', origin=(0, 0), position=(0, .28), scale=2,
             color=color.rgb(255, 220, 120))

def update():
    global speed, cash, checkpoints, checkpoint_z
    dt = time.dt
    accelerate = held_keys['w'] or held_keys['up arrow']
    brake = held_keys['s'] or held_keys['down arrow'] or held_keys['space']
    steer_left = held_keys['a'] or held_keys['left arrow']
    steer_right = held_keys['d'] or held_keys['right arrow']
    boost = held_keys['shift']
    if accelerate:
        speed += 13 * dt
    else:
        speed -= 4.5 * dt
    if brake:
        speed -= 24 * dt
    speed = clamp(speed, 0, 38 if boost else 28)
    turn = (int(steer_right) - int(steer_left))
    car.x += turn * (2.2 + speed*.13) * dt
    car.x = clamp(car.x, -7.2, 7.2)
    car.z += speed * dt
    steering.rotation_z = -turn * 18

    # Move traffic toward the player and recycle it ahead.
    for vehicle, traffic_speed in traffic:
        vehicle.z -= max(5, speed - traffic_speed) * dt
        if vehicle.z < car.z - 12:
            vehicle.z = car.z + random.uniform(250, 520)
            vehicle.x = random.choice([-1, 1]) * random.uniform(2.0, 6.2)

    if car.z > checkpoint_z:
        checkpoints += 1
        cash += 250
        checkpoint_z += 170
        checkpoint.z = checkpoint_z
        toast.text = 'CHECKPOINT  +$250'
        invoke(setattr, toast, 'text', '', delay=1.5)

    hud.text = f'METRO CITY 3D\nSPEED  {int(speed*4)} km/h\nCASH  ${cash}\nCHECKPOINTS  {checkpoints}'
    # Keep the city extending ahead without moving the camera away from the road.
    if car.z > 700:
        shift = 700
        car.z -= shift
        checkpoint_z -= shift
        checkpoint.z -= shift
        for vehicle, _ in traffic:
            vehicle.z -= shift
        for entity in scene.entities:
            if entity not in (car, ground, road) and hasattr(entity, 'z') and entity.z > -100:
                if entity not in [v for v, _ in traffic] and entity not in (checkpoint,):
                    # Distant scenery is a finite test-city strip; loop the whole scene gently.
                    pass

app.run()
