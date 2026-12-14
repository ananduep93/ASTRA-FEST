import * as THREE from "three";
import { VENUE_WAYPOINTS } from "./venues-config";
import { VenueWaypoint } from "./types";
import { getGroundElevation } from "./terrain-clearance";
import obstacleData from "./obstacle-height-data.json";

/**
 * ASTRA scroll tour.
 *
 * One continuous, smooth camera flight (centripetal Catmull-Rom) that visits all
 * 16 programs in a geographic loop: gateway -> east wing -> plaza -> west wing ->
 * highlands -> summit citadel. Each program gets an equal slice of the scroll:
 * the first part flies over the island to it, the rest is a slow drone arc
 * around its building while its card is shown.
 *
 * Every point of the path is precomputed once and lifted above the terrain,
 * the tree canopy and the building roofs with a smoothed lift (no spikes), so
 * the camera does not clip into mountains, trees or buildings.
 *
 * Positions and framings come from the GLB's own nodes (Dest_ProgXX markers,
 * Arch_* buildings and the cam_pos_* / cam_target_* framing helpers).
 */

export type ShowcaseStepCode =
  | "REVEAL"
  | "GATEWAY_APPROACH"
  | "GATEWAY_PASS"
  | "PATHWAY_TRAVEL"
  | "STEP_B_STOP"
  | "STEP_C_TAKEOFF"
  | "STEP_D_ORBIT"
  | "STEP_E_RETURN"
  | "STEP_F_RESUME"
  | "SUMMIT_CLIMAX";

export interface CameraState {
  position: THREE.Vector3;
  lookAt: THREE.Vector3;
  stageIndex: number;
  totalStages: number;
  stageName: string;
  stageSubtitle: string;
  progress: number;
  stageProgress: number; // 0.0 to 1.0 within current stage
  activeProgramId?: string;
  venueWaypoint?: VenueWaypoint;
  isAtBuilding: boolean; // true while the camera is presenting a program
  isPathwayTravel: boolean; // true while flying between programs
  stepCode: ShowcaseStepCode;
  stepLabel: string;
  orbitAngleDeg?: number;
  groundElevation: number;
  groundClearance: number;
}

type V3 = [number, number, number];

/** Building framing helpers exported from the GLB (world space). */
const BUILDINGS = {
  entrance: { target: [0, 25, 520], cam: [0, 60, 575], bounds: [[-24, 26, 506], [24, 70, 534]] },
  dance: { target: [150, 55, 250], cam: [172.5, 90, 305], bounds: [[124, 58, 224], [176, 87, 284]] },
  memories: { target: [310, 55, 220], cam: [356.5, 90, 275], bounds: [[292, 55, 207], [328, 77, 243]] },
  theatre: { target: [330, 105, -90], cam: [379.5, 140, -35], bounds: [[310, 105, -114], [350, 132, -62]] },
  music: { target: [200, 125, -160], cam: [230, 160, -105], bounds: [[172, 125, -188], [228, 146, -119]] },
  plaza: { target: [0, 70, 60], cam: [0, 105, 115], bounds: [[-36, 71, 24], [36, 94, 96]] },
  art: { target: [-150, 55, 250], cam: [-172.5, 90, 305], bounds: [[-176, 58, 228], [-124, 83, 281]] },
  photography: { target: [-330, 60, 260], cam: [-379.5, 95, 315], bounds: [[-354, 60, 236], [-306, 88, 296]] },
  gaming: { target: [-310, 110, -50], cam: [-356.5, 145, 5], bounds: [[-338, 110, -78], [-282, 133, -7]] },
  tech: { target: [-220, 135, -190], cam: [-253, 170, -135], bounds: [[-236, 135, -206], [-204, 171, -155]] },
  citadel: { target: [0, 220, -360], cam: [0, 255, -305], bounds: [[-20, 220, -376], [20, 280, -311]] },
} satisfies Record<string, { target: V3; cam: V3; bounds: [V3, V3] }>;

type BuildingKey = keyof typeof BUILDINGS;

interface StopDef {
  programId: string;
  name: string;
  subtitle: string;
  /** Building used for framing. Programs without their own building use their Dest marker. */
  building?: BuildingKey;
  /** GLB Dest_ProgXX marker (beacon position). */
  dest: V3;
}

/**
 * Tour order. Programs that share a building are consecutive so the drone arc
 * simply continues around the same building.
 * Program -> building mapping follows the GLB's Dest_ProgXX markers.
 */
const STOP_DEFS: StopDef[] = [
  { programId: "prog-01", name: "Scavenger Hunt", subtitle: "Ceremonial Gateway", building: "entrance", dest: [0, 26.5, 510] },
  { programId: "prog-07", name: "Theme Dance", subtitle: "Dance Arena", building: "dance", dest: [150, 55, 260] },
  { programId: "prog-13", name: "Business Quiz", subtitle: "Astra Memories Hall", building: "memories", dest: [330, 49, 260] },
  { programId: "prog-14", name: "Reel Making", subtitle: "East Ridge Creator Terrace", dest: [280, 93.5, -20] },
  { programId: "prog-05", name: "E-Sports (BGMI)", subtitle: "Highland Arena", building: "music", dest: [160, 117.5, -160] },
  { programId: "prog-15", name: "Mini Militia", subtitle: "Highland Arena", building: "music", dest: [170, 116.5, -150] },
  { programId: "prog-06", name: "Fashion Show (Group)", subtitle: "Grand Plaza", building: "plaza", dest: [0, 70, 75] },
  { programId: "prog-09", name: "Fashion Show (Single)", subtitle: "Grand Plaza Runway", building: "plaza", dest: [0, 70, 45] },
  { programId: "prog-16", name: "Astra Conclave", subtitle: "Grand Plaza Inauguration", building: "plaza", dest: [0, 71.5, 60] },
  { programId: "prog-08", name: "Face Painting", subtitle: "Art & Culture Studio", building: "art", dest: [-150, 55, 260] },
  { programId: "prog-11", name: "Logo Design", subtitle: "Art & Culture Studio", building: "art", dest: [-160, 54.5, 270] },
  { programId: "prog-03", name: "Photography", subtitle: "Photography Terrace", building: "photography", dest: [-330, 49, 260] },
  { programId: "prog-04", name: "RJ Hunt", subtitle: "West Ridge Arena", building: "gaming", dest: [-280, 93.5, -20] },
  { programId: "prog-12", name: "Coding Competition", subtitle: "Tech Coding Pavilion", building: "tech", dest: [-160, 117.5, -160] },
  { programId: "prog-02", name: "Corporate Walk", subtitle: "Highland Runway Terrace", dest: [-200, 143, -250] },
  { programId: "prog-10", name: "Best Manager", subtitle: "Celestial Summit Citadel", building: "citadel", dest: [0, 180, -360] },
];

export interface TourStop {
  index: number; // 1-based position in the tour
  programId: string;
  name: string;
  subtitle: string;
  building?: string;
  /** Where the camera looks while presenting this program. */
  focus: THREE.Vector3;
  /** Where the floating 3D label sits. */
  labelPosition: THREE.Vector3;
  /** Scroll progress where the presentation is centred (snap / jump target). */
  progress: number;
  /** Scroll progress range during which the program card is shown. */
  showFrom: number;
  showTo: number;
}

// ---------------------------------------------------------------------------
// Tour layout in scroll space
// ---------------------------------------------------------------------------
export const INTRO_END = 0.05; // reveal + approach
const OUTRO_START = 0.97; // rise above the citadel
const SLOT = (OUTRO_START - INTRO_END) / STOP_DEFS.length;
// Positions inside a program slot (fractions of SLOT)
const F_TRANSIT = 0.18;
const F_ARRIVE = 0.38;
const F_CENTER = 0.62;
const F_LEAVE = 0.9;

const ARC_HALF = THREE.MathUtils.degToRad(15); // half the drone arc per program
const ARC_STEP = THREE.MathUtils.degToRad(36); // spacing between programs sharing a building
const DISTANCE_SCALE = 2.5; // pull back from the GLB framings to show the building and its surroundings
const HEIGHT_SCALE = 1.5; // and rise a little, over the tree tops

const v = (a: readonly number[]) => new THREE.Vector3(a[0], a[1], a[2]);

interface Key {
  pos: THREE.Vector3;
  look: THREE.Vector3;
  p: number; // scroll progress at which the camera passes this key
  ease: boolean; // eased flight into this key (true) vs constant drone arc (false)
}

function buildTour() {
  const keys: Key[] = [];
  const stops: TourStop[] = [];

  const groupCount: Record<string, number> = {};
  const groupSeen: Record<string, number> = {};
  STOP_DEFS.forEach((s) => {
    const g = s.building ?? s.programId;
    groupCount[g] = (groupCount[g] ?? 0) + 1;
  });

  // Intro: distant reveal -> approach to the gateway
  keys.push({ pos: v([0, 620, 1150]), look: v([0, 80, 0]), p: 0, ease: false });
  keys.push({ pos: v([0, 250, 880]), look: v([0, 50, 460]), p: INTRO_END * 0.85, ease: true });

  let prevLeave: Key = keys[keys.length - 1];

  STOP_DEFS.forEach((def, i) => {
    const slotStart = INTRO_END + i * SLOT;
    const g = def.building ?? def.programId;
    const k = groupCount[g];
    const j = (groupSeen[g] = (groupSeen[g] ?? -1) + 1);

    let focus: THREE.Vector3;
    let baseAngle: number;
    let radius: number;
    let height: number;

    if (def.building) {
      const b = BUILDINGS[def.building];
      const lo = b.bounds[0];
      const hi = b.bounds[1];
      focus = new THREE.Vector3(b.target[0], lo[1] + (hi[1] - lo[1]) * 0.35, b.target[2]);
      const dx = b.cam[0] - b.target[0];
      const dz = b.cam[2] - b.target[2];
      baseAngle = Math.atan2(dz, dx);
      const span = Math.hypot(hi[0] - lo[0], hi[2] - lo[2]);
      radius = Math.max(Math.hypot(dx, dz) * DISTANCE_SCALE, span * 2.2);
      height = (b.cam[1] - b.target[1]) * HEIGHT_SCALE;
    } else {
      // No dedicated building: frame the marker from the island-centre side,
      // so the island edge and the sky sit behind it.
      focus = v(def.dest).add(new THREE.Vector3(0, 8, 0));
      baseAngle = Math.atan2(-def.dest[2], -def.dest[0]);
      radius = 150;
      height = 62;
    }

    const centerAngle = baseAngle + (j - (k - 1) / 2) * ARC_STEP;
    const orbit = (a: number) =>
      new THREE.Vector3(focus.x + radius * Math.cos(a), focus.y + height, focus.z + radius * Math.sin(a));

    const arrive = orbit(centerAngle - ARC_HALF);
    const center = orbit(centerAngle);
    const leave = orbit(centerAngle + ARC_HALF);

    // Transit key: only when travelling to a different place
    if (j === 0) {
      const mid = new THREE.Vector3().addVectors(prevLeave.pos, arrive).multiplyScalar(0.5);
      const dist = prevLeave.pos.distanceTo(arrive);
      let maxGround = -Infinity;
      for (let s = 0; s <= 32; s++) {
        const q = new THREE.Vector3().lerpVectors(prevLeave.pos, arrive, s / 32);
        maxGround = Math.max(maxGround, getGroundElevation(q.x, q.z));
      }
      mid.y = Math.max(mid.y + dist * 0.1, maxGround + 75);
      const midLook = new THREE.Vector3().lerpVectors(prevLeave.look, focus, 0.7);
      keys.push({ pos: mid, look: midLook, p: slotStart + SLOT * F_TRANSIT, ease: true });
    }

    keys.push({ pos: arrive, look: focus.clone(), p: slotStart + SLOT * F_ARRIVE, ease: true });
    keys.push({ pos: center, look: focus.clone(), p: slotStart + SLOT * F_CENTER, ease: false });
    const leaveKey: Key = { pos: leave, look: focus.clone(), p: slotStart + SLOT * F_LEAVE, ease: false };
    keys.push(leaveKey);
    prevLeave = leaveKey;

    stops.push({
      index: i + 1,
      programId: def.programId,
      name: def.name,
      subtitle: def.subtitle,
      building: def.building,
      focus,
      labelPosition: v(def.dest),
      progress: slotStart + SLOT * F_CENTER,
      showFrom: slotStart + SLOT * (F_ARRIVE - 0.1),
      showTo: slotStart + SLOT,
    });
  });

  // Outro: rise above the summit citadel
  keys.push({ pos: v([0, 340, -160]), look: v([0, 250, -360]), p: 1.0, ease: true });

  return { keys, stops };
}

const { keys: KEYS, stops: STOPS } = buildTour();
export const TOUR_STOPS: TourStop[] = STOPS;
const KEY_COUNT = KEYS.length;

// ---------------------------------------------------------------------------
// Precompute the clearance-safe camera path
// ---------------------------------------------------------------------------
const SAMPLES = 4096;
const CANOPY_CLEARANCE = 24; // above the highest tree, roof or rock below the camera
const CLEARANCE_RADIUS = 22; // look this far around the camera, not just straight down

/**
 * Highest point of any island geometry (terrain, trees, buildings, rocks) per
 * 10x10 cell, baked from the GLB (tools: heightmap of every mesh except
 * clouds and water).
 */
const OBS = obstacleData as { minX: number; minZ: number; cellSize: number; cols: number; rows: number; heights: number[] };

function obstacleHeight(x: number, z: number): number {
  const c = Math.floor((x - OBS.minX) / OBS.cellSize);
  const r = Math.floor((z - OBS.minZ) / OBS.cellSize);
  if (c < 0 || r < 0 || c >= OBS.cols || r >= OBS.rows) return -999;
  return OBS.heights[r * OBS.cols + c];
}

function requiredHeight(x: number, z: number): number {
  let top = Math.max(obstacleHeight(x, z), getGroundElevation(x, z));
  for (let a = 0; a < 8; a++) {
    const ang = (a / 8) * Math.PI * 2;
    top = Math.max(top, obstacleHeight(x + CLEARANCE_RADIUS * Math.cos(ang), z + CLEARANCE_RADIUS * Math.sin(ang)));
  }
  return top + CANOPY_CLEARANCE;
}

const PATH = new Float32Array(SAMPLES * 3);
const LOOK = new Float32Array(SAMPLES * 3);
const ARC = new Float32Array(SAMPLES); // cumulative path length

(function precompute() {
  const posCurve = new THREE.CatmullRomCurve3(KEYS.map((k) => k.pos), false, "centripetal");
  const lookCurve = new THREE.CatmullRomCurve3(KEYS.map((k) => k.look), false, "centripetal");
  const tmp = new THREE.Vector3();
  const lift = new Float32Array(SAMPLES);
  for (let i = 0; i < SAMPLES; i++) {
    const t = i / (SAMPLES - 1);
    posCurve.getPoint(t, tmp);
    PATH[i * 3] = tmp.x;
    PATH[i * 3 + 1] = tmp.y;
    PATH[i * 3 + 2] = tmp.z;
    lookCurve.getPoint(t, tmp);
    LOOK[i * 3] = tmp.x;
    LOOK[i * 3 + 1] = tmp.y;
    LOOK[i * 3 + 2] = tmp.z;
    lift[i] = Math.max(0, requiredHeight(PATH[i * 3], PATH[i * 3 + 2]) - PATH[i * 3 + 1]);
  }
  // Dilate, then blur twice: the lift is smooth and never below what is needed.
  const R = 28;
  const dil = new Float32Array(SAMPLES);
  for (let i = 0; i < SAMPLES; i++) {
    let m = 0;
    const a = Math.max(0, i - 2 * R);
    const b = Math.min(SAMPLES - 1, i + 2 * R);
    for (let k = a; k <= b; k++) if (lift[k] > m) m = lift[k];
    dil[i] = m;
  }
  const blur = (src: Float32Array) => {
    const out = new Float32Array(SAMPLES);
    for (let i = 0; i < SAMPLES; i++) {
      let s = 0;
      for (let k = i - R; k <= i + R; k++) s += src[Math.max(0, Math.min(SAMPLES - 1, k))];
      out[i] = s / (2 * R + 1);
    }
    return out;
  };
  const smooth = blur(blur(dil));
  for (let i = 0; i < SAMPLES; i++) PATH[i * 3 + 1] += Math.max(smooth[i], lift[i]);

  ARC[0] = 0;
  for (let i = 1; i < SAMPLES; i++) {
    const dx = PATH[i * 3] - PATH[(i - 1) * 3];
    const dy = PATH[i * 3 + 1] - PATH[(i - 1) * 3 + 1];
    const dz = PATH[i * 3 + 2] - PATH[(i - 1) * 3 + 2];
    ARC[i] = ARC[i - 1] + Math.sqrt(dx * dx + dy * dy + dz * dz);
  }
})();

// ---------------------------------------------------------------------------
// Scroll progress -> path parameter (arc-length based, eased flights)
// ---------------------------------------------------------------------------
function smootherstep(t: number) {
  const x = Math.max(0, Math.min(1, t));
  return x * x * x * (x * (x * 6 - 15) + 10);
}

function arcAtU(u: number): number {
  const f = u * (SAMPLES - 1);
  const i0 = Math.max(0, Math.min(SAMPLES - 1, Math.floor(f)));
  const i1 = Math.min(SAMPLES - 1, i0 + 1);
  return ARC[i0] + (ARC[i1] - ARC[i0]) * (f - i0);
}

/** Fractional sample index for a given arc length. */
function indexAtArc(s: number): number {
  let lo = 0;
  let hi = SAMPLES - 1;
  if (s <= 0) return 0;
  if (s >= ARC[hi]) return hi;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (ARC[mid] < s) lo = mid;
    else hi = mid;
  }
  const span = ARC[hi] - ARC[lo];
  return lo + (span > 0 ? (s - ARC[lo]) / span : 0);
}

function progressToIndex(p: number): number {
  if (p <= KEYS[0].p) return 0;
  if (p >= KEYS[KEY_COUNT - 1].p) return SAMPLES - 1;
  let i = 0;
  while (i < KEY_COUNT - 2 && KEYS[i + 1].p <= p) i++;
  // Run [s, e] of keys: an eased flight spans every consecutive eased key
  let s = i;
  let e = i + 1;
  let eased = KEYS[e].ease;
  if (eased) {
    while (s > 0 && KEYS[s].ease) s--;
    while (e < KEY_COUNT - 1 && KEYS[e + 1].ease) e++;
  }
  let t = (p - KEYS[s].p) / (KEYS[e].p - KEYS[s].p);
  if (eased) t = smootherstep(t);
  const a0 = arcAtU(s / (KEY_COUNT - 1));
  const a1 = arcAtU(e / (KEY_COUNT - 1));
  return indexAtArc(a0 + (a1 - a0) * t);
}

function sampleTable(table: Float32Array, f: number, out: THREE.Vector3) {
  const i0 = Math.max(0, Math.min(SAMPLES - 1, Math.floor(f)));
  const i1 = Math.min(SAMPLES - 1, i0 + 1);
  const t = f - i0;
  out.set(
    table[i0 * 3] + (table[i1 * 3] - table[i0 * 3]) * t,
    table[i0 * 3 + 1] + (table[i1 * 3 + 1] - table[i0 * 3 + 1]) * t,
    table[i0 * 3 + 2] + (table[i1 * 3 + 2] - table[i0 * 3 + 2]) * t
  );
  return out;
}

/** Cheap pose lookup for the render loop (no allocations). */
export function sampleCameraPose(progress: number, outPos: THREE.Vector3, outLook: THREE.Vector3) {
  const f = progressToIndex(Math.max(0, Math.min(1, progress)));
  sampleTable(PATH, f, outPos);
  sampleTable(LOOK, f, outLook);
}

/** Index (0-based) of the stop whose slot contains p, or -1 during the intro. */
export function stopIndexAt(p: number): number {
  if (p < INTRO_END) return -1;
  return Math.min(STOPS.length - 1, Math.floor((p - INTRO_END) / SLOT));
}

const WAYPOINT_BY_PROGRAM = new Map(
  VENUE_WAYPOINTS.filter((w) => w.programId).map((w) => [w.programId as string, w])
);

/** Full camera + storytelling state for the UI overlay. */
export function sampleCameraTimeline(progress: number): CameraState {
  const p = Math.max(0, Math.min(1, progress));
  const position = new THREE.Vector3();
  const lookAt = new THREE.Vector3();
  sampleCameraPose(p, position, lookAt);

  const groundY = getGroundElevation(position.x, position.z);
  const base = {
    position,
    lookAt,
    totalStages: STOPS.length,
    progress: p,
    groundElevation: Math.round(groundY),
    groundClearance: Math.round(position.y - groundY),
  };

  if (p < INTRO_END) {
    return {
      ...base,
      stageIndex: 0,
      stageName: "The Distant Realm",
      stageSubtitle: "World Above The Clouds",
      stageProgress: p / INTRO_END,
      isAtBuilding: false,
      isPathwayTravel: true,
      stepCode: p < INTRO_END * 0.6 ? "REVEAL" : "GATEWAY_APPROACH",
      stepLabel: "Arriving",
    };
  }

  if (p >= OUTRO_START) {
    const last = STOPS[STOPS.length - 1];
    return {
      ...base,
      stageIndex: last.index,
      stageName: last.name,
      stageSubtitle: last.subtitle,
      stageProgress: (p - OUTRO_START) / (1 - OUTRO_START),
      activeProgramId: last.programId,
      venueWaypoint: WAYPOINT_BY_PROGRAM.get(last.programId),
      isAtBuilding: true,
      isPathwayTravel: false,
      stepCode: "SUMMIT_CLIMAX",
      stepLabel: "Summit",
    };
  }

  const idx = stopIndexAt(p);
  const stop = STOPS[idx];
  const showing = p >= stop.showFrom && p <= stop.showTo;
  const slotStart = INTRO_END + idx * SLOT;
  return {
    ...base,
    stageIndex: stop.index,
    stageName: stop.name,
    stageSubtitle: stop.subtitle,
    stageProgress: (p - slotStart) / SLOT,
    activeProgramId: stop.programId,
    venueWaypoint: WAYPOINT_BY_PROGRAM.get(stop.programId),
    isAtBuilding: showing,
    isPathwayTravel: !showing,
    stepCode: showing ? "STEP_D_ORBIT" : "PATHWAY_TRAVEL",
    stepLabel: showing ? stop.name : `Flying to ${stop.name}`,
  };
}

/**
 * Navigation keyframes. Index 0 is the opening reveal, 1..16 are the programs
 * in tour order, and the last entry is the summit finale.
 */
export const TIMELINE_KEYFRAMES = [
  { progress: 0.0, stageIndex: 0, name: "Distant Reveal" },
  ...STOPS.map((s) => ({ progress: s.progress, stageIndex: s.index, name: s.name })),
  { progress: 1.0, stageIndex: STOPS.length, name: "Summit Finale" },
];

/** Scroll progress of the stop for a program id (for jumps from the directory or a beacon). */
export function progressForProgram(programId: string): number | undefined {
  return STOPS.find((s) => s.programId === programId)?.progress;
}
