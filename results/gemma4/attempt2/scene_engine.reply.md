```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>3D Inline-4 Engine Cutaway</title>
    <style>
        body { margin: 0; overflow: hidden; background-color: #050505; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        #ui {
            position: absolute;
            top: 20px;
            left: 20px;
            color: #00ffcc;
            background: rgba(0, 0, 0, 0.7);
            padding: 15px;
            border-radius: 8px;
            border: 1px solid #00ffcc;
            pointer-events: none;
            text-shadow: 0 0 5px #00ffcc;
        }
        .label { font-size: 12px; color: #aaa; margin-bottom: 4px; }
        .value { font-size: 24px; font-weight: bold; }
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
    <div id="ui">
        <div class="label">ENGINE STATUS</div>
        <div class="value">RUNNING</div>
        <div class="label" style="margin-top:10px;">ENGINE SPEED</div>
        <div id="rpm-display" class="value">0 RPM</div>
    </div>

    <script type="module">
        import * as THREE from 'three';
        import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

        // --- Configuration ---
        const RPM = 1200;
        const CRANK_RADIUS = 0.5;
        const ROD_LENGTH = 1.6;
        const CYLINDER_SPACING = 1.5;
        const PISTON_RADIUS = 0.4;
        const CYLINDER_RADIUS = 0.48;
        const CYLINDER_HEIGHT = 3.5;
        const ENGINE_WIDTH = 6.5;

        // --- Scene Setup ---
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x050505);

        const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(5, 4, 8);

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
        mainLight.position.set(10, 10, 10);
        mainLight.castShadow = true;
        scene.add(mainLight);

        const blueLight = new THREE.PointLight(0x00ffff, 1, 20);
        blueLight.position.set(-5, 2, -5);
        scene.add(blueLight);

        const rimLight = new THREE.PointLight(0xffffff, 0.5, 20);
        rimLight.position.set(5, 5, 5);
        scene.add(rimLight);

        // --- Materials ---
        const metalMat = new THREE.MeshStandardMaterial({
            color: 0x888888,
            metalness: 1.0,
            roughness: 0.2
        });
        const darkMetalMat = new THREE.MeshStandardMaterial({
            color: 0x333333,
            metalness: 0.9,
            roughness: 0.1
        });
        const glassMat = new THREE.MeshStandardMaterial({
            color: 0x00ffff,
            transparent: true,
            opacity: 0.15,
            metalness: 0.5,
            roughness: 0,
            side: THREE.DoubleSide
        });

        // --- Engine Components Construction ---
        const engineGroup = new THREE.Group();
        scene.add(engineGroup);

        // 1. Crankshaft Main Shaft
        const shaftGeom = new THREE.CylinderGeometry(0.25, 0.25, ENGINE_WIDTH, 32);
        shaftGeom.rotateZ(Math.PI / 2);
        const shaft = new THREE.Mesh(shaftGeom, metalMat);
        engineGroup.add(shaft);

        // 2. Flywheel
        const flywheelGeom = new THREE.CylinderGeometry(1.2, 1.2, 0.3, 64);
        flywheelGeom.rotateZ(Math.PI / 2);
        const flywheel = new THREE.Mesh(flywheelGeom, darkMetalMat);
        flywheel.position.x = -ENGINE_WIDTH / 2 + 0.2;
        engineGroup.add(flywheel);

        // Arrays to hold components for animation
        const pistons = [];
        const rods = [];
        const crankThrows = [];
        const cylinders = [];

        // Timing for Inline-4: 1&4 together, 2&3 at 180 deg
        const cylinderOffsets = [0, Math.PI, Math.PI, 0];

        for (let i = 0; i < 4; i++) {
            const xPos = (i - 1.5) * CYLINDER_SPACING;

            // A. Cylinder (Translucent)
            const cylGeom = new THREE.CylinderGeometry(CYLINDER_RADIUS, CYLINDER_RADIUS, CYLINDER_HEIGHT, 32, 1, true);
            cylGeom.rotateZ(Math.PI / 2);
            const cylMesh = new THREE.Mesh(cylGeom, glassMat);
            cylMesh.position.x = xPos;
            engineGroup.add(cylMesh);
            cylinders.push(cylMesh);

            // B. Crank Throw Group
            const throwGroup = new THREE.Group();
            throwGroup.position.x = xPos;
            engineGroup.add(throwGroup);

            // Throw arm
            const armGeom = new THREE.CylinderGeometry(0.15, 0.15, CRANK_RADIUS, 16);
            armGeom.rotateZ(Math.PI / 2);
            const arm = new THREE.Mesh(armGeom, metalMat);
            arm.position.x = CRANK_RADIUS / 2;
            throwGroup.add(arm);

            // Crank Pin (the point where rod attaches)
            const pinGeom = new THREE.SphereGeometry(0.12, 16, 16);
            const pin = new THREE.Mesh(pinGeom, darkMetalMat);
            pin.position.x = CRANK_RADIUS;
            throwGroup.add(pin);

            crankThrows.push({ group: throwGroup, offset: cylinderOffsets[i], xPos: xPos });

            // C. Connecting Rod
            const rodGeom = new THREE.BoxGeometry(ROD_LENGTH, 0.15, 0.15);
            const rodMesh = new THREE.Mesh(rodGeom, metalMat);
            engineGroup.add(rodMesh);
            rods.push(rodMesh);

            // D. Piston
            const pistonGeom = new THREE.CylinderGeometry(PISTON_RADIUS, PISTON_RADIUS, 0.6, 32);
            pistonGeom.rotateZ(Math.PI / 2);
            const pistonMesh = new THREE.Mesh(pistonGeom, metalMat);
            engineGroup.add(pistonMesh);
            pistons.push(pistonMesh);
        }

        // --- Animation Loop ---
        const rpmDisplay = document.getElementById('rpm-display');
        let lastTime = performance.now();

        function animate() {
            requestAnimationFrame(animate);
            const currentTime = performance.now();
            const deltaTime = (currentTime - lastTime) / 1000;
            lastTime = currentTime;

            // Calculate angle based on RPM
            // RPM / 60 = rotations per second. * 2PI = radians per second.
            const angleStep = (RPM / 60) * Math.PI * 2 * deltaTime;
            
            // We use a global accumulator for the angle to ensure smooth motion
            if (!window.engineAngle) window.engineAngle = 0;
            window.engineAngle += angleStep;

            // Update Flywheel
            flywheel.rotation.x = window.engineAngle;

            for (let i = 0; i < 4; i++) {
                const throwData = crankThrows[i];
                const theta = window.engineAngle + throwData.offset;
                const xCenter = throwData.xPos;

                // 1. Rotate Crank Throw
                throwData.group.rotation.x = theta;

                // 2. Calculate Crank Pin Position in 3D
                // The throw rotates around the X axis. 
                // Local pin position: (CRANK_RADIUS, 0, 0)
                // Rotated pin position relative to center:
                const pinX = xCenter + CRANK_RADIUS * Math.cos(theta);
                const pinY = CRANK_RADIUS * Math.sin(theta);
                const pinZ = 0; 
                // Note: In this simplified 2D-plane math, we use sin/cos to simulate the throw rotation.
                // To make it look 3D, the pin rotates in the XY plane.
                
                // 3. Slider-Crank Kinematics
                // x_piston = x_center + r*cos(theta) + sqrt(L^2 - r^2*sin^2(theta))
                // We'll use the standard formula where the piston moves along the X axis.
                const sinTheta = Math.sin(theta);
                const cosTheta = Math.cos(theta);
                
                const pistonX = xCenter + (CRANK_RADIUS * cosTheta) + Math.sqrt(Math.pow(ROD_LENGTH, 2) - Math.pow(CRANK_RADIUS * sinTheta, 2));
                const pistonY = 0;
                const pistonZ = 0;

                // 4. Update Piston
                pistons[i].position.set(pistonX, pistonY, pistonZ);

                // 5. Update Connecting Rod
                // The rod connects (pinX, pinY, 0) to (pistonX, 0, 0)
                // We'll use the pin position calculated from the rotation:
                // The pin is at the end of the throw arm.
                const actualPinX = xCenter + CRANK_RADIUS * cosTheta;
                const actualPinY = CRANK_RADIUS * sinTheta;
                const actualPinZ = 0;

                const rodMidX = (actualPinX + pistonX) / 2;
                const rodMidY = (actualPinY + 0) / 2;
                const rodMidZ = 0;

                rods[i].position.set(rodMidX, rodMidY, rodMidZ);
                
                // Rotation of the rod: angle between rod and X axis
                const dx = pistonX - actualPinX;
                const dy = 0 - actualPinY;
                rods[i].rotation.z = Math.atan2(dy, dx);
                rods[i].rotation.x = 0; // Keep it in plane
            }

            // Update UI
            rpmDisplay.innerText = `${Math.floor(RPM)} RPM`;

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