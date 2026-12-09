```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Procedural 3D Landscape</title>
<style>
    body{margin:0;overflow:hidden;}
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>
<script type="module">
import * as THREE from 'three';

let scene, camera, renderer;
let terrain, lake, waterMesh;
let trees = [];
let sun;
let clock = new THREE.Clock();

const terrainSize = 200;
const terrainSegments = 128;
const maxHeight = 20;
const waterLevel = 0;
const waterSize = 80;
const waterSegments = 200;
const waterAmplitude = 0.5;
const waterFreq = 0.2;
const numTrees = 15;

init();
animate();

function init() {
    // Scene
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0x87ceeb); // day sky

    // Camera
    camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(0, 80, 150);
    camera.lookAt(0, 0, 0);

    // Renderer
    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.shadowMap.enabled = true;
    document.body.appendChild(renderer.domElement);

    // Lights
    const ambient = new THREE.AmbientLight(0xffffff, 0.3);
    scene.add(ambient);

    sun = new THREE.DirectionalLight(0xffffff, 1);
    sun.position.set(0, 100, 0);
    sun.castShadow = true;
    sun.shadow.mapSize.width = 2048;
    sun.shadow.mapSize.height = 2048;
    sun.shadow.camera.near = 0.5;
    sun.shadow.camera.far = 500;
    const d = 200;
    sun.shadow.camera.left = -d;
    sun.shadow.camera.right = d;
    sun.shadow.camera.top = d;
    sun.shadow.camera.bottom = -d;
    scene.add(sun);

    // Terrain
    const terrainGeo = new THREE.PlaneGeometry(terrainSize, terrainSize, terrainSegments, terrainSegments);
    terrainGeo.rotateX(-Math.PI / 2);
    const posAttr = terrainGeo.attributes.position;
    const colorAttr = new THREE.Float32BufferAttribute(posAttr.count * 3, 3);
    const colors = [];
    for (let i = 0; i < posAttr.count; i++) {
        const x = posAttr.getX(i);
        const z = posAttr.getZ(i);
        const y = getHeight(x, z);
        posAttr.setY(i, y);

        // Color based on height
        let color;
        if (y < 5) {
            color = new THREE.Color(0x4caf50); // grass
        } else if (y < 12) {
            color = new THREE.Color(0x808080); // rock
        } else {
            color = new THREE.Color(0xffffff); // snow
        }
        colors.push(color.r, color.g, color.b);
    }
    colorAttr.array.set(colors);
    terrainGeo.setAttribute('color', colorAttr);

    const terrainMat = new THREE.MeshLambertMaterial({ vertexColors: true });
    terrain = new THREE.Mesh(terrainGeo, terrainMat);
    terrain.receiveShadow = true;
    scene.add(terrain);

    // Lake
    const lakeGeo = new THREE.PlaneGeometry(waterSize, waterSize, waterSegments, waterSegments);
    lakeGeo.rotateX(-Math.PI / 2);
    const lakePosAttr = lakeGeo.attributes.position;
    const lakeOrig = new Float32Array(lakePosAttr.count * 3);
    for (let i = 0; i < lakePosAttr.count; i++) {
        lakeOrig[i * 3] = lakePosAttr.getX(i);
        lakeOrig[i * 3 + 1] = waterLevel;
        lakeOrig[i * 3 + 2] = lakePosAttr.getZ(i);
    }
    const lakeMat = new THREE.MeshPhongMaterial({
        color: 0x1e90ff,
        transparent: true,
        opacity: 0.7,
        shininess: 100
    });
    lake = new THREE.Mesh(lakeGeo, lakeMat);
    lake.position.set(0, waterLevel, 0);
    lake.receiveShadow = true;
    scene.add(lake);

    // Water (animated)
    waterMesh = lake.clone();
    waterMesh.material = new THREE.MeshPhongMaterial({
        color: 0x1e90ff,
        transparent: true,
        opacity: 0.8,
        shininess: 100,
        side: THREE.DoubleSide
    });
    waterMesh.position.set(0, waterLevel + 0.01, 0); // slightly above lake
    scene.add(waterMesh);

    // Trees
    const trunkGeo = new THREE.CylinderGeometry(0.3, 0.3, 2, 8);
    const trunkMat = new THREE.MeshLambertMaterial({ color: 0x8b4513 });
    const foliageGeo = new THREE.ConeGeometry(1, 2, 8);
    const foliageMat = new THREE.MeshLambertMaterial({ color: 0x228b22 });

    let placed = 0;
    while (placed < numTrees) {
        const x = THREE.MathUtils.randFloatSpread(terrainSize - 20);
        const z = THREE.MathUtils.randFloatSpread(terrainSize - 20);
        const y = getHeight(x, z);
        if (y > waterLevel + 2) {
            const tree = new THREE.Group();
            const trunk = new THREE.Mesh(trunkGeo, trunkMat);
            trunk.castShadow = true;
            trunk.receiveShadow = true;
            trunk.position.y = 1; // half height
            tree.add(trunk);

            const foliage = new THREE.Mesh(foliageGeo, foliageMat);
            foliage.castShadow = true;
            foliage.receiveShadow = true;
            foliage.position.y = 3; // above trunk
            tree.add(foliage);

            tree.position.set(x, y, z);
            scene.add(tree);
            trees.push(tree);
            placed++;
        }
    }

    // Handle resize
    window.addEventListener('resize', onWindowResize, false);
}

function onWindowResize() {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
}

function animate() {
    requestAnimationFrame(animate);
    const elapsed = clock.getElapsedTime();
    const t = (elapsed % 20) / 20; // 0 to 1 over 20 seconds

    // Sun movement (circle)
    const sunRadius = 150;
    const sunAngle = t * Math.PI * 2;
    sun.position.set(
        sunRadius * Math.cos(sunAngle),
        sunRadius * Math.sin(sunAngle),
        0
    );

    // Sun color and intensity
    const sunColor = new THREE.Color();
    if (t < 0.5) {
        // Day to sunset
        sunColor.setHSL(0.6, 1, 0.5); // blueish
        sun.intensity = THREE.MathUtils.lerp(1, 0.4, t * 2);
    } else {
        // Sunset to night
        sunColor.setHSL(0.1, 1, 0.4); // orange
        sun.intensity = THREE.MathUtils.lerp(0.4, 0.1, (t - 0.5) * 2);
    }
    sun.color.copy(sunColor);

    // Sky color
    const skyColor = new THREE.Color();
    if (t < 0.5) {
        skyColor.setHSL(0.6, 0.7, 0.8); // day blue
    } else {
        skyColor.setHSL(0.1, 0.8, 0.5); // sunset orange
    }
    scene.background.copy(skyColor);

    // Water animation
    const waterPosAttr = waterMesh.geometry.attributes.position;
    const time = elapsed * 2;
    for (let i = 0; i < waterPosAttr.count; i++) {
        const ix = i * 3;
        const x = waterPosAttr.getX(i);
        const z = waterPosAttr.getZ(i);
        const y = waterLevel + waterAmplitude * Math.sin(time + (x + z) * waterFreq);
        waterPosAttr.setY(i, y);
    }
    waterPosAttr.needsUpdate = true;

    // Camera orbit
    const camRadius = 150;
    const camAngle = elapsed * 0.1;
    camera.position.set(
        camRadius * Math.cos(camAngle),
        80 + 20 * Math.sin(camAngle * 0.5),
        camRadius * Math.sin(camAngle)
    );
    camera.lookAt(0, 0, 0);

    renderer.render(scene, camera);
}

function getHeight(x, z) {
    // Simple fractal noise for height
    let h = 0;
    let amplitude = 1;
    let frequency = 0.01;
    for (let i = 0; i < 4; i++) {
        h += amplitude * noise(x * frequency, z * frequency);
        amplitude *= 0.5;
        frequency *= 2;
    }
    return h * maxHeight;
}

function noise(x, y) {
    // Deterministic pseudo-random hash
    const n = Math.floor(x) + Math.floor(y) * 57;
    const nn = (n << 13) ^ n;
    const result = (1.0 - ((nn * (nn * nn * 15731 + 789221) + 1376312589) & 0x7fffffff) / 1073741824.0);
    return result;
}
</script>
</body>
</html>
```