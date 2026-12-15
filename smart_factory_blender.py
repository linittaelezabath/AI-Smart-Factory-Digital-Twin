import bpy
import math
import os
import random

from mathutils import Vector
from bpy.app.handlers import persistent



# ============================================================
# AI POWERED SMART FACTORY DIGITAL TWIN
# MSME MANUFACTURING FACILITY
#
# BLENDER DIGITAL TWIN + IoT + AI ANOMALY SIMULATION
#
# BLENDER 5.x COMPATIBLE VERSION
# ============================================================



print("=" * 80)
print("AI POWERED SMART FACTORY DIGITAL TWIN")
print("MSME INDUSTRIAL MANUFACTURING SYSTEM")
print("BLENDER 5.x COMPATIBLE VERSION")
print("=" * 80)



# ============================================================
# 1. CLEAN SCENE
# ============================================================

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)



for datablocks in (
    bpy.data.meshes,
    bpy.data.curves,
    bpy.data.cameras,
    bpy.data.lights,
):
    for datablock in list(datablocks):
        if datablock.users == 0:
            try:
                datablocks.remove(datablock)
            except:
                pass



for handler in list(bpy.app.handlers.frame_change_post):
    if getattr(handler, "__name__", "") == "smart_factory_digital_twin_update":
        try:
            bpy.app.handlers.frame_change_post.remove(handler)
        except:
            pass



# ============================================================
# 2. MATERIAL SYSTEM
# ============================================================

def create_material(
    name,
    color,
    metallic=0.0,
    roughness=0.5,
    emission=None,
    emission_strength=0.0
):

    mat = bpy.data.materials.get(name)

    if mat is None:
        mat = bpy.data.materials.new(name)

    mat.use_nodes = True
    mat.diffuse_color = (*color, 1.0)

    nodes = mat.node_tree.nodes
    bsdf = nodes.get("Principled BSDF")

    if bsdf:

        if "Base Color" in bsdf.inputs:
            bsdf.inputs["Base Color"].default_value = (
                *color,
                1.0
            )

        if "Metallic" in bsdf.inputs:
            bsdf.inputs["Metallic"].default_value = metallic

        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = roughness

        if emission is not None:

            if "Emission Color" in bsdf.inputs:
                bsdf.inputs[
                    "Emission Color"
                ].default_value = (
                    *emission,
                    1.0
                )

            if "Emission Strength" in bsdf.inputs:
                bsdf.inputs[
                    "Emission Strength"
                ].default_value = emission_strength

    return mat



# ============================================================
# 3. MATERIALS
# ============================================================

MAT_FLOOR = create_material(
    "MAT_FLOOR",
    (0.055, 0.065, 0.075),
    metallic=0.15,
    roughness=0.72
)

MAT_WALL = create_material(
    "MAT_WALL",
    (0.15, 0.18, 0.22),
    roughness=0.82
)

MAT_STEEL = create_material(
    "MAT_STEEL",
    (0.40, 0.45, 0.50),
    metallic=0.90,
    roughness=0.22
)

MAT_STEEL_DARK = create_material(
    "MAT_STEEL_DARK",
    (0.08, 0.095, 0.11),
    metallic=0.75,
    roughness=0.25
)

MAT_BLACK = create_material(
    "MAT_BLACK",
    (0.005, 0.008, 0.012),
    metallic=0.4,
    roughness=0.30
)

MAT_YELLOW = create_material(
    "MAT_YELLOW",
    (0.95, 0.50, 0.015),
    roughness=0.32
)

MAT_BLUE = create_material(
    "MAT_BLUE",
    (0.015, 0.18, 0.90),
    metallic=0.20,
    roughness=0.25,
    emission=(0.01, 0.12, 1.0),
    emission_strength=5.0
)

MAT_CYAN = create_material(
    "MAT_CYAN",
    (0.01, 0.65, 0.95),
    emission=(0.01, 0.65, 1.0),
    emission_strength=5.0
)

MAT_GREEN = create_material(
    "MAT_GREEN",
    (0.01, 0.70, 0.08),
    emission=(0.01, 1.0, 0.05),
    emission_strength=5.0
)

MAT_ORANGE = create_material(
    "MAT_ORANGE",
    (1.0, 0.30, 0.01),
    emission=(1.0, 0.12, 0.01),
    emission_strength=5.0
)

MAT_RED = create_material(
    "MAT_RED",
    (0.90, 0.01, 0.01),
    emission=(1.0, 0.005, 0.005),
    emission_strength=6.0
)

MAT_WHITE = create_material(
    "MAT_WHITE",
    (0.85, 0.90, 1.0),
    emission=(0.75, 0.85, 1.0),
    emission_strength=4.0
)

MAT_GREY = create_material(
    "MAT_GREY",
    (0.30, 0.32, 0.35),
    roughness=0.65
)

MAT_WOOD = create_material(
    "MAT_WOOD",
    (0.38, 0.18, 0.055),
    roughness=0.82
)

MAT_BAG = create_material(
    "MAT_BAG",
    (0.72, 0.72, 0.64),
    roughness=0.90
)



# ============================================================
# 4. COLLECTION SYSTEM
# ============================================================

def get_collection(name):

    collection = bpy.data.collections.get(name)

    if collection is None:

        collection = bpy.data.collections.new(name)

        bpy.context.scene.collection.children.link(
            collection
        )

    return collection



COL_FACTORY = get_collection("FACTORY")
COL_MACHINE = get_collection("MACHINERY")
COL_IOT = get_collection("IOT_SENSORS")
COL_AI = get_collection("AI_SYSTEM")
COL_CONVEYOR = get_collection("CONVEYORS")
COL_SAFETY = get_collection("SAFETY")
COL_UI = get_collection("DIGITAL_TWIN_UI")



# ============================================================
# 5. COLLECTION LINKING
# ============================================================

def move_to_collection(obj, collection):

    for c in list(obj.users_collection):

        try:
            c.objects.unlink(obj)
        except:
            pass

    collection.objects.link(obj)



# ============================================================
# 6. GEOMETRY HELPERS
# ============================================================

def cube(
    name,
    location,
    scale,
    mat=None,
    bevel=0.0,
    collection=None
):

    bpy.ops.mesh.primitive_cube_add(
        location=location
    )

    obj = bpy.context.object

    obj.name = name
    obj.scale = scale

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    if bevel > 0:

        modifier = obj.modifiers.new(
            "Bevel",
            'BEVEL'
        )

        modifier.width = bevel
        modifier.segments = 3

    if mat:
        obj.data.materials.append(mat)

    if collection:
        move_to_collection(
            obj,
            collection
        )

    return obj



def cylinder(
    name,
    location,
    radius,
    depth,
    mat=None,
    vertices=48,
    collection=None
):

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=location
    )

    obj = bpy.context.object
    obj.name = name

    if mat:
        obj.data.materials.append(mat)

    if collection:
        move_to_collection(
            obj,
            collection
        )

    return obj



def sphere(
    name,
    location,
    scale,
    mat=None,
    collection=None
):

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32,
        ring_count=16,
        location=location
    )

    obj = bpy.context.object
    obj.name = name

    obj.scale = scale

    bpy.ops.object.transform_apply(
        location=False,
        rotation=False,
        scale=True
    )

    if mat:
        obj.data.materials.append(mat)

    if collection:
        move_to_collection(
            obj,
            collection
        )

    return obj



def beam_between(
    name,
    p1,
    p2,
    radius=0.04,
    mat=None,
    collection=None
):

    p1 = Vector(p1)
    p2 = Vector(p2)

    direction = p2 - p1

    length = direction.length

    midpoint = (p1 + p2) / 2

    obj = cylinder(
        name,
        midpoint,
        radius,
        length,
        mat,
        collection=collection
    )

    obj.rotation_mode = 'QUATERNION'

    obj.rotation_quaternion = (
        direction.to_track_quat(
            'Z',
            'Y'
        )
    )

    return obj



# ============================================================
# 7. TEXT SYSTEM
# ============================================================

TEXT_OBJECTS = []



def text_object(
    name,
    text,
    location,
    size=0.25,
    mat=MAT_WHITE,
    collection=COL_UI
):

    curve = bpy.data.curves.new(
        name,
        type='FONT'
    )

    curve.body = text

    curve.align_x = 'CENTER'
    curve.align_y = 'CENTER'

    curve.size = size
    curve.extrude = 0.006

    obj = bpy.data.objects.new(
        name,
        curve
    )

    collection.objects.link(obj)

    obj.location = location

    if mat:
        curve.materials.append(mat)

    TEXT_OBJECTS.append(obj)

    return obj



def update_text(obj, value):

    if obj is not None:
        obj.data.body = str(value)



# ============================================================
# 8. FACTORY FLOOR
# ============================================================

cube(
    "FACTORY_FLOOR",
    (0, 0, -0.25),
    (14, 10, 0.25),
    MAT_FLOOR,
    bevel=0.10,
    collection=COL_FACTORY
)



for x in range(-13, 14, 2):

    cube(
        "FLOOR_GRID_X",
        (x, 0, 0.015),
        (0.018, 9.5, 0.008),
        MAT_GREY,
        collection=COL_FACTORY
    )



for y in range(-9, 10, 2):

    cube(
        "FLOOR_GRID_Y",
        (0, y, 0.018),
        (13.5, 0.018, 0.008),
        MAT_GREY,
        collection=COL_FACTORY
    )



# ============================================================
# 9. FACTORY WALLS
# ============================================================

cube(
    "BACK_WALL",
    (0, 10, 5),
    (14, 0.25, 5),
    MAT_WALL,
    collection=COL_FACTORY
)

cube(
    "LEFT_WALL",
    (-14, 0, 5),
    (0.25, 10, 5),
    MAT_WALL,
    collection=COL_FACTORY
)

cube(
    "RIGHT_WALL",
    (14, 0, 5),
    (0.25, 10, 5),
    MAT_WALL,
    collection=COL_FACTORY
)



# ============================================================
# 10. ROOF STRUCTURE
# ============================================================

for x in (-12, -8, -4, 0, 4, 8, 12):

    cube(
        "ROOF_BEAM",
        (x, 0, 9.5),
        (0.12, 9.5, 0.12),
        MAT_STEEL,
        collection=COL_FACTORY
    )



for y in (-8, -4, 0, 4, 8):

    cube(
        "ROOF_CROSS_BEAM",
        (0, y, 9.35),
        (13.5, 0.12, 0.12),
        MAT_STEEL,
        collection=COL_FACTORY
    )



# ============================================================
# 11. FACTORY SIGN
# ============================================================

cube(
    "FACTORY_SIGN_BOARD",
    (0, 9.55, 7),
    (4.8, 0.12, 0.85),
    MAT_BLACK,
    bevel=0.10,
    collection=COL_FACTORY
)

sign_text = text_object(
    "FACTORY_SIGN_TEXT",
    "MSME SMART FACTORY",
    (0, 9.35, 7),
    0.52,
    MAT_CYAN
)



# ============================================================
# 12. MAIN INDUSTRIAL BLENDER
# ============================================================

BLENDER_X = 0
BLENDER_Y = 1



cube(
    "BLENDER_BASE",
    (0, 1, 0.35),
    (2.7, 2.5, 0.12),
    MAT_BLACK,
    bevel=0.10,
    collection=COL_MACHINE
)



bpy.ops.mesh.primitive_cylinder_add(
    vertices=64,
    radius=2.0,
    depth=3.0,
    location=(0, 1, 3.0)
)

vessel = bpy.context.object

vessel.name = "BLENDER_01"

vessel.data.materials.append(
    MAT_STEEL
)

move_to_collection(
    vessel,
    COL_MACHINE
)



cylinder(
    "VESSEL_LOWER_RING",
    (0, 1, 1.55),
    2.05,
    0.18,
    MAT_STEEL_DARK,
    collection=COL_MACHINE
)

cylinder(
    "VESSEL_UPPER_RING",
    (0, 1, 4.45),
    2.05,
    0.18,
    MAT_STEEL_DARK,
    collection=COL_MACHINE
)



# ============================================================
# 13. BLENDER LID
# ============================================================

cylinder(
    "BLENDER_LID",
    (0, 1, 4.62),
    2.10,
    0.22,
    MAT_BLACK,
    collection=COL_MACHINE
)



cylinder(
    "INSPECTION_HATCH",
    (0, 1, 4.78),
    0.65,
    0.14,
    MAT_STEEL,
    collection=COL_MACHINE
)



cylinder(
    "HATCH_RING",
    (0, 1, 4.88),
    0.72,
    0.08,
    MAT_STEEL_DARK,
    collection=COL_MACHINE
)



beam_between(
    "HATCH_HANDLE",
    (-0.38, 1, 5.02),
    (0.38, 1, 5.02),
    0.06,
    MAT_BLACK,
    COL_MACHINE
)



# ============================================================
# 14. MIXING MOTOR
# ============================================================

motor = cylinder(
    "MAIN_MOTOR",
    (3.25, 1, 3.0),
    0.82,
    1.85,
    MAT_BLACK,
    collection=COL_MACHINE
)

motor.rotation_euler[1] = math.radians(90)



front_cap = cylinder(
    "MOTOR_FRONT_CAP",
    (2.34, 1, 3),
    0.55,
    0.18,
    MAT_STEEL,
    collection=COL_MACHINE
)

front_cap.rotation_euler[1] = math.radians(90)



rear_cap = cylinder(
    "MOTOR_REAR_CAP",
    (4.16, 1, 3),
    0.55,
    0.18,
    MAT_STEEL,
    collection=COL_MACHINE
)

rear_cap.rotation_euler[1] = math.radians(90)



# ============================================================
# 15. MOTOR COOLING FINS
# ============================================================

for angle in range(0, 360, 30):

    a = math.radians(angle)

    x = 3.25

    y = 1 + math.cos(a) * 0.82

    z = 3 + math.sin(a) * 0.82

    fin = cube(
        "MOTOR_COOLING_FIN",
        (x, y, z),
        (0.08, 0.10, 0.10),
        MAT_STEEL,
        collection=COL_MACHINE
    )

    fin.rotation_euler[0] = a



# ============================================================
# 16. GEARBOX
# ============================================================

cube(
    "GEARBOX",
    (2.30, 1, 3),
    (0.45, 0.82, 0.90),
    MAT_YELLOW,
    bevel=0.12,
    collection=COL_MACHINE
)



beam_between(
    "MOTOR_SHAFT",
    (1.75, 1, 3),
    (2.15, 1, 3),
    0.13,
    MAT_STEEL,
    COL_MACHINE
)



# ============================================================
# 17. SUPPORT LEGS
# ============================================================

for x in (-1.4, 1.4):

    for y in (0.0, 2.0):

        cube(
            "BLENDER_SUPPORT",
            (x, y, 1.0),
            (0.20, 0.20, 1.0),
            MAT_STEEL,
            bevel=0.04,
            collection=COL_MACHINE
        )

        cube(
            "BLENDER_FOOT",
            (x, y, 0.18),
            (0.42, 0.42, 0.13),
            MAT_BLACK,
            bevel=0.04,
            collection=COL_MACHINE
        )



# ============================================================
# 18. INTERNAL MIXING SHAFT
# ============================================================

mixing_shaft = cylinder(
    "MIXING_SHAFT",
    (0, 1, 2.7),
    0.12,
    2.5,
    MAT_STEEL,
    collection=COL_MACHINE
)



for z in (2.0, 2.5, 3.0, 3.5):

    beam_between(
        "MIXING_BLADE",
        (-1.2, 1, z),
        (1.2, 1, z),
        0.10,
        MAT_STEEL_DARK,
        COL_MACHINE
    )



# ============================================================
# 19. MACHINE LABEL
# ============================================================

machine_label = text_object(
    "MACHINE_LABEL",
    "BLENDER-01",
    (0, -1.05, 2.75),
    0.32,
    MAT_CYAN
)



# ============================================================
# 20. TEMPERATURE SENSOR
# ============================================================

temp_sensor = sphere(
    "TEMP_SENSOR",
    (1.75, 1.25, 3.8),
    (0.20, 0.20, 0.20),
    MAT_RED,
    collection=COL_IOT
)

temp_sensor["sensor_type"] = "temperature"
temp_sensor["value"] = 42.0



temp_label = text_object(
    "TEMP_LABEL",
    "TEMP",
    (1.75, 0.55, 4.0),
    0.16,
    MAT_RED
)



# ============================================================
# 21. VIBRATION SENSOR
# ============================================================

vibration_sensor = cube(
    "VIBRATION_SENSOR",
    (-1.75, 1.15, 3.2),
    (0.20, 0.20, 0.20),
    MAT_BLUE,
    bevel=0.04,
    collection=COL_IOT
)

vibration_sensor["sensor_type"] = "vibration"
vibration_sensor["value"] = 0.8



vibration_label = text_object(
    "VIBRATION_LABEL",
    "VIBRATION",
    (-1.75, 0.45, 3.4),
    0.15,
    MAT_BLUE
)



# ============================================================
# 22. PRESSURE SENSOR
# ============================================================

pressure_sensor = cylinder(
    "PRESSURE_SENSOR",
    (0, 1, 4.95),
    0.20,
    0.15,
    MAT_BLUE,
    collection=COL_IOT
)

pressure_sensor["sensor_type"] = "pressure"
pressure_sensor["value"] = 2.1



# ============================================================
# 23. RPM SENSOR
# ============================================================

rpm_sensor = sphere(
    "RPM_SENSOR",
    (3.0, 1.85, 3.55),
    (0.16, 0.16, 0.16),
    MAT_GREEN,
    collection=COL_IOT
)

rpm_sensor["sensor_type"] = "rpm"
rpm_sensor["value"] = 1450



# ============================================================
# 24. POWER SENSOR
# ============================================================

power_sensor = cube(
    "POWER_SENSOR",
    (3.4, 0.35, 2.5),
    (0.18, 0.18, 0.18),
    MAT_ORANGE,
    bevel=0.03,
    collection=COL_IOT
)

power_sensor["sensor_type"] = "power"
power_sensor["value"] = 4.8



# ============================================================
# 25. INPUT CONVEYOR
# ============================================================

cube(
    "INPUT_CONVEYOR",
    (-5.2, 1, 1.0),
    (2.7, 1.0, 0.25),
    MAT_BLACK,
    bevel=0.10,
    collection=COL_CONVEYOR
)



for y in (0.90, 1.10):

    cube(
        "INPUT_CONVEYOR_RAIL",
        (-5.2, y, 1.40),
        (2.7, 0.06, 0.15),
        MAT_STEEL,
        collection=COL_CONVEYOR
    )



for x in (-7.5, -6.5, -5.5, -4.5, -3.5):

    roller = cylinder(
        "INPUT_ROLLER",
        (x, 1, 1.32),
        0.22,
        1.8,
        MAT_STEEL,
        vertices=32,
        collection=COL_CONVEYOR
    )

    roller.rotation_euler[0] = math.radians(90)



# ============================================================
# 26. OUTPUT CONVEYOR
# ============================================================

cube(
    "OUTPUT_CONVEYOR",
    (5.2, 1, 1.0),
    (2.7, 1.0, 0.25),
    MAT_BLACK,
    bevel=0.10,
    collection=COL_CONVEYOR
)



for y in (0.90, 1.10):

    cube(
        "OUTPUT_CONVEYOR_RAIL",
        (5.2, y, 1.40),
        (2.7, 0.06, 0.15),
        MAT_STEEL,
        collection=COL_CONVEYOR
    )



for x in (3.0, 4.0, 5.0, 6.0, 7.0):

    roller = cylinder(
        "OUTPUT_ROLLER",
        (x, 1, 1.32),
        0.22,
        1.8,
        MAT_STEEL,
        vertices=32,
        collection=COL_CONVEYOR
    )

    roller.rotation_euler[0] = math.radians(90)



# ============================================================
# 27. RAW MATERIAL BAGS
# ============================================================

def create_bag(x, y):

    bag = cube(
        "RAW_MATERIAL_BAG",
        (x, y, 1.25),
        (0.50, 0.50, 0.65),
        MAT_BAG,
        bevel=0.12,
        collection=COL_FACTORY
    )

    text_object(
        "RAW_LABEL",
        "RAW",
        (x, y - 0.52, 1.25),
        0.14,
        MAT_BLACK
    )

    return bag



for x in (-9.0, -7.8, -6.6):

    for y in (4.0, 5.3):

        create_bag(x, y)



# ============================================================
# 28. PALLET
# ============================================================

cube(
    "PALLET",
    (-8.0, 4.7, 0.35),
    (1.7, 1.3, 0.15),
    MAT_WOOD,
    bevel=0.05,
    collection=COL_FACTORY
)



for x in (-9.0, -8.0, -7.0):

    cube(
        "PALLET_SUPPORT",
        (x, 4.7, 0.58),
        (0.12, 1.15, 0.10),
        MAT_WOOD,
        collection=COL_FACTORY
    )



# ============================================================
# 29. FINISHED PRODUCTS
# ============================================================

for i in range(6):

    x = 5.3 + (i % 3) * 1.15

    y = 3.4 + (i // 3) * 1.15

    cube(
        "FINISHED_PRODUCT_BOX",
        (x, y, 0.75),
        (0.48, 0.48, 0.60),
        MAT_WOOD,
        bevel=0.05,
        collection=COL_FACTORY
    )



# ============================================================
# 30. IoT CONTROL CABINET
# ============================================================

cube(
    "IOT_CONTROL_CABINET",
    (9.0, 4.0, 3.0),
    (1.45, 0.50, 2.50),
    MAT_BLACK,
    bevel=0.15,
    collection=COL_IOT
)



cube(
    "PLC_PANEL",
    (9.0, 3.46, 3.55),
    (1.05, 0.04, 0.85),
    MAT_BLUE,
    bevel=0.05,
    collection=COL_IOT
)



text_object(
    "PLC_TEXT",
    "PLC / IoT",
    (9.0, 3.36, 3.55),
    0.22,
    MAT_WHITE
)



# ============================================================
# 31. IoT GATEWAY
# ============================================================

gateway = cube(
    "IOT_GATEWAY",
    (9.0, 4.0, 6.2),
    (1.1, 0.45, 0.55),
    MAT_BLUE,
    bevel=0.08,
    collection=COL_IOT
)



text_object(
    "IOT_GATEWAY_LABEL",
    "MQTT IoT GATEWAY",
    (9.0, 3.50, 6.2),
    0.18,
    MAT_WHITE
)



# ============================================================
# 32. DIGITAL TWIN DISPLAY
# ============================================================

cube(
    "DIGITAL_TWIN_FRAME",
    (8.0, 2.25, 5.0),
    (2.8, 0.16, 1.75),
    MAT_BLACK,
    bevel=0.12,
    collection=COL_AI
)



digital_display = cube(
    "DIGITAL_TWIN_DISPLAY",
    (8.0, 2.05, 5.0),
    (2.55, 0.035, 1.48),
    MAT_BLUE,
    bevel=0.04,
    collection=COL_AI
)



# ============================================================
# 33. DIGITAL TWIN DASHBOARD
# ============================================================

dashboard_title = text_object(
    "DASHBOARD_TITLE",
    "AI DIGITAL TWIN",
    (8.0, 1.94, 5.95),
    0.28,
    MAT_WHITE
)



dashboard_machine = text_object(
    "DASHBOARD_MACHINE",
    "MACHINE: BLENDER-01",
    (8.0, 1.94, 5.62),
    0.17,
    MAT_WHITE
)



dashboard_status = text_object(
    "DASHBOARD_STATUS",
    "STATUS: RUNNING",
    (8.0, 1.94, 5.32),
    0.19,
    MAT_GREEN
)



dashboard_rpm = text_object(
    "DASHBOARD_RPM",
    "RPM: 1450",
    (8.0, 1.94, 5.00),
    0.18,
    MAT_GREEN
)



dashboard_temp = text_object(
    "DASHBOARD_TEMP",
    "TEMP: 42.0 C",
    (8.0, 1.94, 4.70),
    0.18,
    MAT_GREEN
)



dashboard_vibration = text_object(
    "DASHBOARD_VIB",
    "VIBRATION: 0.8",
    (8.0, 1.94, 4.40),
    0.18,
    MAT_GREEN
)



dashboard_pressure = text_object(
    "DASHBOARD_PRESSURE",
    "PRESSURE: 2.1 bar",
    (8.0, 1.94, 4.10),
    0.17,
    MAT_WHITE
)



dashboard_power = text_object(
    "DASHBOARD_POWER",
    "POWER: 4.8 kW",
    (8.0, 1.94, 3.80),
    0.17,
    MAT_ORANGE
)



# ============================================================
# 34. AI HEALTH PANEL
# ============================================================

cube(
    "AI_HEALTH_FRAME",
    (8.0, 2.05, 2.45),
    (2.55, 0.04, 0.45),
    MAT_BLACK,
    bevel=0.04,
    collection=COL_AI
)



health_text = text_object(
    "AI_HEALTH_TEXT",
    "AI HEALTH: 98%",
    (8.0, 1.96, 2.52),
    0.25,
    MAT_GREEN
)



# ============================================================
# 35. ANOMALY
# ============================================================

anomaly_text = text_object(
    "AI_ANOMALY_TEXT",
    "AI STATUS: NORMAL",
    (8.0, 1.96, 2.20),
    0.20,
    MAT_GREEN
)



# ============================================================
# 36. PREDICTIVE MAINTENANCE
# ============================================================

maintenance_text = text_object(
    "PREDICTIVE_MAINTENANCE",
    "FAILURE RISK: 2%",
    (8.0, 1.96, 1.90),
    0.18,
    MAT_GREEN
)



rul_text = text_object(
    "RUL_TEXT",
    "PREDICTED RUL: 72 H",
    (8.0, 1.96, 1.62),
    0.17,
    MAT_WHITE
)



# ============================================================
# 37. OPERATOR DESK
# ============================================================

cube(
    "OPERATOR_DESK",
    (9, -1.5, 1.2),
    (2.0, 0.85, 0.15),
    MAT_BLACK,
    bevel=0.06,
    collection=COL_FACTORY
)



for x in (7.5, 10.5):

    cube(
        "DESK_LEG",
        (x, -1.5, 0.6),
        (0.12, 0.12, 0.6),
        MAT_STEEL,
        collection=COL_FACTORY
    )



cube(
    "OPERATOR_MONITOR",
    (9, -2.15, 2.15),
    (1.25, 0.08, 0.75),
    MAT_BLACK,
    bevel=0.06,
    collection=COL_FACTORY
)



cube(
    "OPERATOR_SCREEN",
    (9, -2.25, 2.15),
    (1.05, 0.025, 0.55),
    MAT_CYAN,
    collection=COL_FACTORY
)



text_object(
    "OPERATOR_TEXT",
    "FACTORY CONTROL",
    (9, -2.32, 2.15),
    0.18,
    MAT_WHITE
)



# ============================================================
# 38. EMERGENCY STOP
# ============================================================

cube(
    "EMERGENCY_BOX",
    (11.0, 0.0, 2.0),
    (0.55, 0.38, 0.72),
    MAT_YELLOW,
    bevel=0.08,
    collection=COL_SAFETY
)



emergency_button = cylinder(
    "EMERGENCY_BUTTON",
    (11.0, -0.43, 2.15),
    0.18,
    0.12,
    MAT_RED,
    collection=COL_SAFETY
)

emergency_button.rotation_euler[0] = math.radians(90)



text_object(
    "EMERGENCY_LABEL",
    "EMERGENCY STOP",
    (11, -0.48, 1.62),
    0.14,
    MAT_RED
)



# ============================================================
# 39. ALARM TOWER
# ============================================================

cylinder(
    "ALARM_POLE",
    (11, 2, 4.0),
    0.12,
    3.0,
    MAT_BLACK,
    collection=COL_SAFETY
)



alarm_red = cylinder(
    "ALARM_RED",
    (11, 2, 5.4),
    0.25,
    0.35,
    MAT_RED,
    collection=COL_SAFETY
)



alarm_orange = cylinder(
    "ALARM_ORANGE",
    (11, 2, 4.9),
    0.25,
    0.35,
    MAT_ORANGE,
    collection=COL_SAFETY
)



alarm_green = cylinder(
    "ALARM_GREEN",
    (11, 2, 4.4),
    0.25,
    0.35,
    MAT_GREEN,
    collection=COL_SAFETY
)



# ============================================================
# 40. AI SERVER RACK
# ============================================================

cube(
    "AI_SERVER_RACK",
    (11, -5, 2.7),
    (1.3, 0.75, 2.7),
    MAT_BLACK,
    bevel=0.10,
    collection=COL_AI
)



for z in (1.3, 2.1, 2.9, 3.7):

    cube(
        "SERVER_UNIT",
        (11, -5.76, z),
        (0.95, 0.03, 0.25),
        MAT_STEEL_DARK,
        collection=COL_AI
    )

    sphere(
        "SERVER_LED",
        (11.72, -5.82, z),
        (0.045, 0.045, 0.045),
        MAT_GREEN,
        collection=COL_AI
    )



text_object(
    "AI_SERVER_LABEL",
    "AI / DIGITAL TWIN SERVER",
    (11, -5.85, 4.35),
    0.19,
    MAT_CYAN
)



# ============================================================
# 41. KPI BOARD
# ============================================================

cube(
    "KPI_BOARD",
    (-7, 8.75, 5.6),
    (3.6, 0.13, 1.7),
    MAT_BLACK,
    bevel=0.08,
    collection=COL_AI
)



cube(
    "KPI_SCREEN",
    (-7, 8.58, 5.6),
    (3.25, 0.035, 1.40),
    MAT_BLUE,
    bevel=0.04,
    collection=COL_AI
)



text_object(
    "KPI_TITLE",
    "FACTORY KPI",
    (-7, 8.48, 6.35),
    0.28,
    MAT_WHITE
)



kpi_oee = text_object(
    "KPI_OEE",
    "OEE: 86%",
    (-7, 8.47, 5.92),
    0.22,
    MAT_GREEN
)



kpi_availability = text_object(
    "KPI_AVAILABILITY",
    "AVAILABILITY: 94%",
    (-7, 8.47, 5.58),
    0.18,
    MAT_WHITE
)



kpi_quality = text_object(
    "KPI_QUALITY",
    "QUALITY: 98%",
    (-7, 8.47, 5.25),
    0.18,
    MAT_WHITE
)



kpi_production = text_object(
    "KPI_PRODUCTION",
    "PRODUCTION: 120/hr",
    (-7, 8.47, 4.92),
    0.18,
    MAT_WHITE
)



# ============================================================
# 42. IoT CONNECTION LINES
# ============================================================

beam_between(
    "IOT_CABLE_TEMP",
    (1.75, 1.25, 3.8),
    (8.0, 3.8, 6.2),
    0.025,
    MAT_RED,
    COL_IOT
)



beam_between(
    "IOT_CABLE_VIB",
    (-1.75, 1.15, 3.2),
    (8.0, 3.8, 6.2),
    0.025,
    MAT_BLUE,
    COL_IOT
)



beam_between(
    "IOT_CABLE_RPM",
    (3.0, 1.85, 3.55),
    (8.0, 3.8, 6.2),
    0.025,
    MAT_GREEN,
    COL_IOT
)



beam_between(
    "IOT_CABLE_POWER",
    (3.4, 0.35, 2.5),
    (8.0, 3.8, 6.2),
    0.025,
    MAT_ORANGE,
    COL_IOT
)



# ============================================================
# 43. PIPE NETWORK
# ============================================================

beam_between(
    "PIPE_VERTICAL",
    (-1.8, 1, 4.5),
    (-1.8, 1, 7),
    0.09,
    MAT_CYAN,
    COL_FACTORY
)



beam_between(
    "PIPE_HORIZONTAL",
    (-1.8, 1, 7),
    (6, 1, 7),
    0.09,
    MAT_CYAN,
    COL_FACTORY
)



beam_between(
    "PIPE_DOWN",
    (6, 1, 7),
    (6, 4, 7),
    0.09,
    MAT_CYAN,
    COL_FACTORY
)



# ============================================================
# 44. SAFETY BARRIERS
# ============================================================

for x in (-3.2, 3.2):

    for y in (-1.5, 4.2):

        cylinder(
            "SAFETY_POLE",
            (x, y, 1.0),
            0.08,
            2.0,
            MAT_YELLOW,
            collection=COL_SAFETY
        )



beam_between(
    "SAFETY_RAIL_FRONT",
    (-3.2, -1.5, 1.55),
    (3.2, -1.5, 1.55),
    0.055,
    MAT_YELLOW,
    COL_SAFETY
)



beam_between(
    "SAFETY_RAIL_BACK",
    (-3.2, 4.2, 1.55),
    (3.2, 4.2, 1.55),
    0.055,
    MAT_YELLOW,
    COL_SAFETY
)



# ============================================================
# 45. SAFETY FLOOR MARKINGS
# ============================================================

for x in [
    -3.0,
    -2.4,
    -1.8,
    -1.2,
    -0.6,
    0,
    0.6,
    1.2,
    1.8,
    2.4,
    3.0
]:

    cube(
        "SAFETY_STRIPE",
        (x, -1.9, 0.035),
        (0.15, 0.45, 0.012),
        MAT_YELLOW,
        collection=COL_SAFETY
    )



# ============================================================
# 46. MAINTENANCE WORKBENCH
# ============================================================

cube(
    "MAINTENANCE_TABLE",
    (-10, -5, 1.2),
    (2.0, 0.8, 0.15),
    MAT_WOOD,
    bevel=0.06,
    collection=COL_FACTORY
)



for x in (-11.5, -8.5):

    cube(
        "MAINTENANCE_LEG",
        (x, -5, 0.6),
        (0.12, 0.12, 0.6),
        MAT_STEEL,
        collection=COL_FACTORY
    )



text_object(
    "MAINTENANCE_LABEL",
    "MAINTENANCE",
    (-10, -5.85, 1.35),
    0.24,
    MAT_YELLOW
)



# ============================================================
# 47. DIGITAL TWIN STATUS
# ============================================================

status_light = sphere(
    "DIGITAL_TWIN_STATUS_LIGHT",
    (7.3, 3.3, 7.0),
    (0.25, 0.25, 0.25),
    MAT_GREEN,
    collection=COL_AI
)

status_light["status"] = "CONNECTED"



connected_label = text_object(
    "CONNECTED_LABEL",
    "DIGITAL TWIN CONNECTED",
    (7.3, 3.0, 7.0),
    0.18,
    MAT_GREEN
)



# ============================================================
# 48. AI MODEL INFORMATION PANEL
# ============================================================

cube(
    "AI_MODEL_PANEL",
    (-8, -7, 3.0),
    (2.5, 0.12, 1.5),
    MAT_BLACK,
    bevel=0.08,
    collection=COL_AI
)



text_object(
    "AI_MODEL_TITLE",
    "AI MONITORING ENGINE",
    (-8, -7.15, 4.05),
    0.22,
    MAT_CYAN
)



text_object(
    "AI_MODEL_1",
    "ANOMALY DETECTION",
    (-8, -7.15, 3.65),
    0.18,
    MAT_WHITE
)



text_object(
    "AI_MODEL_2",
    "PREDICTIVE MAINTENANCE",
    (-8, -7.15, 3.30),
    0.17,
    MAT_WHITE
)



text_object(
    "AI_MODEL_3",
    "FAILURE PREDICTION",
    (-8, -7.15, 2.95),
    0.17,
    MAT_WHITE
)



text_object(
    "AI_MODEL_4",
    "REAL-TIME ANALYTICS",
    (-8, -7.15, 2.60),
    0.17,
    MAT_WHITE
)



# ============================================================
# 49. CAMERA
# ============================================================

bpy.ops.object.camera_add(
    location=(21, -23, 15)
)

camera = bpy.context.object

camera.name = "MAIN_CAMERA"

bpy.context.scene.camera = camera



def point_camera(camera_obj, target):

    direction = (
        Vector(target) -
        camera_obj.location
    )

    camera_obj.rotation_euler = (
        direction.to_track_quat(
            '-Z',
            'Y'
        ).to_euler()
    )



point_camera(
    camera,
    (0, 1, 3.5)
)

camera.data.lens = 48
camera.data.clip_start = 0.1
camera.data.clip_end = 500



# ============================================================
# 50. FACE ALL TEXT TOWARD CAMERA
# ============================================================

def orient_text_to_camera():

    for obj in TEXT_OBJECTS:

        if obj is None:
            continue

        direction = (
            camera.location -
            obj.location
        )

        if direction.length > 0:

            obj.rotation_mode = 'QUATERNION'

            obj.rotation_quaternion = (
                direction.to_track_quat(
                    'Z',
                    'Y'
                )
            )



orient_text_to_camera()



# ============================================================
# 51. LIGHTING
# ============================================================

for x in (-10, -5, 0, 5, 10):

    for y in (-6, 2, 8):

        bpy.ops.object.light_add(
            type='AREA',
            location=(x, y, 9)
        )

        light = bpy.context.object

        light.name = "FACTORY_AREA_LIGHT"

        light.data.energy = 700

        light.data.shape = 'RECTANGLE'

        light.data.size = 4

        light.data.size_y = 2

        light.rotation_euler = (
            0,
            0,
            0
        )



# ============================================================
# 52. CEILING LED HOUSINGS
# ============================================================

for x in (-9, -3, 3, 9):

    for y in (-5, 3):

        cube(
            "CEILING_LED",
            (x, y, 9.35),
            (1.5, 0.45, 0.08),
            MAT_WHITE,
            bevel=0.04,
            collection=COL_FACTORY
        )



# ============================================================
# 53. WORLD
# ============================================================

scene = bpy.context.scene

world = scene.world

if world is None:

    world = bpy.data.worlds.new(
        "SMART_FACTORY_WORLD"
    )

    scene.world = world



world.use_nodes = True

background = world.node_tree.nodes.get(
    "Background"
)

if background:

    background.inputs["Color"].default_value = (
        0.008,
        0.012,
        0.020,
        1
    )

    background.inputs["Strength"].default_value = 0.28



# ============================================================
# 54. RENDER SETTINGS  (FIXED FOR 5.2 LTS - SEE NOTE BELOW)
# ============================================================

available_engines = [
    item.identifier
    for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items
]

if "BLENDER_EEVEE_NEXT" in available_engines:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
elif "BLENDER_EEVEE" in available_engines:
    scene.render.engine = "BLENDER_EEVEE"
elif "CYCLES" in available_engines:
    scene.render.engine = "CYCLES"
else:
    scene.render.engine = available_engines[0]

print("Using render engine:", scene.render.engine)
print("Available engines were:", available_engines)

scene.render.resolution_x = 1600
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100

scene.render.image_settings.file_format = 'PNG'

scene.render.film_transparent = False



# ============================================================
# 55. COLOR MANAGEMENT
# ============================================================

try:

    scene.view_settings.look = (
        'AgX - Medium High Contrast'
    )

except Exception:

    print(
        "AgX Medium High Contrast unavailable."
    )



# ============================================================
# 56. DIGITAL TWIN PROJECT DATA
# ============================================================

scene["PROJECT_NAME"] = (
    "AI Powered Smart Factory Digital Twin"
)

scene["PROJECT_TYPE"] = (
    "MSME Smart Manufacturing"
)

scene["MACHINE_ID"] = "BLENDER-01"

scene["IOT_PROTOCOL"] = "MQTT"

scene["AI_ENGINE"] = (
    "Anomaly Detection + Predictive Maintenance"
)

scene["DIGITAL_TWIN_STATUS"] = "CONNECTED"

scene["FACTORY_STATUS"] = "RUNNING"



# ============================================================
# 57. MACHINE PARAMETERS
# ============================================================

scene["RPM"] = 1450.0
scene["TEMPERATURE"] = 42.0
scene["VIBRATION"] = 0.8
scene["PRESSURE"] = 2.1
scene["POWER"] = 4.8
scene["HEALTH"] = 98.0
scene["FAILURE_RISK"] = 2.0
scene["RUL_HOURS"] = 72.0
scene["ANOMALY_SCORE"] = 0.02



# ============================================================
# 58. FACTORY KPI
# ============================================================

scene["OEE"] = 86.0
scene["AVAILABILITY"] = 94.0
scene["QUALITY"] = 98.0
scene["PRODUCTION_RATE"] = 120.0



# ============================================================
# 59. VESSEL DIGITAL TWIN PROPERTIES
# ============================================================

vessel["machine_id"] = "BLENDER-01"

vessel["machine_type"] = "Industrial Blender"

vessel["manufacturer"] = (
    "MSME Smart Factory"
)

vessel["rated_rpm"] = 1500

vessel["rated_power_kw"] = 5.5

vessel["temperature_limit_c"] = 70

vessel["vibration_limit_mm_s"] = 2.5

vessel["pressure_limit_bar"] = 4.0

vessel["iot_enabled"] = True

vessel["digital_twin_enabled"] = True

vessel["ai_monitoring"] = True

vessel["predictive_maintenance"] = True



# ============================================================
# 60. AI SIMULATION
# ============================================================

random.seed(42)



# ============================================================
# 61. AI ANOMALY ENGINE
# ============================================================

def ai_anomaly_engine(
    rpm,
    temperature,
    vibration,
    pressure,
    power
):

    score = 0.0

    if temperature > 50:

        score += (
            (temperature - 50) /
            25
        ) * 0.30

    if vibration > 1.2:

        score += (
            (vibration - 1.2) /
            3.0
        ) * 0.35

    rpm_deviation = abs(
        rpm - 1450
    )

    if rpm_deviation > 60:

        score += (
            rpm_deviation /
            500
        ) * 0.15

    if pressure > 3.0:

        score += (
            (pressure - 3.0) /
            2.0
        ) * 0.10

    if power > 5.5:

        score += (
            (power - 5.5) /
            3.0
        ) * 0.10

    score = min(
        max(score, 0.0),
        1.0
    )

    return score



# ============================================================
# 62. MACHINE HEALTH
# ============================================================

def calculate_health(anomaly_score):

    health = (
        100 -
        anomaly_score * 100
    )

    return max(
        0,
        min(
            100,
            health
        )
    )



# ============================================================
# 63. FAILURE RISK
# ============================================================

def calculate_failure_risk(
    anomaly_score,
    vibration,
    temperature
):

    risk = (
        anomaly_score * 70
        +
        max(
            0,
            vibration - 0.8
        ) * 7
        +
        max(
            0,
            temperature - 45
        ) * 1.2
    )

    return max(
        0,
        min(
            100,
            risk
        )
    )



# ============================================================
# 64. SENSOR SIMULATION
# ============================================================

def simulate_sensor_data(frame):

    t = frame / 25.0

    rpm = (
        1450
        +
        35 * math.sin(t)
        +
        12 * math.sin(t * 2.3)
    )

    temperature = (
        42
        +
        4 * math.sin(t * 0.65)
    )

    vibration = (
        0.8
        +
        0.18 * math.sin(t * 1.7)
    )

    pressure = (
        2.1
        +
        0.15 * math.sin(t * 0.8)
    )

    power = (
        4.8
        +
        0.25 * math.sin(t * 1.1)
    )

    cycle = frame % 400

    if 260 <= cycle <= 340:

        abnormal_progress = (
            cycle - 260
        ) / 80.0

        temperature += (
            18 *
            abnormal_progress
        )

        vibration += (
            1.8 *
            abnormal_progress
        )

        rpm -= (
            180 *
            abnormal_progress
        )

        power += (
            1.8 *
            abnormal_progress
        )

        pressure += (
            0.7 *
            abnormal_progress
        )

    if 341 <= cycle <= 380:

        recovery = (
            380 - cycle
        ) / 40.0

        temperature += (
            10 *
            recovery
        )

        vibration += (
            0.8 *
            recovery
        )

    return {
        "rpm": rpm,
        "temperature": temperature,
        "vibration": vibration,
        "pressure": pressure,
        "power": power
    }



# ============================================================
# 65. MATERIAL STATUS
# ============================================================

def set_material(obj, mat):

    if obj is None:
        return

    if not hasattr(
        obj.data,
        "materials"
    ):
        return

    obj.data.materials.clear()

    obj.data.materials.append(mat)



# ============================================================
# 66. UPDATE DIGITAL TWIN
# ============================================================

@persistent
def smart_factory_digital_twin_update(scene):

    frame = scene.frame_current

    data = simulate_sensor_data(
        frame
    )

    rpm = data["rpm"]
    temperature = data["temperature"]
    vibration = data["vibration"]
    pressure = data["pressure"]
    power = data["power"]

    anomaly_score = ai_anomaly_engine(
        rpm,
        temperature,
        vibration,
        pressure,
        power
    )

    health = calculate_health(
        anomaly_score
    )

    failure_risk = calculate_failure_risk(
        anomaly_score,
        vibration,
        temperature
    )

    rul = max(
        4,
        72 -
        failure_risk * 0.65
    )

    if anomaly_score < 0.25:

        status = "NORMAL"
        status_material = MAT_GREEN

    elif anomaly_score < 0.55:

        status = "WARNING"
        status_material = MAT_ORANGE

    else:

        status = "CRITICAL"
        status_material = MAT_RED

    scene["RPM"] = rpm
    scene["TEMPERATURE"] = temperature
    scene["VIBRATION"] = vibration
    scene["PRESSURE"] = pressure
    scene["POWER"] = power
    scene["HEALTH"] = health
    scene["FAILURE_RISK"] = failure_risk
    scene["RUL_HOURS"] = rul
    scene["ANOMALY_SCORE"] = anomaly_score
    scene["ANOMALY_STATUS"] = status

    temp_sensor["value"] = temperature
    vibration_sensor["value"] = vibration
    rpm_sensor["value"] = rpm
    pressure_sensor["value"] = pressure
    power_sensor["value"] = power

    if temperature < 50:
        set_material(temp_sensor, MAT_GREEN)
    elif temperature < 65:
        set_material(temp_sensor, MAT_ORANGE)
    else:
        set_material(temp_sensor, MAT_RED)

    if vibration < 1.2:
        set_material(vibration_sensor, MAT_GREEN)
    elif vibration < 2.5:
        set_material(vibration_sensor, MAT_ORANGE)
    else:
        set_material(vibration_sensor, MAT_RED)

    if rpm > 1380:
        set_material(rpm_sensor, MAT_GREEN)
    elif rpm > 1250:
        set_material(rpm_sensor, MAT_ORANGE)
    else:
        set_material(rpm_sensor, MAT_RED)

    if status == "NORMAL":
        set_material(vessel, MAT_STEEL)
    elif status == "WARNING":
        set_material(vessel, MAT_YELLOW)
    else:
        set_material(vessel, MAT_RED)

    update_text(dashboard_status, "STATUS: " + status)
    update_text(dashboard_rpm, f"RPM: {rpm:.0f}")
    update_text(dashboard_temp, f"TEMP: {temperature:.1f} C")
    update_text(dashboard_vibration, f"VIBRATION: {vibration:.2f}")
    update_text(dashboard_pressure, f"PRESSURE: {pressure:.2f} bar")
    update_text(dashboard_power, f"POWER: {power:.2f} kW")
    update_text(health_text, f"AI HEALTH: {health:.0f}%")
    update_text(anomaly_text, f"AI STATUS: {status}")
    update_text(maintenance_text, f"FAILURE RISK: {failure_risk:.0f}%")
    update_text(rul_text, f"PREDICTED RUL: {rul:.0f} H")

    for obj in (
        dashboard_status,
        anomaly_text,
        health_text,
        maintenance_text
    ):
        if obj:
            obj.data.materials.clear()
            obj.data.materials.append(status_material)

    if status == "NORMAL":
        set_material(alarm_green, MAT_GREEN)
        set_material(alarm_orange, MAT_BLACK)
        set_material(alarm_red, MAT_BLACK)
    elif status == "WARNING":
        set_material(alarm_green, MAT_BLACK)
        set_material(alarm_orange, MAT_ORANGE)
        set_material(alarm_red, MAT_BLACK)
    else:
        set_material(alarm_green, MAT_BLACK)
        set_material(alarm_orange, MAT_BLACK)
        set_material(alarm_red, MAT_RED)

    set_material(status_light, MAT_GREEN)

    vessel["current_rpm"] = rpm
    vessel["current_temperature_c"] = temperature
    vessel["current_vibration_mm_s"] = vibration
    vessel["current_pressure_bar"] = pressure
    vessel["current_power_kw"] = power
    vessel["machine_health_percent"] = health
    vessel["failure_risk_percent"] = failure_risk
    vessel["predicted_rul_hours"] = rul
    vessel["ai_anomaly_score"] = anomaly_score
    vessel["ai_status"] = status



# ============================================================
# 67. REGISTER DIGITAL TWIN ENGINE
# ============================================================

bpy.app.handlers.frame_change_post.append(
    smart_factory_digital_twin_update
)



# ============================================================
# 68. ANIMATION SETTINGS
# ============================================================

scene.frame_start = 1
scene.frame_end = 800
scene.render.fps = 25



# ============================================================
# 69. SAFE SHAFT ANIMATION (DRIVER BASED)
# ============================================================

mixing_shaft.rotation_mode = 'XYZ'

try:
    mixing_shaft.animation_data_clear()
except:
    pass

driver = mixing_shaft.driver_add(
    "rotation_euler",
    2
)

driver.driver.expression = (
    "frame * 0.251327"
)



# ============================================================
# 70. CAMERA SETTINGS
# ============================================================

scene.camera = camera

camera.data.lens = 48



# ============================================================
# 71. FILE PATHS
# ============================================================

documents_dir = os.path.join(
    os.path.expanduser("~"),
    "Documents"
)

os.makedirs(
    documents_dir,
    exist_ok=True
)

blend_path = os.path.join(
    documents_dir,
    "MSME_AI_Smart_Factory_Digital_Twin.blend"
)

render_path = os.path.join(
    documents_dir,
    "MSME_AI_Smart_Factory_Digital_Twin.png"
)

scene.render.filepath = render_path



# ============================================================
# 72. INITIAL DIGITAL TWIN UPDATE
# ============================================================

scene.frame_set(1)

smart_factory_digital_twin_update(
    scene
)



# ============================================================
# 73. SAVE BLENDER FILE
# ============================================================

print()
print("=" * 80)
print("SAVING DIGITAL TWIN PROJECT")
print("=" * 80)

try:

    bpy.ops.wm.save_as_mainfile(
        filepath=blend_path
    )

    print()
    print("BLENDER PROJECT SAVED")
    print(blend_path)
    print()

except Exception as e:

    print()
    print("SAVE ERROR")
    print(str(e))
    print()



# ============================================================
# 74. RENDER
# ============================================================

print("=" * 80)
print("RENDERING DIGITAL TWIN")
print("=" * 80)

try:

    scene.frame_set(1)

    scene.render.filepath = render_path

    bpy.ops.render.render(
        write_still=True
    )

    print()
    print("RENDER SAVED")
    print(render_path)
    print()

except Exception as e:

    print()
    print("RENDER ERROR")
    print(str(e))
    print()



# ============================================================
# 75. FINAL SAVE
# ============================================================

try:

    bpy.ops.wm.save_as_mainfile(
        filepath=blend_path
    )

    print()
    print("FINAL BLEND FILE SAVED")
    print(blend_path)

except Exception as e:

    print(
        "Final save warning:",
        str(e)
    )



# ============================================================
# 76. FINAL PROJECT INFORMATION
# ============================================================

print()
print("=" * 80)
print("AI POWERED SMART FACTORY DIGITAL TWIN COMPLETE")
print("=" * 80)
print()
print("PROJECT:")
print("AI Powered Smart Factory Digital Twin for MSME")
print()
print("MACHINE:")
print("BLENDER-01")
print()
print("IoT:")
print("MQTT ARCHITECTURE READY")
print()
print("AI:")
print("ANOMALY DETECTION ACTIVE")
print()
print("PREDICTIVE MAINTENANCE:")
print("ACTIVE")
print()
print("DIGITAL TWIN:")
print("ACTIVE")
print()
print("ANIMATION:")
print("DRIVER BASED - BLENDER 5.x SAFE")
print()
print("BLEND FILE:")
print(blend_path)
print()
print("RENDER:")
print(render_path)
print()
print("=" * 80)
print("DONE")
print("=" * 80)
