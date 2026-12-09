import * as THREE from '/vendor/build/three.module.js';
import { GLTFLoader } from '/vendor/addons/loaders/GLTFLoader.js';
import { OrbitControls } from '/vendor/addons/controls/OrbitControls.js';

export async function showModel(container, model) {
  const prefix = '/model-assets/';
  const url = new URL(prefix + model.split('/').map(encodeURIComponent).join('/'), location.origin);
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

  const loaded = await new GLTFLoader(manager).loadAsync(url.href);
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
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.domElement.setAttribute('aria-label', 'Interactive 3D model');
  container.append(renderer.domElement);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.copy(sphere.center);
  controls.minDistance = radius * 0.2;
  controls.maxDistance = radius * 20;
  const direction = new THREE.Vector3(1, 0.65, 1).normalize();
  camera.position.copy(sphere.center).addScaledVector(direction, radius * 3);
  controls.update();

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
}
