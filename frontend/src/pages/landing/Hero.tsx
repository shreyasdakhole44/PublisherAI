import React from 'react';
import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Card } from '@/components/ui/card';

export const Hero = () => {
  return (
    <section className="pt-32 pb-20 px-6 bg-slate-50">
      <div className="container mx-auto grid md:grid-cols-2 gap-12 items-center">
        <motion.div 
          initial={{ opacity: 0, x: -20 }}
          whileInView={{ opacity: 1, x: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
        >
          <h1 className="text-5xl md:text-6xl font-extrabold text-slate-900 leading-tight mb-6">
            Never lose a correction to a silent reversion again.
          </h1>
          <p className="text-xl text-slate-600 mb-8">
            Reconstruct your editorial history across every version. Know exactly which "final" file is safe to print.
          </p>
          <div className="flex space-x-4">
            <a href="/upload"><Button size="lg">Start Free Audit</Button></a>
            <a href="#how-it-works"><Button size="lg" variant="outline">See How It Works</Button></a>
          </div>
        </motion.div>
        
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          whileInView={{ opacity: 1, x: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6, delay: 0.2 }}
        >
          <Card className="p-6 shadow-xl border-slate-200">
            <h3 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-4">Correction Timeline</h3>
            <div className="space-y-4">
              <div className="flex items-center justify-between p-3 bg-green-50 rounded-lg border border-green-100">
                <span className="text-sm font-medium text-slate-700">"Changed 'affect' to 'effect'"</span>
                <Badge className="bg-green-100 text-green-800 hover:bg-green-100">Applied</Badge>
              </div>
              <div className="flex items-center justify-between p-3 bg-amber-50 rounded-lg border border-amber-100">
                <span className="text-sm font-medium text-slate-700">"Rewrote intro paragraph"</span>
                <Badge className="bg-amber-100 text-amber-800 hover:bg-amber-100">Retained</Badge>
              </div>
              <div className="flex items-center justify-between p-3 bg-red-50 rounded-lg border border-red-100">
                <span className="text-sm font-medium text-slate-700">"Fixed typo in chapter 4"</span>
                <Badge className="bg-red-100 text-red-800 hover:bg-red-100">Reverted</Badge>
              </div>
            </div>
          </Card>
        </motion.div>
      </div>
    </section>
  );
};
