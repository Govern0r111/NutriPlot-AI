import { useRef, useMemo } from 'react';
import { useFrame } from '@react-three/fiber';
import { RoundedBox } from '@react-three/drei';
import * as THREE from 'three';

export function FloatingLeaf({ position = [0, 0, 0] }) {
  const meshRef = useRef();
  
  // Create a proper leaf shape
  const leafShape = useMemo(() => {
    const shape = new THREE.Shape();
    // Start at bottom tip
    shape.moveTo(0, -0.6);
    // Right curve up to the top tip
    shape.quadraticCurveTo(0.6, 0.2, 0, 1.2);
    // Left curve down to the bottom tip
    shape.quadraticCurveTo(-0.6, 0.2, 0, -0.6);
    return shape;
  }, []);
  
  const extrudeSettings = useMemo(() => ({
    depth: 0.1,
    bevelEnabled: true,
    bevelSegments: 3,
    steps: 1,
    bevelSize: 0.05,
    bevelThickness: 0.05
  }), []);

  useFrame((state) => {
    const t = state.clock.getElapsedTime();
    meshRef.current.rotation.x = Math.sin(t / 2) * 0.2;
    meshRef.current.rotation.y = Math.sin(t / 3) * 0.3 + t * 0.1;
    meshRef.current.position.y = position[1] + Math.sin(t) * 0.1;
  });

  return (
    <group ref={meshRef} position={position} scale={[0.8, 0.8, 0.8]}>
      {/* Main Leaf blade */}
      <mesh position={[0, -0.2, 0]}>
        <extrudeGeometry args={[leafShape, extrudeSettings]} />
        <meshStandardMaterial 
          color="#16a34a" 
          roughness={0.3}
          metalness={0.1}
          emissive="#16a34a"
          emissiveIntensity={0.1}
        />
      </mesh>
      
      {/* Central vein / Stem trailing up */}
      <mesh position={[0, 0.1, 0.05]}>
        <cylinderGeometry args={[0.02, 0.06, 1.8, 8]} />
        <meshStandardMaterial 
          color="#15803d" 
          roughness={0.4}
        />
      </mesh>
    </group>
  );
}
