import React from 'react';
import { motion } from 'framer-motion';
import { Card } from '@/components/ui/card';

export const WhoItsFor = () => {
  const personas = [
    {
      role: "Managing Editors",
      pain: "Stop manually diffing 6 files to find one missing comma.",
      value: "Approve manuscripts with 100% confidence in minutes, not days."
    },
    {
      role: "Typesetters & Prepress",
      pain: "Prove your delivery is compliant before it ships.",
      value: "Generate a Trust Report that proves you didn't drop any text during layout."
    },
    {
      role: "Legal & Compliance",
      pain: "Get a full audit trail for high-stakes titles.",
      value: "Maintain an immutable record of every editorial decision for legal review."
    }
  ];

  return (
    <section className="py-24 bg-slate-900 text-white">
      <div className="container mx-auto px-6">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold mb-4">Built for the Modern Publishing Stack</h2>
        </div>
        <div className="grid md:grid-cols-3 gap-8">
          {personas.map((persona, idx) => (
            <motion.div 
              key={idx}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: idx * 0.15 }}
            >
              <Card className="h-full bg-slate-800 border-slate-700 p-8 hover:bg-slate-750 transition-colors">
                <h3 className="text-2xl font-semibold text-indigo-400 mb-4">{persona.role}</h3>
                <p className="text-lg text-slate-300 mb-6 font-medium">"{persona.pain}"</p>
                <div className="w-full h-px bg-slate-700 mb-6"></div>
                <p className="text-slate-400">{persona.value}</p>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};
