import bpy
import math

# Run this AFTER smart_factory_blender.py, in the same Blender session.
# It makes the machinery visibly move when you press Play.

objs = bpy.data.objects
scene = bpy.context.scene


def by_prefix(prefix):
    return [o for o in objs if o.name.startswith(prefix)]


def add_driver(obj, path, index, expr):
    obj.driver_remove(path, index)
    d = obj.driver_add(path, index).driver
    d.type = 'SCRIPTED'
    d.expression = expr


# 1. Make the vessel see-through in the viewport so the shaft is visible
vessel = objs.get("BLENDER_01")
if vessel:
    vessel.display_type = 'WIRE'

# 2. Attach blades to the shaft so they spin with it
shaft = objs.get("MIXING_SHAFT")
if shaft:
    for blade in by_prefix("MIXING_BLADE"):
        blade.parent = shaft
        blade.matrix_parent_inverse = shaft.matrix_world.inverted()
    # faster spin: 0.6 rad per frame
    add_driver(shaft, "rotation_euler", 2, "frame * 0.6")

# 3. Spin the conveyor rollers about their own axis
for roller in by_prefix("INPUT_ROLLER") + by_prefix("OUTPUT_ROLLER"):
    roller.rotation_mode = 'ZXY'
    roller.rotation_euler = (math.radians(90), 0, 0)
    add_driver(roller, "rotation_euler", 2, "frame * 0.3")

# 4. Moving product boxes on both conveyors
mat = bpy.data.materials.get("MAT_WOOD")
for side, x_start in (("IN", -7.5), ("OUT", 3.0)):
    for i in range(4):
        bpy.ops.mesh.primitive_cube_add(size=0.4, location=(x_start, 1, 1.75))
        box = bpy.context.object
        box.name = f"MOVING_BOX_{side}_{i}"
        if mat:
            box.data.materials.append(mat)
        offset = i * 1.125
        add_driver(
            box, "location", 0,
            f"{x_start} + fmod(frame * 0.05 + {offset}, 4.5)"
        )

# 5. Motor vibration (small shake, base position kept)
motor = objs.get("MAIN_MOTOR")
if motor:
    add_driver(motor, "location", 2, "3.0 + 0.012 * sin(frame * 3.0)")

scene.frame_set(1)
print("Animation added. Press Play (spacebar) over the 3D viewport.")
