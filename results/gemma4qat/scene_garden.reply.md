```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Japanese Garden 3D</title>
    <style>
        body { margin: 0; overflow: hidden; background-color: #050505; }
        canvas { display: block; }
    </style>
</head>
<body>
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

        // --- Configuration & Constants ---
        const PETAL_COUNT = 300;
        const TREE_COUNT = 3;
        const KOI_COUNT = 5;

        let scene, camera, renderer, clock;
        let petals = [], koiFish = [];
        let waterMesh;

        init();
        animate();

        function init() {
            // Scene Setup
            scene = new THREE.Scene();
            scene.background = new THREE.Color(0x87ceeb); // Sky blue
            scene.fog = new THREE.FogExp2(0x87ceeb, 0.005);

            camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
            camera.position.set(40, 20, 40);

            renderer = new THREE.WebGLRenderer({ antialias: true });
            renderer.setSize(window.innerWidth, window.innerHeight);
            renderer.setPixelRatio(window.devicePixelRatio);
            renderer.shadowMap.enabled = true;
            renderer.shadowMap.type = THREE.PCFSoftShadowMap;
            document.body.appendChild(renderer.domElement);

            clock = new THREE.Clock();

            // Lighting
            const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
            scene.add(ambientLight);

            const sunLight = new THREE.DirectionalLight(0xffffff, 1.2);
            sunLight.position.set(50, 100, 50);
            sunLight.castShadow = true;
            sunLight.shadow.mapSize.width = 2048;
            sunLight.shadow.mapSize.height = 2048;
            sunLight.shadow.camera.left = -100;
            sunLight.shadow.camera.right = 100;
            sunLight.shadow.camera.top = 100;
            sunLight.shadow.camera.bottom = -100;
            scene.add(sunLight);

            createEnvironment();
            createTrees();
            createSakuraPetals();
            createKoi();
            createToriiGate();
            createStoneLantern();

            window.addEventListener('resize', onWindowResize);
        }

        function createEnvironment() {
            // Mount Fuji
            const fujiGroup = new THREE.Group();
            const fujiBase = new THREE.Mesh(
                new THREE.ConeGeometry(80, 60, 4),
                new THREE.MeshStandardMaterial({ color: 0x555555, roughness: 0.8 })
            );
            fujiBase.position.set(0, -5, -150);
            fujiBase.receiveShadow = true;
            fujiGroup.add(fujiBase);

            const fujiSnow = new THREE.Mesh(
                new THREE.ConeGeometry(18, 15, 4),
                new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5 })
            );
            fujiSnow.position.set(0, 22, -150);
            fujiGroup.add(fujiSnow);
            scene.add(fujiGroup);

            // Ground (Grass/Gravel)
            const groundGeo = new THREE.PlaneGeometry(300, 300);
            const groundMat = new THREE.MeshStandardMaterial({ color: 0x3a5a40 });
            const ground = new THREE.Mesh(groundGeo, groundMat);
            ground.rotation.x = -Math.PI / 2;
            ground.receiveShadow = true;
            scene.add(ground);

            // Koi Pond
            const pondGeo = new THREE.CircleGeometry(20, 32);
            const pondMat = new THREE.MeshStandardMaterial({ 
                color: 0x0077be, 
                transparent: true, 
                opacity: 0.7, 
                roughness: 0.1, 
                metalness: 0.5 
            });
            waterMesh = new THREE.Mesh(pondGeo, pondMat);
            waterMesh.rotation.x = -Math.PI / 2;
            waterMesh.position.set(0, 0.05, 0); // Slightly above ground
            scene.add(waterMesh);

            // Water ripples (geometry for animation)
            waterMesh.geometry = new THREE.PlaneGeometry(40, 40, 32, 32);
        }

        function createBranch(parent, length, thickness, depth) {
            if (depth <= 0) return;

            const branchGeo = new THREE.CylinderGeometry(thickness * 0.7, thickness, length, 8);
            const branchMat = new THREE.MeshStandardMaterial({ color: 0x4b3621 });
            const branch = new THREE.Mesh(branchGeo, branchMat);
            
            // Position and rotate branch
            const direction = new THREE.Vector3(0, 1, 0);
            direction.applyQuaternion(parent.quaternion);
            const offset = direction.clone().multiplyScalar(length / 2);
            branch.position.copy(parent.position).add(offset);
            branch.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), direction.clone().multiply(Math.random() - 0.5).normalize().add(new THREE.Vector3(0,1,0).normalize())); 
            // Simplified rotation for stability
            branch.rotation.z = (Math.random() - 0.5) * 0.5;
            branch.rotation.x = (Math.random() - 0.5) * 0.5;
            
            parent.add(branch);
            branch.castShadow = true;
            branch.receiveShadow = true;

            // Recurse
            const nextLength = length * 0.75;
            const nextThickness = thickness * 0.7;
            createBranch(branch, nextLength, nextThickness, depth - 1);

            // Add blossoms at the end of branches
            if (depth < 3) {
                const blossomGeo = new THREE.SphereGeometry(length * 0.8, 8, 8);
                const blossomMat = new THREE.MeshStandardMaterial({ color: 0xffb7c5, transparent: true, opacity: 0.9 });
                const blossom = new THREE.Mesh(blossomGeo, blossomMat);
                blossom.position.set(0, length / 2, 0);
                branch.add(blossom);
            }
        }

        function createTrees() {
            for (let i = 0; i < TREE_COUNT; i++) {
                const treeGroup = new THREE.Group();
                const trunkRoot = new THREE.Mesh(
                    new THREE.CylinderGeometry(1, 1.5, 2, 8),
                    new THREE.MeshStandardMaterial({ color: 0x4b3621 })
                );
                trunkRoot.position.y = 1;
                trunkRoot.castShadow = true;
                treeGroup.add(trunkRoot);
                
                createBranch(trunkRoot, 8, 1, 4);

                const x = (i - 1) * 25;
                const z = (i === 0 ? 20 : i === 1 ? -20 : 0);
                treeGroup.position.set(x, 0, z);
                scene.add(treeGroup);
            }
        }

        function createSakuraPetals() {
            const petalGeo = new THREE.PlaneGeometry(0.2, 0.2);
            const petalMat = new THREE.MeshBasicMaterial({ 
                color: 0xffc0cb, 
                side: THREE.DoubleSide,
                transparent: true,
                opacity: 0.8
            });

            for (let i = 0; i < PETAL_COUNT; i++) {
                const petal = new THREE.Mesh(petalGeo, petalMat);
                resetPetal(petal);
                scene.add(petal);
                petals.push(petal);
            }
        }

        function resetPetal(petal) {
            petal.position.set(
                (Math.random() - 0.5) * 100,
                10 + Math.random() * 20,
                (Math.random() - 0.5) * 100
            );
            petal.userData = {
                speed: 0.02 + Math.random() * 0.05,
                angle: Math.random() * Math.PI * 2,
                radius: Math.random() * 0.01
            };
        }

        function createKoi() {
            const colors = [0xff4500, 0xff8c00, 0xffffff];
            for (let i = 0; i < KOI_COUNT; i++) {
                const koiGeo = new THREE.CapsuleGeometry(0.3, 0.8, 4, 8);
                const koiMat = new THREE.MeshStandardMaterial({ color: colors[i % 3] });
                const koi = new THREE.Mesh(koiGeo, koiMat);
                koi.rotation.x = Math.PI / 2;
                koi.position.set(Math.random() * 10 - 5, 0.2, Math.random() * 10 - 5);
                scene.add(koi);
                koiFish.push({
                    mesh: koi,
                    angle: Math.random() * Math.PI * 2,
                    radius: 5 + Math.random() * 5,
                    speed: 0.01 + Math.random() * 0.02
                });
            }
        }

        function createToriiGate() {
            const redMat = new THREE.MeshStandardMaterial({ color: 0x8b0000 });
            const group = new THREE.Group();

            const pillar1 = new THREE.Mesh(new THREE.BoxGeometry(1, 10, 1), redMat);
            pillar1.position.set(-4, 5, 0);
            pillar1.castShadow = true;
            
            const pillar2 = new THREE.Mesh(new THREE.BoxGeometry(1, 10, 1), redMat);
            pillar2.position.set(4, 5, 0);
            pillar2.castShadow = true;

            const beam1 = new THREE.Mesh(new THREE.BoxGeometry(11, 1, 1), redMat);
            beam1.position.set(0, 9, 0);
            beam1.castShadow = true;

            const beam2 = new THREE.Mesh(new THREE.BoxGeometry(13, 0.8, 1), redMat);
            beam2.position.set(0, 9.8, 0);
            beam2.castShadow = true;

            group.add(pillar1, pillar2, beam1, beam2);
            group.position.set(-20, 0, -15);
            scene.add(group);
        }

        function createStoneLantern() {
            const stoneMat = new THREE.MeshStandardMaterial({ color: 0x888888 });
            const group = new THREE.Group();

            const base = new THREE.Mesh(new THREE.CylinderGeometry(1, 1.2, 1, 6), stoneMat);
            base.position.y = 0.5;
            
            const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.5, 3, 6), stoneMat);
            stem.position.y = 2.5;

            const cap = new THREE.Mesh(new THREE.ConeGeometry(1.2, 1, 6), stoneMat);
            cap.position.y = 4.5;

            const light = new THREE.Mesh(new THREE.BoxGeometry(1.2, 1.2, 1.2), new THREE.MeshBasicMaterial({ color: 0xffffaa }));
            light.position.y = 4;

            group.add(base, stem, cap, light);
            group.position.set(15, 0, -10);
            group.traverse(child => { if(child.isMesh) child.castShadow = true; });
            scene.add(group);
        }

        function onWindowResize() {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        }

        function animate() {
            requestAnimationFrame(animate);
            const time = clock.getElapsedTime();

            // 1. Animate Petals
            petals.forEach(p => {
                p.position.y -= p.userData.speed;
                p.position.x += Math.sin(time + p.userData.angle) * 0.02;
                p.position.z += Math.cos(time + p.userData.angle) * 0.02;
                p.rotation.x += 0.02;
                p.rotation.y += 0.01;

                if (p.position.y < 0.1) {
                    resetPetal(p);
                }
            });

            // 2. Animate Water
            const vertices = waterMesh.geometry.attributes.position.array;
            for (let i = 0; i < vertices.length; i += 3) {
                // Only affect Z (which is the "height" in our horizontal plane)
                // In PlaneGeometry, the 3rd component is Z. We'll use a sine wave.
                const x = vertices[i];
                const y = vertices[i+1];
                vertices[i+2] = Math.sin(x * 0.5 + time) * 0.2 + Math.cos(y * 0.5 + time) * 0.2;
            }
            waterMesh.geometry.attributes.position.needsUpdate = true;

            // 3. Animate Koi
            koiFish.forEach(k => {
                k.angle += k.speed;
                k.mesh.position.x = Math.cos(k.angle) * k.radius;
                k.mesh.position.z = Math.sin(k.angle) * k.radius;
                k.mesh.position.y = 0.2 + Math.sin(time * 2 + k.angle) * 0.1;
                k.mesh.rotation.y = -k.angle;
            });

            // 4. Camera Movement
            const camRadius = 50;
            camera.position.x = Math.sin(time * 0.15) * camRadius;
            camera.position.z = Math.cos(time * 0.15) * camRadius;
            camera.position.y = 25 + Math.sin(time * 0.1) * 5;
            camera.lookAt(0, 0, 0);

            renderer.render(scene, camera);
        }
    </script>
</body>
</html>
```