import React from 'react';
import { motion } from 'framer-motion';
import { FileWarning, Files, SearchX } from 'lucide-react';

export const ProblemSection = () => {
  const problems = [
    {
      icon: <FileWarning className="w-10 h-10 text-red-500 mb-4" />,
      title: "Silent Reversions",
      desc: "Corrections are silently reverted during format conversions between DOCX, PDF, and INDD."
    },
    {
      icon: <Files className="w-10 h-10 text-amber-500 mb-4" />,
      title: "Competing 'Final' Files",
      desc: "Multiple files claim to be 'final' with absolutely no way to tell which one is actually safe to print."
    },
    {
      icon: <SearchX className="w-10 h-10 text-blue-500 mb-4" />,
      title: "Manual Diffing Fails",
      desc: "Manual comparison across different file formats is excruciatingly slow and completely misses meaning-preserving rewrites."
    }
  ];

  return (
    <section id="problem" className="py-24 bg-white">
      <div className="container mx-auto px-6">
        <motion.div 
          className="text-center max-w-3xl mx-auto mb-16"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
        >
          <h2 className="text-4xl font-bold text-slate-900 mb-6">
            Every publisher has a file called Book_Final_v3_REAL_FINAL.docx
          </h2>
          <p className="text-lg text-slate-600">
            The traditional editorial process is broken. Version control for books doesn't exist, leading to costly printing errors and lost hours.
          </p>
        </motion.div>
        
        <div className="grid md:grid-cols-3 gap-12">
          {problems.map((prob, idx) => (
            <motion.div 
              key={idx}
              className="text-center md:text-left"
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: idx * 0.2 }}
            >
              {prob.icon}
              <h3 className="text-xl font-semibold text-slate-900 mb-3">{prob.title}</h3>
              <p className="text-slate-600">{prob.desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};
