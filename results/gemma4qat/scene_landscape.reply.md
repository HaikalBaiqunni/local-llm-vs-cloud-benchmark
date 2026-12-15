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

    // --- Configuration & Constants ---
    const WORLD_SIZE = 100;
    const SEGMENTS = 100;
    const TREE_COUNT = 25;
    const CYCLE_TIME = 20; // seconds for one full day/night cycle

    // --- Noise Function (Pseudo-Perlin) ---
    // Since we can't use external noise libraries, we use layered sine waves to simulate terrain.
    function getNoise(x, z) {
        let h = 0;
        let freq = 0.03;
        let amp = 6;
        // Octaves
        for (let i = 0; i < 4; i++) {
            h += Math.sin(x * freq) * Math.cos(z * freq) * amp;
            h += Math.sin(x * freq * 2.5) * Math.sin(z * freq * 2.5) * (amp * 0.5);
            freq *= 2.2;
            amp *= 0.45;
        }
        return h;
    }

    // --- Scene Setup ---
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.set(60, 40, 60);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    document.body.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.autoRotate = true;
    controls.autoRotateSpeed = 0.5;

    // --- Sky & Sun ---
    // A large sphere to act as the sky
    const skyGeo = new THREE.SphereGeometry(500, 32, 32);
    const skyMat = new THREE.ShaderMaterial({
        uniforms: {
            uColorDay: { value: new THREE.Color(0x87CEEB) },
            uColorSunset: { value: new THREE.Color(0xff7e5f) },
            uSunPos: { value: new THREE.Vector3(0, 1, 0) }
        },
        vertexShader: `
            varying vec3 vNormal;
            varying vec3 vWorldPosition;
            void main() {
                vNormal = normalize(matNormalMatrix * normal);
                vec4 worldPosition = modelMatrix * vec4(position, 1.0);
                vWorldPosition = worldPosition.xyz;
                gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
            }
        `,
        fragmentShader: `
            uniform vec3 uColorDay;
            uniform vec3 uColorSunset;
            uniform vec3 uSunPos;
            varying vec3 vNormal;
            varying vec3 vWorldPosition;
            void main() {
                float intensity = pow(clamp(dot(vNormal, uSunPos), 0.0, 1.0), 2.0);
                vec3 color = mix(uColorDay, uColorSunset, clamp(uSunPos.y, 0.0, 1.0));
                gl_FragColor = vec4(color + intensity * 0.2, 1.0);
            }
        `,
        side: THREE.BackSide
    });
    const sky = new THREE.Mesh(skyGeo, skyMat);
    scene.add(sky);

    const sunLight = new THREE.DirectionalLight(0xffffff, 1.5);
    sunLight.castShadow = true;
    sunLight.shadow.camera.left = -70;
    sunLight.shadow.camera.right = 70;
    sunLight.shadow.camera.top = 70;
    sunLight.shadow.camera.bottom = -70;
    sunLight.shadow.mapSize.width = 2048;
    sunLight.shadow.mapSize.height = 2048;
    scene.add(sunLight);

    const sunMesh = new THREE.Mesh(
        new THREE.SphereGeometry(3, 16, 16),
        new THREE.MeshBasicMaterial({ color: 0xffff00 })
    );
    scene.add(sunMesh);

    const ambientLight = new THREE.AmbientLight(0xffffff, 0.4);
    scene.add(ambientLight);

    // --- Terrain Generation ---
    const terrainGeo = new THREE.PlaneGeometry(WORLD_SIZE, WORLD_SIZE, SEGMENTS, SEGMENTS);
    terrainGeo.rotateX(-Math.PI / 2);

    const positions = terrainGeo.attributes.position.array;
    const colors = new Float32Array(positions.length);
    const colorObj = new THREE.Color();

    for (let i = 0; i < positions.length; i += 3) {
        const x = positions[i];
        const z = positions[i + 2];
        const y = getNoise(x, z);
        positions[i + 1] = y;

        // Color by height
        if (y < 1.5) {
            colorObj.setHex(0x3a5a40); // Grass/Dark Green
        } else if (y < 4) {
            colorObj.setHex(0x777777); // Rock/Grey
        } else {
            colorObj.setHex(0xffffff); // Snow/White
        }
        colors[i] = colorObj.r;
        colors[i + 1] = colorObj.g;
        colors[i + 2] = colorObj.b;
    }
    terrainGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    terrainGeo.computeVertexNormals();

    const terrainMat = new THREE.MeshStandardMaterial({ 
        vertexColors: true, 
        flatShading: true,
        roughness: 0.8
    });
    const terrain = new THREE.Mesh(terrainGeo, terrainMat);
    terrain.receiveShadow = true;
    scene.add(terrain);

    // --- Water ---
    const waterGeo = new THREE.PlaneGeometry(WORLD_SIZE, WORLD_SIZE, 32, 32);
    waterGeo.rotateX(-Math.PI / 2);
    const waterMat = new THREE.ShaderMaterial({
        uniforms: {
            uTime: { value: 0.0 },
            uColor: { value: new THREE.Color(0x0077be) }
        },
        vertexShader: `
            uniform float uTime;
            varying float vWave;
            void main() {
                vec3 pos = position;
                float wave = sin(pos.x * 0.5 + uTime) * 0.2 + cos(pos.z * 0.5 + uTime) * 0.2;
                pos.y += wave;
                vWave = wave;
                gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
            }
        `,
        fragmentShader: `
            uniform vec3 uColor;
            varying float vWave;
            void main() {
                gl_FragColor = vec4(uColor + vWave * 0.1, 0.7);
            }
        `,
        transparent: true
    });
    const water = new THREE.Mesh(waterGeo, waterMat);
    water.position.y = 0.2; // Slightly above ground level
    water.receiveShadow = true;
    scene.add(water);

    // --- Trees ---
    function createTree(x, z, y) {
        const treeGroup = new THREE.Group();

        // Trunk
        const trunkGeo = new THREE.CylinderGeometry(0.2, 0.3, 1.5, 6);
        const trunkMat = new THREE.MeshStandardMaterial({ color: 0x4d2926, flatShading: true });
        const trunk = new THREE.Mesh(trunkGeo, trunkMat);
        trunk.position.y = 0.75;
        trunk.castShadow = true;
        treeGroup.add(trunk);

        // Foliage
        const leavesGeo = new THREE.ConeGeometry(1, 2.5, 6);
        const leavesMat = new THREE.MeshStandardMaterial({ color: 0x2d4c1e, flatShading: true });
        const leaves = new THREE.Mesh(leavesGeo, leavesMat);
        leaves.position.y = 2.2;
        leaves.castShadow = true;
        treeGroup.add(leaves);

        treeGroup.position.set(x, y, z);
        return treeGroup;
    }

    for (let i = 0; i < TREE_COUNT; i++) {
        const rx = (Math.random() - 0.5) * (WORLD_SIZE * 0.8);
        const rz = (Math.random() - 0.5) * (WORLD_SIZE * 0.8);
        const ry = getNoise(rx, rz);

        // Ensure tree is on land (not in water) and not too high (snow)
        if (ry > 1.8 && ry < 5) {
            scene.add(createTree(rx, rz, ry));
        }
    }

    // --- Animation Loop ---
    const clock = new THREE.Clock();

    function animate() {
        requestAnimationFrame(animate);
        const elapsed = clock.getElapsedTime();
        const cycle = (elapsed % CYCLE_TIME) / CYCLE_TIME; // 0 to 1
        const angle = cycle * Math.PI * 2;

        // Move Sun
        const sunX = Math.cos(angle) * 50;
        const sunY = Math.sin(angle) * 50;
        const sunZ = Math.sin(angle) * 20;
        sunLight.position.set(sunX, sunY, sunZ);
        sunMesh.position.set(sunX, sunY, sunZ);

        // Update Sky
        skyMat.uniforms.uSunPos.value.set(sunX, sunY, sunZ);
        
        // Adjust light intensity and color based on sun height
        const sunHeightFactor = Math.max(0, sunY / 50);
        sunLight.intensity = 1.5 * sunHeightFactor + 0.2;
        ambientLight.intensity = 0.4 * sunHeightFactor + 0.1;
        
        // Water animation
        waterMat.uniforms.uTime.value = elapsed;

        controls.update();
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