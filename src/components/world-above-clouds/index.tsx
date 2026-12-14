"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import dynamic from "next/dynamic";
import Lenis from "lenis";
import Snap from "lenis/snap";
import {
  sampleCameraTimeline,
  CameraState,
  TIMELINE_KEYFRAMES,
  TOUR_STOPS,
  progressForProgram,
} from "./scroll-camera-timeline";
import { CinematicScrollOverlay } from "./cinematic-scroll-overlay";
import { RegistrationModal } from "@/components/registration-modal";
import { Program } from "@/types";
import { MOCK_PROGRAMS } from "@/data/events.mock";

// Dynamically import Three.js canvas to ensure clean client-side rendering
const WorldCanvas = dynamic(() => import("./world-canvas").then((m) => m.WorldCanvas), { ssr: false });

function maxScroll() {
  return Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
}

export function WorldAboveClouds() {
  const [scrollProgress, setScrollProgress] = useState(0);
  const [isRegisterOpen, setIsRegisterOpen] = useState(false);
  const [selectedProgram, setSelectedProgram] = useState<Program | null>(MOCK_PROGRAMS[0]);

  // Loading state
  const [isLoading, setIsLoading] = useState(true);
  const [loadProgress, setLoadProgress] = useState(15);

  const lenisRef = useRef<Lenis | null>(null);

  // Current camera state calculated from scroll
  const cameraState: CameraState = sampleCameraTimeline(scrollProgress);

  // Smooth wheel scrolling (desktop) + gentle snapping onto each program.
  // Touch keeps the phone's native scrolling, which already feels right.
  useEffect(() => {
    const reduceMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    if (reduceMotion) return;

    const lenis = new Lenis({
      autoRaf: true,
      lerp: 0.085,
      wheelMultiplier: 0.9,
      syncTouch: false,
    });
    lenisRef.current = lenis;

    const snap = new Snap(lenis, {
      type: "proximity",
      distanceThreshold: "28%",
      debounce: 450,
      duration: 1.1,
    });
    let removers: (() => void)[] = [];
    const placeSnaps = () => {
      removers.forEach((r) => r());
      const max = maxScroll();
      removers = TOUR_STOPS.map((s) => snap.add(Math.round(s.progress * max)));
    };
    placeSnaps();
    window.addEventListener("resize", placeSnaps);

    return () => {
      window.removeEventListener("resize", placeSnaps);
      removers.forEach((r) => r());
      snap.destroy();
      lenis.destroy();
      lenisRef.current = null;
    };
  }, []);

  // Track scroll progress for the overlay (RAF throttled)
  useEffect(() => {
    let ticking = false;
    let lastProgress = -1;

    const handleScroll = () => {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(() => {
        const scrollY = window.scrollY || document.documentElement.scrollTop;
        const progress = Math.min(1, Math.max(0, scrollY / maxScroll()));
        if (Math.abs(progress - lastProgress) >= 0.002 || progress === 0 || progress === 1) {
          lastProgress = progress;
          setScrollProgress(progress);
        }
        ticking = false;
      });
    };

    window.addEventListener("scroll", handleScroll, { passive: true });
    handleScroll();
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  /** Fly to a point of the tour by scrolling there, so scrolling keeps working afterwards. */
  const scrollToProgress = useCallback((target: number) => {
    const top = Math.max(0, Math.min(1, target)) * maxScroll();
    const current = window.scrollY / maxScroll();
    const distance = Math.abs(target - current);
    const lenis = lenisRef.current;
    if (lenis) {
      lenis.scrollTo(top, {
        duration: Math.min(4.5, 1.2 + distance * 6),
        easing: (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
        lock: true,
        force: true,
      });
    } else {
      window.scrollTo({ top, behavior: "smooth" });
    }
  }, []);

  // 0 = opening view, 1..16 = programs in tour order, 17 = summit finale
  const handleScrollToStage = useCallback(
    (stage: number) => {
      const kf = TIMELINE_KEYFRAMES[Math.max(0, Math.min(stage, TIMELINE_KEYFRAMES.length - 1))];
      scrollToProgress(kf ? kf.progress : 0);
    },
    [scrollToProgress]
  );

  const handleSelectProgram = useCallback(
    (programId: string) => {
      const p = progressForProgram(programId);
      if (p !== undefined) scrollToProgress(p);
      const prog = MOCK_PROGRAMS.find((x) => x.id === programId);
      if (prog) setSelectedProgram(prog);
    },
    [scrollToProgress]
  );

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
    // ~120vh of scrolling per program
    <div className="relative w-full min-h-[2100vh] bg-[#9cc6ec] select-none">
      <WorldCanvas
        onSelectProgram={handleSelectProgram}
        onLoadingProgress={handleLoadingProgress}
        onModelLoaded={handleModelLoaded}
      />

      <CinematicScrollOverlay
        cameraState={cameraState}
        onSelectProgram={handleSelectProgram}
        onOpenRegisterModal={handleOpenRegisterModal}
        onScrollToStage={handleScrollToStage}
        isLoading={isLoading}
        loadProgress={loadProgress}
      />

      <RegistrationModal isOpen={isRegisterOpen} onClose={() => setIsRegisterOpen(false)} arena={selectedProgram} />
    </div>
  );
}
