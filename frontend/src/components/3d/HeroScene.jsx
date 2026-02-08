import { Suspense } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, PerspectiveCamera, Environment } from '@react-three/drei';
import { FloatingPlant, FloatingFertilizer, AnimatedSphere } from './Models';

export function HeroScene() {
  return (
    <div className="absolute inset-0 -z-10">
      <Canvas>
        <PerspectiveCamera makeDefault position={[0, 0, 8]} />
        <OrbitControls 
          enableZoom={false} 
          enablePan={false}
          autoRotate
          autoRotateSpeed={0.5}
        />
        
        <ambientLight intensity={0.5} />
        <directionalLight position={[10, 10, 5]} intensity={1} />
        <pointLight position={[-10, -10, -5]} intensity={0.5} color="#10b981" />
        
        <Suspense fallback={null}>
          <Environment preset="sunset" />
          
          <FloatingPlant position={[-2, 0, 0]} />
          <FloatingFertilizer position={[2, 0, 0]} />
          <AnimatedSphere position={[0, 2, -2]} color="#10b981" />
          <AnimatedSphere position={[3, -1, -1]} color="#22c55e" />
          <AnimatedSphere position={[-3, -1, -1]} color="#059669" />
        </Suspense>
      </Canvas>
    </div>
  );
}
