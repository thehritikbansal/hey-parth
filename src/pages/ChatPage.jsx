import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import ChatHeader from '../components/ChatHeader';
import ChatMessage from '../components/ChatMessage';
import ChatInput from '../components/ChatInput';
import { getKrishnaResponse } from '../services/aiService';

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const bottomRef = useRef(null);
  const isSendingRef = useRef(false);

  // 1. Automatic Welcome Message (Once per session)
  useEffect(() => {
    if (messages.length === 0) {
      const welcomeMsg = { 
        id: 'welcome', 
        sender: 'krishna', 
        text: "Parth, I am here with you. Speak openly, and together we will look at your heart through the wisdom of the Gita.", 
        type: 'initial' 
      };
      setMessages([welcomeMsg]);
    }
  }, []);

  // 2. Scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  const handleSendMessage = async (text) => {
    if (!text.trim() || isLoading || isSendingRef.current) return;

    isSendingRef.current = true;
    const userMsg = { id: `user-${Date.now()}`, text, sender: 'user' };
    setMessages(prev => [...prev, userMsg]);
    setIsLoading(true);

    try {
      // API call to backend - sending ONLY the message as per the new simplified schema
      const response = await getKrishnaResponse(text);
      
      const krishnaMessages = response.messages || [];

      if (krishnaMessages.length === 0) {
        setIsLoading(false);
        isSendingRef.current = false;
        return;
      }

      // 3. Sequenced 3-Part Response with timing (0ms, 800ms, 1600ms)
      // Bubble 1: Immediately
      setMessages(prev => [...prev, { 
        id: `k1-${Date.now()}`, 
        sender: 'krishna', 
        text: krishnaMessages[0]
      }]);

      // Bubble 2: 800ms
      setTimeout(() => {
        if (krishnaMessages[1]) {
          setMessages(prev => [...prev, { 
            id: `k2-${Date.now()}`, 
            sender: 'krishna', 
            text: krishnaMessages[1]
          }]);
        }
      }, 800);

      // Bubble 3: 1600ms
      setTimeout(() => {
        if (krishnaMessages[2]) {
          setMessages(prev => [...prev, { 
            id: `k3-${Date.now()}`, 
            sender: 'krishna', 
            text: krishnaMessages[2]
          }]);
        }
        setIsLoading(false);
        isSendingRef.current = false;
      }, 1600);
      
    } catch (error) {
      console.error("Chat Flow Error:", error);
      setIsLoading(false);
      isSendingRef.current = false;
    }
  };

  return (
    <div className="flex flex-col h-screen bg-royal-950 relative overflow-hidden selection:bg-saffron-500/30">
      {/* Background Ambience */}
      <div className="absolute inset-0 z-0 pointer-events-none">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] bg-saffron-600/5 rounded-full blur-[120px]" />
        <div className="absolute bottom-[-5%] right-[-5%] w-[35%] h-[35%] bg-royal-400/5 rounded-full blur-[100px]" />
      </div>
      
      <ChatHeader />

      <main className="flex-1 overflow-y-auto relative z-10 w-full scroll-smooth custom-scrollbar">
        <div className="max-w-3xl mx-auto px-4 md:px-8 pt-10 pb-40">
          <AnimatePresence initial={false}>
            {messages.map((msg) => (
              <ChatMessage key={msg.id} message={msg} />
            ))}
          </AnimatePresence>
          
          {isLoading && (
            <motion.div 
              initial={{ opacity: 0, y: 5 }} 
              animate={{ opacity: 1, y: 0 }} 
              className="flex justify-start mb-10"
            >
              <div className="bg-white/5 border border-white/5 px-6 py-3 rounded-full flex items-center space-x-3 backdrop-blur-md shadow-xl">
                <div className="flex space-x-1.5">
                  <div className="w-1.5 h-1.5 bg-saffron-400 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                  <div className="w-1.5 h-1.5 bg-saffron-400 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                  <div className="w-1.5 h-1.5 bg-saffron-400 rounded-full animate-bounce"></div>
                </div>
                <span className="text-[10px] uppercase tracking-[0.25em] text-saffron-300/60 font-bold">
                  Krishna is reflecting
                </span>
              </div>
            </motion.div>
          )}
          <div ref={bottomRef} className="h-4" />
        </div>
      </main>

      <div className="fixed bottom-0 left-0 w-full z-30 pointer-events-none">
        <div className="pointer-events-auto">
          <ChatInput onSendMessage={handleSendMessage} isLoading={isLoading} />
        </div>
      </div>

      <style jsx="true">{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 4px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: transparent;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: rgba(255, 255, 255, 0.05);
          border-radius: 10px;
        }
      `}</style>
    </div>
  );
}
