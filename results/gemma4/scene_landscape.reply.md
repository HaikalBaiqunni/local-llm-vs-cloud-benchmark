```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Three.js Procedural Landscape</title>
    <style>
        body { margin: 0; overflow: hidden; background: #000; }
        canvas { display: block; }
    </style>
    <script type="importmap">
    {
        "imports": {
            "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
            "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
        }
    }
    </script>
</head>
<body>
<script type="module">
    import * as THREE from 'three';

    // --- Configuration ---
    const WORLD_SIZE = 100;
    const TERRAIN_RES = 100;
    const WATER_LEVEL = 1.5;
    const SUN_CYCLE_DURATION = 20; // seconds
    const TREE_COUNT = 20;

    // --- Setup ---
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    document.body.appendChild(renderer.domElement);

    // --- Noise Function (Simple Pseudo-Random) ---
    function getHeight(x, z) {
        // Layered sine waves to simulate noise without external libs
        let h = Math.sin(x * 0.1) * Math.cos(z * 0.1) * 3;
        h += Math.sin(x * 0.05 + z * 0.05) * 2;
        h += Math.sin(x * 0.02) * 5;
        h += Math.cos(z * 0.03) * 4;
        return h;
    }

    // --- Terrain Generation ---
    const terrainGeo = new THREE.PlaneGeometry(WORLD_SIZE, WORLD_SIZE, TERRAIN_RES, TERRAIN_RES);
    terrainGeo.rotateX(-Math.PI / 2);

    const posAttr = terrainGeo.attributes.position;
    const colorAttr = [];
    const vertexHeights = [];

    for (let i = 0; i < posAttr.count; i++) {
        const x = posAttr.getX(i);
        const z = posAttr.getZ(i);
        const h = getHeight(x, z);
        posAttr.setY(i, h);
        vertexHeights.push(h);

        // Coloring by height
        const color = new THREE.Color();
        if (h < WATER_LEVEL + 0.5) {
            color.setHex(0x3a5f0b); // Grass
        } else if (h < WATER_LEVEL + 3.0) {
            color.setHex(0x666666); // Rock
        } else {
            color.setHex(0xffffff); // Snow
        }
        colorAttr.push(color.r, color.g, color.b);
    }
    terrainGeo.setAttribute('color', new THREE.Float32BufferAttribute(colorAttr, 3));
    terrainGeo.computeVertexNormals();

    const terrainMat = new THREE.MeshStandardMaterial({ 
        vertexColors: true, 
        flatShading: true,
        roughness: 0.8 
    });
    const terrain = new THREE.Mesh(terrainGeo, terrainMat);
    terrain.receiveShadow = true;
    scene.add(terrain);

    // --- Water Generation ---
    const waterGeo = new THREE.PlaneGeometry(WORLD_SIZE, WORLD_SIZE, 32, 32);
    waterGeo.rotateX(-Math.PI / 2);
    const waterMat = new THREE.MeshStandardMaterial({
        color: 0x0077ff,
        transparent: true,
        opacity: 0.6,
        roughness: 0.1,
        metalness: 0.2
    });
    const water = new THREE.Mesh(waterGeo, waterMat);
    water.position.y = WATER_LEVEL;
    water.receiveShadow = true;
    scene.add(water);

    // --- Tree Generation ---
    const treesGroup = new THREE.Group();
    scene.add(treesGroup);

    function createTree(x, z, height) {
        const group = new THREE.Group();
        
        // Trunk
        const trunkGeo = new THREE.CylinderGeometry(0.2, 0.4, 1.5, 6);
        const trunkMat = new THREE.MeshStandardMaterial({ color: 0x4d2902 });
        const trunk = new THREE.Mesh(trunkGeo, trunkMat);
        trunk.position.y = 0.75;
        trunk.castShadow = true;
        trunk.receiveShadow = true;
        group.add(trunk);

        // Foliage
        const leafGeo = new THREE.ConeGeometry(1.2, 2.5, 6);
        const leafMat = new THREE.MeshStandardMaterial({ color: 0x1b4d0a });
        const leaves = new THREE.Mesh(leafGeo, leafMat);
        leaves.position.y = 2.2;
        leaves.castShadow = true;
        group.add(leaves);

        group.position.set(x, height, z);
        return group;
    }

    let placedTrees = 0;
    let attempts = 0;
    while (placedTrees < TREE_COUNT && attempts < 1000) {
        attempts++;
        const rx = (Math.random() - 0.5) * WORLD_SIZE;
        const rz = (Math.random() - 0.5) * WORLD_SIZE;
        const rh = getHeight(rx, rz);

        // Check if land is above water and not too steep/low
        if (rh > WATER_LEVEL + 0.3) {
            const tree = createTree(rx, rz, rh);
            treesGroup.add(tree);
            placedTrees++;
        }
    }

    // --- Lighting & Sun ---
    const ambientLight = new THREE.AmbientLight(0x404040, 0.5);
    scene.add(ambientLight);

    const sunLight = new THREE.DirectionalLight(0xffffff, 1.5);
    sunLight.castShadow = true;
    sunLight.shadow.mapSize.width = 1024;
    sunLight.shadow.mapSize.height = 1024;
    sunLight.shadow.camera.left = -50;
    sunLight.shadow.camera.right = 50;
    sunLight.shadow.camera.top = 50;
    sunLight.shadow.camera.bottom = -50;
    scene.add(sunLight);

    // Sun Sphere (visual)
    const sunSphereGeo = new THREE.SphereGeometry(2, 16, 16);
    const sunSphereMat = new THREE.MeshBasicMaterial({ color: 0xffcc00 });
    const sunSphere = new THREE.Mesh(sunSphereGeo, sunSphereMat);
    scene.add(sunSphere);

    // --- Animation Loop ---
    const clock = new THREE.Clock();

    function animate() {
        requestAnimationFrame(animate);
        const elapsed = clock.getElapsedTime();
        const cycleProgress = (elapsed % SUN_CYCLE_DURATION) / SUN_CYCLE_DURATION;
        const sunAngle = cycleProgress * Math.PI * 2;

        // 1. Update Sun position and Sky
        sunLight.position.set(
            Math.cos(sunAngle) * 60,
            Math.sin(sunAngle) * 60,
            Math.sin(sunAngle * 0.5) * 20
        );
        sunSphere.position.copy(sunLight.position);

        // Sky Color transition (Day -> Sunset -> Night)
        // Day: Blue, Sunset: Orange/Red, Night: Dark Blue/Black
        let skyColor = new THREE.Color();
        let lightIntensity = 0;

        if (sunAngle > 0 && sunAngle < Math.PI) { // Day/Sunset
            const dayFactor = Math.sin(sunAngle); // 0 to 1 to 0
            skyColor.setHSL(0.6, 0.5, 0.2 + dayFactor * 0.3); // Blueish
            if (dayFactor < 0.3) { // Sunset phase
                skyColor.setHex(0xff5500); 
            }
            lightIntensity = Math.max(0.2, dayFactor * 1.5);
        } else { // Night
            skyColor.setHex(0x020205);
            lightIntensity = 0.1;
        }
        
        scene.background = skyColor;
        sunLight.intensity = lightIntensity;
        ambientLight.intensity = lightIntensity * 0.3;

        // 2. Animate Water
        const waterPos = waterGeo.attributes.position;
        for (let i = 0; i < waterPos.count; i++) {
            const x = waterPos.getX(i);
            const z = waterPos.getZ(i);
            // Simple wave math
            const wave = Math.sin(elapsed + x * 0.2) * 0.15 + Math.sin(elapsed * 0.5 + z * 0.2) * 0.15;
            waterPos.setY(i, WATER_LEVEL + wave);
        }
        waterGeo.attributes.position.needsUpdate = true;

        // 3. Orbit Camera
        const camAngle = elapsed * 0.15;
        camera.position.x = Math.cos(camAngle) * 70;
        camera.position.z = Math.sin(camAngle) * 70;
        camera.position.y = 40;
        camera.lookAt(0, 0, 0);

        renderer.render(scene, camera);
    }

    // --- Handle Resize ---
    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });

    animate();
</script>
</body>
</html>
```