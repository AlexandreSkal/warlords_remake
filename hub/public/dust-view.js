// Draws the dust of public/motion-dust.js, and finds the heavy end of the piece in the hand (T727).
import * as THREE from '/vendor/build/three.module.js';
import { puffAt } from './motion-dust.js';

const most = 900;
const linger = 1.1; // Seconds a scrape stays on the ground.

// The middle of the thicker end of what hangs on a bone weapon_l or weapon_r.
export function pieceOf(scene) {
  let found = null;
  scene.traverse(mesh => {
    if (!mesh.isSkinnedMesh) return;
    const { position, skinIndex, skinWeight } = mesh.geometry.attributes;
    for (const [index, bone] of mesh.skeleton.bones.entries()) {
      if (!/^weapon_[lr]$/.test(bone.name)) continue;
      const points = [];
      const into = mesh.skeleton.boneInverses[index].clone().multiply(mesh.bindMatrix);
      for (let vertex = 0; vertex < position.count; vertex += 1) {
        for (let slot = 0; slot < 4; slot += 1) {
          if (skinIndex.getComponent(vertex, slot) === index && skinWeight.getComponent(vertex, slot) > 0.9) {
            points.push(new THREE.Vector3().fromBufferAttribute(position, vertex).applyMatrix4(into));
          }
        }
      }
      if (points.length < 8 || found?.count > points.length) continue;
      const box = new THREE.Box3().setFromPoints(points);
      const size = box.getSize(new THREE.Vector3()).toArray();
      const axis = size.indexOf(Math.max(...size));
      const [from, to] = [box.min.getComponent(axis), box.max.getComponent(axis)];
      const ends = [point => point.getComponent(axis) < from + (to - from) / 4, point => point.getComponent(axis) > to - (to - from) / 4]
        .map(inside => new THREE.Box3().setFromPoints(points.filter(inside)));
      const thick = end => end.getSize(new THREE.Vector3()).length();
      const middle = ends.sort((a, b) => thick(b) - thick(a))[0].getCenter(new THREE.Vector3());
      found = { count: points.length, place() {
        scene.updateMatrixWorld(true);
        const { x, y, z } = middle.clone().applyMatrix4(bone.matrixWorld);
        return { x, y, z };
      } };
    }
  });
  return found;
}

const noise = `
  float dot2(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
  float lumps(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(dot2(i), dot2(i + vec2(1, 0)), f.x), mix(dot2(i + vec2(0, 1)), dot2(i + vec2(1, 1)), f.x), f.y); }`;

export function dustNode() {
  const node = new THREE.Group();
  const ground = new THREE.Mesh(new THREE.CircleGeometry(6, 64).rotateX(-Math.PI / 2).translate(0, -0.012, 0), new THREE.MeshBasicMaterial({ color: 0x3a3228 }));
  const geometry = new THREE.BufferGeometry();
  const place = new THREE.BufferAttribute(new Float32Array(most * 3), 3);
  const look = new THREE.BufferAttribute(new Float32Array(most * 4), 4); // size, alpha, turn, earth
  geometry.setAttribute('position', place).setAttribute('look', look);
  const cloud = new THREE.Points(geometry, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { high: { value: 1 } },
    vertexShader: `attribute vec4 look; uniform float high; varying vec3 how;
      void main() { vec4 seen = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * seen;
        gl_PointSize = look.x * high * projectionMatrix[1][1] / 2.0 / -seen.z; how = look.yzw; }`,
    fragmentShader: `varying vec3 how;` + noise + `
      void main() { vec2 p = gl_PointCoord * 2.0 - 1.0; float far = length(p);
        vec2 q = mat2(cos(how.y), -sin(how.y), sin(how.y), cos(how.y)) * p;
        float rough = lumps(q * 2.2 + how.y * 9.0) * 0.6 + lumps(q * 5.0 + how.y * 5.0) * 0.4;
        float soft = smoothstep(0.95, 0.35, far + (rough - 0.5) * 1.1);
        float hard = step(far + (rough - 0.5) * 0.5, 0.8);
        vec3 dust = mix(vec3(0.50, 0.41, 0.30), vec3(0.74, 0.64, 0.49), clamp(rough - p.y * 0.4, 0.0, 1.0));
        vec3 earth = mix(vec3(0.15, 0.10, 0.06), vec3(0.36, 0.26, 0.17), rough);
        gl_FragColor = vec4(mix(dust, earth, how.z), how.x * mix(soft, hard * 1.9, how.z)); }`,
  }));
  cloud.frustumCulled = false;
  cloud.onBeforeRender = renderer => { cloud.material.uniforms.high.value = renderer.getDrawingBufferSize(new THREE.Vector2()).y; };
  const scrape = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { now: { value: 0 } },
    vertexShader: 'attribute vec2 mark; varying vec2 how; varying vec2 on; void main() { how = mark; on = position.xz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform float now; varying vec2 how; varying vec2 on;` + noise + `
      void main() { float age = now - how.x; if (age < 0.0) discard;
        float worn = smoothstep(1.0, 0.45, abs(how.y) + lumps(on * 14.0) * 0.5);
        gl_FragColor = vec4(0.13, 0.095, 0.06, worn * 0.8 * clamp((${linger.toFixed(2)} - age) * 2.5, 0.0, 1.0)); }`,
  }));
  scrape.frustumCulled = false;
  [scrape.renderOrder, cloud.renderOrder] = [1, 2];
  node.add(ground, scrape, cloud);
  let puffs = [];
  return { node,
    set(made) {
      puffs = made.puffs.slice(0, most);
      const points = [];
      const marks = [];
      for (const mark of made.marks) {
        for (let index = 1; index < mark.length; index += 1) {
          const edge = at => {
            const [a, b] = [mark[Math.max(at - 1, 0)], mark[Math.min(at + 1, mark.length - 1)]];
            const long = Math.hypot(b.x - a.x, b.z - a.z) || 1;
            const wide = 0.15 * Math.sin(Math.PI * (at + 0.5) / mark.length);
            return [1, -1].map(side => ({ x: mark[at].x - (b.z - a.z) / long * wide * side, z: mark[at].z + (b.x - a.x) / long * wide * side, t: mark[at].t, side }));
          };
          const [[a, b], [c, d]] = [edge(index - 1), edge(index)];
          for (const point of [a, b, c, b, d, c]) { points.push(point.x, -0.004, point.z); marks.push(point.t, point.side); }
        }
      }
      scrape.geometry.setAttribute('position', new THREE.Float32BufferAttribute(points, 3)).setAttribute('mark', new THREE.Float32BufferAttribute(marks, 2));
    },
    show(moment) {
      let count = 0;
      for (const puff of puffs) {
        const seen = puffAt(puff, moment);
        if (!seen) continue;
        place.setXYZ(count, seen.x, seen.y, seen.z);
        look.setXYZW(count, seen.size, seen.alpha, puff.turn, puff.earth ? 1 : 0);
        count += 1;
      }
      geometry.setDrawRange(0, count);
      place.needsUpdate = look.needsUpdate = true;
      scrape.material.uniforms.now.value = moment;
      node.userData.count = count;
    } };
}
