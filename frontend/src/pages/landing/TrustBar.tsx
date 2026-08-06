import React from 'react';
import { motion } from 'framer-motion';

export const TrustBar = () => {
  const logos = [
    "Globe Press", "Pinnacle Publishing", "Nexus Books", "Meridian Editorial", "Horizon Media",
    "Globe Press", "Pinnacle Publishing", "Nexus Books", "Meridian Editorial", "Horizon Media"
  ];

  return (
    <section className="py-12 border-y border-gray-100 bg-white overflow-hidden relative">
      <div className="absolute inset-y-0 left-0 w-32 bg-gradient-to-r from-white to-transparent z-10" />
      <div className="absolute inset-y-0 right-0 w-32 bg-gradient-to-l from-white to-transparent z-10" />
      
      <div className="container mx-auto px-6 text-center mb-8 relative z-20">
        <p className="text-sm font-semibold text-brand-600 uppercase tracking-[0.2em]">
          Trusted by top editorial teams globally
        </p>
      </div>
      
      <div className="flex whitespace-nowrap opacity-40 grayscale hover:grayscale-0 transition-all duration-500">
        <motion.div 
          className="flex gap-16 items-center px-8"
          animate={{ x: [0, -1035] }}
          transition={{ repeat: Infinity, ease: "linear", duration: 30 }}
        >
          {logos.map((logo, idx) => (
            <div key={idx} className="text-2xl font-bold font-serif flex items-center text-gray-800">
              {logo}
            </div>
          ))}
        </motion.div>
      </div>
    </section>
  );
};
