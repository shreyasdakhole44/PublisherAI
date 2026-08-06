import React from 'react';
import { motion } from 'framer-motion';
import { UploadCloud, Cpu, GitCompare, ShieldCheck } from 'lucide-react';

export const HowItWorks = () => {
  const steps = [
    {
      num: "01",
      icon: <UploadCloud className="w-8 h-8 text-brand-600" />,
      title: "Upload Chain",
      desc: "Drag and drop your entire version chain, from initial manuscript to final print-ready PDF."
    },
    {
      num: "02",
      icon: <Cpu className="w-8 h-8 text-brand-600" />,
      title: "AI Parsing",
      desc: "Our proprietary AI normalizes every file format into a unified structural representation."
    },
    {
      num: "03",
      icon: <GitCompare className="w-8 h-8 text-brand-600" />,
      title: "Semantic Diff",
      desc: "Track meaning-preserving corrections across versions, ignoring layout noise and pagination."
    },
    {
      num: "04",
      icon: <ShieldCheck className="w-8 h-8 text-brand-600" />,
      title: "Trust Report",
      desc: "Get a mathematical confidence score and a clear, actionable printing recommendation."
    }
  ];

  return (
    <section id="how-it-works" className="py-24 bg-white relative">
      <div className="container mx-auto px-6 relative z-10">
        <div className="text-center mb-20">
          <h2 className="text-4xl md:text-5xl font-extrabold text-gray-900 tracking-tight">How It Works</h2>
        </div>
        <div className="relative">
          {/* Glowing Connecting Line */}
          <div className="hidden md:block absolute top-1/2 left-0 w-full h-1 bg-gradient-to-r from-brand-100 via-brand-400 to-brand-100 -translate-y-1/2 z-0 opacity-50"></div>
          
          <div className="grid md:grid-cols-4 gap-8 relative z-10">
            {steps.map((step, idx) => (
              <motion.div 
                key={idx}
                className="bg-white/80 backdrop-blur-xl p-8 rounded-2xl shadow-xl shadow-brand-900/5 border border-brand-100 flex flex-col items-center text-center hover:-translate-y-2 transition-all duration-300 group"
                initial={{ opacity: 0, scale: 0.9, y: 20 }}
                whileInView={{ opacity: 1, scale: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: idx * 0.15, type: "spring", stiffness: 100 }}
              >
                <div className="relative mb-6">
                  <div className="absolute inset-0 bg-brand-400 blur-xl opacity-0 group-hover:opacity-40 transition-opacity duration-300 rounded-full" />
                  <div className="w-16 h-16 bg-brand-50 rounded-2xl flex items-center justify-center relative z-10 border border-brand-100 group-hover:border-brand-300 transition-colors">
                    {step.icon}
                  </div>
                </div>
                <div className="text-sm font-bold text-brand-600 mb-3 tracking-widest">STEP {step.num}</div>
                <h3 className="text-xl font-bold text-gray-900 mb-3">{step.title}</h3>
                <p className="text-gray-600 leading-relaxed">{step.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
};
