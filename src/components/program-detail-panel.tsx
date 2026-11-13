"use client";

import { useEffect } from "react";
import Image from "next/image";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import {
  X,
  Trophy,
  Users,
  Clock,
  MapPin,
  ShieldCheck,
  Calendar,
  Share2,
  Phone,
  MessageSquare,
  ArrowUpRight,
  CheckCircle2,
  AlertCircle,
} from "lucide-react";
import { Program, SeatStatus } from "@/types";
import { FEST_CONFIG } from "@/config/fest.config";

interface ProgramDetailPanelProps {
  program: Program | null;
  isOpen: boolean;
  onClose: () => void;
  onOpenRegister?: (program: Program) => void;
}

export function ProgramDetailPanel({
  program,
  isOpen,
  onClose,
  onOpenRegister,
}: ProgramDetailPanelProps) {
  // Lock background scroll when modal is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = "hidden";
    } else {
      document.body.style.overflow = "";
    }
    return () => {
      document.body.style.overflow = "";
    };
  }, [isOpen]);

  // Keyboard Escape listener
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape" && isOpen) {
        onClose();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, onClose]);

  if (!program) return null;

  const isFull = program.seatsStatus === "Full";

  const whatsappShareUrl = `https://wa.me/?text=${encodeURIComponent(
    `🔥 Compete in ${program.name} at ASTRA 2K27 (Don Bosco College Mampetta)! \nPrize Pool: ${program.prize}\nCheck rules & register: https://astrafest.live/events/${program.slug}`
  )}`;

  const googleCalendarUrl = `https://calendar.google.com/calendar/render?action=TEMPLATE&text=${encodeURIComponent(
    `${program.name} - ASTRA 2K27`
  )}&details=${encodeURIComponent(
    `${program.tagline}\nVenue: ${program.venue}, Don Bosco College Mampetta\nRules: https://astrafest.live/events/${program.slug}`
  )}&location=${encodeURIComponent(
    `${program.venue}, Don Bosco College, Mampetta, Kozhikode, Kerala`
  )}`;

  const renderSeatBadge = (status: SeatStatus) => {
    switch (status) {
      case "Open":
        return (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold uppercase tracking-wider bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
            Seats Open
          </span>
        );
      case "Filling fast":
        return (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold uppercase tracking-wider bg-amber-500/15 text-amber-400 border border-amber-500/30">
            <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-pulse" />
            Filling Fast
          </span>
        );
      case "Full":
        return (
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold uppercase tracking-wider bg-rose-500/15 text-rose-400 border border-rose-500/30">
            <span className="w-1.5 h-1.5 rounded-full bg-rose-400" />
            House Full
          </span>
        );
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <div
          role="dialog"
          aria-modal="true"
          aria-labelledby="modal-program-title"
          className="fixed inset-0 z-[100] flex items-center justify-center p-3 sm:p-6 overflow-y-auto"
        >
          {/* Backdrop with cinematic blur */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.25 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/85 backdrop-blur-xl"
          />

          {/* Connected Modal Window */}
          <motion.div
            initial={{ opacity: 0, scale: 0.94, y: 30 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.94, y: 20 }}
            transition={{ type: "spring", damping: 25, stiffness: 300 }}
            className="relative w-full max-w-4xl max-h-[90vh] overflow-y-auto rounded-3xl bg-[#0A0A0A] border border-white/20 text-fest-warm shadow-[0_25px_80px_rgba(0,0,0,0.95)] z-10 flex flex-col scrollbar-thin scrollbar-thumb-white/20"
          >
            {/* Top Close Button */}
            <button
              onClick={onClose}
              aria-label="Close dialog"
              className="absolute top-4 right-4 z-30 w-10 h-10 rounded-full bg-black/70 border border-white/20 text-zinc-300 hover:text-white hover:bg-black flex items-center justify-center transition-all active:scale-95"
            >
              <X className="w-5 h-5" />
            </button>

            {/* Poster Showcase Header */}
            <div className="relative aspect-[16/9] sm:aspect-[21/9] w-full overflow-hidden bg-black/80 shrink-0">
              <Image
                src={program.image}
                alt={program.name}
                fill
                priority
                sizes="(max-width: 1024px) 100vw, 896px"
                className="object-cover object-center filter brightness-90"
              />
              <div className="absolute inset-0 bg-gradient-to-t from-[#0A0A0A] via-[#0A0A0A]/60 to-transparent" />

              {/* Badges on Header */}
              <div className="absolute top-4 left-4 flex items-center gap-2">
                <span className="font-mono text-xs font-black px-3 py-1 rounded-xl bg-black/80 backdrop-blur-md text-fest-accent border border-fest-accent/30 shadow-lg">
                  ARENA {program.number}
                </span>
                {renderSeatBadge(program.seatsStatus)}
              </div>

              {/* Title & Tagline on Poster */}
              <div className="absolute bottom-4 left-4 right-4">
                <span className="text-[11px] font-mono tracking-widest text-zinc-400 uppercase bg-black/80 px-2.5 py-1 rounded-md backdrop-blur-md border border-white/10">
                  {program.category}
                </span>
                <h2
                  id="modal-program-title"
                  className="font-bebas text-4xl sm:text-6xl text-fest-warm tracking-wide uppercase leading-tight mt-1 drop-shadow-md"
                >
                  {program.name}
                </h2>
                <p className="text-xs sm:text-sm font-mono text-fest-accent font-semibold">
                  {program.tagline}
                </p>
              </div>
            </div>

            {/* Modal Body Content */}
            <div className="p-6 sm:p-8 space-y-8 flex-1">
              
              {/* Tactical Metrics Bar */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 p-4 rounded-2xl bg-white/[0.03] border border-white/10 font-mono text-xs">
                <div>
                  <span className="text-[10px] text-zinc-500 uppercase block mb-1">
                    PRIZE POOL
                  </span>
                  <div className="flex items-center gap-1.5 font-bold text-fest-warm text-sm">
                    <Trophy className="w-4 h-4 text-amber-400 shrink-0" />
                    <span>{program.prize}</span>
                  </div>
                </div>

                <div>
                  <span className="text-[10px] text-zinc-500 uppercase block mb-1">
                    TEAM SQUAD
                  </span>
                  <div className="flex items-center gap-1.5 font-bold text-fest-warm text-sm">
                    <Users className="w-4 h-4 text-fest-accent shrink-0" />
                    <span>
                      {program.minTeamSize === program.maxTeamSize
                        ? `${program.minTeamSize} Member${program.minTeamSize > 1 ? "s" : ""}`
                        : `${program.minTeamSize}-${program.maxTeamSize} Members`}
                    </span>
                  </div>
                </div>

                <div>
                  <span className="text-[10px] text-zinc-500 uppercase block mb-1">
                    TIME SLOT
                  </span>
                  <div className="flex items-center gap-1.5 font-bold text-fest-warm text-sm">
                    <Clock className="w-4 h-4 text-zinc-400 shrink-0" />
                    <span className="truncate">{program.timeSlot}</span>
                  </div>
                </div>

                <div>
                  <span className="text-[10px] text-zinc-500 uppercase block mb-1">
                    ARENA VENUE
                  </span>
                  <div className="flex items-center gap-1.5 font-bold text-fest-warm text-sm">
                    <MapPin className="w-4 h-4 text-zinc-400 shrink-0" />
                    <span className="truncate">{program.venue}</span>
                  </div>
                </div>
              </div>

              {/* Description & Lore */}
              <div className="space-y-2">
                <span className="font-mono text-xs text-fest-accent font-bold uppercase tracking-wider block">
                  ARENA BRIEF &amp; OBJECTIVE
                </span>
                <p className="text-zinc-300 text-sm font-sans leading-relaxed">
                  {program.description}
                </p>
              </div>

              {/* Official Rules & Guidelines */}
              <div className="space-y-4 pt-4 border-t border-white/10">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="w-5 h-5 text-fest-accent" />
                  <h3 className="font-bebas text-2xl text-fest-warm tracking-wide">
                    OFFICIAL REGULATIONS &amp; RULES
                  </h3>
                </div>

                <ul className="space-y-2.5 font-sans text-xs sm:text-sm text-zinc-300">
                  {program.rules.map((rule, idx) => (
                    <li
                      key={idx}
                      className="flex items-start gap-3 bg-white/[0.02] p-3 rounded-xl border border-white/5"
                    >
                      <span className="font-mono text-fest-accent font-bold text-xs mt-0.5 shrink-0">
                        #{String(idx + 1).padStart(2, "0")}
                      </span>
                      <span className="leading-relaxed">{rule}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Eligibility */}
              <div className="space-y-2 pt-4 border-t border-white/10">
                <span className="font-mono text-xs text-fest-accent font-bold uppercase tracking-wider block">
                  ELIGIBILITY CRITERIA
                </span>
                <p className="text-xs sm:text-sm text-zinc-300 font-sans leading-relaxed">
                  {program.eligibility}
                </p>
              </div>

              {/* Student Coordinators Hotline */}
              <div className="space-y-3 pt-4 border-t border-white/10">
                <span className="font-mono text-xs text-fest-accent font-bold uppercase tracking-wider block">
                  ARENA STUDENT COORDINATORS
                </span>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {program.coordinators.map((coord, idx) => (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl bg-white/[0.02] border border-white/10 flex items-center justify-between"
                    >
                      <div>
                        <h4 className="font-display font-bold text-fest-warm text-sm">
                          {coord.name}
                        </h4>
                        <p className="text-[11px] font-mono text-zinc-400">{coord.role}</p>
                        {coord.phone && (
                          <p className="text-xs font-mono text-fest-accent mt-0.5">
                            +91 {coord.phone}
                          </p>
                        )}
                      </div>
                      {coord.phone && (
                        <div className="flex items-center gap-1.5">
                          <a
                            href={`tel:+91${coord.phone}`}
                            className="w-8 h-8 rounded-lg bg-white/5 hover:bg-white/10 flex items-center justify-center text-fest-warm transition-colors"
                            aria-label={`Call ${coord.name}`}
                          >
                            <Phone className="w-3.5 h-3.5" />
                          </a>
                          <a
                            href={`https://wa.me/91${coord.phone}?text=Hi%20${encodeURIComponent(
                              coord.name
                            )},%20I%20have%20a%20query%20about%20${encodeURIComponent(
                              program.name
                            )}%20at%20ASTRA%202K27`}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="w-8 h-8 rounded-lg bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-400 flex items-center justify-center transition-colors"
                            aria-label={`WhatsApp ${coord.name}`}
                          >
                            <MessageSquare className="w-3.5 h-3.5" />
                          </a>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Action Bar & Registration */}
              <div className="pt-6 border-t border-white/15 flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-4">
                <div>
                  <span className="text-[10px] font-mono text-zinc-400 uppercase tracking-widest block">
                    REGISTRATION FEE
                  </span>
                  <span className="font-bebas text-3xl sm:text-4xl text-fest-warm tracking-wider block">
                    {program.feeLabel}
                  </span>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                  <a
                    href={whatsappShareUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex-1 sm:flex-none flex items-center justify-center gap-2 px-4 py-3 rounded-xl bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/30 text-emerald-400 text-xs font-mono font-bold tracking-wider transition-colors"
                  >
                    <Share2 className="w-3.5 h-3.5" />
                    <span>WHATSAPP SHARE</span>
                  </a>

                  {isFull ? (
                    <span className="px-6 py-3 rounded-xl bg-zinc-800 text-zinc-500 text-xs font-mono font-bold tracking-wider uppercase cursor-not-allowed">
                      SEATS FULL
                    </span>
                  ) : (
                    <Link
                      href={`/register?program=${program.id}`}
                      className="flex-1 sm:flex-none flex items-center justify-center gap-1.5 px-6 py-3.5 rounded-xl bg-fest-accent hover:bg-fest-accentHover text-black text-xs font-display font-black tracking-wider uppercase transition-all shadow-[0_4px_24px_rgba(255,85,0,0.4)] active:scale-95"
                    >
                      <span>REGISTER PASS</span>
                      <ArrowUpRight className="w-4 h-4 stroke-[3]" />
                    </Link>
                  )}
                </div>
              </div>

            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
