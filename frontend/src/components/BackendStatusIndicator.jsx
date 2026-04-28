import React, { useState, useEffect } from 'react';
import axios from 'axios';

const BackendStatusIndicator = () => {
  const [status, setStatus] = useState('checking'); // 'checking', 'online', 'offline'
  
  useEffect(() => {
    // Only ping Render backend to check its status, skipping localhost
    const checkStatus = async () => {
      try {
        const renderUrl = import.meta.env.VITE_RENDER_API_URL || 'https://nutriplot-ai-tj6g.onrender.com/api/v1';
        await axios.get(`${renderUrl}/health`);
        setStatus('online');
      } catch (error) {
        setStatus('offline');
      }
    };
    
    // Initial check
    checkStatus();
    
    // Check every 30 seconds
    const interval = setInterval(checkStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="fixed bottom-4 right-4 flex items-center bg-white shadow-lg rounded-full px-3 py-1.5 border border-slate-200 z-50 text-xs font-medium font-sans">
      <div 
        className={`w-2.5 h-2.5 rounded-full mr-2 ${
          status === 'online' ? 'bg-green-500 shadow-[0_0_5px_#22c55e]' : 
          status === 'checking' ? 'bg-yellow-400 animate-pulse' : 
          'bg-red-500'
        }`}
      ></div>
      <span className="text-slate-700">
        {status === 'online' ? 'Backend Online' : 
         status === 'checking' ? 'Waking Backend...' : 
         'Backend Offline'}
      </span>
    </div>
  );
};

export default BackendStatusIndicator;
