import React from 'react';
import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Card } from '@/components/ui/card';
import { FileUp, Search, ShieldCheck } from 'lucide-react';

export const Hero = () => {
  return (
    <section className="relative pt-40 pb-28 px-6 overflow-hidden mesh-bg min-h-[90vh] flex items-center">
      {/* Abstract decorative elements */}
      <div className="absolute top-20 -left-20 w-72 h-72 bg-brand-400/20 rounded-full blur-[100px] pointer-events-none" />
      <div className="absolute bottom-20 -right-20 w-96 h-96 bg-blue-400/20 rounded-full blur-[100px] pointer-events-none" />
      
      <div className="container mx-auto grid lg:grid-cols-2 gap-16 items-center relative z-10">
        <motion.div 
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, ease: "easeOut" }}
          className="max-w-2xl"
        >
          <Badge className="mb-6 bg-brand-50 text-brand-700 hover:bg-brand-100 border border-brand-200 px-3 py-1 text-xs font-bold uppercase tracking-widest shadow-sm">
            <ShieldCheck className="w-4 h-4 mr-2 inline-block" /> PublisherTrust AI 2.0
          </Badge>
          <h1 className="text-5xl md:text-7xl font-extrabold text-gray-900 leading-[1.1] mb-6 tracking-tight">
            Never lose a <span className="text-transparent bg-clip-text bg-gradient-to-r from-brand-600 to-blue-600">correction</span> to a silent reversion.
          </h1>
          <p className="text-xl md:text-2xl text-gray-600 mb-10 font-light leading-relaxed">
            Reconstruct your editorial history across every version. Know exactly which "final" file is mathematically proven safe to print.
          </p>
          <div className="flex flex-col sm:flex-row space-y-4 sm:space-y-0 sm:space-x-4">
            <a href="/auth">
              <Button size="lg" className="w-full sm:w-auto h-14 px-8 text-lg bg-brand-600 text-white hover:bg-brand-700 font-bold shadow-lg shadow-brand-500/30 transition-all hover:-translate-y-1 rounded-xl">
                Start Free Audit
              </Button>
            </a>
            <a href="#how-it-works">
              <Button size="lg" variant="outline" className="w-full sm:w-auto h-14 px-8 text-lg border-gray-300 text-gray-700 hover:bg-gray-50 bg-white shadow-sm font-semibold transition-all rounded-xl">
                See How It Works
              </Button>
            </a>
          </div>
        </motion.div>
        
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8, delay: 0.2, ease: "easeOut" }}
          className="relative"
        >
          {/* Glowing backdrop for the card */}
          <div className="absolute inset-0 bg-gradient-to-tr from-brand-200 to-blue-200 rounded-2xl blur-3xl opacity-60 animate-pulse" />
          
          <Card className="relative p-8 bg-white/70 backdrop-blur-2xl border border-white/50 shadow-2xl shadow-brand-900/10 rounded-2xl overflow-hidden">
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-brand-400 to-blue-400" />
            <div className="flex items-center justify-between mb-8">
              <h3 className="text-sm font-bold text-gray-500 uppercase tracking-widest flex items-center">
                <Search className="w-4 h-4 mr-2" /> Live Trace
              </h3>
              <div className="flex space-x-2">
                <div className="w-3 h-3 rounded-full bg-red-400" />
                <div className="w-3 h-3 rounded-full bg-amber-400" />
                <div className="w-3 h-3 rounded-full bg-green-400" />
              </div>
            </div>
            
            <div className="space-y-5">
              <motion.div 
                initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.5 }}
                className="flex items-center justify-between p-4 bg-white rounded-xl border border-gray-100 hover:border-gray-200 shadow-sm transition-colors"
              >
                <span className="text-sm font-bold text-gray-800">"Changed 'affect' to 'effect'"</span>
                <Badge className="bg-emerald-50 text-emerald-600 border border-emerald-200">Applied</Badge>
              </motion.div>
              <motion.div 
                initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.7 }}
                className="flex items-center justify-between p-4 bg-white rounded-xl border border-gray-100 hover:border-gray-200 shadow-sm transition-colors"
              >
                <span className="text-sm font-bold text-gray-800">"Rewrote intro paragraph"</span>
                <Badge className="bg-amber-50 text-amber-600 border border-amber-200">Retained</Badge>
              </motion.div>
              <motion.div 
                initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.9 }}
                className="flex items-center justify-between p-4 bg-white rounded-xl border border-red-200 shadow-sm shadow-red-500/10 relative overflow-hidden"
              >
                <div className="absolute left-0 top-0 bottom-0 w-1 bg-red-500" />
                <span className="text-sm font-bold text-gray-500 line-through pl-2">"Fixed typo in chapter 4"</span>
                <Badge className="bg-red-500 text-white hover:bg-red-600 shadow-sm">Reverted</Badge>
              </motion.div>
            </div>
          </Card>
        </motion.div>
      </div>
    </section>
  );
};
