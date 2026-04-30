import React, { useState } from 'react';
import { Send } from 'lucide-react';
import { motion } from 'framer-motion';

export default function ChatInput({ onSendMessage, isLoading }) {
  const [text, setText] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (text.trim() && !isLoading) {
      onSendMessage(text);
      setText('');
    }
  };

  return (
    <div className="bg-gradient-to-t from-royal-950 via-royal-950/95 to-transparent pt-10 pb-8 px-4 md:px-6">
      <form 
        onSubmit={handleSubmit}
        className="relative flex items-center max-w-3xl mx-auto gap-3 p-1.5 bg-white/5 backdrop-blur-3xl border border-white/10 rounded-full shadow-[0_20px_50px_rgba(0,0,0,0.5)] transition-all duration-500 focus-within:border-saffron-500/40 focus-within:shadow-[0_0_30px_rgba(245,158,11,0.15)]"
      >
        <input
          type="text"
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Share what is in your heart, Parth..."
          disabled={isLoading}
          className="flex-1 bg-transparent px-6 py-4 text-white placeholder-white/20 focus:outline-none text-lg font-light tracking-wide"
        />
        
        <motion.button
          type="submit"
          whileHover={{ scale: 1.05, backgroundColor: 'rgba(245, 158, 11, 0.9)' }}
          whileTap={{ scale: 0.95 }}
          disabled={!text.trim() || isLoading}
          className={`p-4 rounded-full flex items-center justify-center transition-all duration-300 ${
            text.trim() && !isLoading
              ? 'bg-saffron-500 text-white shadow-[0_0_20px_rgba(245,158,11,0.4)]'
              : 'bg-white/5 text-white/10'
          }`}
        >
          <Send size={22} className={text.trim() && !isLoading ? 'animate-pulse' : ''} />
        </motion.button>
      </form>
    </div>
  );
}
