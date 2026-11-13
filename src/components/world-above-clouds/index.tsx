"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import dynamic from "next/dynamic";
import { VENUE_WAYPOINTS } from "./venues-config";
import { VenueWaypoint } from "./types";
import { sampleCameraTimeline, CameraState, TIMELINE_KEYFRAMES } from "./scroll-camera-timeline";
import { CinematicScrollOverlay } from "./cinematic-scroll-overlay";
import { RegistrationModal } from "@/components/registration-modal";
import { Program } from "@/types";
import { MOCK_PROGRAMS } from "@/data/events.mock";

// Dynamically import Three.js canvas to ensure clean client-side rendering
const WorldCanvas = dynamic(
  () => import("./world-canvas").then((m) => m.WorldCanvas),
  { ssr: false }
);

export function WorldAboveClouds() {
  const [scrollProgress, setScrollProgress] = useState(0);
  const [activeWaypoint, setActiveWaypoint] = useState<VenueWaypoint | null>(null);
  const [isRegisterOpen, setIsRegisterOpen] = useState(false);
  const [selectedProgram, setSelectedProgram] = useState<Program | null>(MOCK_PROGRAMS[0]);

  // Loading state
  const [isLoading, setIsLoading] = useState(true);
  const [loadProgress, setLoadProgress] = useState(15);

  const containerRef = useRef<HTMLDivElement>(null);

  // Current camera state calculated from scroll
  const cameraState: CameraState = sampleCameraTimeline(scrollProgress);

  // Monitor natural browser scroll progress with RAF throttling
  useEffect(() => {
    let ticking = false;
    let lastProgress = -1;

    const handleScroll = () => {
      if (!ticking) {
        window.requestAnimationFrame(() => {
          const scrollY = window.scrollY || document.documentElement.scrollTop;
          const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
          const progress = Math.min(1, Math.max(0, scrollY / maxScroll));

          // Only trigger React state updates when progress moves by at least 0.4% or reaches ends
          if (Math.abs(progress - lastProgress) >= 0.004 || progress === 0 || progress === 1) {
            lastProgress = progress;
            setScrollProgress(progress);
          }
          ticking = false;
        });
        ticking = true;
      }
    };

    window.addEventListener("scroll", handleScroll, { passive: true });
    handleScroll();

    return () => {
      window.removeEventListener("scroll", handleScroll);
    };
  }, []);

  // Smooth scroll to a specific stage across all 19 cinematic waypoints
  const handleScrollToStage = useCallback((stage: number) => {
    const kf = TIMELINE_KEYFRAMES[Math.max(0, Math.min(stage - 1, TIMELINE_KEYFRAMES.length - 1))];
    const targetFraction = kf ? kf.progress : 0;
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    window.scrollTo({
      top: targetFraction * maxScroll,
      behavior: "smooth",
    });
    setActiveWaypoint(null);
  }, []);

  const handleSelectWaypoint = useCallback((wp: VenueWaypoint) => {
    setActiveWaypoint(wp);
    if (wp.programId) {
      const prog = MOCK_PROGRAMS.find((p) => p.id === wp.programId);
      if (prog) setSelectedProgram(prog);
    }
  }, []);

  const handleLoadingProgress = useCallback((p: number) => {
    setLoadProgress(p);
  }, []);

  const handleModelLoaded = useCallback(() => {
    setIsLoading(false);
  }, []);

  const handleOpenRegisterModal = useCallback((program: Program) => {
    setSelectedProgram(program);
    setIsRegisterOpen(true);
  }, []);

  return (
    <div ref={containerRef} className="relative w-full min-h-[1600vh] bg-[#a2d2ff] select-none">
      {/* 1. Fixed Background 3D WebGL Canvas Layer (Stable mount, zero flickering) */}
      <WorldCanvas
        activeWaypoint={activeWaypoint}
        onSelectWaypoint={handleSelectWaypoint}
        onLoadingProgress={handleLoadingProgress}
        onModelLoaded={handleModelLoaded}
      />

      {/* 2. Fixed Storytelling UI Overlay (Header, Stage Cards, Program Drawer) */}
      <CinematicScrollOverlay
        cameraState={cameraState}
        onSelectWaypoint={handleSelectWaypoint}
        onOpenRegisterModal={handleOpenRegisterModal}
        onScrollToStage={handleScrollToStage}
        isLoading={isLoading}
        loadProgress={loadProgress}
      />

      {/* 3. Official Verified Registration Modal */}
      <RegistrationModal
        isOpen={isRegisterOpen}
        onClose={() => setIsRegisterOpen(false)}
        arena={selectedProgram}
      />
    </div>
  );
}
