import terrainData from "./terrain-elevation-data.json";

interface TerrainGrid {
  minX: number;
  maxX: number;
  minZ: number;
  maxZ: number;
  cellSize: number;
  cols: number;
  rows: number;
  elevations: number[][];
}

const grid = terrainData as TerrainGrid;

/**
 * Samples ground elevation Y at any world coordinates (x, z)
 * using smooth bilinear interpolation across the 11,758-vertex terrain mesh.
 */
export function getGroundElevation(x: number, z: number): number {
  const normX = (x - grid.minX) / grid.cellSize;
  const normZ = (z - grid.minZ) / grid.cellSize;

  const col0 = Math.max(0, Math.min(grid.cols - 1, Math.floor(normX)));
  const row0 = Math.max(0, Math.min(grid.rows - 1, Math.floor(normZ)));
  const col1 = Math.max(0, Math.min(grid.cols - 1, col0 + 1));
  const row1 = Math.max(0, Math.min(grid.rows - 1, row0 + 1));

  const tx = Math.max(0, Math.min(1, normX - col0));
  const tz = Math.max(0, Math.min(1, normZ - row0));

  const y00 = grid.elevations[row0]?.[col0] ?? 25.0;
  const y10 = grid.elevations[row0]?.[col1] ?? y00;
  const y01 = grid.elevations[row1]?.[col0] ?? y00;
  const y11 = grid.elevations[row1]?.[col1] ?? y01;

  // Bilinear interpolation
  const y0 = y00 * (1 - tx) + y10 * tx;
  const y1 = y01 * (1 - tx) + y11 * tx;
  return y0 * (1 - tz) + y1 * tz;
}

/**
 * Ensures camera position Y is strictly above terrain by at least minClearance units.
 * Mathematically prevents the camera from ever going underground.
 */
export function enforceTerrainClearance(
  x: number,
  y: number,
  z: number,
  minClearance: number = 20.0
): { safeY: number; groundY: number; clearance: number } {
  const groundY = getGroundElevation(x, z);
  const safeY = Math.max(y, groundY + minClearance);
  return {
    safeY,
    groundY,
    clearance: safeY - groundY,
  };
}
