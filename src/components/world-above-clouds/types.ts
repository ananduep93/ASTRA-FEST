import { Program } from "@/types";

export interface VenueWaypoint {
  id: string;
  name: string;
  category: "Tech & Gaming" | "Stage & Runway" | "Media & Arts" | "Management" | "Overview";
  programId?: string; // Links to MOCK_PROGRAMS
  // 3D position of the venue on the island
  position: [number, number, number];
  // Target position where the camera should look
  lookAt: [number, number, number];
  // Camera position when focused on this venue
  cameraPosition: [number, number, number];
  // Display info for the glassmorphism card
  subtitle: string;
  eventTitle: string;
  prizes: string;
  participation: string;
  coordinators: string;
  rules: string[];
}

export type ViewMode = "overview" | "focused" | "orbit";
