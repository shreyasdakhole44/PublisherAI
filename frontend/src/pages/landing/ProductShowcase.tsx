import React from 'react';
import { motion } from 'framer-motion';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { CheckCircle2, AlertCircle, FileEdit } from 'lucide-react';

export const ProductShowcase = () => {
  return (
    <section id="product" className="py-32 bg-gray-50 overflow-hidden relative">
      {/* Decorative blobs */}
      <div className="absolute top-40 left-0 w-96 h-96 bg-brand-300/10 rounded-full blur-[100px]" />
      <div className="absolute bottom-40 right-0 w-96 h-96 bg-blue-300/10 rounded-full blur-[100px]" />

      <div className="container mx-auto px-6 space-y-40 relative z-10">
        
        {/* Feature 1 */}
        <div className="flex flex-col lg:flex-row items-center gap-16">
          <motion.div 
            className="w-full lg:w-1/2 relative"
            initial={{ opacity: 0, x: -40 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          >
            <div className="absolute inset-0 bg-gradient-to-tr from-brand-200 to-blue-200 rounded-2xl blur-3xl opacity-40" />
            <div className="relative bg-white rounded-xl shadow-2xl border border-gray-200 overflow-hidden">
              {/* Fake browser bar */}
              <div className="bg-gray-100 border-b border-gray-200 px-4 py-3 flex items-center gap-2">
                <div className="flex gap-1.5">
                  <div className="w-3 h-3 rounded-full bg-red-400" />
                  <div className="w-3 h-3 rounded-full bg-amber-400" />
                  <div className="w-3 h-3 rounded-full bg-green-400" />
                </div>
                <div className="mx-auto bg-white text-gray-400 text-xs px-24 py-1 rounded-md border border-gray-200">publishertrust.ai/timeline</div>
              </div>
              <div className="p-8">
                <div className="space-y-4">
                  <div className="flex justify-between items-center pb-3 border-b border-gray-100">
                    <span className="font-bold text-sm text-gray-800">Requested Fix</span>
                    <span className="font-bold text-sm text-gray-800">Status</span>
                  </div>
                  <div className="flex justify-between items-center p-3 hover:bg-gray-50 rounded-lg transition-colors">
                    <span className="text-sm text-gray-600 font-medium flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-brand-500"/> "Remove Oxford comma on pg 42"</span>
                    <Badge className="bg-green-100 text-green-700 hover:bg-green-100 border border-green-200 shadow-sm">99% Confidence</Badge>
                  </div>
                  <div className="flex justify-between items-center p-3 hover:bg-gray-50 rounded-lg transition-colors">
                    <span className="text-sm text-gray-600 font-medium flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-brand-500"/> "Update copyright year to 2024"</span>
                    <Badge className="bg-green-100 text-green-700 hover:bg-green-100 border border-green-200 shadow-sm">98% Confidence</Badge>
                  </div>
                </div>
              </div>
            </div>
          </motion.div>
          <motion.div 
            className="w-full lg:w-1/2"
            initial={{ opacity: 0, x: 40 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          >
            <h3 className="text-4xl font-extrabold text-gray-900 mb-6 tracking-tight">Correction Timeline</h3>
            <p className="text-xl text-gray-600 leading-relaxed font-light">
              Track every requested fix across every version. Our semantic diff engine understands context, assigning confidence scores so you know exactly what made it to the final draft.
            </p>
          </motion.div>
        </div>

        {/* Feature 2 (Reversed) */}
        <div className="flex flex-col lg:flex-row-reverse items-center gap-16">
          <motion.div 
            className="w-full lg:w-1/2 relative"
            initial={{ opacity: 0, x: 40 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          >
            <div className="absolute inset-0 bg-gradient-to-tr from-rose-200 to-orange-200 rounded-2xl blur-3xl opacity-40" />
            <div className="relative bg-[#0f172a] rounded-xl shadow-[0_20px_50px_rgba(15,23,42,0.5)] border border-gray-700 overflow-hidden">
              <div className="bg-[#1e293b] border-b border-gray-700 px-4 py-3 flex items-center gap-2">
                <div className="flex gap-1.5">
                  <div className="w-3 h-3 rounded-full bg-gray-500" />
                  <div className="w-3 h-3 rounded-full bg-gray-500" />
                  <div className="w-3 h-3 rounded-full bg-gray-500" />
                </div>
                <div className="mx-auto bg-[#0f172a] text-gray-500 text-xs px-24 py-1 rounded-md border border-gray-700">Diff Engine Output</div>
              </div>
              <div className="p-8">
                <h4 className="text-xs font-semibold text-gray-400 mb-6 tracking-widest uppercase flex items-center gap-2">
                  <FileEdit className="w-4 h-4"/> Comparing: Final_v2.docx vs Final_PRINT.indd
                </h4>
                <div className="space-y-4">
                  <div className="p-4 bg-red-950/40 rounded-lg border border-red-900/50">
                    <p className="text-[10px] uppercase tracking-wider font-bold text-red-400 mb-2">Missing in INDD</p>
                    <p className="text-sm text-red-100 font-mono">"The author wishes to thank..." (Acknowledgments)</p>
                  </div>
                  <div className="p-4 bg-green-950/40 rounded-lg border border-green-900/50">
                    <p className="text-[10px] uppercase tracking-wider font-bold text-green-400 mb-2">Added in INDD</p>
                    <p className="text-sm text-green-100 font-mono">ISBN: 978-3-16-148410-0</p>
                  </div>
                </div>
                <div className="mt-8 pt-6 border-t border-gray-800 flex justify-between items-center">
                  <span className="text-sm text-gray-400 font-medium">Trust Score:</span>
                  <Badge className="bg-amber-500/20 text-amber-400 border border-amber-500/30 px-3 py-1">Requires Review</Badge>
                </div>
              </div>
            </div>
          </motion.div>
          <motion.div 
            className="w-full lg:w-1/2"
            initial={{ opacity: 0, x: -40 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          >
            <h3 className="text-4xl font-extrabold text-gray-900 mb-6 tracking-tight">Competing Final Comparison</h3>
            <p className="text-xl text-gray-600 leading-relaxed font-light">
              See exactly what's missing or reintroduced between two "final" candidates. Instantly identify discrepancies across completely different file formats with a clear trust score.
            </p>
          </motion.div>
        </div>

        {/* Feature 3 */}
        <div className="flex flex-col lg:flex-row items-center gap-16">
          <motion.div 
            className="w-full lg:w-1/2 relative"
            initial={{ opacity: 0, x: -40 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          >
             <div className="absolute inset-0 bg-gradient-to-tr from-brand-200 to-indigo-200 rounded-2xl blur-3xl opacity-40" />
            <Card className="relative p-8 border-brand-100 bg-white/80 backdrop-blur-xl shadow-2xl rounded-2xl">
              <div className="space-y-6">
                <div className="flex items-start gap-4 p-4 rounded-xl hover:bg-gray-50 transition-colors border border-transparent hover:border-gray-100">
                  <div className="w-10 h-10 rounded-full bg-brand-100 flex items-center justify-center flex-shrink-0">
                    <CheckCircle2 className="w-5 h-5 text-brand-600"/>
                  </div>
                  <div>
                    <h5 className="text-sm font-bold text-gray-900">Semantic Match Found</h5>
                    <p className="text-sm text-gray-500 mt-1 font-medium">"The quick brown fox" → "A fast brown fox"</p>
                    <Badge className="mt-3 bg-gray-100 text-gray-700 hover:bg-gray-200">Auto-Resolved</Badge>
                  </div>
                </div>
                <div className="flex items-start gap-4 p-4 rounded-xl bg-amber-50 border border-amber-100 shadow-inner">
                  <div className="w-10 h-10 rounded-full bg-amber-200 flex items-center justify-center flex-shrink-0">
                    <AlertCircle className="w-5 h-5 text-amber-700"/>
                  </div>
                  <div>
                    <h5 className="text-sm font-bold text-gray-900">Human Review Needed</h5>
                    <p className="text-sm text-gray-600 mt-1">Paragraph 4 completely missing in Target Document.</p>
                    <div className="flex gap-3 mt-4">
                      <button className="text-xs font-semibold bg-white border border-gray-300 text-gray-700 px-3 py-1.5 rounded-md hover:bg-gray-50 transition-colors shadow-sm">Approve Deletion</button>
                      <button className="text-xs font-semibold bg-brand-600 text-white px-3 py-1.5 rounded-md hover:bg-brand-700 transition-colors shadow-md shadow-brand-500/20">Flag Error</button>
                    </div>
                  </div>
                </div>
              </div>
            </Card>
          </motion.div>
          <motion.div 
            className="w-full lg:w-1/2"
            initial={{ opacity: 0, x: 40 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          >
            <h3 className="text-4xl font-extrabold text-gray-900 mb-6 tracking-tight">Human Review Queue</h3>
            <p className="text-xl text-gray-600 leading-relaxed font-light">
              AI only escalates genuinely uncertain findings, not every formatting change. Focus your editorial team's time on meaning-altering discrepancies, not pagination shifts.
            </p>
          </motion.div>
        </div>
      </div>
    </section>
  );
};
