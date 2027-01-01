import * as THREE from '/vendor/build/three.module.js';
import { GLTFLoader } from '/vendor/addons/loaders/GLTFLoader.js';
import { OrbitControls } from '/vendor/addons/controls/OrbitControls.js';
import { RoomEnvironment } from '/vendor/addons/environments/RoomEnvironment.js';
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

export function mountModel(container, loaded, { label = 'Interactive 3D model', room = 1, reflect = false } = {}) {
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
  if (reflect) { // Metal is black without something to mirror (T727).
    const maker = new THREE.PMREMGenerator(renderer);
    const around = new RoomEnvironment();
    scene.environment = maker.fromScene(around, 0.04).texture;
    scene.environmentIntensity = 0.4;
    around.dispose();
    maker.dispose();
  }
  renderer.domElement.setAttribute('aria-label', label);
  canvas.tabIndex = 0;
  canvas.setAttribute('aria-describedby', 'model-orbit-help');
  container.append(canvas);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.copy(sphere.center);
  controls.minDistance = radius * 0.2;
  controls.maxDistance = radius * 20;
  const presets = {
    Front: [0, 0, 1], Side: [1, 0, 0], Back: [0, 0, -1], '3/4': [1, 0.65, 1], Top: [0, 1, 0.001], Game: [-0.45, 0.95, 1],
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
    canvas.dataset.angle = String(Math.round(THREE.MathUtils.radToDeg(controls.getAzimuthalAngle())));
    renderer.render(scene, camera);
  }
  controls.addEventListener('change', draw);
  const observer = new ResizeObserver(() => {
    const width = container.clientWidth;
    const height = container.clientHeight;
    if (!width || !height) return;
    camera.aspect = width / height;
    // Zoom until the model fills the view, whatever its shape and side: `high`
    // and `wide` are what it needs from the presets, `seen` what the camera has.
    const size = bounds.getSize(new THREE.Vector3());
    const wide = Math.hypot(size.x, size.z) / 2;
    const high = Math.max(size.y / 2 * 0.9 + wide * 0.42, wide);
    const seen = radius * 3 * Math.tan(Math.PI / 8);
    camera.zoom = seen / (1.1 * room * Math.max(high, wide / camera.aspect) || seen);
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);
    draw();
  });
  observer.observe(container);
  return {
    preset,
    // For what moves (T727): it changes the scene and then asks for a picture.
    scene, draw,
    // Where the camera is, in model sizes, so models of any scale can share it.
    pose: () => ({ offset: camera.position.clone().sub(controls.target).divideScalar(radius),
      pan: controls.target.clone().sub(sphere.center).divideScalar(radius) }),
    setPose({ offset, pan }) {
      controls.target.copy(sphere.center).addScaledVector(pan, radius);
      camera.position.copy(controls.target).addScaledVector(offset, radius);
      controls.update();
    },
    onMove(listener) { controls.addEventListener('change', listener); },
    dispose() {
      observer.disconnect();
      controls.dispose();
      scene.traverse(object => {
        object.geometry?.dispose();
        for (const material of [object.material ?? []].flat()) {
          for (const value of Object.values(material)) if (value?.isTexture) value.dispose();
          material.dispose();
        }
      });
      scene.environment?.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
    },
  };
}

export async function showModel(container, model) {
  if (!mountModel(container, await loadModel(model))) throw new Error('WebGL unavailable.');
}
