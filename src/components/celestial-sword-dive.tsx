"use client";

import { useEffect, useRef, useState, useMemo } from "react";
import Link from "next/link";
import { motion, useScroll, useTransform, useSpring, AnimatePresence } from "framer-motion";
import * as THREE from "three";
import { Compass, ArrowDown, ArrowUpRight, Flame, Shield, Sparkles } from "lucide-react";
import { FEST_CONFIG } from "@/config/fest.config";

interface CelestialSwordDiveProps {
  onEnterArenas?: () => void;
  onOpenRegister?: () => void;
}

export function CelestialSwordDive({
  onEnterArenas,
  onOpenRegister,
}: CelestialSwordDiveProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [reducedMotion, setReducedMotion] = useState(false);
  const [webGLFailed, setWebGLFailed] = useState(false);

  // Check user accessibility preference
  useEffect(() => {
    const media = window.matchMedia("(prefers-reduced-motion: reduce)");
    if (media.matches) {
      setReducedMotion(true);
    }
  }, []);

  // Continuous Scroll Progress across the 320vh cinematic dive runway
  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start start", "end end"],
  });

  // Spring physics for buttery-smooth camera response
  const smoothProgress = useSpring(scrollYProgress, {
    stiffness: 75,
    damping: 18,
    restDelta: 0.001,
  });

  // 2D Overlay Transforms driven by scroll progress
  // Phase A (0.0 - 0.25): Full visibility
  // Phase B (0.25 - 0.55): Fade out as camera approaches sword
  const titleOpacity = useTransform(smoothProgress, [0, 0.22, 0.42], [1, 0.85, 0]);
  const titleScale = useTransform(smoothProgress, [0, 0.35], [1, 1.25]);
  const titleY = useTransform(smoothProgress, [0, 0.35], [0, -60]);

  const hudOpacity = useTransform(smoothProgress, [0, 0.18], [1, 0]);
  const compassRotate = useTransform(smoothProgress, [0, 1], [0, 720]);

  // Tunnel Emergence Flash (Phase C to D transition around 0.70 - 0.90)
  const tunnelFlashOpacity = useTransform(
    smoothProgress,
    [0.65, 0.78, 0.88, 0.98],
    [0, 0.9, 0.6, 0]
  );

  // Bottom scroll callout opacity
  const bottomControlsOpacity = useTransform(smoothProgress, [0, 0.15], [1, 0]);

  // =========================================================================
  // THREE.JS REAL-TIME 3D SCENE: GENUINE 3D SWORD & DIVE TUNNEL
  // =========================================================================
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    // WebGL support check
    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({
        canvas,
        alpha: true,
        antialias: window.devicePixelRatio < 2,
        powerPreference: "high-performance",
      });
    } catch (e) {
      console.warn("WebGL initialization failed, falling back to 2D view", e);
      setWebGLFailed(true);
      return;
    }

    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.3;

    // Scene & Camera
    const scene = new THREE.Scene();
    scene.fog = new THREE.FogExp2(0x060709, 0.015);

    const camera = new THREE.PerspectiveCamera(
      45,
      window.innerWidth / window.innerHeight,
      0.1,
      1000
    );
    // Initial camera position (looking at the sword in space)
    camera.position.set(0, 0, 32);

    // =========================================================================
    // LIGHTING: DRAMATIC VOLUMETRIC RIM & SOLAR EMBERS
    // =========================================================================
    const ambientLight = new THREE.AmbientLight(0x0d1117, 1.2);
    scene.add(ambientLight);

    // Key Celestial Light (Cold white / cyan rim)
    const keyLight = new THREE.DirectionalLight(0xdbeafe, 2.8);
    keyLight.position.set(-15, 25, 20);
    scene.add(keyLight);

    // Solar Accent Rim Light (Electric Orange / Fire)
    const solarRimLight = new THREE.DirectionalLight(0xff5500, 4.5);
    solarRimLight.position.set(15, -10, 15);
    scene.add(solarRimLight);

    // Warm Gold Backlight (Highlights the bevel edges from behind)
    const backGoldLight = new THREE.DirectionalLight(0xffb703, 3.0);
    backGoldLight.position.set(0, 10, -18);
    scene.add(backGoldLight);

    // Center Core Point Light (At the crossguard jewel)
    const corePointLight = new THREE.PointLight(0xff7700, 3.5, 25);
    corePointLight.position.set(0, 4.2, 1.5);
    scene.add(corePointLight);

    // =========================================================================
    // 3D SWORD ASSEMBLY: PROCEDURAL METALLIC GEOMETRY
    // =========================================================================
    const swordGroup = new THREE.Group();
    scene.add(swordGroup);

    // 1. Blade Geometry (Faceted Diamond Cross-Section with Central Ridge)
    const bladeLength = 22;
    const bladeHalfWidth = 1.25;
    const bladeThickness = 0.28;

    // Custom 3D BufferGeometry for diamond-beveled blade
    const bladeGeo = new THREE.BufferGeometry();
    const vertices: number[] = [];
    const normals: number[] = [];
    const uvs: number[] = [];

    // Construct 4 facet strips from hilt (y = 4) to tip (y = -18)
    // Vertices at hilt:
    // V_center_front: (0, 4, bladeThickness)
    // V_center_back: (0, 4, -bladeThickness)
    // V_edge_left: (-bladeHalfWidth, 4, 0)
    // V_edge_right: (bladeHalfWidth, 4, 0)
    // Tip: (0, -18, 0)

    // Segment count along blade length for smooth light reflection
    const segments = 24;
    for (let i = 0; i < segments; i++) {
      const t0 = i / segments;
      const t1 = (i + 1) / segments;

      const y0 = 4 - t0 * bladeLength;
      const y1 = 4 - t1 * bladeLength;

      // Slight taper towards tip
      const w0 = bladeHalfWidth * (1 - t0 * 0.45);
      const w1 = bladeHalfWidth * (1 - t1 * 0.45);
      const th0 = bladeThickness * (1 - t0 * 0.35);
      const th1 = bladeThickness * (1 - t1 * 0.35);

      // --- Front-Right Facet Quad (2 Triangles) ---
      // v0: (0, y0, th0), v1: (w0, y0, 0), v2: (w1, y1, 0)
      // v0: (0, y0, th0), v2: (w1, y1, 0), v3: (0, y1, th1)
      vertices.push(0, y0, th0, w0, y0, 0, w1, y1, 0);
      vertices.push(0, y0, th0, w1, y1, 0, 0, y1, th1);

      // --- Front-Left Facet Quad ---
      vertices.push(0, y0, th0, -w1, y1, 0, -w0, y0, 0);
      vertices.push(0, y0, th0, 0, y1, th1, -w1, y1, 0);

      // --- Back-Right Facet Quad ---
      vertices.push(0, y0, -th0, w1, y1, 0, w0, y0, 0);
      vertices.push(0, y0, -th0, 0, y1, -th1, w1, y1, 0);

      // --- Back-Left Facet Quad ---
      vertices.push(0, y0, -th0, -w0, y0, 0, -w1, y1, 0);
      vertices.push(0, y0, -th0, -w1, y1, 0, 0, y1, -th1);
    }

    // Razor Tip Triangle Cone
    const tipY0 = 4 - bladeLength;
    const tipY1 = tipY0 - 2.8;
    const tipW = bladeHalfWidth * (1 - 0.45);
    const tipTh = bladeThickness * (1 - 0.35);

    // Front-Right Tip
    vertices.push(0, tipY0, tipTh, tipW, tipY0, 0, 0, tipY1, 0);
    // Front-Left Tip
    vertices.push(0, tipY0, tipTh, 0, tipY1, 0, -tipW, tipY0, 0);
    // Back-Right Tip
    vertices.push(0, tipY0, -tipTh, 0, tipY1, 0, tipW, tipY0, 0);
    // Back-Left Tip
    vertices.push(0, tipY0, -tipTh, -tipW, tipY0, 0, 0, tipY1, 0);

    bladeGeo.setAttribute(
      "position",
      new THREE.Float32BufferAttribute(vertices, 3)
    );
    bladeGeo.computeVertexNormals();

    // High-specular Damascus/Titanium Steel Material
    const bladeMaterial = new THREE.MeshStandardMaterial({
      color: 0xcccccc,
      metalness: 0.94,
      roughness: 0.16,
      envMapIntensity: 2.2,
    });

    const bladeMesh = new THREE.Mesh(bladeGeo, bladeMaterial);
    swordGroup.add(bladeMesh);

    // 2. Central Glowing Fuller Inlay (Runic Solar Energy Channel)
    const fullerGeo = new THREE.BoxGeometry(0.18, 19.5, 0.32);
    const fullerMat = new THREE.MeshBasicMaterial({
      color: 0xff6600,
    });
    const fullerMesh = new THREE.Mesh(fullerGeo, fullerMat);
    fullerMesh.position.set(0, -6.5, 0);
    swordGroup.add(fullerMesh);

    // 3. 3D Swept Wing Crossguard
    const guardGroup = new THREE.Group();
    const wingShape = new THREE.Shape();
    wingShape.moveTo(0, 0);
    wingShape.lineTo(3.8, 1.2);
    wingShape.quadraticCurveTo(4.8, 0.6, 4.4, -0.4);
    wingShape.quadraticCurveTo(2.4, -0.8, 0, -0.5);
    wingShape.closePath();

    const extrudeSettings = {
      steps: 2,
      depth: 0.8,
      bevelEnabled: true,
      bevelThickness: 0.25,
      bevelSize: 0.2,
      bevelSegments: 3,
    };

    const guardWingGeo = new THREE.ExtrudeGeometry(wingShape, extrudeSettings);
    const guardMat = new THREE.MeshStandardMaterial({
      color: 0xd4af37, // Rich Antique Gold
      metalness: 0.88,
      roughness: 0.28,
    });

    const rightWing = new THREE.Mesh(guardWingGeo, guardMat);
    rightWing.position.set(0, 4.0, -0.4);
    guardGroup.add(rightWing);

    const leftWing = new THREE.Mesh(guardWingGeo, guardMat);
    leftWing.position.set(0, 4.0, 0.4);
    leftWing.scale.set(-1, 1, -1);
    guardGroup.add(leftWing);

    // Central Guard Boss / Jewel
    const jewelGeo = new THREE.SphereGeometry(0.65, 16, 16);
    const jewelMat = new THREE.MeshStandardMaterial({
      color: 0xff4400,
      emissive: 0xff4400,
      emissiveIntensity: 0.8,
      metalness: 0.2,
      roughness: 0.1,
    });
    const jewel = new THREE.Mesh(jewelGeo, jewelMat);
    jewel.position.set(0, 4.2, 0);
    jewel.scale.set(1, 1, 1.4);
    guardGroup.add(jewel);

    swordGroup.add(guardGroup);

    // 4. Grip / Handle (Braided Cylinder)
    const gripGeo = new THREE.CylinderGeometry(0.38, 0.35, 4.2, 16);
    const gripMat = new THREE.MeshStandardMaterial({
      color: 0x1a1a1a,
      metalness: 0.4,
      roughness: 0.7,
    });
    const grip = new THREE.Mesh(gripGeo, gripMat);
    grip.position.set(0, 6.4, 0);
    swordGroup.add(grip);

    // Spiral Golden Wire on Grip
    const wireCurve = new THREE.CatmullRomCurve3(
      Array.from({ length: 40 }, (_, i) => {
        const theta = (i / 40) * Math.PI * 10;
        const y = 4.4 + (i / 40) * 4.0;
        return new THREE.Vector3(
          Math.cos(theta) * 0.41,
          y,
          Math.sin(theta) * 0.41
        );
      })
    );
    const wireGeo = new THREE.TubeGeometry(wireCurve, 32, 0.04, 6, false);
    const wireMat = new THREE.MeshStandardMaterial({
      color: 0xffb703,
      metalness: 0.9,
      roughness: 0.2,
    });
    const wireMesh = new THREE.Mesh(wireGeo, wireMat);
    swordGroup.add(wireMesh);

    // 5. Pommel (Faceted Solar Diamond)
    const pommelGeo = new THREE.OctahedronGeometry(0.9, 0);
    const pommelMat = new THREE.MeshStandardMaterial({
      color: 0xffd700,
      metalness: 0.92,
      roughness: 0.15,
      emissive: 0xffaa00,
      emissiveIntensity: 0.3,
    });
    const pommel = new THREE.Mesh(pommelGeo, pommelMat);
    pommel.position.set(0, 9.2, 0);
    pommel.scale.set(0.9, 1.3, 0.9);
    swordGroup.add(pommel);

    // =========================================================================
    // THE CELESTIAL WARP TUNNEL (INSIDE THE BLADE DIMENSION)
    // Activates in Phase C as camera plunges into the central ridge!
    // =========================================================================
    const tunnelGroup = new THREE.Group();
    scene.add(tunnelGroup);
    tunnelGroup.position.set(0, -2.5, 0);
    tunnelGroup.visible = false;

    // Glowing Concentric Runic Rings along the tunnel corridor
    const ringCount = 20;
    const tunnelRings: THREE.Mesh[] = [];
    for (let i = 0; i < ringCount; i++) {
      const ringGeo = new THREE.TorusGeometry(3.5 + (i % 3) * 0.4, 0.06, 8, 32);
      const ringMat = new THREE.MeshBasicMaterial({
        color: i % 2 === 0 ? 0xff5500 : 0xffb703,
        transparent: true,
        opacity: 0.7,
      });
      const ring = new THREE.Mesh(ringGeo, ringMat);
      // Positioned along the tunnel axis
      ring.position.set(0, -i * 6, 0);
      ring.rotation.x = Math.PI / 2;
      tunnelRings.push(ring);
      tunnelGroup.add(ring);
    }

    // High-speed Warp Streaks (Cylinder wireframe / particle stream)
    const streakCount = 180;
    const streakGeo = new THREE.BufferGeometry();
    const streakPositions = new Float32Array(streakCount * 3);
    for (let i = 0; i < streakCount; i++) {
      const radius = 2.0 + Math.random() * 4.5;
      const angle = Math.random() * Math.PI * 2;
      streakPositions[i * 3] = Math.cos(angle) * radius;
      streakPositions[i * 3 + 1] = (Math.random() - 0.5) * 80;
      streakPositions[i * 3 + 2] = Math.sin(angle) * radius;
    }
    streakGeo.setAttribute(
      "position",
      new THREE.BufferAttribute(streakPositions, 3)
    );

    const streakMat = new THREE.PointsMaterial({
      color: 0xffaa00,
      size: 0.18,
      transparent: true,
      opacity: 0.8,
      blending: THREE.AdditiveBlending,
    });
    const streakParticles = new THREE.Points(streakGeo, streakMat);
    tunnelGroup.add(streakParticles);

    // Ambient Starfield Embers
    const starCount = 350;
    const starGeo = new THREE.BufferGeometry();
    const starPositions = new Float32Array(starCount * 3);
    for (let i = 0; i < starCount; i++) {
      starPositions[i * 3] = (Math.random() - 0.5) * 80;
      starPositions[i * 3 + 1] = (Math.random() - 0.5) * 80;
      starPositions[i * 3 + 2] = (Math.random() - 0.5) * 60;
    }
    starGeo.setAttribute(
      "position",
      new THREE.BufferAttribute(starPositions, 3)
    );

    const starMat = new THREE.PointsMaterial({
      color: 0xff7700,
      size: 0.22,
      transparent: true,
      opacity: 0.7,
      blending: THREE.AdditiveBlending,
    });
    const starfield = new THREE.Points(starGeo, starMat);
    scene.add(starfield);

    // =========================================================================
    // ANIMATION & SCROLL DIVE LOOP
    // =========================================================================
    let animId: number;
    let isVisible = true;
    let time = 0;

    // Handle Resize
    const onResize = () => {
      if (!canvas) return;
      const w = window.innerWidth;
      const h = window.innerHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener("resize", onResize);

    // Intersection Observer to pause rendering when off-screen
    const observer = new IntersectionObserver(([entry]) => {
      isVisible = entry.isIntersecting;
    });
    if (containerRef.current) observer.observe(containerRef.current);

    const render = () => {
      animId = requestAnimationFrame(render);
      if (!isVisible) return;

      time += 0.016;

      // Current smooth scroll progress (0.0 to 1.0)
      const p = smoothProgress.get();

      // =====================================================================
      // 4-PHASE CAMERA ORCHESTRATION ("SWORD DIVE")
      // =====================================================================
      if (p < 0.25) {
        // --- PHASE A: INITIAL HERO (Floating breath) ---
        tunnelGroup.visible = false;
        swordGroup.visible = true;

        const floatY = Math.sin(time * 1.5) * 0.25;
        const floatRot = Math.sin(time * 0.8) * 0.04;

        swordGroup.position.set(0, floatY, 0);
        swordGroup.rotation.set(0, floatRot, 0);

        // Initial wide camera view
        camera.position.set(0, 0, 32);
        camera.lookAt(0, 0, 0);

        // Reset lights to base intensity
        solarRimLight.intensity = 4.5;
        keyLight.intensity = 2.8;

        // Gentle pulse on core light
        corePointLight.intensity = 3.0 + Math.sin(time * 3) * 0.8;
      } else if (p < 0.60) {
        // --- PHASE B: APPROACHING THE BLADE ---
        tunnelGroup.visible = false;
        swordGroup.visible = true;

        // Progress normalized to Phase B (0.0 -> 1.0)
        const t = (p - 0.25) / 0.35;

        // Seamless camera zoom directly toward the center ridge of the blade
        const camZ = THREE.MathUtils.lerp(32, 1.2, t * t);
        const camY = THREE.MathUtils.lerp(0, -2.5, t);

        camera.position.set(0, camY, camZ);
        camera.lookAt(0, camY - 0.5, 0);

        // Sword aligns precisely with the camera center with subtle angle for specular gleam
        swordGroup.position.set(0, 0, 0);
        swordGroup.rotation.set(
          THREE.MathUtils.lerp(0, 0.04, t),
          THREE.MathUtils.lerp(0, 0.12, t),
          0
        );

        // Shimmering metallic specular highlights along the blade bevels
        solarRimLight.intensity = THREE.MathUtils.lerp(4.5, 7.5, t);
        keyLight.intensity = THREE.MathUtils.lerp(2.8, 5.0, t);

        // Runic fuller channel intensifies into brilliant neon fire
        fullerMat.color.setHex(0xff7700);
      } else if (p < 0.88) {
        // --- PHASE C: ENTERING THE BLADE (THE DIVE) ---
        // Cross the blade surface into the celestial tunnel corridor!
        const t = (p - 0.60) / 0.28;

        tunnelGroup.visible = true;
        // Blade dissolves as camera passes inside
        swordGroup.visible = t < 0.25;

        // Continuous camera plunge down the corridor
        const tunnelCamY = -2.5 - t * 85;
        const camZ = THREE.MathUtils.lerp(1.2, 0.05, Math.min(1, t * 4));
        camera.position.set(0, tunnelCamY, camZ);
        camera.lookAt(0, tunnelCamY - 12, 0);

        // Animate tunnel rings & streaks speeding past camera
        tunnelRings.forEach((ring, idx) => {
          ring.rotation.z = time * 2.5 + idx * 0.25;
        });

        const positions = streakParticles.geometry.attributes.position
          .array as Float32Array;
        for (let i = 0; i < streakCount; i++) {
          positions[i * 3 + 1] += 2.2; // High speed streak motion
          if (positions[i * 3 + 1] > tunnelCamY + 45) {
            positions[i * 3 + 1] = tunnelCamY - 45;
          }
        }
        streakParticles.geometry.attributes.position.needsUpdate = true;
      } else {
        // --- PHASE D: EMERGING INTO ASTRA CONCLAVE ---
        // Seamless exit handoff to the Genesis section
        tunnelGroup.visible = false;
        swordGroup.visible = false;
      }

      // Rotate ambient stardust
      starfield.rotation.y = time * 0.05;

      renderer.render(scene, camera);
    };

    render();

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener("resize", onResize);
      observer.disconnect();
      renderer.dispose();
      bladeGeo.dispose();
      bladeMaterial.dispose();
      fullerGeo.dispose();
      fullerMat.dispose();
      guardWingGeo.dispose();
      guardMat.dispose();
      gripGeo.dispose();
      gripMat.dispose();
      wireGeo.dispose();
      wireMat.dispose();
      pommelGeo.dispose();
      pommelMat.dispose();
      streakGeo.dispose();
      streakMat.dispose();
      starGeo.dispose();
      starMat.dispose();
    };
  }, [smoothProgress, reducedMotion]);

  const handleScrollToGenesis = () => {
    if (onEnterArenas) {
      onEnterArenas();
      return;
    }
    const el =
      document.getElementById("genesis-story") ||
      document.getElementById("programs");
    if (el) {
      el.scrollIntoView({ behavior: "smooth" });
    }
  };

  return (
    <section
      ref={containerRef}
      id="hero"
      className="relative w-full bg-[#060709] text-white select-none overflow-hidden"
      style={{ height: "320vh" }} // Extended cinematic scroll runway for sword dive
    >
      {/* STICKY 100VH CINEMATIC VIEWPORT */}
      <div className="sticky top-0 h-[100svh] w-full overflow-hidden flex flex-col justify-between p-4 sm:p-8 z-10 pointer-events-none">
        {/* 3D WebGL Canvas Layer (Sticks with 100svh viewport) */}
        <div className="absolute inset-0 pointer-events-none z-0">
          <canvas ref={canvasRef} className="w-full h-full" />
          <div className="absolute inset-0 bg-[radial-gradient(ellipse_75%_55%_at_50%_40%,rgba(255,85,0,0.14),transparent_70%)]" />
        </div>

        {/* FLASH TRANSITION OVERLAY (Emergence from blade interior into ASTRA universe) */}
        <motion.div
          style={{ opacity: tunnelFlashOpacity }}
          className="absolute inset-0 pointer-events-none z-40 bg-gradient-to-b from-fest-accent/40 via-amber-300/30 to-black backdrop-blur-md"
        />
        {/* ========================================================= */}
        {/* TOP HUD BAR: CAMPUS IDENTITY & TATHVA GPS HUD             */}
        {/* ========================================================= */}
        <motion.div
          style={{ opacity: hudOpacity }}
          className="relative z-30 w-full flex items-start justify-between font-mono text-[10px] sm:text-xs pt-16 sm:pt-14 pointer-events-auto"
        >
          {/* Top Left: Campus Pill */}
          <div className="flex flex-col gap-1">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full border border-white/10 bg-black/60 backdrop-blur-md shadow-lg">
              <span className="w-1.5 h-1.5 rounded-full bg-fest-accent animate-ping" />
              <span className="tracking-[0.2em] text-zinc-300 uppercase font-bold text-[9px] sm:text-[11px]">
                DON BOSCO COLLEGE MAMPETTA
              </span>
            </div>
            <span className="text-zinc-500 text-[9px] tracking-widest pl-1 uppercase hidden sm:block">
              ONE-DAY NATIONAL INTER-COLLEGIATE CONCLAVE
            </span>
          </div>

          {/* Top Right: GPS Coordinates HUD Ring */}
          <div className="flex items-center gap-3 text-right">
            <div className="flex flex-col items-end leading-tight text-zinc-400">
              <span className="text-fest-accent font-bold tracking-widest font-mono">
                {FEST_CONFIG.college.coordinates.lat}
              </span>
              <span className="tracking-widest font-mono">
                {FEST_CONFIG.college.coordinates.lng}
              </span>
              <span className="text-[8px] text-zinc-500 uppercase tracking-widest">
                KOZHIKODE, KERALA
              </span>
            </div>

            <motion.div
              style={{ rotate: compassRotate }}
              className="relative w-9 h-9 sm:w-11 sm:h-11 rounded-full border border-fest-accent/40 flex items-center justify-center p-1 bg-fest-accent/[0.06] backdrop-blur-sm shadow-[0_0_15px_rgba(255,85,0,0.2)]"
            >
              <div className="w-full h-full rounded-full border border-dashed border-white/30 flex items-center justify-center">
                <Compass className="w-4 h-4 text-fest-accent" />
              </div>
            </motion.div>
          </div>
        </motion.div>

        {/* ========================================================= */}
        {/* CENTERPIECE: MONUMENTAL ASTRA TITLE BEHIND 3D SWORD       */}
        {/* ========================================================= */}
        <div className="relative flex-1 flex flex-col items-center justify-center text-center pointer-events-none">
          <motion.div
            style={{
              opacity: titleOpacity,
              scale: titleScale,
              y: titleY,
            }}
            className="flex flex-col items-center justify-center"
          >
            {/* Thematic Pre-title */}
            <div className="flex items-center gap-2 mb-2 font-mono text-[10px] sm:text-xs text-fest-accent font-bold">
              <span className="w-1.5 h-1.5 rounded-full bg-fest-accent animate-pulse" />
              <span className="tracking-[0.3em] uppercase">
                THE CELESTIAL WEAPON CONCLAVE
              </span>
              <span className="w-1.5 h-1.5 rounded-full bg-fest-accent animate-pulse" />
            </div>

            {/* Monumental Headline */}
            <div className="overflow-hidden flex items-center justify-center">
              {"ASTRA".split("").map((letter, idx) => (
                <span
                  key={idx}
                  className="font-bebas text-[28vw] sm:text-[22vw] md:text-[17rem] tracking-tight leading-[0.78] text-white inline-block drop-shadow-[0_20px_50px_rgba(0,0,0,0.95)]"
                  style={{
                    textShadow:
                      "0 0 50px rgba(255,85,0,0.5), 0 10px 40px rgba(0,0,0,0.95)",
                  }}
                >
                  {letter}
                </span>
              ))}
            </div>

            {/* Subhead Badge */}
            <div className="inline-flex flex-wrap items-center justify-center gap-2 sm:gap-3 mt-3 px-4 py-1.5 rounded-full bg-black/80 backdrop-blur-md border border-white/10 font-mono text-xs sm:text-sm shadow-xl">
              <span className="px-2.5 py-0.5 rounded bg-fest-accent text-black font-black tracking-widest uppercase shadow-[0_0_15px_rgba(255,85,0,0.5)] text-[10px] sm:text-xs">
                EDITION 2K27
              </span>
              <span className="text-white/20 hidden sm:inline">•</span>
              <span className="text-zinc-200 tracking-[0.2em] uppercase font-bold text-[10px] sm:text-xs">
                FEB 20, 2027 // 1 DAY CONCLAVE
              </span>
            </div>

            {/* Tagline */}
            <p className="max-w-md sm:max-w-xl text-xs sm:text-sm text-zinc-300 font-sans mt-3 px-4 py-1.5 rounded-2xl bg-black/60 backdrop-blur-sm border border-white/5 leading-relaxed font-normal shadow-lg">
              Where intellect, glamour, code, and corporate leadership unite. 15 competitive battlegrounds hosted at Don Bosco College Mampetta.
            </p>
          </motion.div>
        </div>

        {/* ========================================================= */}
        {/* BOTTOM CONTROLS: ACTION BUTTONS & DIVE INSTRUCTION        */}
        {/* ========================================================= */}
        <motion.div
          style={{ opacity: bottomControlsOpacity }}
          className="relative z-30 w-full flex flex-col sm:flex-row items-center justify-between gap-4 font-mono text-xs pb-2 pointer-events-auto"
        >
          {/* Action Triggers */}
          <div className="flex items-center gap-3 w-full sm:w-auto">
            <button
              onClick={handleScrollToGenesis}
              className="group py-3 px-5 rounded-xl border border-fest-accent/60 bg-fest-accent/15 hover:bg-fest-accent hover:text-black text-white font-mono font-bold text-xs uppercase tracking-widest flex items-center gap-2.5 transition-all duration-300 shadow-[0_0_24px_rgba(255,85,0,0.25)] active:scale-95"
            >
              <span className="text-fest-accent group-hover:text-black transition-colors font-mono font-black">[</span>
              <span>ENTER THE ARENAS</span>
              <ArrowDown className="w-3.5 h-3.5 group-hover:translate-y-0.5 transition-transform stroke-[3]" />
              <span className="text-fest-accent group-hover:text-black transition-colors font-mono font-black">]</span>
            </button>

            {onOpenRegister ? (
              <button
                onClick={onOpenRegister}
                className="py-3 px-5 rounded-xl bg-fest-accent hover:bg-fest-accentHover text-black font-mono font-black text-xs uppercase tracking-widest flex items-center gap-1.5 transition-all shadow-[0_4px_24px_rgba(255,85,0,0.4)] active:scale-95"
              >
                <span>REGISTER NOW</span>
                <ArrowUpRight className="w-3.5 h-3.5 stroke-[3]" />
              </button>
            ) : (
              <Link
                href="/register"
                className="py-3 px-5 rounded-xl bg-fest-accent hover:bg-fest-accentHover text-black font-mono font-black text-xs uppercase tracking-widest flex items-center gap-1.5 transition-all shadow-[0_4px_24px_rgba(255,85,0,0.4)] active:scale-95"
              >
                <span>REGISTER NOW</span>
                <ArrowUpRight className="w-3.5 h-3.5 stroke-[3]" />
              </Link>
            )}
          </div>

          {/* Center: Scroll Instruction */}
          <div className="hidden md:flex items-center gap-2 text-zinc-400 text-[10px] tracking-widest uppercase bg-black/60 px-3.5 py-1.5 rounded-full border border-white/10">
            <span className="w-1.5 h-1.5 rounded-full bg-fest-accent animate-ping" />
            <span>SCROLL TO DIVE INTO THE WEAPON</span>
          </div>

          {/* Quick Stats Ticker */}
          <div className="flex items-center gap-3 text-[11px] text-zinc-400">
            <span className="text-fest-accent font-bold">15 BATTLEGROUNDS</span>
            <span className="text-white/20">•</span>
            <span>1 EPIC DAY</span>
            <span className="text-white/20">•</span>
            <a
              href={FEST_CONFIG.leadCoordinator.whatsappUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="text-fest-accent hover:underline"
            >
              HOTLINE: {FEST_CONFIG.leadCoordinator.phone}
            </a>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
