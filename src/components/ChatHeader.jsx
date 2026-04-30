import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ChevronLeft } from 'lucide-react';

export default function ChatHeader() {
  const navigate = useNavigate();

  return (
    <header className="sticky top-0 z-50 w-full bg-royal-950/40 backdrop-blur-xl border-b border-white/5 py-4 px-6 flex items-center justify-between shadow-2xl">
      <div className="flex items-center gap-4">
        <motion.button
          whileHover={{ x: -2, backgroundColor: 'rgba(255, 255, 255, 0.05)' }}
          whileTap={{ scale: 0.95 }}
          onClick={() => navigate('/')}
          className="p-2 rounded-full text-saffron-400/80 transition-all border border-white/5"
        >
          <ChevronLeft size={24} />
        </motion.button>
        
        <div className="flex flex-col">
          <h1 className="font-heading text-xl font-bold text-white tracking-wide">
            Krishna
          </h1>
          <div className="flex items-center gap-2">
            <div className="w-1.5 h-1.5 bg-saffron-500 rounded-full animate-pulse shadow-[0_0_8px_rgba(245,158,11,0.8)]" />
            <span className="text-[10px] uppercase tracking-[0.2em] text-saffron-200/50 font-bold">
              Your eternal guide
            </span>
          </div>
        </div>
      </div>

      <div className="hidden md:block">
        <div className="px-4 py-1.5 rounded-full bg-saffron-500/10 border border-saffron-500/20">
          <span className="text-[10px] uppercase tracking-widest text-saffron-400 font-bold">
            Divine Presence
          </span>
        </div>
      </div>
    </header>
  );
}
