import { Canvas } from '@react-three/fiber';
import { OrbitControls, Environment, Float, Sparkles } from '@react-three/drei';
import { FloatingLeaf } from './FloatingLeaf';
import { Suspense } from 'react';

export function Scene3D({ className = "" }) {
  return (
    <div className={className}>
      <Canvas
        camera={{ position: [0, 0, 5], fov: 45 }}
        style={{ background: 'transparent' }}
      >
        <Suspense fallback={null}>
          {/* Lighting */}
          <ambientLight intensity={0.5} />
          <directionalLight position={[10, 10, 5]} intensity={1} />
          <pointLight position={[-10, -10, -5]} intensity={0.5} color="#16a34a" />
          
          {/* Environment for reflections */}
          <Environment preset="sunset" />
          
          {/* Floating particles */}
          <Sparkles 
            count={30} 
            scale={5} 
            size={2} 
            speed={0.3}
            color="#22c55e"
          />
          
          {/* Floating leaf */}
          <Float
            speed={1.5}
            rotationIntensity={0.5}
            floatIntensity={0.5}
          >
            <FloatingLeaf position={[0, 0, 0]} />
          </Float>
          
          {/* OrbitControls for smooth rotation */}
          <OrbitControls 
            enableZoom={false} 
            autoRotate 
            autoRotateSpeed={2}
            enablePan={false}
          />
        </Suspense>
      </Canvas>
    </div>
  );
}
