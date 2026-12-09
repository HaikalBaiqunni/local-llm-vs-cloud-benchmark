```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>3D Inline-4 Engine Cutaway</title>
    <style>
        body { margin: 0; overflow: hidden; background-color: #111; font-family: sans-serif; }
        canvas { display: block; }
        #ui {
            position: absolute;
            top: 20px;
            left: 20px;
            color: #00ffcc;
            font-size: 24px;
            font-weight: bold;
            text-shadow: 0 0 10px rgba(0, 255, 204, 0.5);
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
    <div id="ui">RPM: <span id="rpm-val">0</span></div>
    <script type="module">
        import * as THREE from 'three';
        import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

        // --- Configuration ---
        const RPM = 1200;
        const R_CRANK = 1.2;
        const L_ROD = 4.5;
        const CYL_SPACING = 4.0;
        const CYL_RADIUS = 1.8;
        const CYL_HEIGHT = 12.0;

        // --- Setup ---
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x050505);

        const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(15, 10, 15);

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

        const mainLight = new THREE.DirectionalLight(0xffffff, 1.5);
        mainLight.position.set(10, 20, 10);
        mainLight.castShadow = true;
        scene.add(mainLight);

        const blueLight = new THREE.PointLight(0x00ffff, 1, 50);
        blueLight.position.set(-10, 5, -10);
        scene.add(blueLight);

        // --- Materials ---
        const metalMat = new THREE.MeshPhysicalMaterial({
            color: 0xaaaaaa,
            metalness: 1.0,
            roughness: 0.2,
            clearcoat: 1.0
        });

        const darkMetalMat = new THREE.MeshPhysicalMaterial({
            color: 0x333333,
            metalness: 0.9,
            roughness: 0.4
        });

        const glassMat = new THREE.MeshPhysicalMaterial({
            color: 0x00ccff,
            transparent: true,
            opacity: 0.2,
            metalness: 0.1,
            roughness: 0.1,
            transmission: 0.5,
            thickness: 1.0
        });

        // --- Engine Construction ---
        const engineGroup = new THREE.Group();
        scene.add(engineGroup);

        // Crankshaft Group (The rotating part)
        const crankshaftGroup = new THREE.Group();
        engineGroup.add(crankshaftGroup);

        // Main Shaft
        const shaftGeom = new THREE.CylinderGeometry(0.6, 0.6, 20, 32);
        shaftGeom.rotateX(Math.PI / 2); // Align with Z axis
        const shaft = new THREE.Mesh(shaftGeom, metalMat);
        crankshaftGroup.add(shaft);

        // Flywheel
        const flywheelGeom = new THREE.CylinderGeometry(3, 3, 1.5, 32);
        flywheelGeom.rotateX(Math.PI / 2);
        const flywheel = new THREE.Mesh(flywheelGeom, metalMat);
        flywheel.position.z = 9;
        crankshaftGroup.add(flywheel);

        // Cylinder Layout Data
        // Phases: 1&4 together (0), 2&3 together (PI)
        const cylData = [
            { z: -6, phase: 0 },   // Cyl 1
            { z: -2, phase: Math.PI }, // Cyl 2
            { z: 2, phase: Math.PI },  // Cyl 3
            { z: 6, phase: 0 }    // Cyl 4
        ];

        const pistons = [];
        const rods = [];
        const pins = []; // To track crank pin positions in world space

        cylData.forEach((data, i) => {
            // 1. Translucent Cylinder (Block)
            const cylGeom = new THREE.CylinderGeometry(CYL_RADIUS, CYL_RADIUS, CYL_HEIGHT, 32);
            const cylMesh = new THREE.Mesh(cylGeom, glassMat);
            cylMesh.position.z = data.z;
            engineGroup.add(cylMesh);

            // 2. Crankshaft Throw/Pin
            // The pin is a small cylinder that rotates with the shaft
            const pinGeom = new THREE.CylinderGeometry(0.4, 0.4, 1.5, 16);
            pinGeom.rotateX(Math.PI / 2);
            const pin = new THREE.Mesh(pinGeom, metalMat);
            // Position the pin relative to the shaft center
            // We place it at the offset z, and offset it by R_CRANK in X
            pin.position.set(R_CRANK, 0, data.z);
            crankshaftGroup.add(pin);
            pins.push(pin);

            // 3. Piston
            const pistonGeom = new THREE.CylinderGeometry(CYL_RADIUS * 0.9, CYL_RADIUS * 0.9, 1.5, 32);
            const piston = new THREE.Mesh(pistonGeom, metalMat);
            engineGroup.add(piston);
            pistons.push(piston);

            // 4. Connecting Rod
            const rodGeom = new THREE.BoxGeometry(0.6, 0.6, 1);
            const rod = new THREE.Mesh(rodGeom, darkMetalMat);
            engineGroup.add(rod);
            rods.push(rod);
        });

        // --- Animation Logic ---
        const rpmDisplay = document.getElementById('rpm-val');
        let angle = 0;

        function animate() {
            requestAnimationFrame(animate);

            // Calculate rotation delta
            // RPM to rad/s: (RPM * 2PI) / 60
            const radPerSec = (RPM * Math.PI * 2) / 60;
            const dt = 0.016; // Approx 60fps
            angle += radPerSec * dt;
            
            // Update Crankshaft
            crankshaftGroup.rotation.z = angle;

            // Update Pistons and Rods
            for (let i = 0; i < 4; i++) {
                const data = cylData[i];
                const pinObj = pins[i];
                const pistonObj = pistons[i];
                const rodObj = rods[i];

                // The pin's position is updated by the crankshaftGroup rotation
                // We need its world position for the kinematics
                const pinWorldPos = new THREE.Vector3();
                pinObj.getWorldPosition(pinWorldPos);

                // The pin's rotation relative to the crank is constant, 
                // but its position is determined by the shaft rotation.
                // However, since the pin is a child of the rotating group,
                // its rotation is already handled. We just need the math.
                
                // theta is the angle of the crankshaft
                const theta = angle + data.phase;

                // Slider-Crank Kinematics (Z-axis engine)
                // Piston moves along Z. Crank pin rotates in XZ plane.
                // Pin local pos in group: [R_CRANK, 0, data.z]
                // Pin world pos: 
                // x = R_CRANK * cos(theta)
                // y = R_CRANK * sin(theta)
                // z = data.z + R_CRANK * sin(theta) -- No, let's use the 2D projection logic:
                
                // Corrected 3D Kinematics for Z-axis engine:
                // Crank pin rotates in the XZ plane (around Y axis)
                // But our shaft rotates around Z. So the pin rotates in the XY plane.
                // Let's use:
                // pin.x = R_CRANK * sin(theta)
                // pin.y = R_CRANK * cos(theta)
                // pin.z = data.z
                
                // Wait, if the shaft rotates around Z, the pin rotates in XY.
                // Let's define the pin position relative to the shaft:
                // In the shaft's local space, the pin is at [R_CRANK, 0, data.z]
                // When the shaft rotates by 'angle', the pin's position is:
                // x = R_CRANK * cos(angle)
                // y = R_CRANK * sin(angle)
                // z = data.z
                // BUT the pin is also offset by 'phase'.
                // Actually, the 'phase' is part of the 'angle' for that specific throw.
                
                // Let's simplify: The crankshaft group rotates. 
                // The pin is a child. Its position in WORLD space is:
                // We'll calculate the piston position based on the pin's world position.
                
                const px = pinWorldPos.x;
                const py = pinWorldPos.y;
                const pz = pinWorldPos.z;

                // Piston is at [0, 0, pistonZ]
                // Distance between [px, py, pz] and [0, 0, pistonZ] must be L_ROD
                // L^2 = (px-0)^2 + (py-0)^2 + (pz-pistonZ)^2
                // L^2 = px^2 + py^2 + (pz-pistonZ)^2
                // (pz-pistonZ)^2 = L^2 - px^2 - py^2
                // pistonZ = pz - sqrt(L^2 - px^2 - py^2) 
                // OR pistonZ = pz + sqrt(L^2 - px^2 - py^2)
                // Since the piston is "above" the crank, we use the + version.
                
                const distSq = px * px + py * py;
                const pistonZ = pz + Math.sqrt(Math.max(0, L_ROD * L_ROD - distSq));
                
                pistonObj.position.set(0, 0, pistonZ);

                // Rod connects pinWorldPos to piston position
                const pistonPos = new THREE.Vector3(0, 0, pistonZ);
                rodObj.position.copy(pinWorldPos).add(pistonPos).multiplyScalar(0.5);
                rodObj.lookAt(pistonPos);
                // Since BoxGeometry's length is Z, and lookAt points Z at target:
                const currentDist = pinWorldPos.distanceTo(pistonPos);
                rodObj.scale.set(0.5, 0.5, currentDist);
            }

            rpmDisplay.innerText = Math.floor(RPM);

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