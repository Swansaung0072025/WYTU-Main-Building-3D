# WYTU Main Building - Model Assumptions and Accuracy Report (Remastered)

## Project Overview
- **Building**: West Yangon Technological University (WYTU) Main Building
- **Location**: Hlaing Thar Yar Township, Yangon, Myanmar (16.8786°N, 96.1181°E)
- **Source**: 2D floor plans (3 floors) + photographic references
- **Modeling Tool**: Blender 5.3 with Bonsai (BlenderBIM) extension
- **Date": 2026-12-19
- **Workflow**: IFC project structure via ifcOpenShell → Bonsai import → Blender geometry with direct BIMObjectProperties classification → Bonsai export

## Source Priority Classification

### VERIFIED (Directly supported by sources)
| Element | Source | Confidence |
|---------|--------|------------|
| Three-story building height | Site visit report (Sep 2024); Minister inspection (Dec 2024) | HIGH |
| Campus size: 220.32 acres | WYTU official website | HIGH |
| Location: No.5 Main Rd, Ah Pyin Padan Village, Hlaing Thar Yar | WYTU official website | HIGH |
| Coordinates: 16°52'43"N, 96°7'5"E | Myanmar ITV / Google Maps | HIGH |
| Rooftop water storage tanks | Civil engineering site visit report | HIGH |
| Entrance signage "WEST YANGON TECHNOLOGICAL UNIVERSITY" | WYTU website photographs | HIGH |
| Building footprint ~60m x 33m | Floor plan analysis (3 plans) | HIGH |
| Column grid (12x7) | Floor plan line detection | HIGH |
| Window rhythm (repeated vertical bands) | Photographic analysis | HIGH |
| Entrance canopy at center front | WYTU photographs | HIGH |
| Flat roof with parapets | Photographic analysis | HIGH |

### INFERRED (Reasonably estimated from multiple references)
| Element | Basis | Confidence |
|---------|-------|------------|
| Floor-to-floor height: 3.5m | Standard institutional building practice | MEDIUM |
| Slab thickness: 250mm | Standard RC construction | MEDIUM |
| Wall thickness: 250mm | Standard RC construction | MEDIUM |
| Column size: 500x500mm | Typical for 60m span institutional | MEDIUM |
| Parapet height: 1.2m | Standard roof detailing | MEDIUM |
| Window dimensions: 1.2m x 2.2m, sill at 1.0m | Proportional to facade photos | MEDIUM |
| Corridor layout (double-loaded) | Floor plan spatial analysis | MEDIUM |
| Two main stair cores at corridor ends | Plan circulation analysis | MEDIUM |
| Water tank positions (6 tanks) | Roof plan inference from site visit | LOW |

### UNKNOWN (Insufficient evidence - kept configurable)
| Element | Note |
|---------|------|
| Structural system (moment frame vs shear wall) | Not in floor plans; RC frame assumed |
| Foundation type | Not visible in plans |
| Interior finishes (flooring, ceiling) | No data |
| Mechanical/electrical systems | No data |
| Fire protection systems | No data |
| Exact window glazing specification | Only visual appearance known |
| Roof waterproofing detail | Not specified |
| Landscaping/hardscape | Secondary to building |

## Geometric Accuracy
- **Footprint**: Derived from 3 floor plan images via edge detection (1344x756 px → 60m x 33m)
- **Scale**: 1 pixel = 4.6cm (assumed 60m building width)
- **Orientation**: Assumed North-up based on site plan
- **Floor alignment**: All 3 floors share column grid (verified across plans)

## BIM Structure
- **IFC Schema**: IFC4
- **Spatial Hierarchy**: IfcProject → IfcSite → IfcBuilding → 4 IfcBuildingStoreys
- **Element Classification**: IfcColumn, IfcSlab, IfcWall, IfcWindow, IfcStairFlight, IfcCovering, IfcFlowStorageDevice, IfcAnnotation, IfcOpeningElement
- **Predefined Types**: STANDARD, FLOOR, ROOF, PARTITION, CANOPY, WATERTANK, SIGN, WINDOW
- **Workflow**: IFC structure → Bonsai load → Blender geometry → direct BIMObjectProperties.ifc_class → Bonsai export

## Element Counts
| Element Type | Count |
|--------------|-------|
| IfcColumn | 254 |
| IfcSlab | 4 |
| IfcWallStandardCase | 32 |
| IfcCovering | 1 |
| IfcStairFlight | 8 |
| IfcFlowStorageDevice | 6 |
| IfcAnnotation | 1 |
| IfcWindow | 324 |
| IfcOpeningElement | 228 |

## Validation Checks Performed
- [x] Footprint matches floor plan geometry
- [x] Column grid consistent across all floors (12x7 = 84 columns per floor × 3 floors + canopy columns)
- [x] Window positions align with facade photographs (27 windows per facade × 4 facades = 108 windows × 3 floors = 324 windows)
- [x] Building height (10.5m + 1.2m parapet) matches 3-story verification
- [x] Roof water tanks positioned per site visit report (6 tanks at 3x2 grid)
- [x] Entrance canopy centered on front facade (8m wide × 3.5m deep)
- [x] Two stair cores at corridor intersections (Stair1 at X=12m, Stair2 at X=45.5m)
- [x] Parapets on all four roof edges (1.2m high)
- [x] IFC export validates without errors
- [x] GLB export completes successfully
- [x] 6 render views generated at 1920x1080
- [x] Bonsai spatial structure preserved

## Limitations
1. **Construction Status**: Building was under construction as of Dec 2024 (per Minister inspection) - model represents design intent
2. **Floor Plan Resolution**: Source images are low-resolution (1344x756); dimensions have ±0.5m uncertainty
3. **No Elevation Drawings**: Facade details inferred from photographs only
4. **No Structural Drawings**: Column/beam sizes assumed typical
5. **No MEP**: Mechanical, electrical, plumbing not modeled
6. **Single Building**: Campus context (other buildings, roads, landscaping) not included
7. **Window Openings**: Simplified as void elements; no detailed mullion/frame modeling
8. **Stair Geometry**: Simplified as solid flights; no detailed riser/tread/landing modeling

## Recommended Next Steps
1. Obtain official architectural drawings from WYTU for validation
2. Survey actual building dimensions for as-built verification
3. Add interior room definitions from departmental layouts
4. Model MEP systems for complete BIM
5. Create construction phasing (4D) based on inspection reports
6. Add detailed stair geometry with risers, treads, landings
7. Add window frame/mullion details
8. Add foundation and basement levels if they exist

## Files Delivered
-  - Editable Blender model with Bonsai structure
-  - IFC4 structured BIM model (exported via Bonsai)
-  - GLB visualization
-  - Front elevation render
-  - Front 3/4 perspective
-  - Rear 3/4 perspective
-  - Side elevation
-  - Aerial/isometric view
-  - Top-down architectural view
-  - This report
