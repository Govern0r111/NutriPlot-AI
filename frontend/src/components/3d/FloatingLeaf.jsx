import { useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import { RoundedBox } from '@react-three/drei';

export function FloatingLeaf({ position = [0, 0, 0] }) {
  const meshRef = useRef();
  
  useFrame((state) => {
    const t = state.clock.getElapsedTime();
    meshRef.current.rotation.x = Math.sin(t / 2) * 0.2;
    meshRef.current.rotation.y = Math.sin(t / 3) * 0.3 + t * 0.1;
    meshRef.current.position.y = position[1] + Math.sin(t) * 0.1;
  });

  return (
    <group ref={meshRef} position={position}>
      {/* Leaf shape */}
      <mesh rotation={[0, 0, 0]}>
        <sphereGeometry args={[0.5, 32, 32]} />
        <meshStandardMaterial 
          color="#16a34a" 
          roughness={0.3}
          metalness={0.1}
          emissive="#16a34a"
          emissiveIntensity={0.1}
        />
      </mesh>
      
      {/* Stem */}
      <mesh position={[0, -0.3, 0]}>
        <cylinderGeometry args={[0.05, 0.05, 0.4, 8]} />
        <meshStandardMaterial 
          color="#15803d" 
          roughness={0.4}
        />
      </mesh>
      
      {/* Small leaves */}
      {[0, 1, 2].map((i) => (
        <mesh 
          key={i}
          position={[
            Math.cos(i * 2.1) * 0.3,
            Math.sin(i * 2.1) * 0.3,
            0
          ]}
          rotation={[0, 0, i * 0.5]}
        >
          <boxGeometry args={[0.2, 0.3, 0.05]} />
          <meshStandardMaterial 
            color="#22c55e" 
            roughness={0.3}
          />
        </mesh>
      ))}
    </group>
  );
}
