import React from 'react';
import { motion } from 'framer-motion';
import { FileWarning, Files, SearchX } from 'lucide-react';
import { Card } from '@/components/ui/card';

export const ProblemSection = () => {
  const problems = [
    {
      icon: <FileWarning className="w-8 h-8 text-rose-500" />,
      bg: "bg-rose-500/10",
      border: "border-rose-500/20",
      title: "Silent Reversions",
      desc: "Corrections are silently reverted during format conversions between DOCX, PDF, and INDD. You never know what got lost."
    },
    {
      icon: <Files className="w-8 h-8 text-amber-500" />,
      bg: "bg-amber-500/10",
      border: "border-amber-500/20",
      title: "Competing 'Final' Files",
      desc: "Multiple files claim to be 'final' with absolutely no mathematical way to tell which one is actually safe to send to the printer."
    },
    {
      icon: <SearchX className="w-8 h-8 text-blue-500" />,
      bg: "bg-blue-500/10",
      border: "border-blue-500/20",
      title: "Manual Diffing Fails",
      desc: "Manual comparison across different file formats is excruciatingly slow, error-prone, and misses meaning-preserving rewrites entirely."
    }
  ];

  return (
    <section id="problem" className="py-24 bg-gray-50 relative overflow-hidden">
      <div className="absolute top-0 right-0 w-[800px] h-[800px] bg-brand-200/20 rounded-full blur-[120px] pointer-events-none transform translate-x-1/2 -translate-y-1/2" />
      
      <div className="container mx-auto px-6 relative z-10">
        <motion.div 
          className="text-center max-w-3xl mx-auto mb-20"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
        >
          <h2 className="text-4xl md:text-5xl font-extrabold text-gray-900 mb-6 tracking-tight">
            Every publisher has a file called <br/><span className="text-transparent bg-clip-text bg-gradient-to-r from-red-500 to-rose-400">Book_Final_v3_REAL_FINAL.docx</span>
          </h2>
          <p className="text-xl text-gray-600 font-light leading-relaxed">
            The traditional editorial process is broken. Version control for books doesn't exist, leading to costly printing errors, missed deadlines, and lost hours.
          </p>
        </motion.div>
        
        <div className="grid md:grid-cols-3 gap-8">
          {problems.map((prob, idx) => (
            <motion.div 
              key={idx}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: idx * 0.2, duration: 0.5 }}
            >
              <Card className={`h-full p-8 bg-white border ${prob.border} shadow-lg shadow-gray-200/50 hover:shadow-xl hover:-translate-y-1 transition-all duration-300 rounded-2xl`}>
                <div className={`w-16 h-16 rounded-2xl ${prob.bg} flex items-center justify-center mb-6`}>
                  {prob.icon}
                </div>
                <h3 className="text-2xl font-bold text-gray-900 mb-4">{prob.title}</h3>
                <p className="text-gray-600 leading-relaxed">{prob.desc}</p>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};
