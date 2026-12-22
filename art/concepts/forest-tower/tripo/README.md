# Forest Tower · Tripo Studio

## Recommended first run

Open [Tripo Studio](https://studio.tripo3d.ai/) and choose 3D Workspace → Multi-view. Submit only the four PNGs inside `multi-view/` as one object. Match the slots by label. Each image is an orthographic render of the same reconstruction at the same scale. The camera moves around the building. Left and right name the camera positions relative to the front elevation.

| Slot | File | Landmark |
| --- | --- | --- |
| Front | 01-front.png | Centered entrance, two spheres |
| Left | 02-left.png | Stairs project to image right, as on PDF page 2 |
| Back | 03-back.png | Closed masonry, no door |
| Right | 04-right.png | Stairs project to image left |

Start with Smart Mesh / Clean Topology, triangles and 20,000 polygons for a static shape test. This is a suggested trial budget. Check the roof, stairs and windows before spending credits on higher detail. If fine trim collapses, try HD Model / Best Quality and a 2K texture first. Inspect the GLB from above and at the intended game camera before simplifying it.

For a separate **Image to 3D** trial, use only `single-view/forest-tower.png`. This painted interpretation emphasizes material and depth. It differs slightly from the orthographic reconstruction. Do not mix it with the four views. The two images in `reference/` are inspection aids only. Keep the roof plan, original PDF, scale screenshot, annotations and contact sheets out of the upload.

## Check the output against Forest-Tower-pranchas.pdf

Pages 1–4 describe the design. For a circular pedestal diameter of 100, use 124 to the finial, 21 for pedestal height, 81–84 across the eaves, 30–33 for stair width and 12–13 for projection beyond the base. These are relative units. The reconstruction uses six steps and a symmetric opposite side. The closed rear, double door, trim and roof plan are interpretations. Window recesses are suggested by shading. The interior is unspecified.

Look for eight roof planes meeting one finial, eight swept gold ribs, a single stair, two stone spheres, an aligned double door and a horizontal gold belt. Reject duplicate doors, floating trim, fused steps or an extra foundation. Page 5 shows about 202 px to the base and 209 px including stairs versus a 57 px archer. Use these ratios only from a comparable camera. Do not convert them into meters.

## Optional text-only alternative

Multi-view accepts images only. For a separate Text to 3D experiment, use the following description.

> A single freestanding octagonal fantasy forest watchtower on a circular pale sage limestone plinth. Overall height 1.24 times plinth diameter. One straight six-step stone staircase occupies one third of the front width and leads between two stone spheres to a centered arched oak double door in green cut stone. Closed rear. Tapered dark moss-green block masonry with gold corner braces, horizontal brass belt, narrower pale green octagonal lookout with two rows of paired arched slit windows on each face. One low concave terracotta tile roof with eight upturned golden hip ribs meeting a single pointed gold finial. Stylized realistic RTS architecture, restrained weathering, clean silhouette, no terrain, trees, flags, people or extra buildings.

## Official guidance

- [Multi-view settings and input limits](https://www.tripo3d.ai/product-doc/studio/model-generation/multi-view-to-3d)
- [Consistent framing and angles](https://www.tripo3d.ai/help/features/how-to-use-multi-view-input-effectively)
- [Subject size and clean backgrounds](https://www.tripo3d.ai/help/features/how-to-get-better-image-to-3d-results)
- [Single-image workflow](https://www.tripo3d.ai/product-doc/studio/model-generation/image-to-3d)
