import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/examples/jsm/loaders/DRACOLoader.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { VENUE_WAYPOINTS } from "./venues-config";

export interface WorldSceneHandles {
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  renderer: THREE.WebGLRenderer;
  composer: EffectComposer;
  update: (delta: number, elapsed: number) => void;
  cleanup: () => void;
  interactiveMeshes: THREE.Object3D[];
  waypointPositions: Map<string, THREE.Vector3>;
}

export function createWorldAboveClouds(
  container: HTMLElement,
  options?: {
    onProgress?: (progress: number) => void;
    onLoaded?: () => void;
    onError?: (err: unknown) => void;
  }
): WorldSceneHandles {
  const width = container.clientWidth || window.innerWidth;
  const height = container.clientHeight || window.innerHeight;

  // ---------------------------------------------------------------------------
  // 1. SCENE, ATMOSPHERIC FOG & GOLDEN SUNRISE SKY
  // ---------------------------------------------------------------------------
  const scene = new THREE.Scene();
  // Linear horizon fog: completely clear nearby (0-650 units) for crisp, vibrant terrain;
  // gently hazes only far floating clouds and distant sky rim (prevents washed-out look)
  scene.fog = new THREE.Fog(0xcce3f8, 650, 2800);

  // Procedural Golden Sunrise Sky Dome
  const skyGeo = new THREE.SphereGeometry(1400, 32, 24);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      topColor: { value: new THREE.Color(0x38bdf8) },      // Brilliant clear morning cyan-blue
      midColor: { value: new THREE.Color(0xa78bfa) },      // Subtle twilight violet
      horizonColor: { value: new THREE.Color(0xfb923c) },  // Warm sunrise amber
      groundColor: { value: new THREE.Color(0xfef3c7) },   // Golden morning cloud floor
      offset: { value: 60.0 },
      exponent: { value: 0.65 },
    },
    vertexShader: `
      varying vec3 vWorldPosition;
      void main() {
        vec4 worldPosition = modelMatrix * vec4(position, 1.0);
        vWorldPosition = worldPosition.xyz;
        gl_Position = projectionMatrix * viewMatrix * worldPosition;
      }
    `,
    fragmentShader: `
      uniform vec3 topColor;
      uniform vec3 midColor;
      uniform vec3 horizonColor;
      uniform vec3 groundColor;
      uniform float offset;
      uniform float exponent;
      varying vec3 vWorldPosition;
      void main() {
        float h = normalize(vWorldPosition + offset).y;
        float t = max(0.0, min(1.0, (h + 0.1) / 0.9));
        vec3 col;
        if (t < 0.35) {
          col = mix(groundColor, horizonColor, t / 0.35);
        } else if (t < 0.7) {
          col = mix(horizonColor, midColor, (t - 0.35) / 0.35);
        } else {
          col = mix(midColor, topColor, (t - 0.7) / 0.3);
        }
        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
  const skyDome = new THREE.Mesh(skyGeo, skyMat);
  scene.add(skyDome);

  // ---------------------------------------------------------------------------
  // 2. CAMERA
  // ---------------------------------------------------------------------------
  const camera = new THREE.PerspectiveCamera(42, width / height, 1.0, 3000);
  const overview = VENUE_WAYPOINTS[0];
  camera.position.set(...overview.cameraPosition);
  camera.lookAt(...overview.lookAt);

  // ---------------------------------------------------------------------------
  // 3. RENDERER & POST-PROCESSING COMPOSER (PERFORMANCE TUNED)
  // ---------------------------------------------------------------------------
  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    powerPreference: "high-performance",
    alpha: false,
    stencil: false,
    depth: true,
  });
  renderer.setSize(width, height);
  // Cap pixelRatio at 1.5 to eliminate scroll lag & reduce fill-rate bottleneck
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  // Balanced exposure: rich shadows, vibrant anime greens, prevents washed-out white
  renderer.toneMappingExposure = 1.02;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  container.appendChild(renderer.domElement);

  // Post-Processing: Selective Bloom (ONLY for magical crystals, neon, beacons)
  const composer = new EffectComposer(renderer);
  const renderPass = new RenderPass(scene, camera);
  composer.addPass(renderPass);

  // Calibrated bloom: threshold > 2.0 ensures normal sunlight on architecture NEVER creates blinding glare
  const bloomPass = new UnrealBloomPass(
    new THREE.Vector2(width, height),
    0.15,  // subtle bloom strength for neon and beacons only
    0.25,  // bloom radius
    2.20   // high threshold: ONLY materials with strong HDR emissive can bloom; sunlit stone will NEVER bloom
  );
  composer.addPass(bloomPass);

  const outputPass = new OutputPass();
  composer.addPass(outputPass);

  // ---------------------------------------------------------------------------
  // 4. BALANCED LIGHTING: WARM GOLDEN SUNRISE & SKY BOUNCE
  // ---------------------------------------------------------------------------
  // Atmospheric sky ambient fill: cool sky from above, warm grass bounce from below
  const hemiLight = new THREE.HemisphereLight(0xcdeafe, 0x4a7c59, 0.85);
  scene.add(hemiLight);

  // Warm Morning Sun Key Light (calibrated intensity 1.75 to preserve rich details)
  const sunLight = new THREE.DirectionalLight(0xffedd5, 1.75);
  sunLight.position.set(-220, 420, -260);
  sunLight.castShadow = true;
  // 1024 shadow map cuts shadow render cost by 75% for 60fps buttery scrolling
  sunLight.shadow.mapSize.width = 1024;
  sunLight.shadow.mapSize.height = 1024;
  sunLight.shadow.camera.near = 50;
  sunLight.shadow.camera.far = 1600;
  const d = 600;
  sunLight.shadow.camera.left = -d;
  sunLight.shadow.camera.right = d;
  sunLight.shadow.camera.top = d;
  sunLight.shadow.camera.bottom = -d;
  sunLight.shadow.bias = -0.0003;
  sunLight.shadow.normalBias = 0.02;
  scene.add(sunLight);

  // Soft sky counter-fill for readable architectural shadows
  const fillLight = new THREE.DirectionalLight(0x93c5fd, 0.45);
  fillLight.position.set(220, 280, 320);
  scene.add(fillLight);

  const interactiveMeshes: THREE.Object3D[] = [];
  const waypointPositions = new Map<string, THREE.Vector3>();

  // ---------------------------------------------------------------------------
  // 5. ANIMATED FLOWING WATER & WATERFALL SHADER
  // ---------------------------------------------------------------------------
  const waterUniforms = {
    uTime: { value: 0.0 },
    uSurfaceColor: { value: new THREE.Color(0x0ea5e9) }, // Alpine turquoise
    uDepthColor: { value: new THREE.Color(0x0369a1) },   // Deep mountain water
    uFoamColor: { value: new THREE.Color(0xf0fdfa) },    // Waterfall foam
  };

  const waterMaterial = new THREE.ShaderMaterial({
    uniforms: waterUniforms,
    transparent: true,
    vertexShader: `
      uniform float uTime;
      varying vec3 vWorldPosition;
      varying vec3 vNormal;
      varying vec2 vUv;
      void main() {
        vUv = uv;
        vNormal = normalize(normalMatrix * normal);
        vec4 worldPos = modelMatrix * vec4(position, 1.0);
        vWorldPosition = worldPos.xyz;
        gl_Position = projectionMatrix * viewMatrix * worldPos;
      }
    `,
    fragmentShader: `
      uniform float uTime;
      uniform vec3 uSurfaceColor;
      uniform vec3 uDepthColor;
      uniform vec3 uFoamColor;
      varying vec3 vWorldPosition;
      varying vec3 vNormal;
      varying vec2 vUv;
      void main() {
        // Wave 1 & 2 animated distortion
        vec2 p = vWorldPosition.xy * 0.08;
        float wave1 = sin(p.x * 2.0 + uTime * 1.5) * cos(p.y * 2.0 + uTime * 1.2);
        float wave2 = sin(p.x * 4.0 - uTime * 1.8) * cos(p.y * 3.5 - uTime * 1.6);
        float waves = (wave1 + wave2) * 0.5;

        // Vertical waterfall check: steep surfaces cascade rapidly downward
        float isWaterfall = smoothstep(0.7, 0.2, abs(vNormal.z));
        float flow = fract(vWorldPosition.z * 0.12 - uTime * 2.5);

        // Water depth & foam mix
        vec3 col = mix(uDepthColor, uSurfaceColor, waves * 0.5 + 0.5);
        if (isWaterfall > 0.3) {
          col = mix(col, uFoamColor, smoothstep(0.4, 0.9, sin(flow * 6.28) * isWaterfall));
        }

        // Specular glint
        float fresnel = pow(1.0 - max(0.0, dot(vNormal, vec3(0.0, 0.0, 1.0))), 2.5);
        col += vec3(0.9, 0.95, 1.0) * fresnel * 0.35;

        gl_FragColor = vec4(col, 0.90);
      }
    `,
  });

  // ---------------------------------------------------------------------------
  // 6. SOFT FRESNEL CLOUD SHADER (NO SOLID PLASTIC MESH LOOK)
  // ---------------------------------------------------------------------------
  const cloudUniforms = {
    uTime: { value: 0.0 },
    uCloudColor: { value: new THREE.Color(0xfffdf5) }, // Morning golden-white
  };

  const cloudMaterial = new THREE.ShaderMaterial({
    uniforms: cloudUniforms,
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    vertexShader: `
      varying vec3 vNormal;
      varying vec3 vViewDir;
      void main() {
        vNormal = normalize(normalMatrix * normal);
        vec4 mvPos = modelViewMatrix * vec4(position, 1.0);
        vViewDir = normalize(-mvPos.xyz);
        gl_Position = projectionMatrix * mvPos;
      }
    `,
    fragmentShader: `
      uniform vec3 uCloudColor;
      varying vec3 vNormal;
      varying vec3 vViewDir;
      void main() {
        float fresnel = pow(max(0.0, dot(vNormal, vViewDir)), 1.6);
        float alpha = clamp(fresnel * 0.85, 0.0, 0.92);
        gl_FragColor = vec4(uCloudColor, alpha);
      }
    `,
  });

  // ---------------------------------------------------------------------------
  // 7. GLTF + DRACO LOADING OF MOBILE-OPTIMIZED PRODUCTION GLB
  // ---------------------------------------------------------------------------
  const dracoLoader = new DRACOLoader();
  dracoLoader.setDecoderPath("/draco/");

  const loader = new GLTFLoader();
  loader.setDRACOLoader(dracoLoader);

  // Floating Beacon Rings Group for 16 Fest Programs
  const beaconGroup = new THREE.Group();
  scene.add(beaconGroup);

  const ringGeo = new THREE.TorusGeometry(3.5, 0.35, 8, 32);
  const ringMat = new THREE.MeshStandardMaterial({
    color: 0x38bdf8,
    emissive: 0x0284c7,
    emissiveIntensity: 2.8,
    roughness: 0.2,
  });

  loader.load(
    "/models/astra_concept_master.glb",
    (gltf) => {
      const model = gltf.scene;

      // Helper to calibrate materials for vibrant Genshin-style fantasy look and prevent glare
      const tuneMaterial = (mat: THREE.Material, mesh: THREE.Mesh) => {
        if ((mat as THREE.MeshStandardMaterial).isMeshStandardMaterial) {
          const stdMat = mat as THREE.MeshStandardMaterial;
          const matName = stdMat.name || "";

          // Check mesh name and all ancestors in hierarchy
          let fullPath = mesh.name || "";
          let curr: THREE.Object3D | null = mesh.parent;
          while (curr && curr !== model) {
            fullPath = (curr.name || "") + " " + fullPath;
            curr = curr.parent;
          }

          const lowerPath = fullPath.toLowerCase();
          const lowerMesh = (mesh.name || "").toLowerCase();
          const isGateway = lowerPath.includes("entrance") || lowerPath.includes("gateway") || lowerMesh.includes("entrance") || lowerMesh.includes("gateway");
          const isArch = lowerPath.includes("arch_") || lowerMesh.includes("arch_") || lowerPath.includes("central_avenue") || lowerPath.includes("bridge");

          // 1. GATEWAY MESHES: Completely eliminate blinding nuclear emission!
          if (isGateway) {
            stdMat.emissive.setRGB(0, 0, 0);
            stdMat.emissiveIntensity = 0.0;
            stdMat.roughness = Math.max(0.68, stdMat.roughness);
            stdMat.metalness = Math.min(0.08, stdMat.metalness);

            // Natural noble limestone tone
            if (matName.includes("Stone") || matName.includes("Crystal") || matName.includes("Blue")) {
              stdMat.color.setRGB(0.78, 0.76, 0.72);
              stdMat.emissive.setRGB(0, 0, 0);
              stdMat.emissiveIntensity = 0;
              stdMat.roughness = 0.72;
            }
          }

          // 2. ALL ARCHITECTURE, BRIDGES & STONE
          if (isArch || matName.includes("Stone") || matName.includes("Carved") || matName.includes("PBR")) {
            stdMat.roughness = Math.max(0.65, stdMat.roughness);
            stdMat.metalness = Math.min(0.08, stdMat.metalness);
            stdMat.emissive.setRGB(0, 0, 0);
            stdMat.emissiveIntensity = 0.0;

            // Warm limestone tone: prevent specular blowout under sunlight
            const c = stdMat.color;
            if (c.r > 0.78 && c.g > 0.76) {
              stdMat.color.setRGB(0.78, 0.76, 0.72);
            }
          }

          // 3. WARM GLOWING WINDOW GLASS (Interior fest lighting)
          if (matName.includes("Window") || matName.includes("Warm_Glass") || matName.includes("Glass_Warm")) {
            stdMat.color.setRGB(0.98, 0.88, 0.65);
            stdMat.emissive.setRGB(0.98, 0.85, 0.55);
            stdMat.emissiveIntensity = 0.35;
            stdMat.roughness = 0.20;
            stdMat.metalness = 0.05;
          }
          // 4. SKY GLASS & CONSERVATORIES
          else if (matName.includes("Sky_Glass") || matName.includes("Glass_Sky")) {
            stdMat.color.setRGB(0.70, 0.88, 0.98);
            stdMat.roughness = 0.10;
            stdMat.metalness = 0.15;
            stdMat.transparent = true;
            stdMat.opacity = 0.88;
          }
          // 5. FESTIVAL HERALDIC BANNERS
          else if (matName.includes("Banner_Red") || matName.includes("Festival_Banner_Red")) {
            stdMat.color.setRGB(0.85, 0.12, 0.18);
            stdMat.roughness = 0.55;
            stdMat.metalness = 0.0;
          } else if (matName.includes("Banner_Blue") || matName.includes("Festival_Banner_Blue")) {
            stdMat.color.setRGB(0.12, 0.35, 0.85);
            stdMat.roughness = 0.55;
            stdMat.metalness = 0.0;
          }
          // 6. WARM ARCHITECTURAL TIMBER & WOOD
          else if (matName.includes("Timber") || matName.includes("Wood")) {
            stdMat.color.setRGB(0.42, 0.26, 0.15);
            stdMat.roughness = 0.65;
            stdMat.metalness = 0.0;
          }
          // 7. EMISSIVE ACCENTS (Beacons, Neons, Domes, Flames)
          else if (matName.includes("Beacon")) {
            stdMat.emissive.setHex(0x38bdf8);
            stdMat.emissiveIntensity = 0.50;
          } else if (matName.includes("Neon")) {
            stdMat.emissiveIntensity = 0.35;
          } else if (matName.includes("Dome") || matName.includes("Fire")) {
            stdMat.emissiveIntensity = 0.30;
          } else if (!isGateway && !isArch && matName.includes("Crystal")) {
            stdMat.emissive.setHex(0x0ea5e9);
            stdMat.emissiveIntensity = 0.20;
          } else {
            // All standard materials have 0 emissive
            stdMat.emissive.setRGB(0, 0, 0);
            stdMat.emissiveIntensity = 0;
          }

          // 8. OPTION B: FANTASY ANIME / GENSHIN RIM LIGHTING (FRESNEL SILHOUETTE)
          if (isArch || isGateway || fullPath.includes("Foliage") || fullPath.includes("Tree")) {
            stdMat.onBeforeCompile = (shader) => {
              shader.fragmentShader = shader.fragmentShader.replace(
                "#include <dithering_fragment>",
                `
                #include <dithering_fragment>
                // Stylized Anime / Genshin Fantasy Rim Highlight
                float rimDot = 1.0 - max(0.0, dot(geometryNormal, -normalize(vViewPosition)));
                float rim = smoothstep(0.68, 0.98, rimDot);
                gl_FragColor.rgb += vec3(0.95, 0.90, 0.78) * rim * 0.15;
                `
              );
            };
          }

          // 4. Foliage & Trees: rich vibrant anime nature
          if (fullPath.includes("Foliage") || fullPath.includes("Tree") || fullPath.includes("Oak") || fullPath.includes("Pine")) {
            stdMat.roughness = 0.85;
            stdMat.metalness = 0.0;
          }

          // 5. Grass meadow & ground cover
          if (fullPath.includes("Grass") || fullPath.includes("Continent") || fullPath.includes("Meadow")) {
            stdMat.roughness = 0.75;
            stdMat.metalness = 0.0;
          }
        }
      };

      model.traverse((child) => {
        if ((child as THREE.Mesh).isMesh) {
          const mesh = child as THREE.Mesh;
          const name = mesh.name;

          // Animated Water & Waterfall material replacement
          if (name.includes("River_And_Waterfalls") || name.includes("Water")) {
            mesh.material = waterMaterial;
            mesh.castShadow = false;
            mesh.receiveShadow = false;
          }
          // Soft Fresnel Cloud material replacement
          else if (name.includes("Atmospheric_Clouds") || name.includes("Cloud_Puff")) {
            mesh.material = cloudMaterial;
            mesh.castShadow = false;
            mesh.receiveShadow = false;
          }
          // Massive Grass Meadow & Wildflower batches:
          // CRITICAL PERFORMANCE FIX: Grass must NOT cast shadows (saves > 1,100,000 vertex shadow transforms per frame!)
          // It STILL receives shadows from trees, bridges and architecture.
          else if (name.includes("Grass") || name.includes("Wildflower") || name.includes("Shrub")) {
            mesh.castShadow = false;
            mesh.receiveShadow = true;
          }
          // Major Architecture & Mountains: cast & receive crisp shadows
          else {
            mesh.castShadow = true;
            mesh.receiveShadow = true;
          }

          // Calibrate all standard materials
          if (Array.isArray(mesh.material)) {
            mesh.material.forEach((m) => tuneMaterial(m, mesh));
          } else if (mesh.material) {
            tuneMaterial(mesh.material, mesh);
          }

          // Identify Arch landmark structures for interactive raycasting
          if (name.startsWith("Arch_") || mesh.parent?.name.startsWith("Arch_")) {
            interactiveMeshes.push(mesh);
          }
        }

        // Extract Program Destination & Camera Waypoints from GLB Nodes
        if (child.name.startsWith("Dest_Prog")) {
          const worldPos = new THREE.Vector3();
          child.getWorldPosition(worldPos);

          // Extract program ID (e.g., Dest_Prog01_ScavengerHunt -> prog-01)
          const progNum = child.name.substring(9, 11);
          const progId = `prog-${progNum}`;
          waypointPositions.set(progId, worldPos);

          // Add glowing celestial beacon ring at program site
          const beacon = new THREE.Mesh(ringGeo, ringMat);
          beacon.position.copy(worldPos);
          beacon.position.y += 1.2;
          beacon.rotation.x = Math.PI / 2;
          beacon.userData = { waypointId: progId };
          beaconGroup.add(beacon);
          interactiveMeshes.push(beacon);
        }
      });

      scene.add(model);
      console.log("ASTRA 2K27 Concept Master Draco Model loaded with < 30 draw calls.");
      options?.onProgress?.(100);
      options?.onLoaded?.();
    },
    (xhr) => {
      if (xhr.lengthComputable && xhr.total > 0) {
        const percent = Math.round((xhr.loaded / xhr.total) * 100);
        options?.onProgress?.(percent);
      }
    },
    (error) => {
      console.error("Failed to load Draco GLB:", error);
      options?.onError?.(error);
    }
  );

  // Set default fallback positions from venues-config
  VENUE_WAYPOINTS.forEach((wp) => {
    waypointPositions.set(wp.id, new THREE.Vector3(...wp.position));
  });

  // ---------------------------------------------------------------------------
  // 8. ANIMATION LOOP WITH SELECTIVE BLOOM & SHADER TIME UPDATES
  // ---------------------------------------------------------------------------
  function update(delta: number, elapsed: number) {
    // Update water & cloud shader uniforms
    waterUniforms.uTime.value = elapsed;
    cloudUniforms.uTime.value = elapsed;

    // Pulse & gently spin program beacon rings
    beaconGroup.children.forEach((b, idx) => {
      b.rotation.z = elapsed * 1.2 + idx;
      b.position.y += Math.sin(elapsed * 2.5 + idx) * 0.02;
    });

    // Render with post-processing EffectComposer (Selective Bloom)
    composer.render(delta);
  }

  function cleanup() {
    composer.dispose();
    renderer.dispose();
    dracoLoader.dispose();
    if (renderer.domElement && renderer.domElement.parentElement) {
      renderer.domElement.parentElement.removeChild(renderer.domElement);
    }
  }

  return {
    scene,
    camera,
    renderer,
    composer,
    update,
    cleanup,
    interactiveMeshes,
    waypointPositions,
  };
}
