import { Canvas } from '@react-three/fiber';
import { OrbitControls, Environment, Float } from '@react-three/drei';
import { Card3D } from './Card3D';
import { Suspense } from 'react';

export function FeaturesScene() {
  const positions = [
    [-2, 0.5, 0],
    [0, 0, 0],
    [2, -0.5, 0]
  ];

  const colors = ["#16a34a", "#22c55e", "#15803d"];

  return (
    <div className="w-full h-[400px] md:h-[500px]">
      <Canvas
        camera={{ position: [0, 0, 5], fov: 45 }}
      >
        <Suspense fallback={null}>
          <ambientLight intensity={0.6} />
          <directionalLight position={[10, 10, 5]} intensity={1.5} />
          <pointLight position={[-10, -10, -5]} intensity={0.5} color="#16a34a" />
          
          <Environment preset="city" />
          
          {positions.map((pos, index) => (
            <Float
              key={index}
              speed={1.5 + index * 0.2}
              rotationIntensity={0.3}
              floatIntensity={0.4}
            >
              <Card3D position={pos} color={colors[index]} />
            </Float>
          ))}
          
          <OrbitControls 
            enableZoom={false}
            autoRotate 
            autoRotateSpeed={1}
            enablePan={false}
            minPolarAngle={Math.PI / 3}
            maxPolarAngle={Math.PI / 1.5}
          />
        </Suspense>
      </Canvas>
    </div>
  );
}
