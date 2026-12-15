```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>3D Inline 4-Cylinder Engine</title>
    <style>
        body { margin: 0; overflow: hidden; background-color: #050505; }
        canvas { display: block; }
        #ui {
            position: absolute;
            top: 20px;
            left: 20px;
            color: #00ff00;
            font-family: 'Courier New', Courier, monospace;
            font-size: 24px;
            text-shadow: 0 0 10px #00ff00;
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
    <div id="ui">RPM: 0</div>
    <script type="module">
        import * as THREE from 'three';

        // --- Configuration ---
        const R = 0.6;               // Crank radius
        const L = 2.5;               // Connecting rod length
        const OFFSET_X = 3.5;        // Piston offset from crank center
        const RPM_BASE = 1200;       // Base RPM
        const CYL_COUNT = 4;

        // --- Scene Setup ---
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(window.devicePixelRatio);
        renderer.shadowMap.enabled = true;
        document.body.appendChild(renderer.domElement);

        const ui = document.getElementById('ui');

        // --- Lighting ---
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.5);
        scene.add(ambientLight);

        const dirLight = new THREE.DirectionalLight(0xffffff, 1.5);
        dirLight.position.set(10, 20, 10);
        dirLight.castShadow = true;
        scene.add(dirLight);

        const pointLight = new THREE.PointLight(0xffffff, 1);
        pointLight.position.set(-5, 5, 5);
        scene.add(pointLight);

        // --- Materials ---
        const metalMat = new THREE.MeshStandardMaterial({ 
            color: 0xaaaaaa, 
            metalness: 1.0, 
            roughness: 0.2 
        });
        const darkMetalMat = new THREE.MeshStandardMaterial({ 
            color: 0x333333, 
            metalness: 1.0, 
            roughness: 0.4 
        });
        const cylinderMat = new THREE.MeshPhysicalMaterial({
            transparent: true,
            opacity: 0.25,
            transmission: 0.9,
            thickness: 0.5,
            roughness: 0.1,
            metalness: 0.1,
            color: 0xccffff
        });

        // --- Engine Components ---
        const engineGroup = new THREE.Group();
        scene.add(engineGroup);

        // 1. Crankshaft Group (Rotates)
        const crankshaftGroup = new THREE.Group();
        engineGroup.add(crankshaftGroup);

        // Crankshaft Core
        const coreGeom = new THREE.CylinderGeometry(0.25, 0.25, 12, 32);
        const core = new THREE.Mesh(coreGeom, metalMat);
        core.rotation.z = Math.PI / 2; // Lay it along X axis
        crankshaftGroup.add(core);

        // Flywheel
        const flywheelGeom = new THREE.CylinderGeometry(1.5, 1.5, 0.5, 64);
        const flywheel = new THREE.Mesh(flywheelGeom, darkMetalMat);
        flywheel.rotation.z = Math.PI / 2;
        flywheel.position.x = -5.5;
        crankshaftGroup.add(flywheel);

        // Throws and Pins
        const throws = [];
        const pins = [];
        const zPositions = [-4.5, -1.5, 1.5, 4.5];
        const thetaOffsets = [0, Math.PI, Math.PI, 0]; // I4 arrangement

        for (let i = 0; i < CYL_COUNT; i++) {
            const throwGroup = new THREE.Group();
            
            // The throw (crank arm)
            const throwGeom = new THREE.CylinderGeometry(0.2, 0.2, 1.2, 16);
            const throwMesh = new THREE.Mesh(throwGeom, darkMetalMat);
            throwMesh.position.y = 0.6;
            throwMesh.rotation.z = Math.PI / 2;
            throwGroup.add(throwMesh);

            // The crank pin (where the rod attaches)
            const pinGeom = new THREE.CylinderGeometry(0.15, 0.15, 0.4, 16);
            const pinMesh = new THREE.Mesh(pinGeom, metalMat);
            pinMesh.rotation.z = Math.PI / 2;
            pinMesh.position.y = 1.2;
            throwGroup.add(pinMesh);

            throwGroup.position.z = zPositions[i];
            crankshaftGroup.add(throwGroup);
            throws.push(throwGroup);
            pins.push(pinMesh);
        }

        // 2. Pistons and Rods Group (Not rotating, but moving)
        const pistonGroup = new THREE.Group();
        engineGroup.add(pistonGroup);

        const pistons = [];
        const rods = [];
        const rodsGeom = new THREE.CylinderGeometry(0.1, 0.1, 1, 12);
        const pistonGeom = new THREE.CylinderGeometry(0.7, 0.7, 0.6, 32);

        for (let i = 0; i < CYL_COUNT; i++) {
            // Piston
            const pMesh = new THREE.Mesh(pistonGeom, metalMat);
            pMesh.rotation.z = Math.PI / 2;
            pistonGroup.add(pMesh);
            pistons.push(pMesh);

            // Connecting Rod
            const rMesh = new THREE.Mesh(rodsGeom, metalMat);
            rMesh.scale.set(1, L, 1); // Scale to correct length
            rMesh.rotation.z = Math.PI / 2;
            pistonGroup.add(rMesh);
            rods.push(rMesh);

            // Cylinder (Translucent)
            const cylGeom = new THREE.CylinderGeometry(0.85, 0.85, 5, 32);
            const cylMesh = new THREE.Mesh(cylGeom, cylinderMat);
            cylMesh.rotation.z = Math.PI / 2;
            // Position cylinder centered on the piston's travel
            cylMesh.position.set(OFFSET_X + L, 0, zPositions[i]);
            pistonGroup.add(cylMesh);
        }

        // 3. Engine Block (Visual frame)
        const blockGeom = new THREE.BoxGeometry(10, 3, 10);
        const blockMat = new THREE.MeshPhysicalMaterial({
            color: 0x333333,
            transparent: true,
            opacity: 0.1,
            transmission: 0.5,
            roughness: 0.2
        });
        const block = new THREE.Mesh(blockGeom, blockMat);
        block.position.set(OFFSET_X, 0, 0);
        engineGroup.add(block);

        // --- Animation Loop ---
        let time = 0;
        function animate() {
            requestAnimationFrame(animate);
            time += 0.015;

            // Rotate crankshaft
            crankshaftGroup.rotation.z = time;

            // Update Piston and Rod Kinematics
            for (let i = 0; i < CYL_COUNT; i++) {
                const theta = time + thetaOffsets[i];
                
                // 1. Pin position (in crankshaft space)
                // Rotation is around Z, so pin is at (r*cos, r*sin, z)
                const pinX = R * Math.cos(theta);
                const pinY = R * Math.sin(theta);
                const pinZ = zPositions[i];

                // 2. Piston position (Slider-Crank Kinematics)
                // Formula: x_piston = r*cos(theta) + sqrt(L^2 - r^2*sin^2(theta))
                const pistonX = pinX + Math.sqrt(L * L - Math.pow(R * Math.sin(theta), 2)) + OFFSET_X;
                const pistonY = 0;
                const pistonZ = 0; // In the local engine space, piston moves on X axis

                // We need to map these to the scene. 
                // Our Crankshaft rotates around Z.
                // The pistons move along the X axis.
                // The pin is at (pinX, pinY, pinZ).
                // The piston is at (pistonX, 0, pinZ).
                
                // Wait, let's align:
                // Crankshaft axis is Z.
                // Rotation is around Z.
                // Pin position relative to crank center: [R*cos(theta), R*sin(theta), 0]
                // Piston position: [pistonX, 0, 0]
                // Rod connects Pin and Piston.
                
                // Let's recalculate pin position in WORLD space (relative to engineGroup)
                // The pin's position is relative to the crankshaftGroup.
                // Since the crankshaft is at the origin (0,0,0), we just add the pin offset.
                // However, the pin's position is actually (pinX, pinY, pinZ)
                // But we want the pin to be at (pinX, pinY, pinZ) where pinX/pinY are the crank rotation.
                
                const worldPinX = pinX;
                const worldPinY = pinY;
                const worldPinZ = pinZ;

                // The piston is at (pistonX, 0, pinZ)
                // BUT, our piston is in the pistonGroup. 
                // We must match the piston's Z to the pin's Z.
                const targetPistonX = pistonX;
                const targetPistonY = 0;
                const targetPistonZ = pinZ;

                pistons[i].position.set(targetPistonX, targetPistonY, targetPistonZ);

                // 3. Rod Kinematics
                // Rod connects Pin and Piston
                const rodMidX = (worldPinX + targetPistonX) / 2;
                const rodMidY = (worldPinY + targetPistonY) / 2;
                const rodMidZ = (worldPinZ + targetPistonZ) / 2;

                rods[i].position.set(rodMidX, rodMidY, rodMidZ);
                rods[i].lookAt(pistons[i].position);
            }

            // Camera Orbit
            camera.position.x = Math.sin(time * 0.2) * 12;
            camera.position.z = Math.cos(time * 0.2) * 12;
            camera.position.y = 6;
            camera.lookAt(OFFSET_X / 2, 0, 0);

            // Update UI
            const rpm = Math.floor(RPM_BASE + Math.sin(time * 2) * 100 + Math.random() * 10);
            ui.innerText = `RPM: ${rpm}`;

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