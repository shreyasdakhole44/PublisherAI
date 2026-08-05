import React from 'react';
import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';

export const FinalCta = () => {
  return (
    <section className="py-24 bg-indigo-600 text-white text-center">
      <div className="container mx-auto px-6">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
        >
          <h2 className="text-4xl md:text-5xl font-bold mb-8">
            Never print the wrong final file again.
          </h2>
          <a href="/upload">
            <Button size="lg" className="bg-white text-indigo-600 hover:bg-slate-100 font-semibold px-8 py-6 text-lg rounded-full">
              Start Your Free Audit Today
            </Button>
          </a>
        </motion.div>
      </div>
    </section>
  );
};
