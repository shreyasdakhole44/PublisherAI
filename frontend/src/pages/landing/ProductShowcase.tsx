import React from 'react';
import { motion } from 'framer-motion';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';

export const ProductShowcase = () => {
  return (
    <section id="product" className="py-24 bg-white overflow-hidden">
      <div className="container mx-auto px-6 space-y-32">
        {/* Feature 1 */}
        <div className="flex flex-col md:flex-row items-center gap-12">
          <motion.div 
            className="w-full md:w-1/2"
            initial={{ opacity: 0, x: -30 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
          >
            <Card className="p-6 bg-slate-50 border-slate-200">
              <div className="space-y-4">
                <div className="flex justify-between items-center pb-2 border-b border-slate-200">
                  <span className="font-semibold text-sm">Requested Fix</span>
                  <span className="font-semibold text-sm">Status</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-slate-600">"Remove Oxford comma on pg 42"</span>
                  <Badge className="bg-green-100 text-green-800">99% Confidence</Badge>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-sm text-slate-600">"Update copyright year to 2024"</span>
                  <Badge className="bg-green-100 text-green-800">98% Confidence</Badge>
                </div>
              </div>
            </Card>
          </motion.div>
          <motion.div 
            className="w-full md:w-1/2"
            initial={{ opacity: 0, x: 30 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
          >
            <h3 className="text-3xl font-bold text-slate-900 mb-4">Correction Timeline</h3>
            <p className="text-lg text-slate-600">
              Track every requested fix across every version. Our semantic diff engine understands context, assigning confidence scores so you know exactly what made it to the final draft.
            </p>
          </motion.div>
        </div>

        {/* Feature 2 (Reversed) */}
        <div className="flex flex-col md:flex-row-reverse items-center gap-12">
          <motion.div 
            className="w-full md:w-1/2"
            initial={{ opacity: 0, x: 30 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
          >
            <Card className="p-6 bg-slate-900 text-white border-slate-800">
              <h4 className="text-sm text-slate-400 mb-4">Comparing: Final_v2.docx vs Final_PRINT.indd</h4>
              <div className="space-y-3">
                <div className="p-3 bg-red-900/30 rounded border border-red-800/50">
                  <p className="text-xs text-red-400 mb-1">Missing in INDD</p>
                  <p className="text-sm">"The author wishes to thank..." (Acknowledgments)</p>
                </div>
                <div className="p-3 bg-green-900/30 rounded border border-green-800/50">
                  <p className="text-xs text-green-400 mb-1">Added in INDD</p>
                  <p className="text-sm">ISBN: 978-3-16-148410-0</p>
                </div>
              </div>
              <div className="mt-4 pt-4 border-t border-slate-800 flex justify-between items-center">
                <span className="text-sm">Trust Score:</span>
                <Badge className="bg-amber-500/20 text-amber-300">Requires Review</Badge>
              </div>
            </Card>
          </motion.div>
          <motion.div 
            className="w-full md:w-1/2"
            initial={{ opacity: 0, x: -30 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
          >
            <h3 className="text-3xl font-bold text-slate-900 mb-4">Competing Final Comparison</h3>
            <p className="text-lg text-slate-600">
              See exactly what's missing or reintroduced between two "final" candidates. Instantly identify discrepancies across completely different file formats with a clear trust score.
            </p>
          </motion.div>
        </div>

        {/* Feature 3 */}
        <div className="flex flex-col md:flex-row items-center gap-12">
          <motion.div 
            className="w-full md:w-1/2"
            initial={{ opacity: 0, x: -30 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
          >
            <Card className="p-6 border-indigo-100 bg-indigo-50/50">
              <div className="space-y-4">
                <div className="flex items-start gap-4">
                  <div className="w-8 h-8 rounded-full bg-indigo-200 flex-shrink-0"></div>
                  <div>
                    <h5 className="text-sm font-semibold">Semantic Match Found</h5>
                    <p className="text-xs text-slate-500 mt-1">"The quick brown fox" → "A fast brown fox"</p>
                    <Badge className="mt-2 bg-slate-200 text-slate-800">Auto-Resolved</Badge>
                  </div>
                </div>
                <div className="flex items-start gap-4 pt-4 border-t border-indigo-100">
                  <div className="w-8 h-8 rounded-full bg-amber-200 flex-shrink-0"></div>
                  <div>
                    <h5 className="text-sm font-semibold text-slate-900">Human Review Needed</h5>
                    <p className="text-xs text-slate-500 mt-1">Paragraph 4 completely missing in Target.</p>
                    <div className="flex gap-2 mt-2">
                      <button className="text-xs bg-white border border-slate-200 px-2 py-1 rounded hover:bg-slate-50">Approve Deletion</button>
                      <button className="text-xs bg-indigo-600 text-white px-2 py-1 rounded hover:bg-indigo-700">Flag Error</button>
                    </div>
                  </div>
                </div>
              </div>
            </Card>
          </motion.div>
          <motion.div 
            className="w-full md:w-1/2"
            initial={{ opacity: 0, x: 30 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
          >
            <h3 className="text-3xl font-bold text-slate-900 mb-4">Human Review Queue</h3>
            <p className="text-lg text-slate-600">
              AI only escalates genuinely uncertain findings, not every formatting change. Focus your editorial team's time on meaning-altering discrepancies, not pagination shifts.
            </p>
          </motion.div>
        </div>
      </div>
    </section>
  );
};
