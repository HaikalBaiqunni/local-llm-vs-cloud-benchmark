```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>3D Inline-4 Engine Cutaway</title>
    <style>
        body { margin: 0; overflow: hidden; background-color: #050505; }
        #ui {
            position: absolute;
            top: 20px;
            left: 20px;
            color: #00ff00;
            font-family: 'Courier New', monospace;
            font-size: 24px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.8);
            pointer-events: none;
        }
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
    <div id="ui">RPM: <span id="rpm-val">3000</span></div>
    <script type="module">
        import * as THREE from 'three';
        import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

        // --- Configuration ---
        const r = 1.0;           // Crank radius
        const l = 4.0;           // Connecting rod length
        const rpm = 3000;
        const pistonRadius = 0.8;
        const pistonHeight = 1.2;
        const shaftRadius = 0.4;
        const zOffsets = [-6, -2, 2, 6];
        const thetaOffsets = [0, Math.PI, Math.PI, 0]; // Inline-4: 1&4 together, 2&3 180 deg apart

        // --- Scene Setup ---
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(12, 8, 12);

        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(window.devicePixelRatio);
        renderer.shadowMap.enabled = true;
        document.body.appendChild(renderer.domElement);

        const controls = new OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.autoRotate = true;
        controls.autoRotateSpeed = 0.5;

        // --- Lighting ---
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.4);
        scene.add(ambientLight);

        const sunLight = new THREE.DirectionalLight(0xffffff, 1.5);
        sunLight.position.set(10, 20, 10);
        sunLight.castShadow = true;
        scene.add(sunLight);

        const fillLight = new THREE.PointLight(0x0088ff, 1, 50);
        fillLight.position.set(-10, 5, -10);
        scene.add(fillLight);

        // --- Materials ---
        const metalMat = new THREE.MeshStandardMaterial({
            color: 0x888888,
            metalness: 1.0,
            roughness: 0.2
        });
        const darkMetalMat = new THREE.MeshStandardMaterial({
            color: 0x333333,
            metalness: 1.0,
            roughness: 0.4
        });
        const cylinderMat = new THREE.MeshStandardMaterial({
            color: 0xaaaaaa,
            transparent: true,
            opacity: 0.2,
            side: THREE.DoubleSide
        });

        // --- Engine Group ---
        const engineGroup = new THREE.Group();
        scene.add(engineGroup);

        // 1. Crankshaft Shaft
        const shaftGeom = new THREE.CylinderGeometry(shaftRadius, shaftRadius, 16, 32);
        const shaft = new THREE.Mesh(shaftGeom, metalMat);
        shaft.rotation.x = Math.PI / 2; // Align with Z axis
        engineGroup.add(shaft);

        // 2. Crankshaft Throws (Pins)
        const throwGroups = [];
        const pinGeom = new THREE.CylinderGeometry(0.2, 0.2, 2 * r, 16);
        
        for (let i = 0; i < 4; i++) {
            const group = new THREE.Group();
            group.position.set(0, 0, zOffsets[i]);
            
            const pin = new THREE.Mesh(pinGeom, metalMat);
            pin.rotation.z = Math.PI / 2; // Align pin axis with X
            pin.position.set(0, r, 0);    // Offset pin from shaft center
            
            group.add(pin);
            shaft.add(group); // Attach to shaft so it rotates
            throwGroups.push({ group, offset: thetaOffsets[i] });
        }

        // 3. Pistons, Rods, and Sleeves
        const pistons = [];
        const rods = [];
        const sleeves = [];

        const pistonGeom = new THREE.CylinderGeometry(pistonRadius, pistonRadius, 1, 32);
        const rodGeom = new THREE.BoxGeometry(0.4, 0.4, 1);
        const sleeveGeom = new THREE.CylinderGeometry(pistonRadius, pistonRadius, 1, 32);

        for (let i = 0; i < 4; i++) {
            // Piston
            const piston = new THREE.Mesh(pistonGeom, metalMat);
            piston.rotation.z = Math.PI / 2; // Align with X axis
            piston.scale.set(1, pistonHeight, 1);
            engineGroup.add(piston);
            pistons.push(piston);

            // Rod
            const rod = new THREE.Mesh(rodGeom, darkMetalMat);
            engineGroup.add(rod);
            rods.push(rod);

            // Sleeve (Translucent Cylinder)
            const sleeve = new THREE.Mesh(sleeveGeom, cylinderMat);
            sleeve.rotation.z = Math.PI / 2;
            // Sleeve length covers the piston's entire movement range
            const sleeveLen = 2 * (l + r + 1); 
            sleeve.scale.set(1, sleeveLen, 1);
            sleeve.position.set(l, 0, zOffsets[i]);
            engineGroup.add(sleeve);
            sleeves.push(sleeve);
        }

        // 4. Flywheel
        const flywheelGeom = new THREE.CylinderGeometry(2.5, 2.5, 0.6, 32);
        const flywheel = new THREE.Mesh(flywheelGeom, darkMetalMat);
        flywheel.rotation.x = Math.PI / 2;
        flywheel.position.set(0, 0, -8);
        shaft.add(flywheel);

        // --- Animation Loop ---
        const rpmValEl = document.getElementById('rpm-val');
        let angle = 0;
        const clock = new THREE.Clock();

        function animate() {
            requestAnimationFrame(animate);
            const delta = clock.getDelta();
            
            // Update angle based on RPM
            const angularVelocity = (rpm * Math.PI * 2) / 60;
            angle += angularVelocity * delta;
            shaft.rotation.z = angle;

            for (let i = 0; i < 4; i++) {
                const currentAngle = angle + throwGroups[i].offset;
                const zPos = zOffsets[i];

                // 1. Crank Pin Position (World space relative to engineGroup)
                // The pin is at (r*cos(a), r*sin(a), z)
                const pinX = r * Math.cos(currentAngle);
                const pinY = r * Math.sin(currentAngle);
                const pinPos = new THREE.Vector3(pinX, pinY, zPos);

                // 2. Piston Position (Slider-Crank Kinematics)
                // x = r*cos(a) + sqrt(l^2 - r^2*sin^2(a))
                const pistonX = r * Math.cos(currentAngle) + Math.sqrt(l * l - Math.pow(r * Math.sin(currentAngle), 2));
                const pistonPos = new THREE.Vector3(pistonX, 0, zPos);

                // Update Piston
                pistons[i].position.copy(pistonPos);

                // 3. Connecting Rod
                // Connect pinPos to pistonPos
                const rodDist = pinPos.distanceTo(pistonPos);
                rods[i].position.copy(pinPos);
                rods[i].lookAt(pistonPos);
                rods[i].translateZ(rodDist / 2);
                rods[i].scale.set(1, 1, rodDist); // Scale Z to match distance
            }

            controls.update();
            renderer.render(scene, camera);
        }

        // --- Resize Handler ---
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