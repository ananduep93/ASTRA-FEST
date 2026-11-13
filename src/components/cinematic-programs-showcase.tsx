"use client";

import { useState, useMemo } from "react";
import Image from "next/image";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import {
  Search,
  Users,
  Trophy,
  Clock,
  MapPin,
  ArrowUpRight,
  Sparkles,
  SlidersHorizontal,
  X,
  ExternalLink,
  Flame,
} from "lucide-react";
import { Program, EventCategory, SeatStatus } from "@/types";
import { MOCK_PROGRAMS } from "@/data/events.mock";
import { ProgramDetailPanel } from "@/components/program-detail-panel";

const CATEGORIES: { label: string; value: string }[] = [
  { label: "All Arenas", value: "All" },
  { label: "Stage & Runway", value: "Stage & Runway" },
  { label: "Tech & Gaming", value: "Tech & Gaming" },
  { label: "Media & Arts", value: "Media & Arts" },
  { label: "Management", value: "Management" },
];

interface CinematicProgramsShowcaseProps {
  initialCategory?: string;
  onOpenRegisterModal?: (program: Program) => void;
}

export function CinematicProgramsShowcase({
  initialCategory = "All",
  onOpenRegisterModal,
}: CinematicProgramsShowcaseProps) {
  const [selectedCategory, setSelectedCategory] = useState<string>(initialCategory);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [activeModalProgram, setActiveModalProgram] = useState<Program | null>(null);
  const [isDetailOpen, setIsDetailOpen] = useState<boolean>(false);

  // Filter programs based on category & search query
  const filteredPrograms = useMemo(() => {
    return MOCK_PROGRAMS.filter((p) => {
      const matchesCategory =
        selectedCategory === "All" || p.category === selectedCategory;
      const q = searchQuery.toLowerCase().trim();
      const matchesSearch =
        !q ||
        p.name.toLowerCase().includes(q) ||
        p.tagline.toLowerCase().includes(q) ||
        p.category.toLowerCase().includes(q) ||
        p.venue.toLowerCase().includes(q);
      return matchesCategory && matchesSearch;
    });
  }, [selectedCategory, searchQuery]);

  const categoryCounts = useMemo(() => {
    const counts: Record<string, number> = { All: MOCK_PROGRAMS.length };
    MOCK_PROGRAMS.forEach((p) => {
      counts[p.category] = (counts[p.category] || 0) + 1;
    });
    return counts;
  }, []);

  const handleOpenDetail = (program: Program) => {
    setActiveModalProgram(program);
    setIsDetailOpen(true);
  };

  const renderSeatBadge = (status: SeatStatus) => {
    switch (status) {
      case "Open":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[10px] font-mono font-bold uppercase tracking-wider bg-emerald-500/10 text-emerald-400 border border-emerald-500/25">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
            Seats Open
          </span>
        );
      case "Filling fast":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[10px] font-mono font-bold uppercase tracking-wider bg-amber-500/10 text-amber-400 border border-amber-500/25">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse" />
            Filling Fast
          </span>
        );
      case "Full":
        return (
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[10px] font-mono font-bold uppercase tracking-wider bg-rose-500/10 text-rose-400 border border-rose-500/25">
            <span className="w-1.5 h-1.5 rounded-full bg-rose-400" />
            House Full
          </span>
        );
    }
  };

  return (
    <section id="programs" className="relative py-24 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full z-20">
      
      {/* ========================================================= */}
      {/* SECTION HEADER                                            */}
      {/* ========================================================= */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 pb-6 border-b border-white/10 mb-8">
        <div>
          <div className="flex items-center gap-2 text-fest-accent font-mono text-xs font-bold tracking-widest uppercase mb-2">
            <Flame className="w-4 h-4 text-fest-accent" />
            <span>INTER-COLLEGIATE CHAMPIONSHIPS</span>
          </div>
          <h2 className="font-bebas text-5xl sm:text-7xl lg:text-8xl text-fest-warm uppercase tracking-tight leading-[0.88]">
            15 COMPETITIVE <span className="text-fest-accent">ARENAS</span>
          </h2>
          <p className="mt-3 text-zinc-400 text-sm sm:text-base font-sans max-w-2xl leading-relaxed">
            Every arena is crafted to test skill, speed, strategy, and artistry. Select any arena to inspect official rules, schedules, coordinators, and secure team passes.
          </p>
        </div>

        <div className="text-right font-mono text-xs text-zinc-400 hidden sm:block">
          <span className="text-fest-accent font-bold">{filteredPrograms.length}</span> OF{" "}
          <span>{MOCK_PROGRAMS.length} ARENAS ACTIVE</span>
        </div>
      </div>

      {/* ========================================================= */}
      {/* INTERACTIVE CONTROLS BAR: CATEGORIES & SEARCH             */}
      {/* ========================================================= */}
      <div className="sticky top-16 z-30 py-4 -mx-4 px-4 sm:-mx-6 sm:px-6 bg-[#060709]/95 backdrop-blur-xl border-y border-white/10 mb-10">
        <div className="flex flex-col md:flex-row gap-4 items-stretch md:items-center justify-between">
          
          {/* Category Tabs (Horizontal Scroll on Mobile) */}
          <div className="flex items-center gap-2 overflow-x-auto pb-1 md:pb-0 scrollbar-none" role="tablist">
            {CATEGORIES.map((cat) => {
              const isSelected = selectedCategory === cat.value;
              const count = categoryCounts[cat.value] || 0;
              return (
                <button
                  key={cat.value}
                  role="tab"
                  aria-selected={isSelected}
                  onClick={() => setSelectedCategory(cat.value)}
                  className={`whitespace-nowrap px-3.5 py-2 rounded-xl text-xs font-mono tracking-wider transition-all duration-200 flex items-center gap-2 ${
                    isSelected
                      ? "bg-fest-accent text-black font-black shadow-[0_2px_16px_rgba(255,85,0,0.35)]"
                      : "bg-white/5 hover:bg-white/10 text-zinc-400 hover:text-fest-warm border border-white/5"
                  }`}
                >
                  <span>{cat.label}</span>
                  <span
                    className={`text-[10px] px-1.5 py-0.2 rounded-full ${
                      isSelected
                        ? "bg-black/25 text-black font-extrabold"
                        : "bg-white/10 text-zinc-500"
                    }`}
                  >
                    {count}
                  </span>
                </button>
              );
            })}
          </div>

          {/* Search Input */}
          <div className="relative flex-1 max-w-sm">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-zinc-500" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by arena, rules, venue..."
              className="w-full pl-10 pr-9 py-2.5 rounded-xl bg-white/5 border border-white/10 text-fest-warm text-xs font-sans placeholder:text-zinc-500 focus:outline-none focus:border-fest-accent focus:ring-1 focus:ring-fest-accent transition-all"
            />
            {searchQuery && (
              <button
                onClick={() => setSearchQuery("")}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-zinc-500 hover:text-white"
                aria-label="Clear search"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

        </div>
      </div>

      {/* ========================================================= */}
      {/* CINEMATIC ARENA PANELS (Distinctive Editorial Layout)     */}
      {/* ========================================================= */}
      {filteredPrograms.length === 0 ? (
        <div className="py-20 text-center rounded-3xl border border-dashed border-white/10 bg-white/[0.01] max-w-xl mx-auto p-8">
          <p className="font-bebas text-3xl text-fest-warm uppercase">
            NO ARENAS MATCH YOUR SEARCH
          </p>
          <p className="text-xs text-zinc-400 font-mono mt-2">
            No events match query &quot;{searchQuery}&quot; in category &quot;{selectedCategory}&quot;.
          </p>
          <button
            onClick={() => {
              setSearchQuery("");
              setSelectedCategory("All");
            }}
            className="mt-6 px-4 py-2 rounded-xl bg-fest-accent text-black font-mono text-xs font-bold uppercase"
          >
            SHOW ALL 15 ARENAS
          </button>
        </div>
      ) : (
        <div className="space-y-6">
          {filteredPrograms.map((prog, idx) => {
            const isFull = prog.seatsStatus === "Full";
            const isEven = idx % 2 === 0;

            return (
              <article
                key={prog.id}
                className="group relative rounded-3xl bg-white/[0.02] hover:bg-white/[0.05] border border-white/10 hover:border-fest-accent/40 transition-all duration-300 overflow-hidden shadow-xl hover:shadow-[0_15px_50px_rgba(255,85,0,0.12)]"
              >
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-0 items-stretch">
                  
                  {/* Left (or alternating right) Image Poster Container */}
                  <div
                    className={`relative aspect-[16/10] sm:aspect-[16/9] lg:aspect-auto lg:col-span-5 overflow-hidden bg-black/60 min-h-[220px] sm:min-h-[280px] ${
                      isEven ? "lg:order-1" : "lg:order-2"
                    }`}
                  >
                    <Image
                      src={prog.image}
                      alt={prog.name}
                      fill
                      sizes="(max-width: 1024px) 100vw, 45vw"
                      className="object-cover object-center group-hover:scale-105 transition-transform duration-700"
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-[#060709] via-transparent to-transparent opacity-80" />
                    
                    {/* Top Floating Badges */}
                    <div className="absolute top-4 left-4 right-4 flex items-center justify-between">
                      <span className="font-mono text-xs font-black px-3 py-1 rounded-xl bg-black/80 backdrop-blur-md text-fest-accent border border-fest-accent/30 shadow-lg">
                        ARENA {prog.number}
                      </span>
                      {renderSeatBadge(prog.seatsStatus)}
                    </div>

                    {/* Bottom Tag on Image */}
                    <div className="absolute bottom-4 left-4">
                      <span className="text-[10px] font-mono tracking-widest text-zinc-300 uppercase bg-black/80 px-2.5 py-1 rounded-md backdrop-blur-md border border-white/10">
                        {prog.category}
                      </span>
                    </div>
                  </div>

                  {/* Body Content Container */}
                  <div
                    className={`p-6 sm:p-8 lg:col-span-7 flex flex-col justify-between space-y-6 ${
                      isEven ? "lg:order-2" : "lg:order-1"
                    }`}
                  >
                    <div>
                      {/* Oversized Number & Category Row */}
                      <div className="flex items-center justify-between text-zinc-500 font-mono text-xs mb-2">
                        <span className="text-fest-accent font-bold tracking-widest uppercase text-[11px]">
                          {prog.badge}
                        </span>
                        <span className="font-bebas text-4xl sm:text-5xl text-white/[0.07] select-none">
                          #{prog.number}
                        </span>
                      </div>

                      {/* Monumental Title */}
                      <h3 className="font-bebas text-3xl sm:text-5xl text-fest-warm group-hover:text-fest-accent transition-colors leading-tight uppercase">
                        {prog.name}
                      </h3>
                      
                      {/* Tagline */}
                      <p className="text-xs sm:text-sm font-mono text-fest-accent font-semibold mt-1">
                        {prog.tagline}
                      </p>

                      {/* Brief Excerpt */}
                      <p className="text-xs sm:text-sm text-zinc-400 font-sans mt-3 line-clamp-2 leading-relaxed">
                        {prog.description}
                      </p>
                    </div>

                    {/* Quick Specs Matrix */}
                    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-4 border-t border-white/5 font-mono text-xs">
                      <div>
                        <span className="text-[10px] text-zinc-500 uppercase block mb-0.5">
                          PRIZE POOL
                        </span>
                        <div className="flex items-center gap-1.5 font-bold text-fest-warm text-xs sm:text-sm">
                          <Trophy className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                          <span className="truncate">{prog.prize}</span>
                        </div>
                      </div>

                      <div>
                        <span className="text-[10px] text-zinc-500 uppercase block mb-0.5">
                          SQUAD FORMAT
                        </span>
                        <div className="flex items-center gap-1.5 font-bold text-fest-warm text-xs sm:text-sm">
                          <Users className="w-3.5 h-3.5 text-fest-accent shrink-0" />
                          <span>
                            {prog.minTeamSize === prog.maxTeamSize
                              ? `${prog.minTeamSize} Person`
                              : `${prog.minTeamSize}-${prog.maxTeamSize} Persons`}
                          </span>
                        </div>
                      </div>

                      <div>
                        <span className="text-[10px] text-zinc-500 uppercase block mb-0.5">
                          SLOT TIME
                        </span>
                        <div className="flex items-center gap-1.5 font-bold text-fest-warm text-xs sm:text-sm">
                          <Clock className="w-3.5 h-3.5 text-zinc-400 shrink-0" />
                          <span className="truncate">{prog.timeSlot}</span>
                        </div>
                      </div>

                      <div>
                        <span className="text-[10px] text-zinc-500 uppercase block mb-0.5">
                          CAMPUS VENUE
                        </span>
                        <div className="flex items-center gap-1.5 font-bold text-fest-warm text-xs sm:text-sm">
                          <MapPin className="w-3.5 h-3.5 text-zinc-400 shrink-0" />
                          <span className="truncate">{prog.venue}</span>
                        </div>
                      </div>
                    </div>

                    {/* Action Bar */}
                    <div className="pt-4 border-t border-white/10 flex flex-wrap items-center justify-between gap-4">
                      <div>
                        <span className="text-[10px] font-mono text-zinc-500 uppercase block">
                          REGISTRATION FEE
                        </span>
                        <span className="text-lg font-bebas text-fest-warm tracking-wider">
                          {prog.feeLabel}
                        </span>
                      </div>

                      <div className="flex items-center gap-2">
                        {/* Interactive Modal Opener */}
                        <button
                          type="button"
                          onClick={() => handleOpenDetail(prog)}
                          className="px-4 py-2.5 rounded-xl border border-white/15 bg-white/5 hover:bg-white/10 text-fest-warm text-xs font-mono tracking-wider uppercase transition-colors"
                        >
                          RULES &amp; BRIEF
                        </button>

                        {/* Direct Register Link */}
                        {isFull ? (
                          <span className="px-4 py-2.5 rounded-xl bg-zinc-800 text-zinc-500 text-xs font-mono font-bold tracking-wider uppercase cursor-not-allowed">
                            HOUSE FULL
                          </span>
                        ) : (
                          <Link
                            href={`/register?program=${prog.id}`}
                            className="flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-fest-accent hover:bg-fest-accentHover text-black text-xs font-display font-black tracking-wider uppercase transition-all shadow-[0_2px_16px_rgba(255,85,0,0.35)] active:scale-95"
                          >
                            <span>REGISTER</span>
                            <ArrowUpRight className="w-3.5 h-3.5 stroke-[3]" />
                          </Link>
                        )}
                      </div>
                    </div>

                  </div>

                </div>
              </article>
            );
          })}
        </div>
      )}

      {/* ========================================================= */}
      {/* CONNECTED ANIMATED PROGRAM DETAILS PANEL                  */}
      {/* ========================================================= */}
      <ProgramDetailPanel
        program={activeModalProgram}
        isOpen={isDetailOpen}
        onClose={() => setIsDetailOpen(false)}
        onOpenRegister={(p) => {
          setIsDetailOpen(false);
          if (onOpenRegisterModal) {
            onOpenRegisterModal(p);
          }
        }}
      />

    </section>
  );
}
