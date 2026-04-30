import React from 'react';
import { motion } from 'framer-motion';

export default function ChatMessage({ message }) {
  const isKrishna = message.sender === 'krishna';

  return (
    <motion.div
      initial={{ opacity: 0, y: 15, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ duration: 0.6, ease: "easeOut" }}
      className={`flex ${isKrishna ? 'justify-start' : 'justify-end'} mb-8 w-full group`}
    >
      <div
        className={`max-w-[85%] md:max-w-[70%] px-7 py-5 rounded-[2rem] shadow-2xl border transition-all duration-500 ${
          isKrishna
            ? 'bg-white/5 border-white/10 backdrop-blur-2xl text-white rounded-tl-none hover:bg-white/10'
            : 'bg-royal-900/40 border-saffron-500/20 text-white rounded-tr-none hover:bg-royal-900/60'
        }`}
      >
        <div className="relative z-10">
          <p className={`whitespace-pre-wrap leading-relaxed text-[16px] md:text-[18px] tracking-wide ${isKrishna ? 'font-light text-saffron-50' : 'font-normal text-white/90'}`}>
            {message.text}
          </p>
        </div>
      </div>
    </motion.div>
  );
}
