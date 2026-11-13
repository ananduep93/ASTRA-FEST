"use client";

import { useState } from "react";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import {
  Compass,
  RotateCcw,
  BookOpen,
  X,
  ArrowRight,
  Sparkles,
  Phone,
  Trophy,
  Users,
  ShieldCheck,
  ChevronRight,
  MapPin,
} from "lucide-react";
import { VenueWaypoint } from "./types";
import { VENUE_WAYPOINTS } from "./venues-config";
import { MOCK_PROGRAMS } from "@/data/events.mock";
import { Program } from "@/types";

interface WorldOverlayProps {
  activeWaypoint: VenueWaypoint;
  onSelectWaypoint: (wp: VenueWaypoint) => void;
  onResetCamera: () => void;
  onOpenRegisterModal: (program: Program) => void;
  screenLabels: { id: string; name: string; x: number; y: number; visible: boolean }[];
}

export function WorldOverlay({
  activeWaypoint,
  onSelectWaypoint,
  onResetCamera,
  onOpenRegisterModal,
  screenLabels,
}: WorldOverlayProps) {
  const [isDirectoryOpen, setIsDirectoryOpen] = useState(false);
  const isOverview = activeWaypoint.id === "overview";

  // Find linked full program data if available
  const currentProgram = activeWaypoint.programId
    ? MOCK_PROGRAMS.find((p) => p.id === activeWaypoint.programId) || MOCK_PROGRAMS[0]
    : MOCK_PROGRAMS[0];

  return (
    <div className="pointer-events-none absolute inset-0 z-20 flex flex-col justify-between overflow-hidden p-4 sm:p-6 lg:p-8">
      
      {/* ================================================================= */}
      {/* 1. TOP NAVIGATION BAR (Matching Reference 00.0s / 07.5s)          */}
      {/* ================================================================= */}
      <header className="pointer-events-auto flex items-center justify-between gap-4">
        {/* Brand / Logo */}
        <div className="flex items-center gap-3">
          <Link
            href="/"
            onClick={onResetCamera}
            className="group flex flex-col transition-transform active:scale-95"
          >
            <div className="flex items-baseline gap-2">
              <span className="font-bebas text-3xl sm:text-4xl tracking-wider text-white drop-shadow-[0_2px_12px_rgba(0,0,0,0.5)]">
                ASTRA
              </span>
              <span className="text-[11px] font-mono font-bold tracking-widest text-cyan-300 drop-shadow-[0_1px_8px_rgba(0,0,0,0.4)]">
                2K27
              </span>
            </div>
            <span className="text-[10px] font-mono tracking-widest text-white/80 uppercase -mt-1 drop-shadow-[0_1px_6px_rgba(0,0,0,0.5)]">
              WORLD ABOVE THE CLOUDS
            </span>
          </Link>
        </div>

        {/* Right Nav Actions */}
        <nav className="flex items-center gap-2 sm:gap-3">
          {/* Program Directory Button */}
          <button
            type="button"
            onClick={() => setIsDirectoryOpen(true)}
            className="flex items-center gap-2 px-3.5 py-2 rounded-full backdrop-blur-md bg-white/10 hover:bg-white/20 border border-white/20 text-white text-xs font-mono tracking-wider transition-all shadow-lg active:scale-95"
          >
            <BookOpen className="w-3.5 h-3.5 text-cyan-300" />
            <span className="hidden sm:inline">Program Directory</span>
          </button>

          {/* Reset Camera Button */}
          <button
            type="button"
            onClick={onResetCamera}
            title="Reset Camera Overview"
            className="flex items-center gap-2 px-3.5 py-2 rounded-full backdrop-blur-md bg-white/10 hover:bg-white/20 border border-white/20 text-white text-xs font-mono tracking-wider transition-all shadow-lg active:scale-95"
          >
            <RotateCcw className="w-3.5 h-3.5 text-amber-300" />
            <span className="hidden sm:inline">Reset Camera</span>
          </button>

          {/* Quick Register CTA */}
          <button
            type="button"
            onClick={() => onOpenRegisterModal(currentProgram)}
            className="px-5 py-2 rounded-full bg-gradient-to-r from-cyan-400 to-sky-500 hover:from-cyan-300 hover:to-sky-400 text-black text-xs font-display font-black tracking-wider uppercase transition-all shadow-[0_2px_20px_rgba(0,240,255,0.4)] active:scale-95"
          >
            REGISTER
          </button>
        </nav>
      </header>

      {/* ================================================================= */}
      {/* 2. IN-WORLD 3D FLOATING LABELS (Matching Reference 05.0s / 15.0s) */}
      {/* ================================================================= */}
      <div className="pointer-events-none absolute inset-0">
        {screenLabels.map((lbl) => {
          if (!lbl.visible) return null;
          const isSelected = activeWaypoint.id === lbl.id;

          return (
            <div
              key={lbl.id}
              style={{
                transform: `translate3d(${lbl.x}px, ${lbl.y}px, 0) translate(-50%, -100%)`,
              }}
              className="pointer-events-auto absolute transition-opacity duration-300"
            >
              <button
                type="button"
                onClick={() => {
                  const wp = VENUE_WAYPOINTS.find((w) => w.id === lbl.id);
                  if (wp) onSelectWaypoint(wp);
                }}
                className={`group flex items-center gap-1.5 px-3 py-1.5 rounded-full backdrop-blur-md transition-all duration-300 shadow-xl ${
                  isSelected
                    ? "bg-cyan-500/80 border border-cyan-200 text-white scale-110 shadow-[0_0_24px_rgba(0,240,255,0.8)]"
                    : "bg-black/40 hover:bg-black/60 border border-white/20 text-white/90 hover:scale-105"
                }`}
              >
                <Sparkles
                  className={`w-3.5 h-3.5 ${
                    isSelected ? "text-amber-200 animate-spin" : "text-cyan-300"
                  }`}
                />
                <span className="text-[11px] font-sans font-bold tracking-wide drop-shadow-sm">
                  {lbl.name}
                </span>
              </button>
            </div>
          );
        })}
      </div>

      {/* ================================================================= */}
      {/* 3. FROSTED GLASS INFORMATION CARD (Exact match to 07.5s & 17.5s) */}
      {/* ================================================================= */}
      <div className="pointer-events-none flex items-end justify-between gap-6 pb-2">
        {/* Bottom Left: Hint / Subtitle */}
        <div className="pointer-events-auto max-w-sm">
          {isOverview ? (
            <div className="p-4 rounded-2xl backdrop-blur-md bg-black/30 border border-white/10 text-white/90 shadow-xl">
              <span className="text-[10px] font-mono font-bold tracking-widest text-cyan-300 uppercase block mb-1">
                ✦ EXPLORATION MODE
              </span>
              <p className="text-xs font-sans leading-relaxed text-zinc-200">
                Left drag to rotate the floating world. Scroll to zoom. Click any venue banner or 3D arena to fly the camera down into its grounds.
              </p>
            </div>
          ) : (
            <button
              type="button"
              onClick={onResetCamera}
              className="flex items-center gap-2 px-4 py-2 rounded-xl backdrop-blur-md bg-black/40 hover:bg-black/60 border border-white/20 text-white text-xs font-mono tracking-wider transition-all shadow-lg active:scale-95"
            >
              <ArrowRight className="w-3.5 h-3.5 rotate-180 text-cyan-300" />
              <span>← Back to World Overview</span>
            </button>
          )}
        </div>

        {/* Right Side: Frosted Glass Information Card */}
        <AnimatePresence mode="wait">
          {!isOverview && (
            <motion.div
              key={activeWaypoint.id}
              initial={{ opacity: 0, x: 40, scale: 0.95 }}
              animate={{ opacity: 1, x: 0, scale: 1 }}
              exit={{ opacity: 0, x: 40, scale: 0.95 }}
              transition={{ duration: 0.35, ease: "easeOut" }}
              className="pointer-events-auto w-full max-w-sm rounded-3xl backdrop-blur-2xl bg-white/[0.12] border border-white/30 p-6 text-white shadow-[0_20px_60px_rgba(0,0,0,0.4)] relative overflow-hidden"
            >
              {/* Subtle top glare accent */}
              <div
                aria-hidden
                className="absolute -top-24 -right-24 w-48 h-48 rounded-full bg-cyan-400/20 blur-3xl pointer-events-none"
              />

              {/* Close Button */}
              <button
                type="button"
                onClick={onResetCamera}
                className="absolute top-4 right-4 p-1.5 rounded-full bg-white/10 hover:bg-white/25 text-white/80 hover:text-white transition-colors"
                aria-label="Close details"
              >
                <X className="w-4 h-4" />
              </button>

              {/* Header */}
              <div className="pr-6">
                <span className="text-[10px] font-mono tracking-widest text-cyan-300 uppercase block font-semibold">
                  {activeWaypoint.subtitle}
                </span>
                <h3 className="font-bebas text-3xl sm:text-4xl text-white tracking-wide uppercase leading-tight mt-1">
                  {activeWaypoint.name}
                </h3>
              </div>

              {/* Event Details Grid */}
              <div className="mt-4 space-y-2.5 text-xs font-sans border-y border-white/15 py-3.5">
                <div className="flex items-start justify-between gap-2">
                  <span className="text-white/60 font-mono text-[11px] uppercase">Event:</span>
                  <span className="font-semibold text-right text-white">
                    {activeWaypoint.eventTitle}
                  </span>
                </div>

                <div className="flex items-center justify-between gap-2">
                  <span className="text-white/60 font-mono text-[11px] uppercase">Prizes:</span>
                  <span className="font-bold text-amber-300">
                    {activeWaypoint.prizes}
                  </span>
                </div>

                <div className="flex items-center justify-between gap-2">
                  <span className="text-white/60 font-mono text-[11px] uppercase">Participation:</span>
                  <span className="font-medium text-white/90">
                    {activeWaypoint.participation}
                  </span>
                </div>

                <div className="flex items-center justify-between gap-2">
                  <span className="text-white/60 font-mono text-[11px] uppercase">Coordinators:</span>
                  <span className="font-medium text-cyan-200">
                    {activeWaypoint.coordinators}
                  </span>
                </div>
              </div>

              {/* Rules Bullet List */}
              <div className="mt-3 space-y-1.5">
                <span className="text-[10px] font-mono uppercase tracking-wider text-white/60 font-semibold block">
                  Rules &amp; Guidelines:
                </span>
                <ul className="space-y-1 text-[11px] text-white/85 font-sans leading-relaxed list-disc list-inside">
                  {activeWaypoint.rules.slice(0, 3).map((rule, idx) => (
                    <li key={idx} className="line-clamp-2">
                      {rule}
                    </li>
                  ))}
                </ul>
              </div>

              {/* REGISTER NOW Button */}
              <div className="mt-5">
                <button
                  type="button"
                  onClick={() => onOpenRegisterModal(currentProgram)}
                  className="w-full py-3 rounded-2xl backdrop-blur-md bg-white/90 hover:bg-white text-zinc-900 text-xs font-display font-black tracking-wider uppercase transition-all shadow-[0_4px_24px_rgba(0,240,255,0.4)] hover:shadow-[0_6px_30px_rgba(0,240,255,0.6)] active:scale-95 flex items-center justify-center gap-2"
                >
                  <span>REGISTER NOW</span>
                  <ArrowRight className="w-4 h-4 text-cyan-600 stroke-[3]" />
                </button>
              </div>

            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* ================================================================= */}
      {/* 4. PROGRAM DIRECTORY DRAWER (Slide-over Modal)                    */}
      {/* ================================================================= */}
      <AnimatePresence>
        {isDirectoryOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="pointer-events-auto fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-md"
          >
            <motion.div
              initial={{ x: "100%" }}
              animate={{ x: 0 }}
              exit={{ x: "100%" }}
              transition={{ type: "spring", damping: 25, stiffness: 200 }}
              className="relative w-full max-w-lg h-full bg-[#0a121e]/95 border-l border-white/20 p-6 flex flex-col justify-between overflow-y-auto text-white"
            >
              <div>
                <div className="flex items-center justify-between pb-4 border-b border-white/10">
                  <div>
                    <span className="text-[10px] font-mono text-cyan-300 uppercase tracking-widest block font-bold">
                      ASTRA 2K27 CONCLAVE
                    </span>
                    <h2 className="font-bebas text-3xl sm:text-4xl text-white">
                      PROGRAM DIRECTORY
                    </h2>
                  </div>
                  <button
                    onClick={() => setIsDirectoryOpen(false)}
                    className="p-2 rounded-full bg-white/10 hover:bg-white/20"
                  >
                    <X className="w-5 h-5 text-white" />
                  </button>
                </div>

                <p className="text-xs text-zinc-400 font-sans mt-3">
                  Select any competitive arena to fly the camera directly to its 3D venue in the floating world:
                </p>

                {/* Arenas List */}
                <div className="mt-5 space-y-3">
                  {VENUE_WAYPOINTS.filter((w) => w.id !== "overview").map((wp) => (
                    <div
                      key={wp.id}
                      onClick={() => {
                        onSelectWaypoint(wp);
                        setIsDirectoryOpen(false);
                      }}
                      className="group cursor-pointer p-4 rounded-2xl bg-white/[0.04] hover:bg-white/[0.1] border border-white/10 hover:border-cyan-400/50 transition-all flex items-center justify-between gap-3"
                    >
                      <div>
                        <span className="text-[10px] font-mono text-cyan-300 uppercase">
                          {wp.category}
                        </span>
                        <h4 className="font-bebas text-xl text-white group-hover:text-cyan-300 transition-colors">
                          {wp.name}
                        </h4>
                        <p className="text-xs text-zinc-400 line-clamp-1">
                          {wp.eventTitle} • {wp.prizes}
                        </p>
                      </div>
                      <ChevronRight className="w-5 h-5 text-zinc-500 group-hover:text-cyan-300 group-hover:translate-x-1 transition-all" />
                    </div>
                  ))}
                </div>
              </div>

              <div className="pt-6 border-t border-white/10 mt-6">
                <Link
                  href="/register"
                  className="w-full py-3 rounded-xl bg-gradient-to-r from-cyan-400 to-sky-500 text-black font-display font-black text-xs uppercase tracking-wider flex items-center justify-center gap-2"
                >
                  <span>BROWSE FULL 15 EVENTS &amp; REGISTER</span>
                  <ArrowRight className="w-4 h-4" />
                </Link>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

    </div>
  );
}
