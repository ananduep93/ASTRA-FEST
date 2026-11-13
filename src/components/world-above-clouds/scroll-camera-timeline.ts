import * as THREE from "three";
import { VENUE_WAYPOINTS } from "./venues-config";
import { VenueWaypoint } from "./types";

export type ShowcaseStepCode =
  | "REVEAL"
  | "GATEWAY_APPROACH"
  | "GATEWAY_PASS"
  | "CAUSEWAY"
  | "STEP_A"
  | "STEP_B"
  | "STEP_C"
  | "STEP_D"
  | "STEP_E"
  | "STEP_F";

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
  // Precise Showcase Flags
  isAtBuilding: boolean;        // true ONLY when camera has stopped at or is showcasing the building
  isPathwayTravel: boolean;     // true when travelling along the stone road / flying
  stepCode: ShowcaseStepCode;
  stepLabel: string;
  orbitAngleDeg?: number;       // 0 to 360 during Step D
}

// ---------------------------------------------------------------------------
// AUTHORITATIVE GEOMETRY FOR FIRST SHOWCASE: ARCH_ART_CULTURE_STUDIO
// ---------------------------------------------------------------------------
// Building Center:
const BUILDING_CENTER = new THREE.Vector3(-150.0, 64.0, 250.0);
// Cinematic drone orbit radius & height giving panoramic visibility of the building:
const ORBIT_RADIUS = 120.0;
const ORBIT_HEIGHT = 118.0;
// Angle corresponding to front stopping vector (45 degrees / South-East):
const ORBIT_THETA_0 = Math.PI * 0.25;

// Elevated orbit start position:
const ORBIT_START_POS = new THREE.Vector3(
  BUILDING_CENTER.x + ORBIT_RADIUS * Math.cos(ORBIT_THETA_0), // ~ -65.15
  ORBIT_HEIGHT,
  BUILDING_CENTER.z + ORBIT_RADIUS * Math.sin(ORBIT_THETA_0)  // ~ 334.85
);

// Front Stopping Point along stone pathway (ground height Y = 82):
const PATH_FRONT_STOP = new THREE.Vector3(
  BUILDING_CENTER.x + 95.0 * Math.cos(ORBIT_THETA_0), // ~ -82.82
  82.0,
  BUILDING_CENTER.z + 95.0 * Math.sin(ORBIT_THETA_0)  // ~ 317.18
);

// South-West Branch Road curve points from Causeway crossroad to Art Studio:
// Crossroad at (0, 55.4, 251.2) -> (-35, 64, 270) -> (-60, 72, 290) -> Front Stop
const branchCurve = new THREE.CatmullRomCurve3(
  [
    new THREE.Vector3(0.0, 55.4, 251.2),
    new THREE.Vector3(-35.0, 64.0, 270.0),
    new THREE.Vector3(-60.0, 72.0, 290.0),
    PATH_FRONT_STOP.clone(),
  ],
  false,
  "centripetal",
  0.5
);

// Smooth Hermite interpolation helper (zero jerk at boundaries)
function smoothstep(t: number): number {
  const x = Math.max(0, Math.min(1, t));
  return x * x * (3 - 2 * x);
}

// Reusable vectors for zero GC in RAF loop
const _pos = new THREE.Vector3();
const _lookAt = new THREE.Vector3();

// Get the waypoint data for Prog 08
const artStudioWaypoint = VENUE_WAYPOINTS.find((w) => w.id === "prog-08" || w.programId === "prog-08");

/**
 * High-precision piecewise camera journey sampler.
 * Strictly enforces pathway centerline flight, gateway center alignment,
 * hides labels until front arrival, and executes the 6-Step 360° showcase.
 */
export function sampleCameraTimeline(progress: number): CameraState {
  const p = Math.max(0, Math.min(1, progress));

  let stepCode: ShowcaseStepCode = "REVEAL";
  let stepLabel = "";
  let stageIndex = 1;
  let stageName = "";
  let stageSubtitle = "";
  let isAtBuilding = false;
  let isPathwayTravel = true;
  let orbitAngleDeg = 0;
  let stageProgress = 0;
  let activeProgId: string | undefined = undefined;

  // -------------------------------------------------------------------------
  // PHASE 1: Distant Island Reveal [0.00 to 0.08]
  // -------------------------------------------------------------------------
  if (p < 0.08) {
    const t = smoothstep(p / 0.08);
    stageProgress = t;
    stepCode = "REVEAL";
    stepLabel = "Distant Reveal";
    stageIndex = 1;
    stageName = "The Distant Realm";
    stageSubtitle = "World Above The Clouds";
    isAtBuilding = false;
    isPathwayTravel = true;

    _pos.lerpVectors(
      new THREE.Vector3(0.0, 580.0, 1150.0),
      new THREE.Vector3(0.0, 180.0, 850.0),
      t
    );
    _lookAt.lerpVectors(
      new THREE.Vector3(0.0, 75.0, 0.0),
      new THREE.Vector3(0.0, 45.0, 520.0),
      t
    );
  }
  // -------------------------------------------------------------------------
  // PHASE 2: Entrance Gateway Centerline Approach [0.08 to 0.16]
  // -------------------------------------------------------------------------
  else if (p < 0.16) {
    const t = smoothstep((p - 0.08) / 0.08);
    stageProgress = t;
    stepCode = "GATEWAY_APPROACH";
    stepLabel = "Approaching Ceremonial Gateway";
    stageIndex = 2;
    stageName = "Ceremonial Approach";
    stageSubtitle = "Aligning with Portal Centerline";
    isAtBuilding = false;
    isPathwayTravel = true;

    // Aligns perfectly with gateway center: X = 0.0, Y = 34.5
    _pos.lerpVectors(
      new THREE.Vector3(0.0, 180.0, 850.0),
      new THREE.Vector3(0.0, 34.5, 560.0),
      t
    );
    _lookAt.lerpVectors(
      new THREE.Vector3(0.0, 45.0, 520.0),
      new THREE.Vector3(0.0, 34.5, 420.0),
      t
    );
  }
  // -------------------------------------------------------------------------
  // PHASE 3: Gateway Pass-Through [0.16 to 0.28]
  // Physically flies straight through middle opening of the Archway at Z = 520
  // -------------------------------------------------------------------------
  else if (p < 0.28) {
    const t = (p - 0.16) / 0.12;
    stageProgress = t;
    stepCode = "GATEWAY_PASS";
    stepLabel = "Passing Through Ceremonial Portal";
    stageIndex = 3;
    stageName = "The Grand Portal";
    stageSubtitle = "Ceremonial Gateway Arch";
    isAtBuilding = false;
    isPathwayTravel = true;

    // Strict horizontal centerline through opening
    const z = THREE.MathUtils.lerp(560.0, 440.0, t);
    _pos.set(0.0, 34.5, z);
    _lookAt.set(0.0, 34.5, 250.0);
  }
  // -------------------------------------------------------------------------
  // PHASE 4: Main South Causeway Stone Road [0.28 to 0.42]
  // Climbs gently from Y = 34.5 to 55.4 along stone road to crossroad (Z = 251.2)
  // -------------------------------------------------------------------------
  else if (p < 0.42) {
    const t = smoothstep((p - 0.28) / 0.14);
    stageProgress = t;
    stepCode = "CAUSEWAY";
    stepLabel = "South Avenue Causeway";
    stageIndex = 4;
    stageName = "South Avenue";
    stageSubtitle = "Central Stone Causeway";
    isAtBuilding = false;
    isPathwayTravel = true;

    _pos.lerpVectors(
      new THREE.Vector3(0.0, 34.5, 440.0),
      new THREE.Vector3(0.0, 55.4, 251.2),
      t
    );
    _lookAt.lerpVectors(
      new THREE.Vector3(0.0, 34.5, 250.0),
      new THREE.Vector3(0.0, 58.0, 160.0),
      t
    );
  }
  // -------------------------------------------------------------------------
  // STEP A: South-West Branch Approach [0.42 to 0.52]
  // Destination becomes visible. Program label is STRICTLY HIDDEN!
  // -------------------------------------------------------------------------
  else if (p < 0.52) {
    const t = (p - 0.42) / 0.10;
    stageProgress = t;
    stepCode = "STEP_A";
    stepLabel = "Step A // Pathway Approach";
    stageIndex = 5;
    stageName = "Artisan District Trail";
    stageSubtitle = "South-West Branch Avenue";
    isAtBuilding = false; // Label strictly hidden!
    isPathwayTravel = true;

    // Follow the modelled stone road curve
    branchCurve.getPoint(smoothstep(t), _pos);
    // Smoothly focus towards the building
    _lookAt.lerpVectors(
      new THREE.Vector3(0.0, 58.0, 160.0),
      BUILDING_CENTER,
      smoothstep(t)
    );
  }
  // -------------------------------------------------------------------------
  // STEP B: Front Stopping Point [0.52 to 0.60]
  // Camera halts at (-110, 65, 290) facing building center. PROGRAM CARD REVEALED!
  // -------------------------------------------------------------------------
  else if (p < 0.60) {
    const t = (p - 0.52) / 0.08;
    stageProgress = t;
    stepCode = "STEP_B";
    stepLabel = "Step B // Front View";
    stageIndex = 6;
    stageName = "Face Painting";
    stageSubtitle = "Art & Culture Studio Atelier";
    isAtBuilding = true; // REVEAL PROGRAM CARD!
    isPathwayTravel = false;
    activeProgId = "prog-08";

    _pos.copy(PATH_FRONT_STOP);
    _lookAt.copy(BUILDING_CENTER);
  }
  // -------------------------------------------------------------------------
  // STEP C: Elevated Drone Takeoff [0.60 to 0.68]
  // Ascends smoothly from pathway front stop to elevated orbit start position.
  // -------------------------------------------------------------------------
  else if (p < 0.68) {
    const t = smoothstep((p - 0.60) / 0.08);
    stageProgress = t;
    stepCode = "STEP_C";
    stepLabel = "Step C // Aerial Drone Takeoff";
    stageIndex = 6;
    stageName = "Face Painting";
    stageSubtitle = "Art & Culture Studio Atelier";
    isAtBuilding = true;
    isPathwayTravel = false;
    activeProgId = "prog-08";

    _pos.lerpVectors(PATH_FRONT_STOP, ORBIT_START_POS, t);
    _lookAt.copy(BUILDING_CENTER);
  }
  // -------------------------------------------------------------------------
  // STEP D: Complete 360° Drone Orbital Showcase [0.68 to 0.86]
  // Full 2*pi rotation around building center revealing every angle!
  // -------------------------------------------------------------------------
  else if (p < 0.86) {
    const t = (p - 0.68) / 0.18;
    stageProgress = t;
    stepCode = "STEP_D";
    stepLabel = "Step D // 360° Showcase";
    stageIndex = 6;
    stageName = "Face Painting";
    stageSubtitle = "Art & Culture Studio Atelier";
    isAtBuilding = true;
    isPathwayTravel = false;
    activeProgId = "prog-08";

    // 0 to 360 degrees
    orbitAngleDeg = Math.round(t * 360);
    const theta = ORBIT_THETA_0 + Math.PI * 2 * t;

    _pos.set(
      BUILDING_CENTER.x + ORBIT_RADIUS * Math.cos(theta),
      ORBIT_HEIGHT,
      BUILDING_CENTER.z + ORBIT_RADIUS * Math.sin(theta)
    );
    _lookAt.copy(BUILDING_CENTER);
  }
  // -------------------------------------------------------------------------
  // STEP E: Return to Original Pathway [0.86 to 0.94]
  // Descends back to front stop and re-aligns forward along the road
  // -------------------------------------------------------------------------
  else if (p < 0.94) {
    const t = smoothstep((p - 0.86) / 0.08);
    stageProgress = t;
    stepCode = "STEP_E";
    stepLabel = "Step E // Pathway Return";
    stageIndex = 6;
    stageName = "Face Painting";
    stageSubtitle = "Art & Culture Studio Atelier";
    isAtBuilding = true;
    isPathwayTravel = false;
    activeProgId = "prog-08";

    _pos.lerpVectors(ORBIT_START_POS, PATH_FRONT_STOP, t);
    // Smoothly rotate heading from building center toward next pathway heading
    _lookAt.lerpVectors(
      BUILDING_CENTER,
      new THREE.Vector3(-145.0, 62.0, 320.0),
      t
    );
  }
  // -------------------------------------------------------------------------
  // STEP F: Resume Forward Movement along Pathway [0.94 to 1.00]
  // Card fades out. Camera moves forward toward the next district!
  // -------------------------------------------------------------------------
  else {
    const t = smoothstep((p - 0.94) / 0.06);
    stageProgress = t;
    stepCode = "STEP_F";
    stepLabel = "Step F // Resuming Trail";
    stageIndex = 7;
    stageName = "Western Terrace Trail";
    stageSubtitle = "Connecting to Photography Terrace";
    isAtBuilding = false; // Card fades out!
    isPathwayTravel = true;

    _pos.lerpVectors(
      PATH_FRONT_STOP,
      new THREE.Vector3(-145.0, 62.0, 320.0),
      t
    );
    _lookAt.lerpVectors(
      new THREE.Vector3(-150.0, 60.0, 330.0),
      new THREE.Vector3(-220.0, 58.0, 310.0),
      t
    );
  }

  return {
    position: _pos.clone(),
    lookAt: _lookAt.clone(),
    stageIndex,
    totalStages: 7,
    stageName,
    stageSubtitle,
    progress: p,
    stageProgress,
    activeProgramId: activeProgId,
    venueWaypoint: artStudioWaypoint,
    isAtBuilding,
    isPathwayTravel,
    stepCode,
    stepLabel,
    orbitAngleDeg,
  };
}

// Stage keyframes for quick UI jumping
export const TIMELINE_KEYFRAMES = [
  { progress: 0.00, stageIndex: 1, name: "Distant Realm" },
  { progress: 0.08, stageIndex: 2, name: "Ceremonial Approach" },
  { progress: 0.16, stageIndex: 3, name: "Gateway Portal" },
  { progress: 0.28, stageIndex: 4, name: "Central Causeway" },
  { progress: 0.42, stageIndex: 5, name: "Art Studio Trail" },
  { progress: 0.52, stageIndex: 6, name: "Art & Culture Studio (Prog 08)" },
  { progress: 0.94, stageIndex: 7, name: "Next Trail" },
];
