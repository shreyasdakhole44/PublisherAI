import React from 'react';
import { motion } from 'framer-motion';
import { UploadCloud, Cpu, GitCompare, ShieldCheck } from 'lucide-react';

export const HowItWorks = () => {
  const steps = [
    {
      num: "01",
      icon: <UploadCloud className="w-6 h-6 text-indigo-600" />,
      title: "Upload Chain",
      desc: "Upload your entire version chain."
    },
    {
      num: "02",
      icon: <Cpu className="w-6 h-6 text-indigo-600" />,
      title: "AI Parsing",
      desc: "AI normalizes every file format."
    },
    {
      num: "03",
      icon: <GitCompare className="w-6 h-6 text-indigo-600" />,
      title: "Semantic Diff",
      desc: "Track corrections across versions."
    },
    {
      num: "04",
      icon: <ShieldCheck className="w-6 h-6 text-indigo-600" />,
      title: "Trust Report",
      desc: "Get a clear printing recommendation."
    }
  ];

  return (
    <section id="how-it-works" className="py-24 bg-slate-50">
      <div className="container mx-auto px-6">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold text-slate-900">How It Works</h2>
        </div>
        <div className="relative">
          {/* Connecting Line */}
          <div className="hidden md:block absolute top-1/2 left-0 w-full h-0.5 bg-slate-200 -translate-y-1/2 z-0"></div>
          
          <div className="grid md:grid-cols-4 gap-8 relative z-10">
            {steps.map((step, idx) => (
              <motion.div 
                key={idx}
                className="bg-white p-6 rounded-xl shadow-sm border border-slate-100 flex flex-col items-center text-center"
                initial={{ opacity: 0, scale: 0.9 }}
                whileInView={{ opacity: 1, scale: 1 }}
                viewport={{ once: true }}
                transition={{ delay: idx * 0.15 }}
              >
                <div className="w-12 h-12 bg-indigo-50 rounded-full flex items-center justify-center mb-4">
                  {step.icon}
                </div>
                <div className="text-xs font-bold text-indigo-600 mb-2">STEP {step.num}</div>
                <h3 className="text-lg font-semibold text-slate-900 mb-2">{step.title}</h3>
                <p className="text-sm text-slate-600">{step.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
};
