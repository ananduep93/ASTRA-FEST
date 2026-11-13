"use client";

import { useEffect, useRef, useCallback } from "react";
import * as THREE from "three";
import { createWorldAboveClouds, WorldSceneHandles } from "./world-scene";
import { VENUE_WAYPOINTS } from "./venues-config";
import { VenueWaypoint } from "./types";
import { sampleCameraTimeline } from "./scroll-camera-timeline";

interface WorldCanvasProps {
  scrollProgress?: number; // 0.0 to 1.0 (optional)
  activeWaypoint?: VenueWaypoint | null;
  onSelectWaypoint?: (wp: VenueWaypoint) => void;
  onLoadingProgress?: (progress: number) => void;
  onModelLoaded?: () => void;
}

export function WorldCanvas({
  activeWaypoint,
  onSelectWaypoint,
  onLoadingProgress,
  onModelLoaded,
}: WorldCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const handlesRef = useRef<WorldSceneHandles | null>(null);

  // Stable callback refs to ensure the Three.js scene NEVER re-initializes on render
  const onSelectWaypointRef = useRef(onSelectWaypoint);
  onSelectWaypointRef.current = onSelectWaypoint;

  const onLoadingProgressRef = useRef(onLoadingProgress);
  onLoadingProgressRef.current = onLoadingProgress;

  const onModelLoadedRef = useRef(onModelLoaded);
  onModelLoadedRef.current = onModelLoaded;

  // Current interpolated camera positions
  const currentCamPos = useRef(new THREE.Vector3(0, 580, 1150));
  const currentLookAt = useRef(new THREE.Vector3(0, 75, 0));

  // Desired target from scroll spline or selected waypoint
  const targetCamPos = useRef(new THREE.Vector3(0, 580, 1150));
  const targetLookAt = useRef(new THREE.Vector3(0, 75, 0));

  // Track if override waypoint is active
  const isWaypointOverride = useRef(false);

  // Update target when user clicks a specific waypoint
  useEffect(() => {
    if (activeWaypoint && activeWaypoint.id !== "overview") {
      targetCamPos.current.set(...activeWaypoint.cameraPosition);
      targetLookAt.current.set(...activeWaypoint.lookAt);
      isWaypointOverride.current = true;
    } else {
      isWaypointOverride.current = false;
    }
  }, [activeWaypoint]);

  // INITIALIZE THREE.JS SCENE EXACTLY ONCE ON MOUNT
  // NEVER dispose or recreate the renderer on scroll or prop change!
  useEffect(() => {
    if (!containerRef.current) return;

    const handles = createWorldAboveClouds(containerRef.current, {
      onProgress: (p) => onLoadingProgressRef.current?.(p),
      onLoaded: () => onModelLoadedRef.current?.(),
      onError: (e) => console.error("Error loading model:", e),
    });
    handlesRef.current = handles;

    // Raycasting for interactive landmarks & beacons
    const raycaster = new THREE.Raycaster();
    const mouse = new THREE.Vector2();

    const handleClick = (e: MouseEvent) => {
      const rect = handles.renderer.domElement.getBoundingClientRect();
      mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;

      raycaster.setFromCamera(mouse, handles.camera);
      const intersects = raycaster.intersectObjects(handles.interactiveMeshes, true);

      if (intersects.length > 0) {
        let obj: THREE.Object3D | null = intersects[0].object;
        while (obj && !obj.userData?.waypointId) {
          obj = obj.parent;
        }
        if (obj?.userData?.waypointId) {
          const wp = VENUE_WAYPOINTS.find((w) => w.id === obj?.userData.waypointId);
          if (wp && onSelectWaypointRef.current) {
            onSelectWaypointRef.current(wp);
          }
        }
      }
    };

    const domElement = handles.renderer.domElement;
    domElement.addEventListener("click", handleClick);

    // Resize Handler
    const handleResize = () => {
      if (!containerRef.current) return;
      const w = containerRef.current.clientWidth;
      const h = containerRef.current.clientHeight;
      handles.camera.aspect = w / h;
      handles.camera.updateProjectionMatrix();
      handles.renderer.setSize(w, h);
      handles.composer.setSize(w, h);
    };
    window.addEventListener("resize", handleResize);

    // Animation Loop (Continuous 60/120fps decoupling from React render cycles)
    let lastTime = performance.now();
    let animId: number;

    const animate = () => {
      animId = requestAnimationFrame(animate);
      const now = performance.now();
      const delta = Math.min(0.1, (now - lastTime) / 1000);
      lastTime = now;

      // Sample camera spline directly from browser scroll in RAF loop
      if (!isWaypointOverride.current) {
        const scrollY = window.scrollY || document.documentElement.scrollTop;
        const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        const p = Math.min(1, Math.max(0, scrollY / maxScroll));
        const state = sampleCameraTimeline(p);
        targetCamPos.current.copy(state.position);
        targetLookAt.current.copy(state.lookAt);
      }

      // Smooth camera interpolation towards target (60fps buttery damping)
      const lerpSpeed = isWaypointOverride.current ? 0.05 : 0.07;
      currentCamPos.current.lerp(targetCamPos.current, lerpSpeed);
      currentLookAt.current.lerp(targetLookAt.current, lerpSpeed);

      handles.camera.position.copy(currentCamPos.current);
      handles.camera.lookAt(currentLookAt.current);

      handles.update(delta, now * 0.001);
    };

    animate();

    return () => {
      cancelAnimationFrame(animId);
      window.removeEventListener("resize", handleResize);
      domElement.removeEventListener("click", handleClick);
      handles.cleanup();
    };
  }, []);

  return (
    <div
      ref={containerRef}
      className="fixed inset-0 w-full h-full pointer-events-auto select-none"
    />
  );
}
