// Writes a light copy of a GLB for the Hub: node model-preview.js <in> <out>.
// Textures become 1024 px WebP, very dense meshes are simplified and geometry
// is compressed. Shape, skeleton and clips stay.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { meshopt, simplify, textureCompress, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';

const denseTriangles = 200_000;
const [input, output] = process.argv.slice(2);
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const document = await io.read(input);
let triangles = 0;
for (const mesh of document.getRoot().listMeshes()) {
  for (const primitive of mesh.listPrimitives()) {
    triangles += (primitive.getIndices() ?? primitive.getAttribute('POSITION')).getCount() / 3;
  }
}
const steps = [textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [1024, 1024], quality: 82 })];
if (triangles > denseTriangles) {
  steps.push(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: denseTriangles / triangles, error: 0.002 }));
}
await document.transform(...steps, meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
await io.write(output, document);
