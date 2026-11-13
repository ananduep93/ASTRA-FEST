"use client";

import { useState } from "react";
import Link from "next/link";
import { Clock, MapPin, Calendar, ArrowUpRight, Flame, Sparkles } from "lucide-react";
import { MOCK_SCHEDULE } from "@/data/events.mock";

export function FestivalScheduleSection() {
  const [activeStage, setActiveStage] = useState<string>("All");

  const stages = ["All", "Main Auditorium", "Grounds & Quadrangle", "Gaming Hub Room 204", "Open Stage Amphitheatre"];

  const filtered = activeStage === "All"
    ? MOCK_SCHEDULE
    : MOCK_SCHEDULE.filter((s) => s.venue.includes(activeStage) || s.stageName.includes(activeStage));

  return (
    <section id="schedule-preview" className="relative py-20 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto w-full z-20">
      
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-6 pb-6 border-b border-white/10 mb-10">
        <div>
          <span className="inline-block px-3 py-1 rounded-md bg-fest-accent/10 border border-fest-accent/25 text-fest-accent text-[11px] font-mono font-bold tracking-widest uppercase mb-3">
            CONCLAVE TIMELINE // FEB 20, 2027
          </span>
          <h2 className="font-bebas text-5xl sm:text-7xl text-fest-warm uppercase tracking-tight leading-[0.9]">
            ONE DAY <span className="text-fest-accent">SCHEDULE</span>
          </h2>
          <p className="mt-3 text-zinc-400 text-sm sm:text-base font-sans max-w-xl">
            From morning inaugural ceremonies to high-voltage evening runway finales. Explore key chronological stage slots across Don Bosco campus.
          </p>
        </div>

        <Link
          href="/schedule"
          className="inline-flex items-center gap-2 px-5 py-3 rounded-xl border border-white/15 bg-white/5 hover:border-fest-accent/50 text-fest-warm text-xs font-mono tracking-wider uppercase transition-all duration-300 self-start md:self-end group"
        >
          <span>OPEN LIVE TIMELINE SIMULATOR</span>
          <ArrowUpRight className="w-4 h-4 text-fest-accent group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
        </Link>
      </div>

      {/* Stage Filter Pills */}
      <div className="flex items-center gap-2 overflow-x-auto pb-4 mb-6 scrollbar-none">
        {stages.map((stg) => (
          <button
            key={stg}
            onClick={() => setActiveStage(stg)}
            className={`whitespace-nowrap px-3.5 py-1.5 rounded-xl text-xs font-mono tracking-wider transition-all ${
              activeStage === stg
                ? "bg-fest-accent text-black font-bold shadow-[0_2px_12px_rgba(255,85,0,0.3)]"
                : "bg-white/5 hover:bg-white/10 text-zinc-400 hover:text-fest-warm border border-white/5"
            }`}
          >
            {stg}
          </button>
        ))}
      </div>

      {/* Timeline Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.slice(0, 6).map((item, idx) => (
          <div
            key={item.id}
            className="p-5 rounded-2xl bg-white/[0.02] hover:bg-white/[0.05] border border-white/10 hover:border-fest-accent/30 transition-all flex flex-col justify-between space-y-4"
          >
            <div className="space-y-2">
              <div className="flex items-center justify-between text-[11px] font-mono">
                <span className="text-fest-accent font-bold flex items-center gap-1.5">
                  <Clock className="w-3.5 h-3.5" />
                  <span>{item.displayTime}</span>
                </span>
                <span className="text-zinc-500 uppercase">{item.category}</span>
              </div>

              <h4 className="font-bebas text-2xl sm:text-3xl text-fest-warm tracking-wide">
                {item.programName}
              </h4>
            </div>

            <div className="pt-3 border-t border-white/5 flex items-center justify-between text-xs font-mono text-zinc-400">
              <span className="flex items-center gap-1 truncate max-w-[200px]">
                <MapPin className="w-3.5 h-3.5 text-fest-accent shrink-0" />
                <span className="truncate">{item.venue}</span>
              </span>
              <span className="text-zinc-600 text-[10px]">SLOT {String(idx + 1).padStart(2, "0")}</span>
            </div>
          </div>
        ))}
      </div>

    </section>
  );
}
