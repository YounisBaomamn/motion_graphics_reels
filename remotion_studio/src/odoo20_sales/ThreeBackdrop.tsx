import React, { useEffect, useRef } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { ODOO_PALETTE } from "./theme";

export type ThreeBackdropVariant = "commissions" | "outro";

interface ThreeBackdropProps {
  variant: ThreeBackdropVariant;
  opacity?: number;
}

interface SceneObjects {
  renderer: THREE.WebGLRenderer;
  scene: THREE.Scene;
  camera: THREE.PerspectiveCamera;
  shapes: {
    mesh: THREE.Mesh;
    basePos: [number, number, number];
    speedX: number;
    speedY: number;
    floatAmp: number;
    floatSpeed: number;
    phase: number;
  }[];
}

export const ThreeBackdrop: React.FC<ThreeBackdropProps> = ({
  variant,
  opacity = 1,
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const objectsRef = useRef<SceneObjects | null>(null);
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    let renderer: THREE.WebGLRenderer;
    try {
      renderer = new THREE.WebGLRenderer({
        canvas,
        alpha: true,
        antialias: true,
        powerPreference: "high-performance",
      });
    } catch {
      return;
    }

    renderer.setSize(width, height, false);
    renderer.setPixelRatio(1);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 100);
    camera.position.set(0, 0, 10);

    const ambient = new THREE.AmbientLight(0xffffff, variant === "outro" ? 0.9 : 1.15);
    scene.add(ambient);

    const keyLight = new THREE.DirectionalLight(0xffffff, 1.5);
    keyLight.position.set(4, 6, 8);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(
      variant === "outro" ? 0x00a09d : 0x714b67,
      1.2
    );
    rimLight.position.set(-5, -4, 4);
    scene.add(rimLight);

    const purpleMat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(ODOO_PALETTE.purple),
      roughness: 0.25,
      metalness: 0.35,
      transparent: true,
      opacity: variant === "outro" ? 0.55 : 0.28,
    });

    const tealMat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(ODOO_PALETTE.teal),
      roughness: 0.22,
      metalness: 0.4,
      transparent: true,
      opacity: variant === "outro" ? 0.6 : 0.3,
    });

    const goldCoinMat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(ODOO_PALETTE.success),
      roughness: 0.2,
      metalness: 0.55,
      transparent: true,
      opacity: 0.32,
    });

    const shapes: SceneObjects["shapes"] = [];

    if (variant === "commissions") {
      const torusGeo = new THREE.TorusGeometry(0.95, 0.22, 24, 64);
      const torusMesh = new THREE.Mesh(torusGeo, tealMat);
      scene.add(torusMesh);
      shapes.push({
        mesh: torusMesh,
        basePos: [-2.1, 3.1, -1.5],
        speedX: 0.35,
        speedY: 0.5,
        floatAmp: 0.22,
        floatSpeed: 0.9,
        phase: 0,
      });

      const coinGeo = new THREE.CylinderGeometry(0.85, 0.85, 0.2, 48);
      const coinMesh = new THREE.Mesh(coinGeo, goldCoinMat);
      scene.add(coinMesh);
      shapes.push({
        mesh: coinMesh,
        basePos: [2.2, 2.6, -1.2],
        speedX: 0.25,
        speedY: 0.65,
        floatAmp: 0.25,
        floatSpeed: 1.1,
        phase: 1.4,
      });

      const icoGeo = new THREE.IcosahedronGeometry(0.75, 0);
      const icoMesh = new THREE.Mesh(icoGeo, purpleMat);
      scene.add(icoMesh);
      shapes.push({
        mesh: icoMesh,
        basePos: [-1.8, -2.9, -2.0],
        speedX: 0.4,
        speedY: 0.3,
        floatAmp: 0.2,
        floatSpeed: 0.85,
        phase: 2.5,
      });
    } else {
      const ringGeo = new THREE.TorusGeometry(1.35, 0.2, 24, 72);
      const ringMesh = new THREE.Mesh(ringGeo, tealMat);
      scene.add(ringMesh);
      shapes.push({
        mesh: ringMesh,
        basePos: [-2.0, 2.7, -2.0],
        speedX: 0.3,
        speedY: 0.45,
        floatAmp: 0.26,
        floatSpeed: 0.8,
        phase: 0.3,
      });

      const icoGeo = new THREE.IcosahedronGeometry(0.95, 0);
      const icoMesh = new THREE.Mesh(icoGeo, purpleMat);
      scene.add(icoMesh);
      shapes.push({
        mesh: icoMesh,
        basePos: [2.1, 2.2, -1.8],
        speedX: 0.42,
        speedY: 0.32,
        floatAmp: 0.22,
        floatSpeed: 1.0,
        phase: 1.8,
      });

      const smallRingGeo = new THREE.TorusGeometry(0.85, 0.16, 20, 56);
      const smallRingMesh = new THREE.Mesh(smallRingGeo, purpleMat);
      scene.add(smallRingMesh);
      shapes.push({
        mesh: smallRingMesh,
        basePos: [1.9, -2.6, -1.6],
        speedX: 0.36,
        speedY: 0.55,
        floatAmp: 0.24,
        floatSpeed: 0.95,
        phase: 3.1,
      });
    }

    objectsRef.current = { renderer, scene, camera, shapes };

    return () => {
      shapes.forEach((s) => s.mesh.geometry.dispose());
      purpleMat.dispose();
      tealMat.dispose();
      goldCoinMat.dispose();
      renderer.dispose();
      objectsRef.current = null;
    };
  }, [variant, width, height]);

  useEffect(() => {
    const objs = objectsRef.current;
    if (!objs) return;

    const t = frame / fps;
    for (const item of objs.shapes) {
      item.mesh.rotation.x = t * item.speedX + item.phase;
      item.mesh.rotation.y = t * item.speedY + item.phase * 0.5;
      item.mesh.position.set(
        item.basePos[0],
        item.basePos[1] + Math.sin(t * item.floatSpeed + item.phase) * item.floatAmp,
        item.basePos[2]
      );
    }

    objs.renderer.render(objs.scene, objs.camera);
  }, [frame, fps]);

  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity }}>
      <canvas
        ref={canvasRef}
        width={width}
        height={height}
        style={{ width: "100%", height: "100%", display: "block" }}
      />
    </AbsoluteFill>
  );
};
