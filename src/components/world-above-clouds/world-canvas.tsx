"use client";

import { useEffect, useRef, useState } from "react";
import * as THREE from "three";
import { CSS2DRenderer, CSS2DObject } from "three/examples/jsm/renderers/CSS2DRenderer.js";
import { createWorldAboveClouds, WorldSceneHandles } from "./world-scene";
import { sampleCameraPose, sampleCameraTimeline, stopIndexAt, TOUR_STOPS } from "./scroll-camera-timeline";

interface WorldCanvasProps {
  /** Called when a program beacon, label or building is clicked. */
  onSelectProgram?: (programId: string) => void;
  onLoadingProgress?: (progress: number) => void;
  onModelLoaded?: () => void;
}

/** Clicking a building flies to the first program held there. */
const BUILDING_BY_ARCH: [string, string][] = [
  ["art_culture", "art"],
  ["astra_memories", "memories"],
  ["summit_citadel", "citadel"],
  ["grand_plaza", "plaza"],
  ["dance_arena", "dance"],
  ["gaming_arena", "gaming"],
  ["entrance_gateway", "entrance"],
  ["music_zone", "music"],
  ["photography_terrace", "photography"],
  ["tech_coding", "tech"],
];

function hasWebGL(): boolean {
  try {
    const c = document.createElement("canvas");
    return !!(c.getContext("webgl2") || c.getContext("webgl"));
  } catch {
    return false;
  }
}

function scrollProgress(): number {
  const scrollY = window.scrollY || document.documentElement.scrollTop;
  const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
  return Math.min(1, Math.max(0, scrollY / maxScroll));
}

export function WorldCanvas({ onSelectProgram, onLoadingProgress, onModelLoaded }: WorldCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [failed, setFailed] = useState(false);

  // Stable callback refs so the Three.js scene never re-initialises on render
  const onSelectProgramRef = useRef(onSelectProgram);
  onSelectProgramRef.current = onSelectProgram;
  const onLoadingProgressRef = useRef(onLoadingProgress);
  onLoadingProgressRef.current = onLoadingProgress;
  const onModelLoadedRef = useRef(onModelLoaded);
  onModelLoadedRef.current = onModelLoaded;

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    if (!hasWebGL()) {
      setFailed(true);
      onModelLoadedRef.current?.();
      return;
    }

    let handles: WorldSceneHandles;
    try {
      handles = createWorldAboveClouds(container, {
        onProgress: (p) => onLoadingProgressRef.current?.(p),
        onLoaded: () => onModelLoadedRef.current?.(),
        onError: (e) => {
          console.error("Error loading model:", e);
          onModelLoadedRef.current?.();
        },
      });
    } catch (e) {
      console.error("3D scene could not start:", e);
      setFailed(true);
      onModelLoadedRef.current?.();
      return;
    }
    const { camera, renderer, scene } = handles;

    // -------------------------------------------------------------------------
    // Floating program labels (HTML, so they stay sharp and clickable)
    // -------------------------------------------------------------------------
    const labelRenderer = new CSS2DRenderer();
    labelRenderer.setSize(container.clientWidth, container.clientHeight);
    const labelLayer = labelRenderer.domElement;
    labelLayer.style.position = "absolute";
    labelLayer.style.inset = "0";
    labelLayer.style.pointerEvents = "none";
    labelLayer.style.zIndex = "1";
    container.appendChild(labelLayer);

    const groupSeen: Record<string, number> = {};
    const labels = TOUR_STOPS.map((stop) => {
      const g = stop.building ?? stop.programId;
      const j = (groupSeen[g] = (groupSeen[g] ?? -1) + 1);
      const el = document.createElement("button");
      el.type = "button";
      el.className = "astra-pin";
      el.setAttribute("aria-label", `Go to program ${stop.index}: ${stop.name}`);
      const num = document.createElement("span");
      num.className = "astra-pin__num";
      num.textContent = String(stop.index).padStart(2, "0");
      const name = document.createElement("span");
      name.className = "astra-pin__name";
      name.textContent = stop.name;
      el.append(num, name);
      el.addEventListener("click", (e) => {
        e.stopPropagation();
        onSelectProgramRef.current?.(stop.programId);
      });
      const obj = new CSS2DObject(el);
      obj.position.copy(stop.labelPosition).add(new THREE.Vector3(0, 24 + j * 13, 0));
      scene.add(obj);
      return { el, obj, state: "" };
    });

    // -------------------------------------------------------------------------
    // Click on a beacon or a building -> fly to that program
    // -------------------------------------------------------------------------
    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();
    const handleClick = (e: MouseEvent) => {
      const rect = renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(mouse, camera);
      const hit = raycaster.intersectObjects(handles.interactiveMeshes, true)[0];
      if (!hit) return;
      let obj: THREE.Object3D | null = hit.object;
      while (obj) {
        if (obj.userData?.waypointId) {
          onSelectProgramRef.current?.(obj.userData.waypointId);
          return;
        }
        const n = obj.name.toLowerCase();
        if (n.startsWith("arch_")) {
          const b = BUILDING_BY_ARCH.find(([key]) => n.includes(key))?.[1];
          const stop = b ? TOUR_STOPS.find((s) => s.building === b) : undefined;
          if (stop) onSelectProgramRef.current?.(stop.programId);
          return;
        }
        obj = obj.parent;
      }
    };
    const domElement = renderer.domElement;
    domElement.addEventListener("click", handleClick);

    const handleResize = () => {
      const w = container.clientWidth;
      const h = container.clientHeight;
      handles.resize(w, h);
      labelRenderer.setSize(w, h);
    };
    window.addEventListener("resize", handleResize);

    // -------------------------------------------------------------------------
    // Render loop
    // -------------------------------------------------------------------------
    const currentPos = new THREE.Vector3();
    const currentLook = new THREE.Vector3();
    const targetPos = new THREE.Vector3();
    const targetLook = new THREE.Vector3();
    sampleCameraPose(scrollProgress(), currentPos, currentLook);

    let lastTime = performance.now();
    let animId = 0;
    let activeIdx = -2;
    let viewShiftX = 0;
    let viewShiftY = 0;

    // Adaptive resolution: lower the pixel ratio when frames get slow, raise it when there is headroom
    let pixelRatio = handles.maxPixelRatio;
    let frameAccum = 0;
    let frameCount = 0;
    let goodWindows = 0;
    const startTime = performance.now();

    const animate = () => {
      animId = requestAnimationFrame(animate);
      const now = performance.now();
      const rawDelta = (now - lastTime) / 1000;
      const delta = Math.min(0.1, rawDelta);
      lastTime = now;

      const p = scrollProgress();
      sampleCameraPose(p, targetPos, targetLook);

      // Frame-rate independent smoothing (same feel at 30, 60 or 120 fps)
      const k = 1 - Math.exp(-5.5 * delta);
      currentPos.lerp(targetPos, k);
      currentLook.lerp(targetLook, k);
      camera.position.copy(currentPos);
      camera.lookAt(currentLook);

      // Keep the program's building clear of the info card: shift the view to the right on wide
      // screens (card on the left) and downwards on narrow screens (card at the top).
      const cardShown = p >= 0.03 && sampleCameraTimeline(p).isAtBuilding;
      const vw = container.clientWidth;
      const vh = container.clientHeight;
      const wide = vw >= 640;
      // The card sits at the top: right of it on wide screens, below it on phones
      const wantX = cardShown && wide ? 0.16 : 0;
      const wantY = cardShown ? (wide ? -0.05 : -0.16) : 0;
      viewShiftX += (wantX - viewShiftX) * k;
      viewShiftY += (wantY - viewShiftY) * k;
      if (Math.abs(viewShiftX) > 0.0005 || Math.abs(viewShiftY) > 0.0005) {
        camera.setViewOffset(vw, vh, -viewShiftX * vw, viewShiftY * vh, vw, vh);
      } else if (camera.view) {
        camera.clearViewOffset();
      }

      const idx = stopIndexAt(p);
      if (idx !== activeIdx) {
        activeIdx = idx;
        handles.setActiveProgram(idx >= 0 ? TOUR_STOPS[idx].programId : null);
      }

      handles.update(delta, now * 0.001);

      // Labels: current program highlighted, far ones shrink to their number
      for (let i = 0; i < labels.length; i++) {
        const l = labels[i];
        const dist = camera.position.distanceTo(l.obj.position);
        const state =
          p < 0.03 ? "hidden" : i === idx ? "active" : dist < 520 ? "near" : dist < 1800 ? "far" : "hidden";
        if (state !== l.state) {
          l.state = state;
          l.el.className = `astra-pin astra-pin--${state}`;
        }
      }
      labelRenderer.render(scene, camera);

      if (now - startTime > 4000 && rawDelta < 0.5) {
        frameAccum += rawDelta;
        frameCount++;
        if (frameCount >= 45) {
          const avg = frameAccum / frameCount;
          frameAccum = 0;
          frameCount = 0;
          if (avg > 1 / 40 && pixelRatio > handles.minPixelRatio) {
            pixelRatio = Math.max(handles.minPixelRatio, pixelRatio - 0.15);
            handles.setPixelRatio(pixelRatio);
            goodWindows = 0;
          } else if (avg < 1 / 57 && pixelRatio < handles.maxPixelRatio) {
            if (++goodWindows >= 3) {
              pixelRatio = Math.min(handles.maxPixelRatio, pixelRatio + 0.1);
              handles.setPixelRatio(pixelRatio);
              goodWindows = 0;
            }
          } else {
            goodWindows = 0;
          }
        }
      }
    };
    animate();

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener("resize", handleResize);
      domElement.removeEventListener("click", handleClick);
      labels.forEach((l) => scene.remove(l.obj));
      if (labelLayer.parentElement) labelLayer.parentElement.removeChild(labelLayer);
      handles.cleanup();
    };
  }, []);

  if (failed) {
    return (
      <div className="fixed inset-0 w-full h-full bg-gradient-to-b from-[#3f86d8] via-[#9cc6ec] to-[#f4dcc0]">
        <p className="absolute top-24 left-1/2 -translate-x-1/2 w-full max-w-sm text-center text-xs text-slate-900/70 px-4">
          This device can&apos;t show the 3D world, but you can still scroll through every program and open
          the full list.
        </p>
      </div>
    );
  }

  return <div ref={containerRef} className="fixed inset-0 w-full h-full pointer-events-auto select-none" />;
}
