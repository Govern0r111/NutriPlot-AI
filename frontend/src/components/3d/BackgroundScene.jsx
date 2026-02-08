import { Canvas } from '@react-three/fiber';
import { OrbitControls, Environment, Sparkles } from '@react-three/drei';
import { BackgroundSphere } from './BackgroundSphere';
import { Suspense } from 'react';

export function BackgroundScene() {
  return (
    <div className="absolute inset-0 -z-10 opacity-30">
      <Canvas
        camera={{ position: [0, 0, 8], fov: 50 }}
      >
        <Suspense fallback={null}>
          <ambientLight intensity={0.5} />
          <pointLight position={[10, 10, 10]} intensity={1} color="#16a34a" />
          <Environment preset="sunset" />
          
          <Sparkles 
            count={50} 
            scale={15} 
            size={1.5} 
            speed={0.2}
            color="#22c55e"
            opacity={0.4}
          />
          
          <BackgroundSphere position={[-3, 2, -5]} />
          <BackgroundSphere position={[3, -2, -8]} />
          <BackgroundSphere position={[0, 0, -10]} />
          
          <OrbitControls 
            enableZoom={false} 
            autoRotate 
            autoRotateSpeed={0.5}
            enablePan={false}
          />
        </Suspense>
      </Canvas>
    </div>
  );
}
