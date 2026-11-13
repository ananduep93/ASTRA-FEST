"use client";

import { useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { Countdown } from "@/components/countdown";
import { FEST_CONFIG } from "@/config/fest.config";
import { Trophy, Users, Calendar, MapPin, Sparkles, ArrowUpRight, ChevronRight } from "lucide-react";

interface ConclaveGenesisProps {
  onSelectCategory?: (category: string) => void;
}

export function ConclaveGenesis({ onSelectCategory }: ConclaveGenesisProps) {
  const [activePillar, setActivePillar] = useState<number>(0);

  const pillars = [
    {
      num: "01",
      title: "STAGE & RUNWAY",
      subtitle: "GLAMOUR & ACOUSTICS",
      desc: "Designer fashion ramp walks, electric dance choreography battles, and high-octane stage showdowns under concert lights.",
      highlight: "Corporate Walk • Theme Dance • Fashion Show",
      category: "Stage & Runway",
      color: "from-amber-500/20 to-orange-500/5",
    },
    {
      num: "02",
      title: "TECH & GAMING",
      subtitle: "CODE & COMBAT ARENA",
      desc: "Competitive algorithmic coding sprints, hardware debugging, and intense esports duels across BGMI and eFootball arenas.",
      highlight: "Coding Competition • BGMI Lobbies • Mini Militia",
      category: "Tech & Gaming",
      color: "from-cyan-500/20 to-blue-500/5",
    },
    {
      num: "03",
      title: "MEDIA & ARTS",
      subtitle: "VISUAL ALCHEMY & VOICE",
      desc: "Spot campus photojournalism, cinematic reel storytelling, graphic logo synthesis, face painting, and radio jockey auditions.",
      highlight: "Photography • Reel Making • Logo Design • RJ Hunt",
      category: "Media & Arts",
      color: "from-purple-500/20 to-pink-500/5",
    },
    {
      num: "04",
      title: "MANAGEMENT",
      subtitle: "STRATEGY & CAMPUS QUEST",
      desc: "The premier Best Manager executive crucible, high-stakes Business Quiz, and the campus-wide clue-decoding Scavenger Hunt.",
      highlight: "Scavenger Hunt • Best Manager • Business Quiz",
      category: "Management",
      color: "from-emerald-500/20 to-teal-500/5",
    },
  ];

  return (
    <section id="genesis-story" className="relative py-20 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full z-20">
      
      {/* ========================================================= */}
      {/* COUNTDOWN & KEY CONCLAVE METRICS HUD                      */}
      {/* ========================================================= */}
      <div className="mb-16 p-6 sm:p-8 rounded-3xl bg-white/[0.03] border border-white/10 backdrop-blur-xl shadow-2xl">
        <div className="flex flex-col lg:flex-row items-center justify-between gap-8">
          
          {/* Countdown Block */}
          <div className="flex flex-col sm:flex-row items-center gap-5 text-center sm:text-left">
            <div className="space-y-1">
              <span className="inline-block text-[10px] font-mono tracking-widest text-fest-accent font-bold uppercase">
                CONCLAVE TIMELINE
              </span>
              <h3 className="font-bebas text-3xl sm:text-4xl text-fest-warm tracking-wide">
                FEB 20, 2027 // 09:00 AM
              </h3>
              <p className="text-xs text-zinc-400 font-mono">
                {FEST_CONFIG.college.name}, {FEST_CONFIG.college.campus}
              </p>
            </div>
            <Countdown />
          </div>

          {/* Key Metrics HUD */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 sm:gap-6 font-mono text-center divide-x divide-white/10 w-full lg:w-auto">
            <div className="px-3">
              <span className="font-bebas text-4xl sm:text-5xl text-fest-accent block leading-none">
                15
              </span>
              <span className="text-[10px] text-zinc-400 uppercase tracking-widest mt-1 block font-semibold">
                BATTLEGROUNDS
              </span>
            </div>

            <div className="px-3">
              <span className="font-bebas text-4xl sm:text-5xl text-fest-warm block leading-none">
                ₹50K+
              </span>
              <span className="text-[10px] text-zinc-400 uppercase tracking-widest mt-1 block font-semibold">
                PRIZE POOL
              </span>
            </div>

            <div className="px-3">
              <span className="font-bebas text-4xl sm:text-5xl text-fest-warm block leading-none">
                50+
              </span>
              <span className="text-[10px] text-zinc-400 uppercase tracking-widest mt-1 block font-semibold">
                INSTITUTIONS
              </span>
            </div>

            <div className="px-3">
              <span className="font-bebas text-4xl sm:text-5xl text-fest-accent block leading-none">
                1 DAY
              </span>
              <span className="text-[10px] text-zinc-400 uppercase tracking-widest mt-1 block font-semibold">
                MEGA CONCLAVE
              </span>
            </div>
          </div>

        </div>
      </div>

      {/* ========================================================= */}
      {/* SECTION HEADER: THE NARRATIVE OF ASTRA                    */}
      {/* ========================================================= */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 pb-6 border-b border-white/10 mb-12">
        <div className="max-w-2xl">
          <span className="inline-block px-3 py-1 rounded-md bg-fest-accent/10 border border-fest-accent/25 text-fest-accent text-[11px] font-mono font-bold tracking-widest uppercase mb-3">
            WHERE TALENT BECOMES A WEAPON
          </span>
          <h2 className="font-bebas text-5xl sm:text-7xl text-fest-warm uppercase tracking-tight leading-[0.9]">
            THE 4 DOMAINS OF <span className="text-fest-accent">CHAMPIONS</span>
          </h2>
          <p className="mt-4 text-zinc-400 text-sm sm:text-base font-sans leading-relaxed">
            ASTRA 2K27 gathers collegiate titans across South India for an intense single-day battle. Four distinct domains of excellence await your arrival.
          </p>
        </div>

        <Link
          href="/events"
          className="inline-flex items-center gap-2 px-5 py-3 rounded-xl border border-white/15 bg-white/5 hover:border-fest-accent/50 text-fest-warm text-xs font-mono tracking-wider uppercase transition-all duration-300 self-start md:self-end group"
        >
          <span>BROWSE ALL 15 ARENAS</span>
          <ArrowUpRight className="w-4 h-4 text-fest-accent group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
        </Link>
      </div>

      {/* ========================================================= */}
      {/* 4 PILLARS INTERACTIVE SHOWCASE                            */}
      {/* ========================================================= */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        {pillars.map((pillar, idx) => (
          <div
            key={idx}
            onMouseEnter={() => setActivePillar(idx)}
            className={`group relative p-6 sm:p-7 rounded-3xl border transition-all duration-300 flex flex-col justify-between space-y-6 ${
              activePillar === idx
                ? "bg-white/[0.05] border-fest-accent/50 shadow-[0_12px_40px_rgba(255,85,0,0.15)] -translate-y-1"
                : "bg-white/[0.02] border-white/10 hover:border-white/20"
            }`}
          >
            <div>
              {/* Top Pillar Number Badge */}
              <div className="flex items-center justify-between mb-4">
                <span className="font-mono text-sm font-black text-fest-accent">
                  {pillar.num}
                </span>
                <span className="text-[10px] font-mono uppercase tracking-widest text-zinc-500">
                  DOMAIN
                </span>
              </div>

              {/* Title & Subhead */}
              <h3 className="font-bebas text-3xl sm:text-4xl text-fest-warm group-hover:text-fest-accent transition-colors leading-tight">
                {pillar.title}
              </h3>
              <p className="text-[11px] font-mono text-fest-accent font-semibold tracking-wider mt-1 uppercase">
                {pillar.subtitle}
              </p>

              {/* Description */}
              <p className="text-xs text-zinc-400 font-sans mt-3 leading-relaxed">
                {pillar.desc}
              </p>
            </div>

            {/* Bottom Highlighted Arenas Pill */}
            <div className="pt-4 border-t border-white/5 space-y-3">
              <div className="text-[10px] font-mono text-zinc-500 uppercase tracking-widest">
                SIGNATURE ARENAS:
              </div>
              <div className="text-xs font-mono font-bold text-zinc-300 group-hover:text-white transition-colors">
                {pillar.highlight}
              </div>

              <button
                type="button"
                onClick={() => {
                  if (onSelectCategory) {
                    onSelectCategory(pillar.category);
                    const el = document.getElementById("programs");
                    if (el) el.scrollIntoView({ behavior: "smooth" });
                  }
                }}
                className="w-full flex items-center justify-between pt-2 text-xs font-mono text-fest-accent group-hover:translate-x-1 transition-transform"
              >
                <span>EXPLORE {pillar.title}</span>
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        ))}
      </div>

    </section>
  );
}
