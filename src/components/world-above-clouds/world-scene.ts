import * as THREE from "three";
import { applySurfaceDetail, createFloatingIslets, surfaceKindFor } from "./world-detail";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/examples/jsm/loaders/DRACOLoader.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/examples/jsm/postprocessing/ShaderPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { VENUE_WAYPOINTS } from "./venues-config";

export type QualityTier = "low" | "medium" | "high";

export interface WorldSceneHandles {
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  renderer: THREE.WebGLRenderer;
  composer: EffectComposer;
  update: (delta: number, elapsed: number) => void;
  cleanup: () => void;
  interactiveMeshes: THREE.Object3D[];
  waypointPositions: Map<string, THREE.Vector3>;
  tier: QualityTier;
  /** Max pixel ratio this device should ever render at. */
  maxPixelRatio: number;
  /** Lowest pixel ratio the adaptive resolution may drop to. */
  minPixelRatio: number;
  setPixelRatio: (pr: number) => void;
  resize: (w: number, h: number) => void;
  /** Highlight the beacon of the program currently presented. */
  setActiveProgram: (programId: string | null) => void;
}

/** Rough device class so phones get a lighter scene and laptops the full look. */
export function detectQualityTier(): QualityTier {
  if (typeof window === "undefined") return "medium";
  const params = new URLSearchParams(window.location.search);
  const forced = params.get("quality");
  if (forced === "low" || forced === "medium" || forced === "high") return forced;
  const coarse = window.matchMedia?.("(pointer: coarse)").matches;
  const small = Math.min(window.innerWidth, window.innerHeight) < 700;
  const cores = navigator.hardwareConcurrency || 4;
  const memory = (navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? 8;
  if ((coarse && small) || cores <= 4 || memory <= 4) return "low";
  if (coarse || cores <= 8) return "medium";
  return "high";
}

// Sun direction: low golden-morning sun from the north-west, so buildings seen
// from the south get warm rim light and long soft shadows.
const SUN_DIR = new THREE.Vector3(-220, 205, -260).normalize();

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
  const tier = detectQualityTier();
  const isLow = tier === "low";

  const dpr = window.devicePixelRatio || 1;
  const maxPixelRatio = Math.min(dpr, tier === "high" ? 1.75 : tier === "medium" ? 1.5 : 1.25);
  const minPixelRatio = Math.min(maxPixelRatio, isLow ? 0.6 : 0.75);

  // ---------------------------------------------------------------------------
  // 1. SCENE, AERIAL-PERSPECTIVE FOG & SKY
  // ---------------------------------------------------------------------------
  const scene = new THREE.Scene();
  const hazeColor = new THREE.Color(0xdcd8d0);
  // Exponential fog: crisp near the camera, soft warm haze on distant land
  scene.fog = new THREE.FogExp2(hazeColor, 0.0002);
  scene.background = hazeColor.clone();

  const skyUniforms = {
    uSunDir: { value: SUN_DIR.clone() },
    uZenith: { value: new THREE.Color(0x3f86d8) },
    uMid: { value: new THREE.Color(0x9cc6ec) },
    uHorizon: { value: new THREE.Color(0xf4dcc0) },
    uBelow: { value: new THREE.Color(0xf3efe8) },
    uSunColor: { value: new THREE.Color(0xffc98a) },
  };
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    depthTest: false,
    fog: false,
    uniforms: skyUniforms,
    vertexShader: /* glsl */ `
      varying vec3 vDir;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vDir = wp.xyz - cameraPosition;
        gl_Position = projectionMatrix * viewMatrix * wp;
        gl_Position.z = gl_Position.w;
      }
    `,
    fragmentShader: /* glsl */ `
      uniform vec3 uSunDir;
      uniform vec3 uZenith;
      uniform vec3 uMid;
      uniform vec3 uHorizon;
      uniform vec3 uBelow;
      uniform vec3 uSunColor;
      varying vec3 vDir;
      void main() {
        vec3 dir = normalize(vDir);
        float h = dir.y;
        float sunAmt = max(dot(dir, uSunDir), 0.0);
        // Vertical gradient: warm haze at the horizon, clear blue overhead
        vec3 col = mix(uHorizon, uMid, smoothstep(0.0, 0.22, h));
        col = mix(col, uZenith, smoothstep(0.18, 0.85, h));
        // Below the horizon: bright cloud-sea glow
        col = mix(col, uBelow, smoothstep(0.0, -0.12, h));
        // Warm forward scattering around the sun + a soft bright disc
        col += uSunColor * (pow(sunAmt, 6.0) * 0.45 + pow(sunAmt, 64.0) * 0.8);
        col += vec3(1.0, 0.93, 0.8) * smoothstep(0.9985, 0.9995, sunAmt) * 6.0;
        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
  const skyDome = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), skyMat);
  skyDome.frustumCulled = false;
  skyDome.renderOrder = -1000;
  scene.add(skyDome);

  // ---------------------------------------------------------------------------
  // 2. CAMERA
  // ---------------------------------------------------------------------------
  const camera = new THREE.PerspectiveCamera(42, width / height, 1.0, 4000);
  const overview = VENUE_WAYPOINTS[0];
  camera.position.set(...overview.cameraPosition);
  camera.lookAt(...overview.lookAt);

  // ---------------------------------------------------------------------------
  // 3. RENDERER, IMAGE-BASED LIGHTING & POST-PROCESSING
  // ---------------------------------------------------------------------------
  const renderer = new THREE.WebGLRenderer({
    antialias: false, // MSAA happens in the composer's render target
    powerPreference: "high-performance",
    alpha: false,
    stencil: false,
    depth: true,
  });
  renderer.setPixelRatio(maxPixelRatio);
  renderer.setSize(width, height);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.92;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap; // PCFSoft was removed in recent three.js and falls back to this
  // The island never moves, so the shadow map is drawn once after loading
  // instead of every frame (saves a full extra pass over ~2.8M triangles).
  renderer.shadowMap.autoUpdate = false;
  container.appendChild(renderer.domElement);

  // Sky-tinted environment light, generated once from the same sky shader
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.add(new THREE.Mesh(new THREE.SphereGeometry(100, 32, 16), skyMat));
  const envRT = pmrem.fromScene(envScene, 0, 0.1, 1000);
  scene.environment = envRT.texture;
  scene.environmentIntensity = 0.4;
  pmrem.dispose();

  const renderTarget = new THREE.WebGLRenderTarget(width * maxPixelRatio, height * maxPixelRatio, {
    type: THREE.HalfFloatType,
    samples: isLow ? 2 : 4,
  });
  const composer = new EffectComposer(renderer, renderTarget);
  composer.setPixelRatio(maxPixelRatio);
  composer.setSize(width, height);
  composer.addPass(new RenderPass(scene, camera));

  let bloomPass: UnrealBloomPass | null = null;
  if (!isLow) {
    // Soft glow for the sun, beacons and warm windows; sunlit stone stays clean
    bloomPass = new UnrealBloomPass(new THREE.Vector2(width, height), 0.32, 0.55, 1.15);
    composer.addPass(bloomPass);
  }

  // Gentle colour grade + vignette (works in linear HDR before tone mapping)
  const gradePass = new ShaderPass({
    uniforms: {
      tDiffuse: { value: null },
      uSaturation: { value: 1.1 },
      uWarm: { value: new THREE.Vector3(1.03, 1.0, 0.96) },
      uVignette: { value: 0.28 },
    },
    vertexShader: /* glsl */ `
      varying vec2 vUv;
      void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
    `,
    fragmentShader: /* glsl */ `
      uniform sampler2D tDiffuse;
      uniform float uSaturation;
      uniform vec3 uWarm;
      uniform float uVignette;
      varying vec2 vUv;
      void main() {
        vec4 c = texture2D(tDiffuse, vUv);
        float l = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));
        vec3 col = mix(vec3(l), c.rgb, uSaturation) * uWarm;
        vec2 d = vUv - 0.5;
        col *= 1.0 - uVignette * smoothstep(0.25, 0.85, dot(d, d) * 2.2);
        gl_FragColor = vec4(col, c.a);
      }
    `,
  });
  composer.addPass(gradePass);
  composer.addPass(new OutputPass());

  // ---------------------------------------------------------------------------
  // 4. LIGHTING: WARM LOW SUN + SKY BOUNCE
  // ---------------------------------------------------------------------------
  const hemiLight = new THREE.HemisphereLight(0xcfe4ff, 0x5d6f45, 0.4);
  scene.add(hemiLight);

  const sunLight = new THREE.DirectionalLight(0xffdcb0, 2.3);
  sunLight.position.copy(SUN_DIR).multiplyScalar(900);
  sunLight.target.position.set(0, 60, 0);
  scene.add(sunLight.target);
  sunLight.castShadow = true;
  const shadowSize = tier === "high" ? 4096 : isLow ? 1024 : 2048;
  sunLight.shadow.mapSize.set(shadowSize, shadowSize);
  sunLight.shadow.camera.near = 100;
  sunLight.shadow.camera.far = 2000;
  const d = 720;
  sunLight.shadow.camera.left = -d;
  sunLight.shadow.camera.right = d;
  sunLight.shadow.camera.top = d;
  sunLight.shadow.camera.bottom = -d;
  sunLight.shadow.bias = -0.0004;
  sunLight.shadow.normalBias = 0.6;
  sunLight.shadow.radius = 3;
  scene.add(sunLight);

  // Cool sky counter-fill from the camera side keeps shadowed faces readable
  const fillLight = new THREE.DirectionalLight(0xa9cdf5, 0.35);
  fillLight.position.set(260, 220, 380);
  scene.add(fillLight);

  const interactiveMeshes: THREE.Object3D[] = [];
  const waypointPositions = new Map<string, THREE.Vector3>();

  // ---------------------------------------------------------------------------
  // 5. RIVERS & WATERFALLS
  // ---------------------------------------------------------------------------
  const waterUniforms = THREE.UniformsUtils.merge([
    THREE.UniformsLib.fog,
    {
      uTime: { value: 0.0 },
      uShallow: { value: new THREE.Color(0x3fb6c9) },
      uDeep: { value: new THREE.Color(0x0f5f86) },
      uFoam: { value: new THREE.Color(0xf4fbff) },
      uSkyTop: { value: new THREE.Color(0x9cc6ec) },
      uSkyHorizon: { value: new THREE.Color(0xf4dcc0) },
      uSunDir: { value: SUN_DIR.clone() },
    },
  ]);

  const waterMaterial = new THREE.ShaderMaterial({
    uniforms: waterUniforms,
    transparent: true,
    fog: true,
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      varying vec3 vWorldPosition;
      varying vec3 vWorldNormal;
      void main() {
        vec4 worldPos = modelMatrix * vec4(position, 1.0);
        vWorldPosition = worldPos.xyz;
        vWorldNormal = normalize(mat3(modelMatrix) * normal);
        vec4 mvPosition = viewMatrix * worldPos;
        gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      uniform vec3 uShallow;
      uniform vec3 uDeep;
      uniform vec3 uFoam;
      uniform vec3 uSkyTop;
      uniform vec3 uSkyHorizon;
      uniform vec3 uSunDir;
      varying vec3 vWorldPosition;
      varying vec3 vWorldNormal;
      #include <fog_pars_fragment>

      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float noise(vec2 p) {
        vec2 i = floor(p); vec2 f = fract(p);
        vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
                   mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
      }

      void main() {
        vec3 n = normalize(vWorldNormal);
        float steep = 1.0 - smoothstep(0.35, 0.8, abs(n.y));
        vec3 viewDir = normalize(cameraPosition - vWorldPosition);

        // Small animated ripples perturb the flat river normal
        vec2 p = vWorldPosition.xz * 0.09;
        float n1 = noise(p + vec2(uTime * 0.35, uTime * 0.2));
        float n2 = noise(p * 2.3 - vec2(uTime * 0.25, -uTime * 0.4));
        vec3 rn = normalize(n + vec3((n1 - 0.5) * 0.35, 0.0, (n2 - 0.5) * 0.35));

        float fres = pow(1.0 - max(dot(rn, viewDir), 0.0), 4.0);
        vec3 r = reflect(-viewDir, rn);
        vec3 skyRefl = mix(uSkyHorizon, uSkyTop, smoothstep(0.0, 0.5, r.y));
        vec3 base = mix(uDeep, uShallow, 0.45 + 0.35 * n1);
        vec3 col = mix(base, skyRefl, 0.12 + 0.6 * fres);
        // Sun glint
        float spec = pow(max(dot(r, uSunDir), 0.0), 220.0);
        col += vec3(1.0, 0.9, 0.75) * spec * 3.0;

        // Waterfalls: streaks of foam flowing down
        float flow = noise(vec2(vWorldPosition.x * 0.25 + vWorldPosition.z * 0.25, vWorldPosition.y * 0.18 + uTime * 2.2));
        float foam = smoothstep(0.35, 0.75, flow) * steep;
        col = mix(col, uFoam, clamp(foam + steep * 0.35, 0.0, 1.0));

        gl_FragColor = vec4(col, mix(0.92, 0.97, steep));
        #include <fog_fragment>
      }
    `,
  });

  // ---------------------------------------------------------------------------
  // 6. CLOUDS: soft model clouds + an endless cloud sea under the island
  // ---------------------------------------------------------------------------
  const cloudUniforms = THREE.UniformsUtils.merge([
    THREE.UniformsLib.fog,
    {
      uTime: { value: 0.0 },
      uCloudColor: { value: new THREE.Color(0xfffaf0) },
      uShadeColor: { value: new THREE.Color(0xc9d4e6) },
      uSunDir: { value: SUN_DIR.clone() },
    },
  ]);

  const cloudMaterial = new THREE.ShaderMaterial({
    uniforms: cloudUniforms,
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    fog: true,
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      varying vec3 vWorldNormal;
      varying vec3 vViewDir;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldNormal = normalize(mat3(modelMatrix) * normal);
        vViewDir = normalize(cameraPosition - wp.xyz);
        vec4 mvPosition = viewMatrix * wp;
        gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }
    `,
    fragmentShader: /* glsl */ `
      uniform vec3 uCloudColor;
      uniform vec3 uShadeColor;
      uniform vec3 uSunDir;
      varying vec3 vWorldNormal;
      varying vec3 vViewDir;
      #include <fog_pars_fragment>
      void main() {
        vec3 n = normalize(vWorldNormal);
        float facing = abs(dot(n, vViewDir));
        float lit = dot(n, uSunDir) * 0.5 + 0.5;
        vec3 col = mix(uShadeColor, uCloudColor, smoothstep(0.1, 0.9, lit));
        // Silver lining where the sun shines through the cloud edge
        col += vec3(1.0, 0.85, 0.65) * pow(1.0 - facing, 3.0) * 0.35;
        float alpha = clamp(pow(facing, 1.4) * 0.9, 0.0, 0.92);
        gl_FragColor = vec4(col, alpha);
        #include <fog_fragment>
      }
    `,
  });

  const cloudSeaUniforms = THREE.UniformsUtils.merge([
    THREE.UniformsLib.fog,
    {
      uTime: { value: 0.0 },
      uLit: { value: new THREE.Color(0xfffaf2) },
      uShade: { value: new THREE.Color(0xb9c8de) },
      uOctaves: { value: isLow ? 3 : 5 },
    },
  ]);
  const cloudSeaMat = new THREE.ShaderMaterial({
    uniforms: cloudSeaUniforms,
    transparent: true,
    depthWrite: false,
    fog: true,
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      varying vec2 vXZ;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vXZ = wp.xz;
        vec4 mvPosition = viewMatrix * wp;
        gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }
    `,
    fragmentShader: /* glsl */ `
      uniform float uTime;
      uniform vec3 uLit;
      uniform vec3 uShade;
      uniform int uOctaves;
      varying vec2 vXZ;
      #include <fog_pars_fragment>
      float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float noise(vec2 p) {
        vec2 i = floor(p); vec2 f = fract(p);
        vec2 u = f * f * (3.0 - 2.0 * f);
        return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
                   mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
      }
      float fbm(vec2 p) {
        float v = 0.0; float a = 0.5;
        for (int i = 0; i < 6; i++) {
          if (i >= uOctaves) break;
          v += a * noise(p); p = p * 2.03 + 17.1; a *= 0.5;
        }
        return v;
      }
      void main() {
        vec2 p = vXZ * 0.0022 + vec2(uTime * 0.006, uTime * 0.003);
        float c = fbm(p);
        float c2 = fbm(p + vec2(0.04, 0.03)); // offset sample = cheap self-shadowing
        float density = smoothstep(0.32, 0.72, c);
        float shade = clamp((c - c2) * 4.0 + 0.6, 0.0, 1.0);
        vec3 col = mix(uShade, uLit, shade);
        float r = length(vXZ);
        float edge = 1.0 - smoothstep(2600.0, 4200.0, r);
        gl_FragColor = vec4(col, (0.55 + 0.45 * density) * edge);
        #include <fog_fragment>
      }
    `,
  });
  const cloudSea = new THREE.Mesh(new THREE.PlaneGeometry(9000, 9000, 1, 1), cloudSeaMat);
  cloudSea.rotation.x = -Math.PI / 2;
  cloudSea.position.y = -60;
  cloudSea.renderOrder = -10;
  scene.add(cloudSea);

  // ---------------------------------------------------------------------------
  // 7. PROGRAM BEACONS (ring + soft light pillar per program)
  // ---------------------------------------------------------------------------
  // Small floating islets and drifting rocks around the main island
  const islets = createFloatingIslets(isLow);
  scene.add(islets.group);

  const beaconGroup = new THREE.Group();
  scene.add(beaconGroup);
  const ringGeo = new THREE.TorusGeometry(3.5, 0.35, 8, 32);
  const ringMat = new THREE.MeshStandardMaterial({
    color: 0x7dd3fc,
    emissive: 0x38bdf8,
    emissiveIntensity: 3.0,
    roughness: 0.2,
  });
  const ringActiveMat = new THREE.MeshStandardMaterial({
    color: 0xfde68a,
    emissive: 0xf59e0b,
    emissiveIntensity: 5.0,
    roughness: 0.2,
  });
  const pillarGeo = new THREE.CylinderGeometry(1.6, 1.6, 70, 16, 1, true);
  pillarGeo.translate(0, 35, 0);
  const pillarMat = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    blending: THREE.AdditiveBlending,
    uniforms: { uColor: { value: new THREE.Color(0x7dd3fc) }, uStrength: { value: 0.9 } },
    vertexShader: /* glsl */ `
      varying float vH;
      void main() { vH = position.y / 70.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
    `,
    fragmentShader: /* glsl */ `
      uniform vec3 uColor;
      uniform float uStrength;
      varying float vH;
      void main() { gl_FragColor = vec4(uColor * uStrength * pow(1.0 - vH, 2.0), 1.0); }
    `,
  });
  const pillarActiveMat = pillarMat.clone();
  pillarActiveMat.uniforms.uColor.value = new THREE.Color(0xfbbf24);
  pillarActiveMat.uniforms.uStrength.value = 1.4;

  interface Beacon {
    ring: THREE.Mesh;
    pillar: THREE.Mesh;
    baseY: number;
    programId: string;
  }
  const beacons: Beacon[] = [];
  let activeProgramId: string | null = null;

  // ---------------------------------------------------------------------------
  // 8. LOAD THE ISLAND (GLB + DRACO)
  // ---------------------------------------------------------------------------
  const dracoLoader = new DRACOLoader();
  dracoLoader.setDecoderPath("/draco/");
  const loader = new GLTFLoader();
  loader.setDRACOLoader(dracoLoader);

  let shadowFramesLeft = 1; // draw once at start so the shadow map exists before the model arrives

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
          if (!stdMat.userData.astraRim && (isArch || isGateway || fullPath.includes("Foliage") || fullPath.includes("Tree"))) {
            stdMat.userData.astraRim = true;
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

          // Softer, sunnier greens (the raw meadow reads as flat dark green).
          // Materials are shared between meshes, so only adjust each one once.
          if (!stdMat.userData.astraGraded && /grass|meadow|foliage|oak|pine|birch|shrub/i.test(fullPath + " " + matName)) {
            stdMat.userData.astraGraded = true;
            const hsl = { h: 0, s: 0, l: 0 };
            stdMat.color.getHSL(hsl);
            if (hsl.h > 0.18 && hsl.h < 0.45) {
              stdMat.color.setHSL(hsl.h - 0.008, Math.min(1, hsl.s * 1.04), Math.min(0.6, hsl.l * 1.06));
            }
          }

          // Real-world surface detail: meadow variation, rock strata, moss,
          // stone courses, roof tiles and leaf clumps (shader only, no downloads)
          const kind = surfaceKindFor(matName, fullPath);
          if (kind) applySurfaceDetail(stdMat, kind, isLow);
        }
      };

      model.traverse((child) => {
        if ((child as THREE.Mesh).isMesh) {
          const mesh = child as THREE.Mesh;
          const name = mesh.name;

          // Phones skip the densest ground cover (~700k triangles)
          if (isLow && (name.includes("Understory_Shrubs") || name.includes("Wildflower"))) {
            mesh.visible = false;
            return;
          }

          if (name.includes("River_And_Waterfalls") || name.includes("Water")) {
            mesh.material = waterMaterial;
            mesh.castShadow = false;
            mesh.receiveShadow = false;
          } else if (name.includes("Atmospheric_Clouds") || name.includes("Cloud_Puff")) {
            mesh.material = cloudMaterial;
            mesh.castShadow = false;
            mesh.receiveShadow = false;
          } else if (name.includes("Grass") || name.includes("Wildflower") || name.includes("Shrub")) {
            mesh.castShadow = false;
            mesh.receiveShadow = true;
          } else {
            mesh.castShadow = true;
            mesh.receiveShadow = true;
          }

          if (Array.isArray(mesh.material)) {
            mesh.material.forEach((m) => tuneMaterial(m, mesh));
          } else if (mesh.material) {
            tuneMaterial(mesh.material, mesh);
          }

          if (name.startsWith("Arch_") || mesh.parent?.name.startsWith("Arch_")) {
            interactiveMeshes.push(mesh);
          }
        }

        // Program destinations -> beacons
        if (child.name.startsWith("Dest_Prog")) {
          const worldPos = new THREE.Vector3();
          child.getWorldPosition(worldPos);
          const progId = `prog-${child.name.substring(9, 11)}`;
          waypointPositions.set(progId, worldPos);

          const ring = new THREE.Mesh(ringGeo, ringMat);
          ring.position.copy(worldPos);
          ring.position.y += 4;
          ring.rotation.x = Math.PI / 2;
          ring.userData = { waypointId: progId };
          ring.castShadow = false;
          const pillar = new THREE.Mesh(pillarGeo, pillarMat);
          pillar.position.copy(worldPos);
          pillar.renderOrder = 5;
          beaconGroup.add(ring, pillar);
          interactiveMeshes.push(ring);
          beacons.push({ ring, pillar, baseY: ring.position.y, programId: progId });
        }
      });

      scene.add(model);
      setActiveProgram(activeProgramId);
      // Draw the static shadow map over the next couple of frames
      shadowFramesLeft = 2;
      options?.onProgress?.(100);
      options?.onLoaded?.();
    },
    (xhr) => {
      if (xhr.lengthComputable && xhr.total > 0) {
        options?.onProgress?.(Math.round((xhr.loaded / xhr.total) * 100));
      }
    },
    (error) => {
      console.error("Failed to load Draco GLB:", error);
      options?.onError?.(error);
    }
  );

  VENUE_WAYPOINTS.forEach((wp) => {
    waypointPositions.set(wp.id, new THREE.Vector3(...wp.position));
  });

  function setActiveProgram(programId: string | null) {
    activeProgramId = programId;
    for (const b of beacons) {
      const on = b.programId === programId;
      b.ring.material = on ? ringActiveMat : ringMat;
      b.pillar.material = on ? pillarActiveMat : pillarMat;
      b.ring.scale.setScalar(on ? 1.6 : 1);
    }
  }

  // ---------------------------------------------------------------------------
  // 9. FRAME UPDATE
  // ---------------------------------------------------------------------------
  function update(delta: number, elapsed: number) {
    waterUniforms.uTime.value = elapsed;
    cloudUniforms.uTime.value = elapsed;
    cloudSeaUniforms.uTime.value = elapsed;
    islets.update(elapsed);

    // Keep the sky centred on the camera
    skyDome.position.copy(camera.position);

    for (let i = 0; i < beacons.length; i++) {
      const b = beacons[i];
      b.ring.rotation.z = elapsed * 1.2 + i;
      b.ring.position.y = b.baseY + Math.sin(elapsed * 2.0 + i) * 0.8;
    }

    if (shadowFramesLeft > 0) {
      renderer.shadowMap.needsUpdate = true;
      shadowFramesLeft--;
    }

    composer.render(delta);
  }

  function setPixelRatio(pr: number) {
    const clamped = Math.max(minPixelRatio, Math.min(maxPixelRatio, pr));
    renderer.setPixelRatio(clamped);
    composer.setPixelRatio(clamped);
  }

  function resize(w: number, h: number) {
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    composer.setSize(w, h);
  }

  function cleanup() {
    islets.dispose();
    composer.dispose();
    renderTarget.dispose();
    envRT.dispose();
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
    tier,
    maxPixelRatio,
    minPixelRatio,
    setPixelRatio,
    resize,
    setActiveProgram,
  };
}
