import React from 'react';
import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';

export const FinalCta = () => {
  return (
    <section className="py-32 relative overflow-hidden bg-brand-950 text-white text-center">
      <div className="absolute inset-0 bg-gradient-to-tr from-brand-900 via-brand-800 to-blue-900" />
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full h-[600px] bg-brand-500/20 rounded-full blur-[120px] pointer-events-none" />
      
      <div className="container mx-auto px-6 relative z-10">
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 20 }}
          whileInView={{ opacity: 1, scale: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
        >
          <h2 className="text-5xl md:text-6xl font-extrabold mb-8 tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-white to-brand-100">
            Never print the wrong final file again.
          </h2>
          <p className="text-xl text-brand-100/80 font-light max-w-2xl mx-auto mb-12">
            Join the world's most innovative publishers using AI to secure their editorial workflow.
          </p>
          <a href="/auth">
            <Button size="lg" className="bg-white text-brand-900 hover:bg-gray-100 font-bold px-10 h-16 text-xl rounded-full shadow-[0_0_40px_rgba(255,255,255,0.2)] transition-all hover:scale-105">
              Start Your Free Audit Today
            </Button>
          </a>
        </motion.div>
      </div>
    </section>
  );
};
