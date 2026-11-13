import * as THREE from "three";
import { VENUE_WAYPOINTS } from "./venues-config";
import { VenueWaypoint } from "./types";
import { enforceTerrainClearance, getGroundElevation } from "./terrain-clearance";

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
  // Precise Showcase Flags
  isAtBuilding: boolean;        // true ONLY when camera has stopped at or is showcasing the building
  isPathwayTravel: boolean;     // true when travelling along the stone road / flying
  stepCode: ShowcaseStepCode;
  stepLabel: string;
  orbitAngleDeg?: number;       // 0 to 360 during Step D
  // Terrain Telemetry
  groundElevation: number;
  groundClearance: number;
}

export interface VenueShowcaseConfig {
  programId: string;
  venueIndex: number;
  name: string;
  subtitle: string;
  center: THREE.Vector3;
  pathApproach: THREE.Vector3;
  orbitRadius: number;
  orbitElevation: number;
  initialTheta: number; // radians
  pathNext: THREE.Vector3;
}

// ---------------------------------------------------------------------------
// ALL 16 PROGRAM VENUES WITH AUTHORITATIVE GEOMETRY FROM MODEL
// ---------------------------------------------------------------------------
export const ALL_16_VENUES: VenueShowcaseConfig[] = [
  // 1. Scavenger Hunt (Entrance Gateway & Causeway)
  {
    programId: "prog-01",
    venueIndex: 1,
    name: "Scavenger Hunt",
    subtitle: "Ceremonial Gateway Arch & Causeway",
    center: new THREE.Vector3(0.0, 36.0, 520.0),
    pathApproach: new THREE.Vector3(0.0, 34.5, 470.0),
    orbitRadius: 65.0,
    orbitElevation: 45.0,
    initialTheta: Math.PI * 0.5,
    pathNext: new THREE.Vector3(0.0, 48.0, 380.0),
  },
  // 2. Face Painting (Art Studio Atelier)
  {
    programId: "prog-08",
    venueIndex: 2,
    name: "Face Painting",
    subtitle: "Art & Culture Studio Atelier",
    center: new THREE.Vector3(-150.0, 64.0, 250.0),
    pathApproach: new THREE.Vector3(-85.0, 80.0, 315.0),
    orbitRadius: 115.0,
    orbitElevation: 50.0,
    initialTheta: Math.PI * 0.25,
    pathNext: new THREE.Vector3(-120.0, 78.0, 310.0),
  },
  // 3. Logo Design (Creative Design Terrace)
  {
    programId: "prog-11",
    venueIndex: 3,
    name: "Logo Design",
    subtitle: "Creative Design Terrace",
    center: new THREE.Vector3(-150.0, 64.0, 250.0),
    pathApproach: new THREE.Vector3(-120.0, 78.0, 310.0),
    orbitRadius: 100.0,
    orbitElevation: 48.0,
    initialTheta: Math.PI * 0.35,
    pathNext: new THREE.Vector3(-220.0, 75.0, 290.0),
  },
  // 4. Spot Photography (Cliffside Photography Terrace)
  {
    programId: "prog-03",
    venueIndex: 4,
    name: "Spot Photography",
    subtitle: "Vintage Camera Terrace Overlook",
    center: new THREE.Vector3(-330.0, 70.0, 260.0),
    pathApproach: new THREE.Vector3(-280.0, 85.0, 280.0),
    orbitRadius: 90.0,
    orbitElevation: 45.0,
    initialTheta: Math.PI * 0.15,
    pathNext: new THREE.Vector3(-300.0, 95.0, 160.0),
  },
  // 5. RJ Hunt (West Ridge Broadcast Studio)
  {
    programId: "prog-04",
    venueIndex: 5,
    name: "RJ Hunt",
    subtitle: "Media Broadcast Studio",
    center: new THREE.Vector3(-280.0, 95.0, -20.0),
    pathApproach: new THREE.Vector3(-240.0, 125.0, 30.0),
    orbitRadius: 85.0,
    orbitElevation: 48.0,
    initialTheta: Math.PI * 0.4,
    pathNext: new THREE.Vector3(-280.0, 130.0, -10.0),
  },
  // 6. BGMI E-Sports (Obsidian Gaming Colosseum)
  {
    programId: "prog-05",
    venueIndex: 6,
    name: "BGMI E-Sports",
    subtitle: "Obsidian Gaming Colosseum",
    center: new THREE.Vector3(-310.0, 115.0, -50.0),
    pathApproach: new THREE.Vector3(-260.0, 140.0, -30.0),
    orbitRadius: 100.0,
    orbitElevation: 52.0,
    initialTheta: Math.PI * 0.3,
    pathNext: new THREE.Vector3(-250.0, 145.0, -110.0),
  },
  // 7. Coding Hackathon (Tech Coding Pavilion)
  {
    programId: "prog-12",
    venueIndex: 7,
    name: "Coding Hackathon",
    subtitle: "Tech Coding Pavilion",
    center: new THREE.Vector3(-220.0, 145.0, -190.0),
    pathApproach: new THREE.Vector3(-170.0, 165.0, -140.0),
    orbitRadius: 95.0,
    orbitElevation: 50.0,
    initialTheta: Math.PI * 0.25,
    pathNext: new THREE.Vector3(-170.0, 168.0, -210.0),
  },
  // 8. Corporate Walk (Mountain Amphitheatre Runway)
  {
    programId: "prog-02",
    venueIndex: 8,
    name: "Corporate Walk",
    subtitle: "Amphitheatre Theatre Runway",
    center: new THREE.Vector3(-200.0, 150.0, -250.0),
    pathApproach: new THREE.Vector3(-150.0, 175.0, -230.0),
    orbitRadius: 90.0,
    orbitElevation: 48.0,
    initialTheta: Math.PI * 0.2,
    pathNext: new THREE.Vector3(-50.0, 160.0, -220.0),
  },
  // 9. Reel Making (East Ridge Creative Studio)
  {
    programId: "prog-14",
    venueIndex: 9,
    name: "Reel Making",
    subtitle: "Digital Creator Terrace",
    center: new THREE.Vector3(280.0, 95.0, -20.0),
    pathApproach: new THREE.Vector3(230.0, 125.0, 20.0),
    orbitRadius: 85.0,
    orbitElevation: 45.0,
    initialTheta: Math.PI * 0.8,
    pathNext: new THREE.Vector3(240.0, 135.0, -80.0),
  },
  // 10. Mini Militia (Tactical Multiplayer Arena)
  {
    programId: "prog-15",
    venueIndex: 10,
    name: "Mini Militia",
    subtitle: "Tactical Multiplayer Annex",
    center: new THREE.Vector3(170.0, 120.0, -150.0),
    pathApproach: new THREE.Vector3(120.0, 145.0, -110.0),
    orbitRadius: 90.0,
    orbitElevation: 48.0,
    initialTheta: Math.PI * 0.7,
    pathNext: new THREE.Vector3(180.0, 110.0, -20.0),
  },
  // 11. Business Quiz (Astra Memories Hall)
  {
    programId: "prog-13",
    venueIndex: 11,
    name: "Business Quiz",
    subtitle: "Astra Memories Hall",
    center: new THREE.Vector3(310.0, 65.0, 220.0),
    pathApproach: new THREE.Vector3(260.0, 85.0, 230.0),
    orbitRadius: 85.0,
    orbitElevation: 45.0,
    initialTheta: Math.PI * 0.9,
    pathNext: new THREE.Vector3(210.0, 75.0, 240.0),
  },
  // 12. Theme Dance (Dance Dome Arena)
  {
    programId: "prog-07",
    venueIndex: 12,
    name: "Theme Dance",
    subtitle: "Dance Dome Arena",
    center: new THREE.Vector3(150.0, 62.0, 250.0),
    pathApproach: new THREE.Vector3(90.0, 80.0, 280.0),
    orbitRadius: 95.0,
    orbitElevation: 48.0,
    initialTheta: Math.PI * 0.75,
    pathNext: new THREE.Vector3(50.0, 75.0, 210.0),
  },
  // 13. Fashion Show Group (Grand Plaza Promenade)
  {
    programId: "prog-06",
    venueIndex: 13,
    name: "Fashion Show (Group)",
    subtitle: "Grand Plaza Promenade",
    center: new THREE.Vector3(0.0, 75.0, 75.0),
    pathApproach: new THREE.Vector3(0.0, 95.0, 140.0),
    orbitRadius: 100.0,
    orbitElevation: 48.0,
    initialTheta: Math.PI * 0.5,
    pathNext: new THREE.Vector3(0.0, 95.0, 60.0),
  },
  // 14. Fashion Show Single (Grand Plaza Runway)
  {
    programId: "prog-09",
    venueIndex: 14,
    name: "Fashion Show (Single)",
    subtitle: "Grand Plaza Runway",
    center: new THREE.Vector3(0.0, 75.0, 45.0),
    pathApproach: new THREE.Vector3(0.0, 95.0, 80.0),
    orbitRadius: 90.0,
    orbitElevation: 46.0,
    initialTheta: Math.PI * 0.5,
    pathNext: new THREE.Vector3(0.0, 100.0, 20.0),
  },
  // 15. Astra Conclave (Grand Central Monolith)
  {
    programId: "prog-16",
    venueIndex: 15,
    name: "Astra Conclave",
    subtitle: "Central Celestial Monolith",
    center: new THREE.Vector3(0.0, 75.0, 60.0),
    pathApproach: new THREE.Vector3(0.0, 110.0, 0.0),
    orbitRadius: 110.0,
    orbitElevation: 55.0,
    initialTheta: Math.PI * 0.5,
    pathNext: new THREE.Vector3(0.0, 130.0, -100.0),
  },
  // 16. Best Manager (Celestial Summit Citadel)
  {
    programId: "prog-10",
    venueIndex: 16,
    name: "Best Manager",
    subtitle: "Celestial Summit Citadel",
    center: new THREE.Vector3(0.0, 240.0, -360.0),
    pathApproach: new THREE.Vector3(0.0, 275.0, -240.0),
    orbitRadius: 150.0,
    orbitElevation: 75.0,
    initialTheta: Math.PI * 0.5,
    pathNext: new THREE.Vector3(0.0, 310.0, -180.0),
  },
];

// Helper: smooth Hermite curve
function smoothstep(t: number): number {
  const x = Math.max(0, Math.min(1, t));
  return x * x * (3 - 2 * x);
}

// Reusable scratch vectors for zero GC in RAF loop
const _rawPos = new THREE.Vector3();
const _finalPos = new THREE.Vector3();
const _lookAt = new THREE.Vector3();

/**
 * Master Parametric Camera Timeline Sampler.
 * Covers ALL 16 programs continuously across p in [0.0, 1.0].
 * Dynamically enforces terrain clearance to prevent camera from ever going underground.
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
  // PHASE 0: Distant Island Reveal [0.00 to 0.04]
  // -------------------------------------------------------------------------
  if (p < 0.04) {
    const t = smoothstep(p / 0.04);
    stageProgress = t;
    stepCode = "REVEAL";
    stepLabel = "Distant Reveal";
    stageIndex = 1;
    stageName = "The Distant Realm";
    stageSubtitle = "World Above The Clouds";
    isAtBuilding = false;
    isPathwayTravel = true;

    _rawPos.lerpVectors(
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
  // PHASE 1: Entrance Gateway Alignment & Flight [0.04 to 0.08]
  // Aligns with X=0, Y=34.5 and physically passes through arch opening at Z=520
  // -------------------------------------------------------------------------
  else if (p < 0.08) {
    const t = (p - 0.04) / 0.04;
    stageProgress = t;
    stepCode = t < 0.5 ? "GATEWAY_APPROACH" : "GATEWAY_PASS";
    stepLabel = t < 0.5 ? "Approaching Gateway" : "Passing Gateway Arch";
    stageIndex = 1;
    stageName = "Ceremonial Gateway";
    stageSubtitle = "The Grand Portal";
    isAtBuilding = false;
    isPathwayTravel = true;

    const z = THREE.MathUtils.lerp(750.0, 480.0, t);
    _rawPos.set(0.0, 34.5, z);
    _lookAt.set(0.0, 34.5, z - 120.0);
  }
  // -------------------------------------------------------------------------
  // PHASES 2 THROUGH 17: DYNAMIC 16-PROGRAM JOURNEY [0.08 to 0.98]
  // Each venue gets an equal parametric share of progress
  // -------------------------------------------------------------------------
  else if (p < 0.98) {
    const totalVenues = ALL_16_VENUES.length; // 16
    const venueSpan = (0.98 - 0.08) / totalVenues; // ~0.05625 per venue
    const currentVenueFloat = (p - 0.08) / venueSpan;
    const vIdx = Math.min(totalVenues - 1, Math.floor(currentVenueFloat));
    const subT = currentVenueFloat - vIdx; // 0.0 to 1.0 within this venue segment

    const venue = ALL_16_VENUES[vIdx];
    const prevVenue = vIdx > 0 ? ALL_16_VENUES[vIdx - 1] : venue;

    stageIndex = venue.venueIndex;
    stageName = venue.name;
    stageSubtitle = venue.subtitle;
    activeProgId = venue.programId;

    // Ground & Orbit calculation
    const groundY = getGroundElevation(venue.center.x, venue.center.z);
    const orbitHeight = Math.max(venue.center.y + venue.orbitElevation, groundY + 32.0);

    // Starting approach position (coming from previous venue's pathNext or current approach)
    const travelStart = prevVenue !== venue ? prevVenue.pathNext : new THREE.Vector3(0.0, 45.0, 480.0);

    // Front stopping position on road
    const frontStopPos = venue.pathApproach.clone();
    const elevatedTakeoffPos = new THREE.Vector3(
      venue.center.x + venue.orbitRadius * Math.cos(venue.initialTheta),
      orbitHeight,
      venue.center.z + venue.orbitRadius * Math.sin(venue.initialTheta)
    );

    // 1. SUB-STEP A: Pathway Approach [0.00 to 0.22] (Label strictly hidden)
    if (subT < 0.22) {
      const segT = smoothstep(subT / 0.22);
      stageProgress = segT;
      stepCode = "PATHWAY_TRAVEL";
      stepLabel = `${venue.name} // Road Approach`;
      isAtBuilding = false;
      isPathwayTravel = true;

      _rawPos.lerpVectors(travelStart, frontStopPos, segT);
      _lookAt.lerpVectors(
        new THREE.Vector3().addVectors(travelStart, new THREE.Vector3(0, 5, -50)),
        venue.center,
        segT
      );
    }
    // 2. SUB-STEP B: Front Stop & Frame [0.22 to 0.38] (REVEAL PROGRAM CARD!)
    else if (subT < 0.38) {
      const segT = (subT - 0.22) / 0.16;
      stageProgress = segT;
      stepCode = "STEP_B_STOP";
      stepLabel = `Step B // Front View`;
      isAtBuilding = true; // REVEAL CARD!
      isPathwayTravel = false;

      _rawPos.copy(frontStopPos);
      _lookAt.copy(venue.center);
    }
    // 3. SUB-STEP C: Drone Takeoff [0.38 to 0.50] (Ascends to elevated orbit)
    else if (subT < 0.50) {
      const segT = smoothstep((subT - 0.38) / 0.12);
      stageProgress = segT;
      stepCode = "STEP_C_TAKEOFF";
      stepLabel = `Step C // Aerial Takeoff`;
      isAtBuilding = true;
      isPathwayTravel = false;

      _rawPos.lerpVectors(frontStopPos, elevatedTakeoffPos, segT);
      _lookAt.copy(venue.center);
    }
    // 4. SUB-STEP D: 360° Drone Orbital Showcase [0.50 to 0.82] (Full 2*pi rotation)
    else if (subT < 0.82) {
      const segT = (subT - 0.50) / 0.32;
      stageProgress = segT;
      stepCode = "STEP_D_ORBIT";
      orbitAngleDeg = Math.round(segT * 360);
      stepLabel = `Step D // 360° Orbit (${orbitAngleDeg}°)`;
      isAtBuilding = true;
      isPathwayTravel = false;

      const theta = venue.initialTheta + Math.PI * 2 * segT;
      _rawPos.set(
        venue.center.x + venue.orbitRadius * Math.cos(theta),
        orbitHeight,
        venue.center.z + venue.orbitRadius * Math.sin(theta)
      );
      _lookAt.copy(venue.center);
    }
    // 5. SUB-STEP E: Return to Pathway [0.82 to 0.92] (Descends & re-aligns forward)
    else if (subT < 0.92) {
      const segT = smoothstep((subT - 0.82) / 0.10);
      stageProgress = segT;
      stepCode = "STEP_E_RETURN";
      stepLabel = `Step E // Pathway Return`;
      isAtBuilding = true;
      isPathwayTravel = false;

      _rawPos.lerpVectors(elevatedTakeoffPos, frontStopPos, segT);
      _lookAt.lerpVectors(
        venue.center,
        venue.pathNext,
        segT
      );
    }
    // 6. SUB-STEP F: Resume Forward Trail [0.92 to 1.00] (Card exits cleanly)
    else {
      const segT = smoothstep((subT - 0.92) / 0.08);
      stageProgress = segT;
      stepCode = "STEP_F_RESUME";
      stepLabel = `Step F // Resuming Trail`;
      isAtBuilding = false; // Card fades out!
      isPathwayTravel = true;

      _rawPos.lerpVectors(frontStopPos, venue.pathNext, segT);
      _lookAt.lerpVectors(
        venue.pathNext,
        new THREE.Vector3().addVectors(venue.pathNext, new THREE.Vector3(0, 5, -50)),
        segT
      );
    }
  }
  // -------------------------------------------------------------------------
  // PHASE 18: Grand Climax at Summit Citadel [0.98 to 1.00]
  // -------------------------------------------------------------------------
  else {
    const t = smoothstep((p - 0.98) / 0.02);
    stageProgress = t;
    stepCode = "SUMMIT_CLIMAX";
    stepLabel = "Celestial Climax";
    stageIndex = 16;
    stageName = "Celestial Summit Citadel";
    stageSubtitle = "Citadel of Champions";
    isAtBuilding = true;
    isPathwayTravel = false;
    activeProgId = "prog-10";

    _rawPos.lerpVectors(
      new THREE.Vector3(0.0, 290.0, -220.0),
      new THREE.Vector3(0.0, 360.0, -150.0),
      t
    );
    _lookAt.set(0.0, 240.0, -360.0);
  }

  // -------------------------------------------------------------------------
  // CRITICAL: DYNAMIC TERRAIN CLEARANCE ENFORCEMENT
  // Mathematically checks terrain elevation directly beneath camera and clamps
  // camera Y to guarantee it stays strictly above ground!
  // -------------------------------------------------------------------------
  const minClearance = isAtBuilding ? 28.0 : 18.0;
  const clearanceCheck = enforceTerrainClearance(
    _rawPos.x,
    _rawPos.y,
    _rawPos.z,
    minClearance
  );

  _finalPos.set(_rawPos.x, clearanceCheck.safeY, _rawPos.z);

  // Match corresponding venue waypoint metadata
  const wp = VENUE_WAYPOINTS.find(
    (w) => w.programId === activeProgId || w.id === activeProgId
  );

  return {
    position: _finalPos.clone(),
    lookAt: _lookAt.clone(),
    stageIndex,
    totalStages: 16,
    stageName,
    stageSubtitle,
    progress: p,
    stageProgress,
    activeProgramId: activeProgId,
    venueWaypoint: wp,
    isAtBuilding,
    isPathwayTravel,
    stepCode,
    stepLabel,
    orbitAngleDeg,
    groundElevation: Math.round(clearanceCheck.groundY),
    groundClearance: Math.round(clearanceCheck.clearance),
  };
}

// Stage keyframes for navigation buttons
export const TIMELINE_KEYFRAMES = [
  { progress: 0.00, stageIndex: 1, name: "Distant Reveal" },
  ...ALL_16_VENUES.map((v, i) => ({
    progress: 0.08 + (i / ALL_16_VENUES.length) * 0.90,
    stageIndex: v.venueIndex,
    name: v.name,
  })),
  { progress: 1.00, stageIndex: 16, name: "Summit Climax" },
];
