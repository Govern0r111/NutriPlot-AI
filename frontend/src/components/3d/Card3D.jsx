import { useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { RoundedBox, Text } from '@react-three/drei';

export function Card3D({ position, icon, color = "#16a34a" }) {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);
  
  useFrame((state) => {
    const t = state.clock.getElapsedTime();
    if (hovered) {
      meshRef.current.rotation.y = Math.sin(t * 2) * 0.1;
      meshRef.current.position.z = Math.sin(t * 3) * 0.1;
    } else {
      meshRef.current.rotation.y = Math.sin(t + position[0]) * 0.05;
      meshRef.current.position.z = Math.sin(t + position[0]) * 0.05;
    }
  });

  return (
    <group position={position}>
      <RoundedBox
        ref={meshRef}
        args={[1.2, 1.5, 0.2]}
        radius={0.1}
        smoothness={4}
        onPointerOver={() => setHovered(true)}
        onPointerOut={() => setHovered(false)}
      >
        <meshStandardMaterial 
          color={hovered ? color : "#ffffff"}
          roughness={0.3}
          metalness={0.1}
          emissive={color}
          emissiveIntensity={hovered ? 0.3 : 0.05}
        />
      </RoundedBox>
      
      {/* Icon representation */}
      <mesh position={[0, 0, 0.15]}>
        <sphereGeometry args={[0.2, 16, 16]} />
        <meshStandardMaterial 
          color={color}
          roughness={0.2}
          metalness={0.3}
        />
      </mesh>
    </group>
  );
}
