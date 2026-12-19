import ifcopenshell
import ifcopenshell.guid
import os

# ============================================================
# PARAMETERS
# ============================================================
BLD_W = 60.0
BLD_D = 33.0
FLOOR_H = 3.5
SLAB_T = 0.25
WALL_T = 0.25
COL_W = 0.5
COL_D = 0.5
PARAPET_H = 1.2

COL_X = [0.87, 14.2, 18.1, 22.1, 34.8, 41.0, 42.5, 43.7, 44.6, 46.3, 47.5, 60.87]
COL_Y = [0.87, 9.0, 16.1, 19.0, 28.1, 31.5, 33.8]

WIN_W = 1.2
WIN_H = 2.2
WIN_SILL = 1.0
WIN_X = [3.0, 5.0, 7.0, 9.0, 11.0, 13.0, 16.5, 18.5, 20.5, 22.5, 24.5, 26.5, 29.0, 31.0, 33.0, 35.0, 37.0, 39.0, 41.5, 43.5, 45.5, 47.5, 49.5, 51.5, 53.5, 55.5, 57.5]
WIN_Y = [3.0, 5.5, 8.0, 10.5, 13.0, 15.5, 18.5, 21.0, 23.5, 26.0, 28.5]

# ============================================================
# CREATE IFC FILE
# ============================================================
ifc = ifcopenshell.file(schema='IFC4')
guid = ifcopenshell.guid.new

# Project
project = ifc.createIfcProject(guid(), None, "WYTU Main Building", None, None, None, None, None, None)

# Units
length_unit = ifc.createIfcSIUnit(None, "LENGTHUNIT", None, "METRE")
area_unit = ifc.createIfcSIUnit(None, "AREAUNIT", None, "SQUARE_METRE")
volume_unit = ifc.createIfcSIUnit(None, "VOLUMEUNIT", None, "CUBIC_METRE")
unit_assignment = ifc.createIfcUnitAssignment([length_unit, area_unit, volume_unit])

# Geometric context
origin = ifc.createIfcCartesianPoint((0.0, 0.0, 0.0))
z_axis = ifc.createIfcDirection((0.0, 0.0, 1.0))
x_axis = ifc.createIfcDirection((1.0, 0.0, 0.0))
axis2pl3d = ifc.createIfcAxis2Placement3D(origin, z_axis, x_axis)
context = ifc.createIfcGeometricRepresentationContext(None, "Model", 3, 1.0e-5, axis2pl3d)
subcontext_body = ifc.createIfcGeometricRepresentationSubcontext("Body", "Model", None, None, None, None, context, None, "MODEL_VIEW", None)

# Site
site = ifc.createIfcSite(guid(), None, "Site", None, None, None, None, "ELEMENT", None, None, None, None, None)
ifc.createIfcRelAggregates(guid(), None, None, None, project, [site])

# Building
building = ifc.createIfcBuilding(guid(), None, "WYTU Main Building", None, None, None, None, None, "ELEMENT", None, None, None)
ifc.createIfcRelAggregates(guid(), None, None, None, site, [building])

# Storeys
elevations = [0.0, 3.5, 7.0, 10.5]
names = ["Ground Floor", "First Floor", "Second Floor", "Roof"]
storeys = {}
for name, elev in zip(names, elevations):
    storey = ifc.createIfcBuildingStorey(guid(), None, name, None, None, None, None, str(elev), "ELEMENT", None)
    storeys[name] = storey
    ifc.createIfcRelAggregates(guid(), None, None, None, building, [storey])

# Local placements for storeys
storey_placements = {}
for name, elev in zip(names, elevations):
    point = ifc.createIfcCartesianPoint((0.0, 0.0, elev))
    z_dir = ifc.createIfcDirection((0.0, 0.0, 1.0))
    x_dir = ifc.createIfcDirection((1.0, 0.0, 0.0))
    axis = ifc.createIfcAxis2Placement3D(point, z_dir, x_dir)
    placement = ifc.createIfcLocalPlacement(None, axis)
    storey_placements[name] = placement

# Helper: create wall with windows (returns wall element)
def create_wall_with_openings(ifc, name, width, depth, height, location, window_positions, axis, storey_name, placement):
    # Create wall solid
    wall_solid = ifc.createIfcExtrudedAreaSolid(
        ifc.createIfcRectangleProfileDef("AREA", None, None, width if axis=='X' else depth),
        ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        height
    )
    
    # Create window opening solids and subtract
    # For simplicity, create wall as a single solid and add opening elements separately
    wall_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [wall_solid])
    wall_product_repr = ifc.createIfcProductDefinitionShape(None, None, [wall_repr])
    
    wall = ifc.createIfcWallStandardCase(
        guid(), None, name, None, None,
        placement,  # Object placement
        wall_product_repr,  # Representation
        None,  # Tag
        None
    )
    
    # Assign to storey
    ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [wall], storeys[storey_name])
    
    # Add window openings as IfcOpeningElement
    for i, pos in enumerate(window_positions):
        if axis == 'X':
            opening_loc = (pos, -WALL_T/2 - 0.05, WIN_SILL)
        else:
            opening_loc = (-WALL_T/2 - 0.05, pos, WIN_SILL)
        
        opening_point = ifc.createIfcCartesianPoint(opening_loc)
        opening_axis = ifc.createIfcAxis2Placement3D(opening_point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
        opening_placement = ifc.createIfcLocalPlacement(placement, opening_axis)
        
        opening_solid = ifc.createIfcExtrudedAreaSolid(
            ifc.createIfcRectangleProfileDef("AREA", None, None, WIN_W),
            opening_axis,
            ifc.createIfcDirection((1.0, 0.0, 0.0)) if axis=='X' else ifc.createIfcDirection((0.0, 1.0, 0.0)),
            depth + 0.1
        )
        opening_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [opening_solid])
        opening_product_repr = ifc.createIfcProductDefinitionShape(None, None, [opening_repr])
        
        opening = ifc.createIfcOpeningElement(
            guid(), None, f"{name}_Opening_{i}", None, None,
            opening_placement,
            opening_product_repr,
            None,
            "OPENING"
        )
        ifc.createIfcRelVoidsElement(guid(), None, None, None, wall, opening)
    
    return wall

# Helper: create simple slab
def create_slab(ifc, name, width, depth, thickness, elevation, storey_name):
    slab_solid = ifc.createIfcExtrudedAreaSolid(
        ifc.createIfcRectangleProfileDef("AREA", None, None, width, depth),
        ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        thickness
    )
    slab_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [slab_solid])
    slab_product_repr = ifc.createIfcProductDefinitionShape(None, None, [slab_repr])
    
    slab_point = ifc.createIfcCartesianPoint((0.0, 0.0, elevation))
    slab_axis = ifc.createIfcAxis2Placement3D(slab_point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
    slab_placement = ifc.createIfcLocalPlacement(None, slab_axis)
    
    slab = ifc.createIfcSlab(
        guid(), None, name, None, None,
        slab_placement,
        slab_product_repr,
        None,
        None if storey_name != "Roof" else None
    )
    ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [slab], storeys[storey_name])
    return slab

# Helper: create column
def create_column(ifc, name, x, y, z_base, height, storey_name):
    col_solid = ifc.createIfcExtrudedAreaSolid(
        ifc.createIfcRectangleProfileDef("AREA", None, None, COL_W, COL_D),
        ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        height
    )
    col_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [col_solid])
    col_product_repr = ifc.createIfcProductDefinitionShape(None, None, [col_repr])
    
    col_point = ifc.createIfcCartesianPoint((x, y, z_base))
    col_axis = ifc.createIfcAxis2Placement3D(col_point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
    col_placement = ifc.createIfcLocalPlacement(None, col_axis)
    
    col = ifc.createIfcColumn(
        guid(), None, name, None, None,
        col_placement,
        col_product_repr,
        None,
        None
    )
    ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [col], storeys[storey_name])
    return col

# ============================================================
# BUILD MODEL
# ============================================================
wall_h = FLOOR_H - SLAB_T

# Ground Floor
storey_name = "Ground Floor"
placement = storey_placements[storey_name]

# Columns
for x in COL_X:
    for y in COL_Y:
        create_column(ifc, f"Column_{x:.2f}_{y:.2f}_GF", x, y, 0.0, FLOOR_H, storey_name)

# Slab
create_slab(ifc, "Slab_GF", BLD_W, BLD_D, SLAB_T, 0.0, storey_name)

# External walls
create_wall_with_openings(ifc, "FrontWall_GF", BLD_W, WALL_T, wall_h, (BLD_W/2, 0.0, SLAB_T), WIN_X, 'X', storey_name, placement)
create_wall_with_openings(ifc, "RearWall_GF", BLD_W, WALL_T, wall_h, (BLD_W/2, BLD_D, SLAB_T), WIN_X, 'X', storey_name, placement)
create_wall_with_openings(ifc, "LeftWall_GF", WALL_T, BLD_D, wall_h, (0.0, BLD_D/2, SLAB_T), WIN_Y, 'Y', storey_name, placement)
create_wall_with_openings(ifc, "RightWall_GF", WALL_T, BLD_D, wall_h, (BLD_W, BLD_D/2, SLAB_T), WIN_Y, 'Y', storey_name, placement)

# Interior walls (simplified - no openings)
for wall_name, loc, size in [
    ("CorrWall1_GF", (BLD_W/2, 10.0, SLAB_T), (BLD_W - 4.0, 0.15, wall_h)),
    ("CorrWall2_GF", (BLD_W/2, 23.0, SLAB_T), (BLD_W - 4.0, 0.15, wall_h)),
    ("CrossCorr1_GF", (15.0, 16.5, SLAB_T), (0.15, 13.0, wall_h)),
    ("CrossCorr2_GF", (45.0, 16.5, SLAB_T), (0.15, 13.0, wall_h)),
]:
    # Create simple wall solid
    wall_solid = ifc.createIfcExtrudedAreaSolid(
        ifc.createIfcRectangleProfileDef("AREA", None, None, size[0], size[1]),
        ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        size[2]
    )
    wall_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [wall_solid])
    wall_product_repr = ifc.createIfcProductDefinitionShape(None, None, [wall_repr])
    
    point = ifc.createIfcCartesianPoint((loc[0] - size[0]/2, loc[1] - size[1]/2, loc[2]))
    axis = ifc.createIfcAxis2Placement3D(point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
    placement = ifc.createIfcLocalPlacement(placement, axis)
    
    wall = ifc.createIfcWallStandardCase(
        guid(), None, wall_name, None, None,
        placement, wall_product_repr, None, None
    )
    ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [wall], storeys[storey_name])

# Canopy
canopy_solid = ifc.createIfcExtrudedAreaSolid(
    ifc.createIfcRectangleProfileDef("AREA", None, None, 8.0, 3.5),
    ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
    ifc.createIfcDirection((0.0, 0.0, 1.0)),
    0.3
)
canopy_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [canopy_solid])
canopy_product_repr = ifc.createIfcProductDefinitionShape(None, None, [canopy_repr])
canopy_point = ifc.createIfcCartesianPoint((26.0 + 4.0, -3.5 + 1.75, 3.0 + 0.15))
canopy_axis = ifc.createIfcAxis2Placement3D(canopy_point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
canopy_placement = ifc.createIfcLocalPlacement(None, canopy_axis)
canopy = ifc.createIfcCovering(
    guid(), None, "Canopy_GF", None, None,
    canopy_placement, canopy_product_repr, None, None
)
ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [canopy], storeys[storey_name])

# Canopy columns
for cx, cy in [(26.0, -3.5), (33.7, -3.5)]:
    create_column(ifc, f"CanopyCol_{cx}_{cy}_GF", cx, cy, 0.0, 3.0, storey_name)

# Stairs
stair_w, stair_d = 2.5, 4.0
for stair_name, x, y in [("Stair1", 12.0, 10.0), ("Stair2", 45.5, 10.0)]:
    for floor in range(4):
        z = floor * FLOOR_H + SLAB_T
        stair_solid = ifc.createIfcExtrudedAreaSolid(
            ifc.createIfcRectangleProfileDef("AREA", None, None, stair_w, stair_d),
            ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
            ifc.createIfcDirection((0.0, 0.0, 1.0)),
            SLAB_T
        )
        stair_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [stair_solid])
        stair_product_repr = ifc.createIfcProductDefinitionShape(None, None, [stair_repr])
        stair_point = ifc.createIfcCartesianPoint((x + stair_w/2, y + stair_d/2, z))
        stair_axis = ifc.createIfcAxis2Placement3D(stair_point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
        stair_placement = ifc.createIfcLocalPlacement(None, stair_axis)
        stair = ifc.createIfcStairFlight(
            guid(), None, f"{stair_name}_F{floor}_GF", None, None,
            stair_placement, stair_product_repr, None, None
        )
        ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [stair], storeys[storey_name])
    
    # Stair walls
    for wx, wy, ww, wd in [
        (x + stair_w/2, y + stair_d + WALL_T/2, stair_w, WALL_T),
        (x + WALL_T/2, y + stair_d/2, WALL_T, stair_d),
    ]:
        wall_solid = ifc.createIfcExtrudedAreaSolid(
            ifc.createIfcRectangleProfileDef("AREA", None, None, ww, wd),
            ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
            ifc.createIfcDirection((0.0, 0.0, 1.0)),
            3*FLOOR_H + PARAPET_H
        )
        wall_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [wall_solid])
        wall_product_repr = ifc.createIfcProductDefinitionShape(None, None, [wall_repr])
        wall_point = ifc.createIfcCartesianPoint((wx - ww/2, wy - wd/2, 0.0))
        wall_axis = ifc.createIfcAxis2Placement3D(wall_point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
        wall_placement = ifc.createIfcLocalPlacement(placement, wall_axis)
        wall = ifc.createIfcWallStandardCase(
            guid(), None, f"{stair_name}_Wall_{wx}_{wy}_GF", None, None,
            wall_placement, wall_product_repr, None, None
        )
        ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [wall], storeys[storey_name])

# First Floor
storey_name = "First Floor"
placement = storey_placements[storey_name]
z_base = FLOOR_H

for x in COL_X:
    for y in COL_Y:
        create_column(ifc, f"Column_{x:.2f}_{y:.2f}_F1", x, y, z_base, FLOOR_H, storey_name)

create_slab(ifc, "Slab_F1", BLD_W, BLD_D, SLAB_T, z_base, storey_name)

create_wall_with_openings(ifc, "FrontWall_F1", BLD_W, WALL_T, wall_h, (BLD_W/2, 0.0, z_base + SLAB_T), WIN_X, 'X', storey_name, placement)
create_wall_with_openings(ifc, "RearWall_F1", BLD_W, WALL_T, wall_h, (BLD_W/2, BLD_D, z_base + SLAB_T), WIN_X, 'X', storey_name, placement)
create_wall_with_openings(ifc, "LeftWall_F1", WALL_T, BLD_D, wall_h, (0.0, BLD_D/2, z_base + SLAB_T), WIN_Y, 'Y', storey_name, placement)
create_wall_with_openings(ifc, "RightWall_F1", WALL_T, BLD_D, wall_h, (BLD_W, BLD_D/2, z_base + SLAB_T), WIN_Y, 'Y', storey_name, placement)

for wall_name, loc, size in [
    ("CorrWall1_F1", (BLD_W/2, 10.0, z_base + SLAB_T), (BLD_W - 4.0, 0.15, wall_h)),
    ("CorrWall2_F1", (BLD_W/2, 23.0, z_base + SLAB_T), (BLD_W - 4.0, 0.15, wall_h)),
    ("CrossCorr1_F1", (15.0, 16.5, z_base + SLAB_T), (0.15, 13.0, wall_h)),
    ("CrossCorr2_F1", (45.0, 16.5, z_base + SLAB_T), (0.15, 13.0, wall_h)),
]:
    wall_solid = ifc.createIfcExtrudedAreaSolid(
        ifc.createIfcRectangleProfileDef("AREA", None, None, size[0], size[1]),
        ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        size[2]
    )
    wall_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [wall_solid])
    wall_product_repr = ifc.createIfcProductDefinitionShape(None, None, [wall_repr])
    point = ifc.createIfcCartesianPoint((loc[0] - size[0]/2, loc[1] - size[1]/2, loc[2]))
    axis = ifc.createIfcAxis2Placement3D(point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
    wall_placement = ifc.createIfcLocalPlacement(placement, axis)
    wall = ifc.createIfcWallStandardCase(
        guid(), None, wall_name, None, None,
        wall_placement, wall_product_repr, None, None
    )
    ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [wall], storeys[storey_name])

# Second Floor
storey_name = "Second Floor"
placement = storey_placements[storey_name]
z_base = 2 * FLOOR_H

for x in COL_X:
    for y in COL_Y:
        create_column(ifc, f"Column_{x:.2f}_{y:.2f}_F2", x, y, z_base, FLOOR_H, storey_name)

create_slab(ifc, "Slab_F2", BLD_W, BLD_D, SLAB_T, z_base, storey_name)

create_wall_with_openings(ifc, "FrontWall_F2", BLD_W, WALL_T, wall_h, (BLD_W/2, 0.0, z_base + SLAB_T), WIN_X, 'X', storey_name, placement)
create_wall_with_openings(ifc, "RearWall_F2", BLD_W, WALL_T, wall_h, (BLD_W/2, BLD_D, z_base + SLAB_T), WIN_X, 'X', storey_name, placement)
create_wall_with_openings(ifc, "LeftWall_F2", WALL_T, BLD_D, wall_h, (0.0, BLD_D/2, z_base + SLAB_T), WIN_Y, 'Y', storey_name, placement)
create_wall_with_openings(ifc, "RightWall_F2", WALL_T, BLD_D, wall_h, (BLD_W, BLD_D/2, z_base + SLAB_T), WIN_Y, 'Y', storey_name, placement)

for wall_name, loc, size in [
    ("CorrWall1_F2", (BLD_W/2, 10.0, z_base + SLAB_T), (BLD_W - 4.0, 0.15, wall_h)),
    ("CorrWall2_F2", (BLD_W/2, 23.0, z_base + SLAB_T), (BLD_W - 4.0, 0.15, wall_h)),
    ("CrossCorr1_F2", (15.0, 16.5, z_base + SLAB_T), (0.15, 13.0, wall_h)),
    ("CrossCorr2_F2", (45.0, 16.5, z_base + SLAB_T), (0.15, 13.0, wall_h)),
]:
    wall_solid = ifc.createIfcExtrudedAreaSolid(
        ifc.createIfcRectangleProfileDef("AREA", None, None, size[0], size[1]),
        ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        size[2]
    )
    wall_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [wall_solid])
    wall_product_repr = ifc.createIfcProductDefinitionShape(None, None, [wall_repr])
    point = ifc.createIfcCartesianPoint((loc[0] - size[0]/2, loc[1] - size[1]/2, loc[2]))
    axis = ifc.createIfcAxis2Placement3D(point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
    wall_placement = ifc.createIfcLocalPlacement(placement, axis)
    wall = ifc.createIfcWallStandardCase(
        guid(), None, wall_name, None, None,
        wall_placement, wall_product_repr, None, None
    )
    ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [wall], storeys[storey_name])

# Roof
storey_name = "Roof"
placement = storey_placements[storey_name]
roof_z = 3 * FLOOR_H

create_slab(ifc, "RoofSlab", BLD_W, BLD_D, SLAB_T, roof_z, storey_name)

# Parapets
for name, loc, size in [
    ("Parapet_Front", (BLD_W/2, WALL_T/2, roof_z + SLAB_T), (BLD_W, WALL_T, PARAPET_H)),
    ("Parapet_Rear", (BLD_W/2, BLD_D - WALL_T/2, roof_z + SLAB_T), (BLD_W, WALL_T, PARAPET_H)),
    ("Parapet_Left", (WALL_T/2, BLD_D/2, roof_z + SLAB_T), (WALL_T, BLD_D, PARAPET_H)),
    ("Parapet_Right", (BLD_W - WALL_T/2, BLD_D/2, roof_z + SLAB_T), (WALL_T, BLD_D, PARAPET_H)),
]:
    wall_solid = ifc.createIfcExtrudedAreaSolid(
        ifc.createIfcRectangleProfileDef("AREA", None, None, size[0], size[1]),
        ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
        ifc.createIfcDirection((0.0, 0.0, 1.0)),
        size[2]
    )
    wall_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [wall_solid])
    wall_product_repr = ifc.createIfcProductDefinitionShape(None, None, [wall_repr])
    point = ifc.createIfcCartesianPoint((loc[0] - size[0]/2, loc[1] - size[1]/2, loc[2]))
    axis = ifc.createIfcAxis2Placement3D(point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
    wall_placement = ifc.createIfcLocalPlacement(placement, axis)
    wall = ifc.createIfcWallStandardCase(
        guid(), None, name, None, None,
        wall_placement, wall_product_repr, None, None
    )
    ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [wall], storeys[storey_name])

# Water tanks
for x in [10.0, 30.0, 50.0]:
    for y in [8.0, 25.0]:
        tank_solid = ifc.createIfcExtrudedAreaSolid(
            ifc.createIfcCircleProfileDef("AREA", None, None, 1.5),
            ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
            ifc.createIfcDirection((0.0, 0.0, 1.0)),
            2.0
        )
        tank_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [tank_solid])
        tank_product_repr = ifc.createIfcProductDefinitionShape(None, None, [tank_repr])
        tank_point = ifc.createIfcCartesianPoint((x, y, roof_z + SLAB_T + 0.1 + 1.0))
        tank_axis = ifc.createIfcAxis2Placement3D(tank_point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
        tank_placement = ifc.createIfcLocalPlacement(None, tank_axis)
        tank = ifc.createIfcFlowStorageDevice(guid(), None, f"WaterTank_{x}_{y}", None, None,

# Signage
sign_solid = ifc.createIfcExtrudedAreaSolid(
    ifc.createIfcRectangleProfileDef("AREA", None, None, 12.0, 0.1),
    ifc.createIfcAxis2Placement3D(ifc.createIfcCartesianPoint((0.0, 0.0, 0.0)), ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0))),
    ifc.createIfcDirection((0.0, 0.0, 1.0)),
    1.5
)
sign_repr = ifc.createIfcShapeRepresentation(context, "Body", "SweptSolid", [sign_solid])
sign_product_repr = ifc.createIfcProductDefinitionShape(None, None, [sign_repr])
sign_point = ifc.createIfcCartesianPoint((24.0 + 6.0, -0.2, 2.0 + 0.75))
sign_axis = ifc.createIfcAxis2Placement3D(sign_point, ifc.createIfcDirection((0.0, 0.0, 1.0)), ifc.createIfcDirection((1.0, 0.0, 0.0)))
sign_placement = ifc.createIfcLocalPlacement(None, sign_axis)
sign = ifc.createIfcAnnotation(
    guid(), None, "Sign_Base", None, None,
    sign_placement, sign_product_repr, None
)
ifc.createIfcRelContainedInSpatialStructure(guid(), None, None, None, [sign], storeys["Ground Floor"])

# ============================================================
# SAVE IFC
# ============================================================
output_dir = "C:/Users/NYAN SWAN SAUNG/wytu_project/wytu_blender"
ifc_path = os.path.join(output_dir, "WYTU_Main_Building.ifc")
ifc.write(ifc_path)
print(f"Exported IFC to {ifc_path}")

# Validate
print(f"Project: {len(ifc.by_type('IfcProject'))}")
print(f"Site: {len(ifc.by_type('IfcSite'))}")
print(f"Building: {len(ifc.by_type('IfcBuilding'))}")
print(f"Storeys: {len(ifc.by_type('IfcBuildingStorey'))}")
print(f"Columns: {len(ifc.by_type('IfcColumn'))}")
print(f"Slabs: {len(ifc.by_type('IfcSlab'))}")
print(f"Walls: {len(ifc.by_type('IfcWall'))}")
print(f"Coverings: {len(ifc.by_type('IfcCovering'))}")
print(f"StairFlights: {len(ifc.by_type('IfcStairFlight'))}")
print(f"FlowStorageDevices: {len(ifc.by_type('IfcFlowStorageDevice'))}")
print(f"Annotations: {len(ifc.by_type('IfcAnnotation'))}")

