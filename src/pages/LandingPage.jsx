import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import BackgroundMusic from '../components/BackgroundMusic';

export default function LandingPage() {
  const navigate = useNavigate();

  const handleStartChat = (e) => {
    e.preventDefault();
    navigate('/chat');
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center relative overflow-hidden bg-royal-950">
      
      {/* Homepage Background Music */}
      <BackgroundMusic />
      
      <div className="absolute inset-0 z-0">
        <img 
          src="/assets/krishna_bg.png" 
          alt="Krishna Spiritual Background" 
          className="w-full h-full object-cover opacity-60"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-royal-950 via-transparent to-royal-950/50" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[100vw] h-[100vw] bg-royal-400/10 rounded-full blur-[120px] animate-pulse" />
      </div>

      <div className="relative z-10 flex flex-col items-center justify-center w-full max-w-lg px-6 mx-auto text-center">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 1.2, ease: "easeOut" }}
          className="mb-12"
        >
          <h1 className="font-heading text-6xl md:text-8xl font-bold tracking-tight text-white mb-6 drop-shadow-2xl">
            Hey Parth
          </h1>
          <div className="relative inline-block px-8 py-3">
            <div className="absolute inset-0 bg-royal-950/40 blur-xl rounded-full" />
            <p className="relative z-10 font-sans text-saffron-200 text-xl md:text-2xl font-light tracking-wide leading-relaxed max-w-md mx-auto">
              Guidance for life through the eternal wisdom of the Bhagavad Gita
            </p>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.5, ease: "easeOut" }}
          className="w-full flex flex-col items-center"
        >
          <motion.button
            onClick={handleStartChat}
            whileHover={{ scale: 1.05, boxShadow: "0 0 30px rgba(245, 158, 11, 0.4)" }}
            whileTap={{ scale: 0.95 }}
            className="group relative px-12 py-5 bg-gradient-to-r from-saffron-600 to-saffron-500 rounded-full overflow-hidden shadow-2xl transition-all duration-300"
          >
            <div className="absolute inset-0 bg-white/20 opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
            <span className="relative z-10 font-heading text-2xl font-bold text-white tracking-widest uppercase">
              Talk to Krishna
            </span>
          </motion.button>
          
          <p className="mt-8 text-saffron-300/60 font-sans text-sm tracking-widest uppercase font-medium">
            Begin your journey of self-reflection
          </p>
        </motion.div>
      </div>
      
      {/* Decorative Elements to prevent layout shift */}
      <div className="absolute bottom-0 w-full h-32 bg-gradient-to-t from-royal-950 to-transparent z-1" />
    </div>
  );
}
