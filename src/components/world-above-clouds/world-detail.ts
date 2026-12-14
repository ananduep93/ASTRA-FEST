import * as THREE from "three";

/**
 * Procedural surface detail for the floating island.
 *
 * The GLB is mostly flat-coloured low-poly materials, so up close everything
 * reads as "a structure". These shader patches add world-space detail
 * (colour variation, rock strata, moss, stone courses, roof tiles, leaf
 * clumps and a little bump) without any new texture downloads, so it stays
 * light on phones. The low tier skips the bump and the finest layers.
 */

export type SurfaceKind = "ground" | "rock" | "snow" | "stone" | "roof" | "foliage" | "grass";

const NOISE_GLSL = /* glsl */ `
  float astraHash(vec3 p) {
    p = fract(p * 0.3183099 + 0.1);
    p *= 17.0;
    return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
  }
  float astraNoise(vec3 x) {
    vec3 i = floor(x);
    vec3 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    return mix(
      mix(mix(astraHash(i + vec3(0, 0, 0)), astraHash(i + vec3(1, 0, 0)), f.x),
          mix(astraHash(i + vec3(0, 1, 0)), astraHash(i + vec3(1, 1, 0)), f.x), f.y),
      mix(mix(astraHash(i + vec3(0, 0, 1)), astraHash(i + vec3(1, 0, 1)), f.x),
          mix(astraHash(i + vec3(0, 1, 1)), astraHash(i + vec3(1, 1, 1)), f.x), f.y),
      f.z);
  }
  float astraFbm(vec3 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 4; i++) {
      v += a * astraNoise(p);
      p = p * 2.03 + vec3(17.1, 3.7, 9.2);
      a *= 0.5;
    }
    return v;
  }
`;

/** Colour logic per surface. Reads astraWP/astraWN, edits `c` (the albedo). */
function colourChunk(kind: SurfaceKind, low: boolean): string {
  const fine = low ? "0.5" : "astraNoise(astraWP * 0.45)";
  switch (kind) {
    case "ground":
      return /* glsl */ `
        float macro = astraFbm(astraWP * 0.0045);
        float mid = astraNoise(astraWP * 0.035);
        // lush and sun-dried meadow patches
        vec3 lush = c * vec3(0.82, 1.06, 0.78);
        vec3 dry = c * vec3(1.32, 1.18, 0.62);
        c = mix(lush, dry, smoothstep(0.42, 0.72, macro) * 0.65);
        // clover / darker grass clumps
        c *= 0.84 + 0.3 * mid;
        c *= 0.9 + 0.2 * ${fine};
        // bare earth where the meadow thins
        float earth = smoothstep(0.66, 0.8, astraNoise(astraWP * 0.012 + 4.0)) * 0.55;
        c = mix(c, vec3(0.46, 0.36, 0.25), earth);
        // exposed rock on steep ground
        float slope = 1.0 - astraWN.y;
        vec3 rockCol = mix(vec3(0.42, 0.39, 0.35), vec3(0.55, 0.47, 0.38), mid);
        c = mix(c, rockCol, smoothstep(0.32, 0.58, slope + (mid - 0.5) * 0.25));
      `;
    case "rock":
      return /* glsl */ `
        float warp = astraNoise(astraWP * 0.018) * 16.0;
        float strata = 0.5 + 0.5 * sin((astraWP.y + warp) * 0.42);
        float band = astraNoise(vec3(0.0, (astraWP.y + warp) * 0.22, 0.0));
        vec3 warm = vec3(0.58, 0.47, 0.37);
        vec3 cool = vec3(0.41, 0.41, 0.43);
        vec3 rockCol = mix(cool, warm, astraFbm(astraWP * 0.006));
        rockCol *= 0.78 + 0.22 * strata + 0.18 * (band - 0.5);
        c = mix(c, rockCol, 0.62);
        // dark crevices
        c *= 0.72 + 0.32 * smoothstep(0.18, 0.62, astraNoise(astraWP * 0.09));
        c *= 0.92 + 0.14 * ${fine};
        // moss and grass on ledges facing up
        float moss = smoothstep(0.5, 0.85, astraWN.y) * smoothstep(0.35, 0.65, astraNoise(astraWP * 0.05 + 2.0));
        c = mix(c, vec3(0.3, 0.42, 0.18), moss * 0.75);
        // the island underside fades into cool shadow
        c *= mix(0.62, 1.0, smoothstep(-230.0, 30.0, astraWP.y));
        c = mix(c, c * vec3(0.86, 0.9, 1.05), 1.0 - smoothstep(-200.0, 0.0, astraWP.y));
      `;
    case "snow":
      return /* glsl */ `
        float drift = astraNoise(astraWP * 0.04);
        c *= 0.93 + 0.09 * drift;
        c = mix(c * vec3(0.86, 0.92, 1.04), c, smoothstep(0.2, 0.8, astraWN.y));
        // rock poking through the snow on steep faces
        c = mix(c, vec3(0.42, 0.41, 0.42), smoothstep(0.45, 0.7, 1.0 - astraWN.y) * 0.8);
      `;
    case "stone":
      return /* glsl */ `
        // stone courses on walls, slabs on floors
        float vert = 1.0 - abs(astraWN.y);
        float rowCoord = astraWP.y / 1.7;
        float along = (abs(astraWN.x) > abs(astraWN.z) ? astraWP.z : astraWP.x);
        vec2 cellUv = vert > 0.5
          ? vec2(along / 3.4 + floor(rowCoord) * 0.5, rowCoord)
          : vec2(astraWP.x / 4.0 + floor(astraWP.z / 4.0) * 0.5, astraWP.z / 4.0);
        vec2 cellId = floor(cellUv);
        vec2 f = fract(cellUv);
        float edge = min(min(f.x, 1.0 - f.x) * 1.4, min(f.y, 1.0 - f.y));
        float aa = clamp(1.0 - length(fwidth(cellUv)) * 2.5, 0.0, 1.0);
        float mortar = (1.0 - smoothstep(0.03, 0.08, edge)) * aa;
        float blockTint = astraHash(vec3(cellId, 3.0));
        c *= 0.93 + 0.12 * blockTint;
        c *= 1.0 - mortar * 0.22;
        // weathering: soft vertical streaks and grime
        float streak = astraNoise(vec3(astraWP.x * 0.35, astraWP.y * 0.035, astraWP.z * 0.35));
        c *= 0.9 + 0.12 * streak;
        c = mix(c, c * vec3(0.92, 0.95, 0.86), astraNoise(astraWP * 0.06) * 0.35);
      `;
    case "roof":
      return /* glsl */ `
        float rowCoord = astraWP.y / 0.9;
        vec2 cellUv = vec2((astraWP.x + astraWP.z) / 1.6 + floor(rowCoord) * 0.5, rowCoord);
        vec2 f = fract(cellUv);
        float aa = clamp(1.0 - length(fwidth(cellUv)) * 2.5, 0.0, 1.0);
        float lip = (1.0 - smoothstep(0.0, 0.18, f.y)) * aa;
        c *= 0.9 + 0.16 * astraHash(vec3(floor(cellUv), 7.0));
        c *= 1.0 - lip * 0.25;
        c *= 0.9 + 0.12 * astraNoise(astraWP * 0.08);
      `;
    case "foliage":
      return /* glsl */ `
        // every tree gets its own shade, and leaves clump within a crown
        float treeTint = astraNoise(astraWP * 0.04);
        float grove = astraNoise(astraWP * 0.009 + 11.0);
        c *= mix(vec3(0.86, 0.95, 0.84), vec3(1.12, 1.05, 0.88), treeTint);
        c *= 0.84 + 0.3 * grove;
        c *= 0.86 + 0.24 * ${low ? "0.5" : "astraNoise(astraWP * 0.55)"};
        // crowns are darker underneath and inside
        c *= 0.66 + 0.34 * smoothstep(-0.7, 0.75, astraWN.y);
      `;
    case "grass":
      return /* glsl */ `
        float patchTint = astraNoise(astraWP * 0.03);
        c *= mix(vec3(0.85, 1.0, 0.82), vec3(1.15, 1.08, 0.8), patchTint);
        c *= 0.86 + 0.26 * astraNoise(astraWP * 0.12);
      `;
  }
}

function bumpChunk(kind: SurfaceKind): string {
  const cfg: Record<SurfaceKind, [number, number]> = {
    ground: [0.18, 0.28],
    rock: [0.09, 0.9],
    snow: [0.06, 0.25],
    stone: [0.5, 0.2],
    roof: [0.6, 0.15],
    foliage: [0.35, 0.45],
    grass: [0.3, 0.2],
  };
  const [scale, strength] = cfg[kind];
  return /* glsl */ `
    {
      vec3 bp = astraWP * ${scale.toFixed(3)};
      float e = 0.35;
      float n0 = astraNoise(bp);
      vec3 grad = vec3(
        astraNoise(bp + vec3(e, 0.0, 0.0)) - n0,
        astraNoise(bp + vec3(0.0, e, 0.0)) - n0,
        astraNoise(bp + vec3(0.0, 0.0, e)) - n0
      ) / e;
      // keep only the part of the gradient that lies along the surface
      grad -= astraWN * dot(grad, astraWN);
      float fade = 1.0 - smoothstep(250.0, 900.0, length(vViewPosition));
      vec3 viewGrad = (viewMatrix * vec4(grad, 0.0)).xyz;
      normal = normalize(normal - viewGrad * ${strength.toFixed(2)} * fade);
    }
  `;
}

/**
 * Adds world-space detail to a material. Keeps any shader patch the material
 * already has (the rim light) and gives each kind its own compiled program.
 */
export function applySurfaceDetail(mat: THREE.MeshStandardMaterial, kind: SurfaceKind, low: boolean) {
  if (mat.userData.astraDetail) return;
  mat.userData.astraDetail = kind;
  const previous = mat.onBeforeCompile;

  mat.onBeforeCompile = (shader, renderer) => {
    previous?.call(mat, shader, renderer);

    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        "#include <common>\nvarying vec3 astraWorldPos;\nvarying vec3 astraWorldNormal;"
      )
      .replace(
        "#include <project_vertex>",
        `#include <project_vertex>
        {
          vec4 astraP = vec4(transformed, 1.0);
          vec3 astraN = objectNormal;
          #ifdef USE_INSTANCING
            astraP = instanceMatrix * astraP;
            astraN = mat3(instanceMatrix) * astraN;
          #endif
          astraWorldPos = (modelMatrix * astraP).xyz;
          astraWorldNormal = normalize(mat3(modelMatrix) * astraN);
        }`
      );

    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>\nvarying vec3 astraWorldPos;\nvarying vec3 astraWorldNormal;\n${NOISE_GLSL}`
      )
      .replace(
        "#include <color_fragment>",
        `#include <color_fragment>
        vec3 astraWP = astraWorldPos;
        vec3 astraWN = normalize(astraWorldNormal);
        {
          vec3 c = diffuseColor.rgb;
          ${colourChunk(kind, low)}
          diffuseColor.rgb = clamp(c, 0.0, 1.0);
        }`
      );

    if (!low) {
      shader.fragmentShader = shader.fragmentShader.replace(
        "#include <normal_fragment_maps>",
        `#include <normal_fragment_maps>\n${bumpChunk(kind)}`
      );
    }
  };
  mat.customProgramCacheKey = () => `astra-detail-${kind}-${low ? "l" : "h"}-${mat.userData.astraRim ? "r" : ""}`;
  mat.needsUpdate = true;
}

/** Decide which detail a GLB material gets, from its name and the mesh path. */
export function surfaceKindFor(matName: string, path: string): SurfaceKind | null {
  const m = matName.toLowerCase();
  const p = path.toLowerCase();
  if (/water|waterfall|cloud|window|glass|banner|beacon|neon|fire|crystal|gold/.test(m)) return null;
  if (/snow/.test(m)) return "snow";
  if (/cliff|granite|mossy_rock|river_stone|boulder/.test(m) || /boulder|river_stones/.test(p)) return "rock";
  if (/grass_plateau|pbr_grass|sakura_grove/.test(m)) return "ground";
  if (/anime_grass|wildflower|shrub/.test(m) || /meadow|understory|wildflower/.test(p)) return "grass";
  if (/canopy|foliage|pine|sakura|autumn|birch|bark/.test(m) || /foliage/.test(p)) return "foliage";
  if (/roof|slate/.test(m)) return "roof";
  if (/stone|paving|carved|obsidian|timber|wood/.test(m) || /arch_|avenue|bridge|gateway/.test(p)) return "stone";
  return null;
}

// ---------------------------------------------------------------------------
// Small floating islets and rocks around the main island
// ---------------------------------------------------------------------------

function seeded(seed: number) {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

function valueNoise3(x: number, y: number, z: number) {
  const s = Math.sin(x * 12.9898 + y * 78.233 + z * 37.719) * 43758.5453;
  return s - Math.floor(s);
}

function makeIsletGeometry(rand: () => number, withTop: boolean, detail: number) {
  const geo = new THREE.IcosahedronGeometry(1, detail);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const colors = new Float32Array(pos.count * 3);
  const grass = new THREE.Color(withTop ? 0x6f9a3a : 0x8a8172);
  const grassDark = new THREE.Color(withTop ? 0x4f7a2c : 0x6f675b);
  const rockA = new THREE.Color(0x8a7563);
  const rockB = new THREE.Color(0x5f5a57);
  const under = new THREE.Color(0x46464f);
  const tmp = new THREE.Color();
  const phase = rand() * 100;
  const taper = 1.6 + rand() * 1.4;

  for (let i = 0; i < pos.count; i++) {
    let x = pos.getX(i);
    let y = pos.getY(i);
    let z = pos.getZ(i);
    const n = valueNoise3(x * 2.3 + phase, y * 2.3, z * 2.3);
    if (y > 0.05) {
      // flattened grassy top with a gentle dome
      const r = Math.hypot(x, z);
      y = 0.12 + (1 - r) * 0.14 + n * 0.05;
      x *= 1.05;
      z *= 1.05;
    } else {
      // long rocky root that narrows to a point
      const depth = Math.max(0, -y);
      y = -Math.pow(depth, 0.9) * taper - n * 0.25;
      const squeeze = 1 - depth * 0.55;
      x *= squeeze + n * 0.15;
      z *= squeeze + n * 0.15;
    }
    pos.setXYZ(i, x, y, z);

    if (y > 0.08) tmp.copy(grass).lerp(grassDark, n);
    else if (y > 0.0) tmp.copy(grassDark).lerp(rockA, 0.6);
    else {
      const band = 0.5 + 0.5 * Math.sin(y * 9 + n * 3);
      tmp.copy(rockA).lerp(rockB, band).lerp(under, Math.min(1, -y / (taper * 1.1)));
    }
    colors[i * 3] = tmp.r;
    colors[i * 3 + 1] = tmp.g;
    colors[i * 3 + 2] = tmp.b;
  }
  geo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  geo.computeVertexNormals();
  return geo;
}

export interface FloatingIslets {
  group: THREE.Group;
  update: (time: number) => void;
  dispose: () => void;
}

export function createFloatingIslets(low: boolean): FloatingIslets {
  const group = new THREE.Group();
  group.name = "Astra_Floating_Islets";
  const rand = seeded(2027);
  const detail = low ? 2 : 3;

  const rockMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, metalness: 0, flatShading: true });
  const treeMat = new THREE.MeshStandardMaterial({ color: 0x3f7a35, roughness: 0.85, flatShading: true });
  const blossomMat = new THREE.MeshStandardMaterial({ color: 0xe9a3c0, roughness: 0.85, flatShading: true });
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6a4a32, roughness: 0.9 });
  const treeGeo = new THREE.ConeGeometry(0.09, 0.3, 7);
  const crownGeo = new THREE.IcosahedronGeometry(0.11, 0);
  const trunkGeo = new THREE.CylinderGeometry(0.012, 0.018, 0.1, 5);

  const items: { obj: THREE.Object3D; baseY: number; speed: number; phase: number; spin: number }[] = [];
  const geometries: THREE.BufferGeometry[] = [treeGeo, crownGeo, trunkGeo];

  // Larger islets around the horizon. Keep the sector in front of the opening
  // shot (south, towards +z) clear so they never block the first view.
  const isletCount = low ? 6 : 11;
  for (let i = 0; i < isletCount; i++) {
    const angle = Math.PI * 0.72 + (i / isletCount) * Math.PI * 1.56 + (rand() - 0.5) * 0.25;
    const dist = 950 + rand() * 650;
    const scale = 38 + rand() * 70;
    const geo = makeIsletGeometry(rand, true, detail);
    geometries.push(geo);
    const islet = new THREE.Group();
    const body = new THREE.Mesh(geo, rockMat);
    body.castShadow = false;
    body.receiveShadow = false;
    islet.add(body);

    // a handful of trees on top
    const trees = low ? 3 : 6;
    for (let t = 0; t < trees; t++) {
      const a = rand() * Math.PI * 2;
      const r = rand() * 0.65;
      const tx = Math.cos(a) * r;
      const tz = Math.sin(a) * r;
      const ty = 0.12 + (1 - r) * 0.14;
      const blossom = rand() < 0.3;
      const crown = new THREE.Mesh(blossom ? crownGeo : treeGeo, blossom ? blossomMat : treeMat);
      crown.position.set(tx, ty + (blossom ? 0.16 : 0.2), tz);
      const s = 0.7 + rand() * 0.7;
      crown.scale.setScalar(s);
      const trunk = new THREE.Mesh(trunkGeo, trunkMat);
      trunk.position.set(tx, ty + 0.05, tz);
      islet.add(crown, trunk);
    }

    islet.scale.setScalar(scale);
    const y = -110 + rand() * 330;
    islet.position.set(Math.cos(angle) * dist, y, Math.sin(angle) * dist);
    islet.rotation.y = rand() * Math.PI * 2;
    group.add(islet);
    items.push({ obj: islet, baseY: y, speed: 0.12 + rand() * 0.12, phase: rand() * 10, spin: (rand() - 0.5) * 0.01 });
  }

  // Small rocks drifting just under the rim of the main island
  const rockCount = low ? 8 : 18;
  const rockGeos = [makeIsletGeometry(rand, false, 1), makeIsletGeometry(rand, false, 1), makeIsletGeometry(rand, false, 1)];
  geometries.push(...rockGeos);
  for (let i = 0; i < rockCount; i++) {
    const angle = rand() * Math.PI * 2;
    const rx = Math.cos(angle) * (560 + rand() * 180);
    const rz = Math.sin(angle) * (640 + rand() * 180);
    if (rz > 500 && Math.abs(rx) < 260) continue; // keep the entrance view clear
    const rock = new THREE.Mesh(rockGeos[i % rockGeos.length], rockMat);
    const s = 6 + rand() * 16;
    rock.scale.set(s, s * (0.8 + rand() * 0.6), s);
    const y = -70 + rand() * 90;
    rock.position.set(rx, y, rz);
    rock.rotation.set(rand() * 0.4, rand() * Math.PI * 2, rand() * 0.4);
    group.add(rock);
    items.push({ obj: rock, baseY: y, speed: 0.25 + rand() * 0.3, phase: rand() * 10, spin: (rand() - 0.5) * 0.04 });
  }

  return {
    group,
    update(time: number) {
      for (const it of items) {
        it.obj.position.y = it.baseY + Math.sin(time * it.speed + it.phase) * 4;
        it.obj.rotation.y += it.spin * 0.016;
      }
    },
    dispose() {
      geometries.forEach((g) => g.dispose());
      rockMat.dispose();
      treeMat.dispose();
      blossomMat.dispose();
      trunkMat.dispose();
    },
  };
}
