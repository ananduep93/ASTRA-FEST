"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import {
  Compass,
  RotateCcw,
  BookOpen,
  ArrowRight,
  Sparkles,
  ChevronDown,
  Volume2,
  VolumeX,
  Trophy,
  Gamepad2,
  Code2,
  Palette,
  Flame,
  X,
  MapPin,
  CheckCircle2,
  ArrowLeft,
} from "lucide-react";
import { CameraState, TOUR_STOPS } from "./scroll-camera-timeline";
import { VENUE_WAYPOINTS } from "./venues-config";
import { Program } from "@/types";
import { MOCK_PROGRAMS } from "@/data/events.mock";

interface CinematicScrollOverlayProps {
  cameraState: CameraState;
  onSelectProgram: (programId: string) => void;
  onOpenRegisterModal: (program: Program) => void;
  onScrollToStage: (stageIndex: number) => void;
  isLoading: boolean;
  loadProgress: number;
}

export function CinematicScrollOverlay({
  cameraState,
  onSelectProgram,
  onOpenRegisterModal,
  onScrollToStage,
  isLoading,
  loadProgress,
}: CinematicScrollOverlayProps) {
  const [isDirectoryOpen, setIsDirectoryOpen] = useState(false);
  const [isDebugOpen, setIsDebugOpen] = useState(false);
  const [isMuted, setIsMuted] = useState(true);
  // Developer telemetry stays hidden unless the page is opened with ?debug=1
  const [showDebugTools, setShowDebugTools] = useState(false);
  useEffect(() => {
    setShowDebugTools(new URLSearchParams(window.location.search).get("debug") === "1");
  }, []);

  const { progress, stageIndex, stageName, stageSubtitle } = cameraState;

  // Selected program for quick-view modal
  const [activeModalProgram, setActiveModalProgram] = useState<Program | null>(null);

  // Quick jump helper: flies along the tour to the program
  const handleJumpToProgram = (programId: string) => {
    onSelectProgram(programId);
    setIsDirectoryOpen(false);
  };
  const totalStops = TOUR_STOPS.length;
  const currentStop = stageIndex > 0 ? TOUR_STOPS[stageIndex - 1] : undefined;

  return (
    <>
      {/* ===================================================================== */}
      {/* 1. PROFESSIONAL LOADING SCREEN                                         */}
      {/* ===================================================================== */}
      <AnimatePresence>
        {isLoading && (
          <motion.div
            initial={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.8, ease: "easeInOut" }}
            className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-gradient-to-b from-[#0f172a] via-[#1e293b] to-[#0f172a] select-none pointer-events-auto"
          >
            <div className="flex flex-col items-center max-w-sm px-6 text-center">
              {/* Animated Emblem */}
              <div className="relative mb-8 flex items-center justify-center">
                <div className="w-20 h-20 rounded-full border border-amber-400/30 animate-ping opacity-25" />
                <div className="absolute w-16 h-16 rounded-full border-2 border-amber-400/60 border-t-transparent animate-spin" />
                <span className="font-bebas text-4xl text-amber-300 drop-shadow-[0_0_15px_rgba(251,191,36,0.5)]">
                  A
                </span>
              </div>

              {/* Title */}
              <h1 className="font-bebas text-3xl sm:text-4xl tracking-widest text-white mb-2">
                ASTRA 2K27
              </h1>
              <p className="font-mono text-xs uppercase tracking-[0.3em] text-amber-200/80 mb-6">
                World Above The Clouds
              </p>

              {/* Progress Bar */}
              <div className="w-full bg-slate-800/80 rounded-full h-1.5 overflow-hidden border border-slate-700/50 mb-3">
                <motion.div
                  className="h-full bg-gradient-to-r from-amber-400 via-amber-300 to-cyan-400 rounded-full"
                  initial={{ width: "0%" }}
                  animate={{ width: `${Math.max(5, loadProgress)}%` }}
                  transition={{ ease: "easeOut", duration: 0.3 }}
                />
              </div>

              {/* Status info */}
              <div className="flex justify-between w-full font-mono text-[11px] text-slate-400">
                <span>Summoning Celestial Realm</span>
                <span className="text-amber-300 font-bold">{loadProgress}%</span>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* ===================================================================== */}
      {/* 2. PERSISTENT MINIMAL TOP NAVIGATION BAR                               */}
      {/* ===================================================================== */}
      <header className="fixed top-0 left-0 right-0 z-40 flex items-center justify-between p-4 sm:p-6 lg:p-8 pointer-events-none">
        {/* Brand */}
        <div className="pointer-events-auto flex items-center gap-3">
          <button
            type="button"
            onClick={() => onScrollToStage(0)}
            className="group flex flex-col text-left transition-transform active:scale-95"
          >
            <div className="flex items-baseline gap-2">
              <span className="font-bebas text-2xl sm:text-3xl tracking-wider text-white drop-shadow-[0_2px_10px_rgba(0,0,0,0.6)]">
                ASTRA
              </span>
              <span className="text-[10px] font-mono font-bold tracking-widest text-amber-300 drop-shadow-[0_1px_6px_rgba(0,0,0,0.6)]">
                2K27
              </span>
            </div>
            <span className="text-[9px] font-mono tracking-widest text-white/80 uppercase -mt-1 drop-shadow-[0_1px_4px_rgba(0,0,0,0.6)] hidden sm:inline">
              World Above The Clouds
            </span>
          </button>
        </div>

        {/* Right Nav Action Pills */}
        <nav className="pointer-events-auto flex items-center gap-2 sm:gap-3">
          {/* Audio toggle */}
          <button
            type="button"
            onClick={() => setIsMuted(!isMuted)}
            title={isMuted ? "Unmute Ambient Sound" : "Mute Sound"}
            className="flex items-center justify-center w-9 h-9 rounded-full backdrop-blur-md bg-black/30 hover:bg-black/50 border border-white/20 text-white transition-all active:scale-95 shadow-lg"
          >
            {isMuted ? <VolumeX className="w-4 h-4 text-white/70" /> : <Volume2 className="w-4 h-4 text-amber-300" />}
          </button>

          {/* Program Directory Drawer Button */}
          <button
            type="button"
            onClick={() => setIsDirectoryOpen(true)}
            className="flex items-center gap-2 px-3.5 py-2 rounded-full backdrop-blur-md bg-white/10 hover:bg-white/20 border border-white/25 text-white text-xs font-mono tracking-wider transition-all shadow-lg active:scale-95"
          >
            <BookOpen className="w-3.5 h-3.5 text-amber-300" />
            <span className="hidden sm:inline">All 16 Programs</span>
          </button>

          {/* Quick Register CTA Button */}
          <button
            type="button"
            onClick={() => onOpenRegisterModal(MOCK_PROGRAMS[0])}
            className="flex items-center gap-2 px-4 py-2 rounded-full bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-400 hover:to-amber-500 text-slate-950 font-bold text-xs tracking-wider uppercase transition-all shadow-[0_0_20px_rgba(245,158,11,0.4)] active:scale-95"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>Register</span>
          </button>
        </nav>
      </header>

      {/* ===================================================================== */}
      {/* 3. SCROLL STORYTELLING CONTENT STAGES (SYNCHRONIZED TO CAMERA)         */}
      {/* ===================================================================== */}
      <div className="fixed inset-0 z-20 pointer-events-none flex flex-col justify-center items-center px-4 sm:px-8">
        <AnimatePresence mode="wait">
          {/* STAGE 1: Distant World Reveal (Opening Only) */}
          {cameraState.stepCode === "REVEAL" && (
            <motion.div
              key="stage-reveal"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -30 }}
              transition={{ duration: 0.45 }}
              className="flex flex-col items-center text-center max-w-2xl pointer-events-auto"
            >
              <span className="px-3 py-1 rounded-full text-[10px] font-mono uppercase tracking-[0.3em] bg-white/10 backdrop-blur-md text-amber-200 border border-amber-300/30 mb-4 shadow-lg">
                Don Bosco College, Mampetta
              </span>
              <h1 className="font-bebas text-6xl sm:text-8xl md:text-9xl tracking-widest text-white drop-shadow-[0_10px_35px_rgba(0,0,0,0.7)] leading-none mb-3">
                ASTRA 2K27
              </h1>
              <p className="font-mono text-sm sm:text-base uppercase tracking-[0.35em] text-amber-100/90 mb-8 drop-shadow-[0_2px_12px_rgba(0,0,0,0.8)]">
                The World Above The Clouds
              </p>

              {/* Scroll prompt */}
              <div className="flex flex-col items-center gap-2 animate-bounce cursor-pointer" onClick={() => onScrollToStage(1)}>
                <span className="font-mono text-xs uppercase tracking-[0.25em] text-white/90 drop-shadow">
                  Scroll To Explore
                </span>
                <ChevronDown className="w-5 h-5 text-amber-300" />
              </div>
            </motion.div>
          )}

          {/* ALL 16 PROGRAM SHOWCASES: REVEALED DYNAMICALLY UPON FRONT ARRIVAL */}
          {cameraState.isAtBuilding && (
            <motion.div
              key={`showcase-${cameraState.activeProgramId || cameraState.stageIndex}`}
              initial={{ opacity: 0, x: -40, scale: 0.96 }}
              animate={{ opacity: 1, x: 0, scale: 1 }}
              exit={{ opacity: 0, x: -40, scale: 0.96 }}
              transition={{ duration: 0.45, ease: "easeOut" }}
              className="absolute left-3 right-3 sm:right-auto sm:left-12 lg:left-16 top-20 sm:top-24 bottom-20 sm:bottom-24 flex items-end sm:items-center pointer-events-none"
            >
              <div className="w-full sm:w-[26rem] max-h-full overflow-y-auto overscroll-contain rounded-3xl pointer-events-auto">
              {(() => {
                const wp = cameraState.venueWaypoint;
                const prog = MOCK_PROGRAMS.find((p) => p.id === cameraState.activeProgramId) || MOCK_PROGRAMS[0];

                return (
                  <div className="p-5 sm:p-7 rounded-3xl bg-slate-950/80 backdrop-blur-2xl border border-amber-400/30 shadow-[0_0_50px_rgba(0,0,0,0.8)] text-white">
                    {/* Live Sequence Badge (Step B, C, D, E) */}
                    <div className="flex items-center justify-between gap-3 mb-3">
                      <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-400/20 text-[11px] font-mono uppercase tracking-wider text-amber-300 border border-amber-400/30">
                        <Sparkles className="w-3.5 h-3.5 text-amber-400 animate-pulse" />
                        <span>
                          Program {cameraState.stageIndex} of {cameraState.totalStages}
                          {cameraState.stepCode === "SUMMIT_CLIMAX" ? " · Summit finale" : ""}
                        </span>
                      </div>
                      <span className="text-xs font-mono text-emerald-400 font-bold">
                        {wp?.prizes || prog?.prize || "₹5,000 + Certificate"}
                      </span>
                    </div>

                    {/* Title & Subtitle */}
                    <h2 className="font-bebas text-3xl sm:text-4xl tracking-wide text-white mb-1">
                      {wp?.name || cameraState.stageName}
                    </h2>
                    <p className="font-mono text-[11px] uppercase tracking-wider text-amber-200/90 mb-3">
                      {cameraState.stageSubtitle}
                    </p>

                    {/* Venue Details & Rule Preview */}
                    <div className="space-y-2 mb-5 text-xs text-slate-300">
                      <div className="flex items-center gap-2 text-slate-300">
                        <MapPin className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                        <span className="font-mono text-[11px]">
                          {wp?.eventTitle || wp?.name} • {wp?.participation || "Team / Solo"}
                        </span>
                      </div>
                      {wp?.coordinators && (
                        <div className="text-[11px] font-mono text-slate-400">
                          Coord: <span className="text-slate-300">{wp.coordinators}</span>
                        </div>
                      )}
                      {wp?.rules?.[0] && (
                        <p className="line-clamp-2 text-slate-300/90 leading-relaxed text-[12px] pt-2 border-t border-white/10">
                          {wp.rules[0]}
                        </p>
                      )}
                    </div>

                    {/* Action Buttons */}
                    <div className="flex items-center gap-3">
                      <button
                        type="button"
                        onClick={() => onOpenRegisterModal(prog)}
                        className="flex-1 py-2.5 px-4 rounded-xl bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-400 hover:to-amber-500 text-slate-950 font-bold text-xs tracking-wider uppercase transition-all shadow-[0_0_20px_rgba(245,158,11,0.4)] flex items-center justify-center gap-2 active:scale-95"
                      >
                        <Sparkles className="w-3.5 h-3.5" />
                        <span>Register Arena</span>
                      </button>

                      <button
                        type="button"
                        onClick={() => onScrollToStage(Math.max(0, cameraState.stageIndex - 1))}
                        className="px-3 py-2.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/20 text-white text-xs font-mono transition-all flex items-center active:scale-95"
                        title="Previous program"
                        aria-label="Previous program"
                      >
                        <ArrowLeft className="w-3.5 h-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => onScrollToStage(Math.min(cameraState.totalStages + 1, cameraState.stageIndex + 1))}
                        className="px-3.5 py-2.5 rounded-xl bg-white/10 hover:bg-white/20 border border-white/20 text-white text-xs font-mono transition-all flex items-center gap-1.5 active:scale-95"
                        title="Fly to Next Program Arena"
                      >
                        <span className="hidden sm:inline">Next</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                );
              })()}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* ===================================================================== */}
      {/* 4. PERSISTENT BOTTOM FLIGHT TELEMETRY & TERRAIN CLEARANCE BAR          */}
      {/* ===================================================================== */}
      <footer className="fixed bottom-0 left-0 right-0 z-30 flex items-center justify-between p-4 sm:p-6 lg:p-8 pointer-events-none select-none">
        {/* Left: where you are in the tour, with previous / next */}
        <div className="pointer-events-auto flex items-center gap-1 pl-1 pr-3 py-1 rounded-full bg-black/60 backdrop-blur-md border border-white/15 text-white shadow-lg max-w-[70vw]">
          <button
            type="button"
            onClick={() => onScrollToStage(Math.max(0, stageIndex - 1))}
            className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-white/10 active:scale-95 transition"
            aria-label="Previous program"
          >
            <ArrowLeft className="w-3.5 h-3.5 text-amber-300" />
          </button>
          <button
            type="button"
            onClick={() => onScrollToStage(Math.min(totalStops + 1, stageIndex + 1))}
            className="w-8 h-8 rounded-full flex items-center justify-center hover:bg-white/10 active:scale-95 transition"
            aria-label="Next program"
          >
            <ArrowRight className="w-3.5 h-3.5 text-amber-300" />
          </button>
          <span className="font-mono text-xs text-amber-300 font-bold tracking-wider ml-1 shrink-0">
            {currentStop ? `${String(currentStop.index).padStart(2, "0")} / ${totalStops}` : "START"}
          </span>
          <span className="h-3 w-px bg-white/20 mx-1 shrink-0" />
          <span className="font-mono text-xs text-white/85 uppercase tracking-wider truncate">
            {currentStop ? (cameraState.isAtBuilding ? currentStop.name : `Flying to ${currentStop.name}`) : "Scroll to explore"}
          </span>
          {showDebugTools && (
            <span className="font-mono text-xs text-cyan-300 ml-2 hidden sm:inline">ALT +{cameraState.groundClearance}m</span>
          )}
        </div>

        {/* Right: Progress, Debug Toggle & Return to Top */}
        <div className="pointer-events-auto flex items-center gap-3">
          {showDebugTools && (
          <button
            type="button"
            onClick={() => setIsDebugOpen((prev) => !prev)}
            className={`px-3 py-1.5 rounded-full border text-[11px] font-mono tracking-wider transition-all ${
              isDebugOpen
                ? "bg-amber-400 text-slate-950 border-amber-300 font-bold"
                : "bg-black/60 text-white/70 hover:text-white border-white/15"
            }`}
            title="Toggle Development Camera & Terrain Debugger"
          >
            DEBUG
          </button>
          )}

          <button
            type="button"
            onClick={() => onScrollToStage(0)}
            title="Back to the start"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-black/60 backdrop-blur-md border border-white/15 text-white/80 hover:text-white text-[11px] font-mono tracking-wider transition-all"
          >
            <RotateCcw className="w-3 h-3 text-amber-300" />
            <span className="hidden sm:inline">Reset</span>
          </button>

          {/* Minimal circular progress indicator */}
          <div className="w-10 h-10 rounded-full bg-black/60 backdrop-blur-md border border-white/15 flex items-center justify-center text-[10px] font-mono text-amber-300 font-bold shadow-lg">
            {Math.round(progress * 100)}%
          </div>
        </div>
      </footer>

      {/* Program rail: one dot per program, click to fly there (desktop) */}
      <nav
        aria-label="Programs"
        className="fixed right-3 lg:right-6 top-1/2 -translate-y-1/2 z-30 hidden md:flex flex-col items-end gap-1.5 pointer-events-auto"
      >
        {TOUR_STOPS.map((stop) => {
          const active = stop.index === stageIndex;
          return (
            <button
              key={stop.programId}
              type="button"
              onClick={() => onSelectProgram(stop.programId)}
              className="group flex items-center gap-2"
              aria-label={`Program ${stop.index}: ${stop.name}`}
              aria-current={active ? "step" : undefined}
            >
              <span
                className={`font-mono text-[10px] tracking-wider px-2 py-0.5 rounded-full bg-black/60 text-white whitespace-nowrap transition-opacity ${
                  active ? "opacity-100 text-amber-300" : "opacity-0 group-hover:opacity-100"
                }`}
              >
                {String(stop.index).padStart(2, "0")} {stop.name}
              </span>
              <span
                className={`block rounded-full transition-all ${
                  active
                    ? "w-3 h-3 bg-amber-400 shadow-[0_0_10px_rgba(251,191,36,0.8)]"
                    : stop.index < stageIndex
                    ? "w-2 h-2 bg-white/80"
                    : "w-2 h-2 bg-white/35 group-hover:bg-white/80"
                }`}
              />
            </button>
          );
        })}
      </nav>

      {/* ===================================================================== */}
      {/* 5. DEVELOPMENT CAMERA & TERRAIN CLEARANCE DEBUG HUD                   */}
      {/* ===================================================================== */}
      <AnimatePresence>
        {showDebugTools && isDebugOpen && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className="fixed top-20 right-6 sm:right-12 z-40 p-4 rounded-2xl bg-black/85 backdrop-blur-xl border border-amber-400/40 text-xs font-mono text-white shadow-2xl max-w-sm pointer-events-auto select-text"
          >
            <div className="flex items-center justify-between border-b border-white/15 pb-2 mb-3">
              <span className="text-amber-300 font-bold tracking-wider">CAMERA & TERRAIN TELEMETRY</span>
              <button
                type="button"
                onClick={() => setIsDebugOpen(false)}
                className="text-slate-400 hover:text-white"
              >
                ✕
              </button>
            </div>
            <div className="space-y-1.5 text-[11px]">
              <div><span className="text-slate-400">Position:</span> X={cameraState.position.x.toFixed(1)}, Y={cameraState.position.y.toFixed(1)}, Z={cameraState.position.z.toFixed(1)}</div>
              <div><span className="text-slate-400">LookAt:</span> X={cameraState.lookAt.x.toFixed(1)}, Y={cameraState.lookAt.y.toFixed(1)}, Z={cameraState.lookAt.z.toFixed(1)}</div>
              <div><span className="text-slate-400">Terrain Ground Y:</span> <span className="text-emerald-400 font-bold">{cameraState.groundElevation}m</span></div>
              <div><span className="text-slate-400">Ground Clearance:</span> <span className="text-cyan-300 font-bold">+{cameraState.groundClearance}m</span></div>
              <div><span className="text-slate-400">Venue Stage:</span> {cameraState.stageIndex} / 16 ({cameraState.stageName})</div>
              <div><span className="text-slate-400">Step Code:</span> <span className="text-amber-300">{cameraState.stepCode}</span></div>
              {cameraState.orbitAngleDeg !== undefined && (
                <div><span className="text-slate-400">Orbit Angle:</span> {cameraState.orbitAngleDeg}°</div>
              )}
              <div><span className="text-slate-400">Normalized Progress:</span> {(cameraState.progress * 100).toFixed(1)}%</div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* ===================================================================== */}
      {/* 5. FULL 16-PROGRAM DIRECTORY DRAWER                                   */}
      {/* ===================================================================== */}
      <AnimatePresence>
        {isDirectoryOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-sm pointer-events-auto"
            onClick={() => setIsDirectoryOpen(false)}
          >
            <motion.div
              initial={{ x: "100%" }}
              animate={{ x: 0 }}
              exit={{ x: "100%" }}
              transition={{ type: "spring", damping: 25, stiffness: 200 }}
              className="w-full max-w-xl h-full bg-slate-900/95 backdrop-blur-2xl border-l border-white/15 p-6 overflow-y-auto text-white flex flex-col justify-between"
              onClick={(e) => e.stopPropagation()}
            >
              <div>
                {/* Header */}
                <div className="flex items-center justify-between border-b border-white/10 pb-4 mb-6">
                  <div>
                    <h3 className="font-bebas text-3xl tracking-wider text-white">
                      OFFICIAL 16 FEST PROGRAMS
                    </h3>
                    <p className="font-mono text-xs text-amber-300 uppercase tracking-widest">
                      ASTRA 2K27 // CHAMPIONSHIP DIRECTORY
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => setIsDirectoryOpen(false)}
                    className="p-2 rounded-full hover:bg-white/10 text-white/70 hover:text-white transition-colors"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>

                {/* Program List */}
                <div className="space-y-3">
                  {TOUR_STOPS.map((stop) => {
                    const wp = VENUE_WAYPOINTS.find((w) => w.programId === stop.programId);
                    const prog = MOCK_PROGRAMS.find((p) => p.id === stop.programId);
                    const isCurrent = stop.index === stageIndex;
                    return (
                      <div
                        key={stop.programId}
                        className={`group p-4 rounded-2xl border transition-all flex items-center justify-between gap-4 ${
                          isCurrent
                            ? "bg-amber-400/10 border-amber-400/50"
                            : "bg-white/5 hover:bg-white/10 border-white/10 hover:border-amber-400/40"
                        }`}
                      >
                        <div className="flex items-center gap-3 min-w-0">
                          <span className="font-mono text-sm font-bold text-amber-400">
                            {String(stop.index).padStart(2, "0")}
                          </span>
                          <div className="min-w-0">
                            <h4 className="font-bold text-sm text-white group-hover:text-amber-200 transition-colors truncate">
                              {wp?.name || stop.name}
                            </h4>
                            <span className="text-[11px] font-mono text-slate-400">
                              {stop.subtitle}
                              {wp?.prizes ? ` • ${wp.prizes}` : ""}
                            </span>
                          </div>
                        </div>

                        <div className="flex items-center gap-2 shrink-0">
                          <button
                            type="button"
                            onClick={() => handleJumpToProgram(stop.programId)}
                            className="px-2.5 py-1.5 rounded-lg bg-cyan-500/20 hover:bg-cyan-500/30 text-cyan-300 text-[11px] font-mono tracking-wider transition-colors"
                          >
                            Fly To
                          </button>
                          {prog && (
                            <button
                              type="button"
                              onClick={() => {
                                setIsDirectoryOpen(false);
                                onOpenRegisterModal(prog);
                              }}
                              className="px-3 py-1.5 rounded-lg bg-amber-400 hover:bg-amber-300 text-slate-950 font-bold text-[11px] tracking-wider uppercase transition-colors"
                            >
                              Register
                            </button>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Drawer Footer */}
              <div className="pt-6 border-t border-white/10 mt-6 text-center">
                <p className="text-xs font-mono text-slate-400">
                  Don Bosco College, Mampetta • Inter-Collegiate Fest 2K27
                </p>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}
