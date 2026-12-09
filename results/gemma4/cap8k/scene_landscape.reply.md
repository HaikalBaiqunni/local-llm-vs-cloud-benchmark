```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Three.js Procedural Landscape</title>
    <style>
        body { margin: 0; overflow: hidden; background-color: #000; }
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
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    // --- Configuration & State ---
    const WORLD_SIZE = 100;
    const TERRAIN_RES = 60;
    const WATER_LEVEL = 0.5;
    const SUN_CYCLE_DURATION = 20; // seconds
    let scene, camera, renderer, controls, clock;
    let terrain, water, sunLight, skySphere;
    let terrainGeometry, terrainMaterial;
    let waterGeometry, waterMaterial;

    // --- Simple Noise Function (Deterministic Pseudo-Random) ---
    const noise = (x, z) => {
        // A simple combination of sine waves to simulate organic terrain
        let h = Math.sin(x * 0.05) * Math.cos(z * 0.05);
        h += Math.sin(x * 0.12) * Math.sin(z * 0.12) * 0.5;
        h += Math.sin(x * 0.2) * 0.2;
        // Create a central basin for the lake
        const distToCenter = Math.sqrt(x * x + z * z);
        const basin = Math.exp(-distToCenter * 0.02) * 1.5;
        return (h + basin);
    };

    function init() {
        scene = new THREE.Scene();
        camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(60, 40, 60);

        renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(window.devicePixelRatio);
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        document.body.appendChild(renderer.domElement);

        clock = new THREE.Clock();
        controls = new OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.autoRotate = true;
        controls.autoRotateSpeed = 0.5;

        // --- Sky ---
        const skyGeo = new THREE.SphereGeometry(500, 32, 32);
        const skyMat = new THREE.MeshBasicMaterial({ color: 0x87ceeb, side: THREE.BackSide });
        skySphere = new THREE.Mesh(skyGeo, skyMat);
        scene.add(skySphere);

        // --- Lighting ---
        sunLight = new THREE.DirectionalLight(0xffffff, 1.5);
        sunLight.position.set(0, 50, 0);
        sunLight.castShadow = true;
        sunLight.shadow.camera.left = -70;
        sunLight.shadow.camera.right = 70;
        sunLight.shadow.camera.top = 70;
        sunLight.shadow.camera.bottom = -70;
        sunLight.shadow.mapSize.width = 2048;
        sunLight.shadow.mapSize.height = 2048;
        scene.add(sunLight);

        const ambientLight = new THREE.AmbientLight(0x404040, 0.5);
        scene.add(ambientLight);

        // --- Terrain ---
        terrainGeometry = new THREE.PlaneGeometry(WORLD_SIZE, WORLD_SIZE, TERRAIN_RES, TERRAIN_RES);
        terrainGeometry.rotateX(-Math.PI / 2);

        const posAttr = terrainGeometry.attributes.position;
        const colorAttr = [];
        const vertex = new THREE.Vector3();

        for (let i = 0; i < posAttr.count; i++) {
            vertex.fromBufferAttribute(posAttr, i);
            const h = noise(vertex.x, vertex.z);
            posAttr.setY(i, h);

            // Height-based coloring
            const col = new THREE.Color();
            if (h > 2.2) col.setHex(0xffffff); // Snow
            else if (h > 1.5) col.setHex(0x808080); // Rock
            else if (h > 0.4) col.setHex(0x3a5f0b); // Grass
            else col.setHex(0xd2b48c); // Sand/Beach

            colorAttr.push(col.r, col.g, col.b);
        }
        terrainGeometry.setAttribute('color', new THREE.Float32BufferAttribute(colorAttr, 3));
        terrainGeometry.computeVertexNormals();

        terrainMaterial = new THREE.MeshStandardMaterial({ 
            vertexColors: true, 
            flatShading: true,
            roughness: 0.8 
        });
        terrain = new THREE.Mesh(terrainGeometry, terrainMaterial);
        terrain.receiveShadow = true;
        scene.add(terrain);

        // --- Water ---
        waterGeometry = new THREE.PlaneGeometry(WORLD_SIZE, WORLD_SIZE, 32, 32);
        waterGeometry.rotateX(-Math.PI / 2);
        waterMaterial = new THREE.MeshStandardMaterial({ 
            color: 0x0077ff, 
            transparent: true, 
            opacity: 0.7,
            roughness: 0.1,
            metalness: 0.2
        });
        water = new THREE.Mesh(waterGeometry, waterMaterial);
        water.position.y = 0.5; // Fixed water level
        water.receiveShadow = true;
        scene.add(water);

        // --- Trees ---
        const treeCount = 20;
        const trunkMat = new THREE.MeshStandardMaterial({ color: 0x4d2902 });
        const foliageMat = new THREE.MeshStandardMaterial({ color: 0x1a470a, flatShading: true });

        for (let i = 0; i < treeCount; i++) {
            let x, z, h;
            let attempts = 0;
            // Find a valid land position
            do {
                x = (Math.random() - 0.5) * (WORLD_SIZE * 0.8);
                z = (Math.random() - 0.5) * (WORLD_SIZE * 0.8);
                h = noise(x, z);
                attempts++;
            } while (h < WATER_LEVEL + 0.2 && attempts < 50);

            if (attempts < 50) {
                const treeGroup = new THREE.Group();
                
                // Trunk
                const trunkGeo = new THREE.CylinderGeometry(0.2, 0.4, 1.5, 6);
                const trunk = new THREE.Mesh(trunkGeo, trunkMat);
                trunk.position.y = 0.75;
                trunk.castShadow = true;
                treeGroup.add(trunk);

                // Foliage
                const foliageGeo = new THREE.ConeGeometry(1.2, 3, 6);
                const foliage = new THREE.Mesh(foliageGeo, foliageMat);
                foliage.position.y = 2.5;
                foliage.castShadow = true;
                treeGroup.add(foliage);

                treeGroup.position.set(x, h, z);
                scene.add(treeGroup);
            }
        }

        window.addEventListener('resize', onWindowResize);
    }

    function onWindowResize() {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    }

    function animate() {
        requestAnimationFrame(animate);
        const elapsed = clock.getElapsedTime();

        // --- Sun/Sky Cycle Logic ---
        // Map elapsed time to a 0-1 cycle over 20 seconds
        const cycle = (elapsed % SUN_CYCLE_DURATION) / SUN_CYCLE_DURATION;
        const angle = cycle * Math.PI * 2;

        // Sun Position (Orbiting)
        sunLight.position.set(Math.cos(angle) * 80, Math.sin(angle) * 80, 20);
        
        // Sky Color Interpolation (Day -> Sunset -> Night)
        // We use a sine wave to transition between colors
        const dayColor = new THREE.Color(0x87ceeb);
        const sunsetColor = new THREE.Color(0xffa500);
        const nightColor = new THREE.Color(0x111122);

        // Determine current phase
        // 0.0-0.4: Day, 0.4-0.6: Sunset, 0.6-1.0: Night/Dusk
        if (cycle < 0.4) {
            const t = cycle / 0.4;
            skySphere.material.color.lerpColors(dayColor, sunsetColor, t);
            sunLight.intensity = 1.5 * (1 - t);
        } else if (cycle < 0.6) {
            const t = (cycle - 0.4) / 0.2;
            skySphere.material.color.lerpColors(sunsetColor, nightColor, t);
            sunLight.intensity = 1.5 * (1 - t);
        } else {
            const t = (cycle - 0.6) / 0.4;
            skySphere.material.color.lerpColors(nightColor, dayColor, t);
            sunLight.intensity = 0.1 + (1.5 * t);
        }
        sunLight.color.copy(skySphere.material.color);

        // --- Water Animation ---
        const waterPos = waterGeometry.attributes.position;
        for (let i = 0; i < waterPos.count; i++) {
            const x = waterPos.getX(i);
            const z = waterPos.getZ(i);
            // Simple sine wave displacement for the surface
            const wave = Math.sin(x * 0.2 + elapsed) * 0.1 + Math.sin(z * 0.2 + elapsed) * 0.1;
            waterPos.setY(i, wave);
        }
        waterPos.needsUpdate = true;

        controls.update();
        renderer.render(scene, camera);
    }

    init();
    animate();
</script>
</body>
</html>

```