import * as THREE from '/vendor/build/three.module.js';
import { GLTFLoader } from '/vendor/addons/loaders/GLTFLoader.js';
import { OrbitControls } from '/vendor/addons/controls/OrbitControls.js';
import { MeshoptDecoder } from '/vendor/addons/libs/meshopt_decoder.module.js';

// Art pipeline models (T129) are served from /art-media/ and Tripo GLBs use meshopt compression.
export async function loadModel(model, { prefix = '/model-assets/' } = {}) {
  const url = new URL(model.startsWith(prefix) ? model : prefix + model.split('/').map(encodeURIComponent).join('/'), location.origin);
  if (!/\.(gltf|glb)$/i.test(url.pathname) || !url.pathname.startsWith(prefix)) {
    throw new Error('Expected a .gltf or .glb file under content/models.');
  }

  const manager = new THREE.LoadingManager();
  manager.setURLModifier(resource => {
    if (/^(blob|data):/.test(resource)) return resource;
    const asset = new URL(resource, location.origin);
    if (asset.origin !== location.origin || !asset.pathname.startsWith(prefix)) {
      throw new Error('Model assets must be local to content/models.');
    }
    return asset.href;
  });

  return new GLTFLoader(manager).setMeshoptDecoder(MeshoptDecoder).loadAsync(url.href);
}

export function modelDetails(loaded) {
  let triangles = 0;
  loaded.scene.traverse(object => {
    if (!object.isMesh) return;
    const geometry = object.geometry;
    triangles += (geometry.index?.count ?? geometry.attributes.position.count) / 3;
  });
  return { triangles, clips: loaded.animations.map(clip => clip.name) };
}

export function mountModel(container, loaded) {
  const canvas = document.createElement('canvas');
  const context = canvas.getContext('webgl2', { antialias: true });
  if (!context) return null;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#141d24');
  scene.add(loaded.scene);
  scene.add(new THREE.HemisphereLight(0xf5f8ff, 0x7b665a, 2));
  const light = new THREE.DirectionalLight(0xffead1, 3);
  light.position.set(3, 5, 4);
  scene.add(light);

  const bounds = new THREE.Box3().setFromObject(loaded.scene);
  const sphere = bounds.getBoundingSphere(new THREE.Sphere());
  const radius = sphere.radius || 1;
  const camera = new THREE.PerspectiveCamera(45, 1, radius / 100, radius * 100);
  const renderer = new THREE.WebGLRenderer({ canvas, context, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.domElement.setAttribute('aria-label', 'Interactive 3D model');
  canvas.tabIndex = 0;
  canvas.setAttribute('aria-describedby', 'model-orbit-help');
  container.append(canvas);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.copy(sphere.center);
  controls.minDistance = radius * 0.2;
  controls.maxDistance = radius * 20;
  const presets = {
    Front: [0, 0, 1], Side: [1, 0, 0], '3/4': [1, 0.65, 1], Top: [0, 1, 0.001],
  };
  function preset(view) {
    const direction = new THREE.Vector3(...presets[view]).normalize();
    controls.target.copy(sphere.center);
    camera.position.copy(sphere.center).addScaledVector(direction, radius * 3);
    controls.update();
  }
  preset('3/4');
  canvas.addEventListener('keydown', event => {
    const directions = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };
    if (!Object.hasOwn(directions, event.key)) return;
    event.preventDefault();
    const [horizontal, vertical] = directions[event.key];
    const orbit = new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
    orbit.theta += horizontal * 0.15;
    orbit.phi += vertical * 0.15;
    orbit.makeSafe();
    camera.position.setFromSpherical(orbit).add(controls.target);
    controls.update();
  });

  function draw() {
    renderer.render(scene, camera);
  }
  controls.addEventListener('change', draw);
  const observer = new ResizeObserver(() => {
    const width = container.clientWidth;
    const height = container.clientHeight;
    if (!width || !height) return;
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);
    draw();
  });
  observer.observe(container);
  return { preset };
}

export async function showModel(container, model) {
  if (!mountModel(container, await loadModel(model))) throw new Error('WebGL unavailable.');
}
