```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Three.js Japanese Garden</title>
    <style>
        body { margin: 0; overflow: hidden; background-color: #87CEEB; }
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

    // --- Scene Setup ---
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x87CEEB); // Sky blue
    scene.fog = new THREE.Fog(0x87CEEB, 20, 100);

    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    document.body.appendChild(renderer.domElement);

    // --- Lighting ---
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);

    const sunLight = new THREE.DirectionalLight(0xfffaf0, 1.2);
    sunLight.position.set(50, 100, 50);
    sunLight.castShadow = true;
    sunLight.shadow.camera.left = -50;
    sunLight.shadow.camera.right = 50;
    sunLight.shadow.camera.top = 50;
    sunLight.shadow.camera.bottom = -50;
    sunLight.shadow.mapSize.width = 2048;
    sunLight.shadow.mapSize.height = 2048;
    scene.add(sunLight);

    // --- Ground & Environment ---
    const groundGeo = new THREE.PlaneGeometry(200, 200);
    const groundMat = new THREE.MeshStandardMaterial({ color: 0x4a7c44 }); // Grass green
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);

    // --- Mount Fuji ---
    function createFuji() {
        const fujiGroup = new THREE.Group();
        // Main volcano
        const baseGeo = new THREE.ConeGeometry(40, 30, 4);
        const baseMat = new THREE.MeshStandardMaterial({ color: 0x444444 });
        const base = new THREE.Mesh(baseGeo, baseMat);
        base.position.set(0, 15, -80);
        base.castShadow = true;
        base.receiveShadow = true;
        fujiGroup.add(base);

        // Snow cap
        const snowGeo = new THREE.ConeGeometry(15, 12, 4);
        const snowMat = new THREE.MeshStandardMaterial({ color: 0xffffff });
        const snow = new THREE.Mesh(snowGeo, snowMat);
        snow.position.set(0, 22, -80);
        fujiGroup.add(snow);

        scene.add(fujiGroup);
    }
    createFuji();

    // --- Koi Pond ---
    const pondGroup = new THREE.Group();
    const pondGeo = new THREE.CircleGeometry(12, 32);
    const pondMat = new THREE.MeshStandardMaterial({ 
        color: 0x0077be, 
        transparent: true, 
        opacity: 0.8, 
        roughness: 0.1, 
        metalness: 0.5 
    });
    const pond = new THREE.Mesh(pondGeo, pondMat);
    pond.rotation.x = -Math.PI / 2;
    pond.position.set(0, 0.05, 0);
    pond.receiveShadow = true;
    scene.add(pond);

    // Koi Fish
    const koiCount = 6;
    const koiMeshes = [];
    const koiData = [];

    for (let i = 0; i < koiCount; i++) {
        const koiGeo = new THREE.SphereGeometry(0.3, 8, 8);
        koiGeo.scale(1.5, 0.4, 0.6);
        const koiMat = new THREE.MeshStandardMaterial({ color: i % 2 === 0 ? 0xff8c00 : 0xffffff });
        const koi = new THREE.Mesh(koiGeo, koiMat);
        scene.add(koi);
        koiMeshes.push(koi);
        koiData.push({
            angle: Math.random() * Math.PI * 2,
            radius: 2 + Math.random() * 6,
            speed: 0.005 + Math.random() * 0.01
        });
    }

    // --- Sakura Trees ---
    function createSakuraTree(x, z) {
        const treeGroup = new THREE.Group();

        // Procedural Trunk (Multiple segments)
        const trunkMat = new THREE.MeshStandardMaterial({ color: 0x3d2b1f });
        const segments = 4;
        for (let i = 0; i < segments; i++) {
            const segGeo = new THREE.CylinderGeometry(0.4 - i*0.1, 0.5 - i*0.1, 1.5);
            const seg = new THREE.Mesh(segGeo, trunkMat);
            seg.position.y = i * 1.2;
            seg.rotation.set(Math.random()*0.2, Math.random()*0.2, Math.random()*0.2);
            seg.castShadow = true;
            treeGroup.add(seg);
        }

        // Canopy (Pink Blossom clusters)
        const canopyMat = new THREE.MeshStandardMaterial({ 
            color: 0xffb7c5, 
            transparent: true, 
            opacity: 0.9 
        });
        const canopyCount = 25;
        for (let i = 0; i < canopyCount; i++) {
            const blossomGeo = new THREE.SphereGeometry(0.8, 6, 6);
            const blossom = new THREE.Mesh(blossomGeo, canopyMat);
            blossom.position.set(
                (Math.random() - 0.5) * 4,
                3 + (Math.random() - 0.5) * 3,
                (Math.random() - 0.5) * 4
            );
            blossom.castShadow = true;
            treeGroup.add(blossom);
        }

        treeGroup.position.set(x, 0, z);
        scene.add(treeGroup);
    }

    createSakuraTree(-10, -10);
    createSakuraTree(12, -5);
    createSakuraTree(-5, 15);

    // --- Extra Elements: Torii Gate ---
    function createTorii(x, z) {
        const toriiGroup = new THREE.Group();
        const mat = new THREE.MeshStandardMaterial({ color: 0xcc0000 });
        
        const pillar1 = new THREE.Mesh(new THREE.BoxGeometry(0.4, 4, 0.4), mat);
        pillar1.position.set(-2, 2, 0);
        pillar1.castShadow = true;
        
        const pillar2 = new THREE.Mesh(new THREE.BoxGeometry(0.4, 4, 0.4), mat);
        pillar2.position.set(2, 2, 0);
        pillar2.castShadow = true;

        const beam1 = new THREE.Mesh(new THREE.BoxGeometry(5, 0.4, 0.5), mat);
        beam1.position.set(0, 3.8, 0);
        beam1.castShadow = true;

        const beam2 = new THREE.Mesh(new THREE.BoxGeometry(5.5, 0.3, 0.4), mat);
        beam2.position.set(0, 4.2, 0);
        beam2.castShadow = true;

        toriiGroup.add(pillar1, pillar2, beam1, beam2);
        toriiGroup.position.set(x, 0, z);
        scene.add(toriiGroup);
    }
    createTorii(15, 15);

    // --- Extra Elements: Stone Lantern ---
    function createLantern(x, z) {
        const lanternGroup = new THREE.Group();
        const stoneMat = new THREE.MeshStandardMaterial({ color: 0x888888 });
        
        const base = new THREE.Mesh(new THREE.BoxGeometry(1, 0.5, 1), stoneMat);
        const pillar = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 1.5), stoneMat);
        pillar.position.y = 1;
        const head = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.2, 1.2), stoneMat);
        head.position.y = 2;
        
        const light = new THREE.PointLight(0xffaa00, 10, 5);
        light.position.set(0, 2, 0);
        
        lanternGroup.add(base, pillar, head, light);
        lanternGroup.position.set(x, 0, z);
        scene.add(lanternGroup);
    }
    createLantern(-8, 5);

    // --- Falling Petals (Particle System) ---
    const petalCount = 300;
    const petalGeo = new THREE.BufferGeometry();
    const petalPos = new Float32Array(petalCount * 3);
    const petalVel = new Float32Array(petalCount * 3);
    const petalScale = new Float32Array(petalCount);

    for (let i = 0; i < petalCount; i++) {
        petalPos[i * 3] = (Math.random() - 0.5) * 40;
        petalPos[i * 3 + 1] = Math.random() * 20;
        petalPos[i * 3 + 2] = (Math.random() - 0.5) * 40;
        
        petalVel[i * 3] = (Math.random() - 0.5) * 0.02;
        petalVel[i * 3 + 1] = -0.01 - Math.random() * 0.02;
        petalVel[i * 3 + 2] = (Math.random() - 0.5) * 0.02;
        
        petalScale[i] = Math.random();
    }

    petalGeo.setAttribute('position', new THREE.BufferAttribute(petalPos, 3));
    const petalMat = new THREE.PointsMaterial({
        color: 0xffb7c5,
        size: 0.15,
        transparent: true,
        opacity: 0.8
    });
    const petalSystem = new THREE.Points(petalGeo, petalMat);
    scene.add(petalSystem);

    // --- Animation Loop ---
    const clock = new THREE.Clock();

    function animate() {
        requestAnimationFrame(animate);
        const delta = clock.getDelta();
        const elapsed = clock.getElapsedTime();

        // 1. Camera Movement (Slow Orbit)
        const camRadius = 40;
        camera.position.x = Math.sin(elapsed * 0.15) * camRadius;
        camera.position.z = Math.cos(elapsed * 0.15) * camRadius;
        camera.position.y = 25 + Math.sin(elapsed * 0.1) * 10;
        camera.lookAt(0, 5, 0);

        // 2. Petal Animation
        const positions = petalGeo.attributes.position.array;
        for (let i = 0; i < petalCount; i++) {
            const idx = i * 3;
            // Apply velocity
            positions[idx] += petalVel[idx];
            positions[idx + 1] += petalVel[idx + 1];
            positions[idx + 2] += petalVel[idx + 2];

            // Wind effect
            positions[idx] += Math.sin(elapsed + i) * 0.005;

            // Recycle petals
            if (positions[idx + 1] < 0) {
                positions[idx + 1] = 20;
                positions[idx] = (Math.random() - 0.5) * 40;
                positions[idx + 2] = (Math.random() - 0.5) * 40;
            }
        }
        petalGeo.attributes.position.needsUpdate = true;

        // 3. Koi Movement
        koiMeshes.forEach((mesh, i) => {
            const data = koiData[i];
            data.angle += data.speed;
            mesh.position.x = Math.cos(data.angle) * data.radius;
            mesh.position.z = Math.sin(data.angle) * data.radius;
            mesh.position.y = 0.1;
            // Make fish "swim" by rotating towards direction
            mesh.rotation.y = -data.angle;
        });

        // 4. Water Surface "Animation" (Subtle scale/pulse)
        pond.scale.set(
            1 + Math.sin(elapsed * 0.5) * 0.01,
            1 + Math.cos(elapsed * 0.5) * 0.01,
            1
        );

        renderer.render(scene, camera);
    }

    // Handle Resize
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