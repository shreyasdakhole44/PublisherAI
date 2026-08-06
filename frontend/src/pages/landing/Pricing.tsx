import React from 'react';
import { motion } from 'framer-motion';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Check } from 'lucide-react';

export const Pricing = () => {
  return (
    <section id="pricing" className="py-24 bg-white relative">
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] bg-brand-50 rounded-full blur-[120px] pointer-events-none" />
      
      <div className="container mx-auto px-6 relative z-10">
        <div className="text-center mb-20">
          <h2 className="text-4xl md:text-5xl font-extrabold text-gray-900 mb-6 tracking-tight">Transparent Pricing</h2>
          <p className="text-xl text-gray-600 font-light">Scale your editorial trust as you grow.</p>
        </div>
        <div className="grid md:grid-cols-3 gap-8 max-w-6xl mx-auto items-center">
          {/* Tier 1 */}
          <motion.div initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ duration: 0.5 }}>
            <Card className="p-8 border-gray-200 shadow-xl shadow-gray-100 rounded-2xl bg-white hover:border-gray-300 transition-colors">
              <h3 className="text-2xl font-bold text-gray-900 mb-2">Pay-Per-Title</h3>
              <p className="text-gray-500 text-sm mb-6 font-medium">For indie and small presses</p>
              <div className="mb-8"><span className="text-5xl font-extrabold text-gray-900">$49</span><span className="text-gray-500 font-medium">/title</span></div>
              <ul className="space-y-4 mb-8">
                <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Up to 5 versions per title</li>
                <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Standard semantic diffing</li>
                <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Basic Trust Report export</li>
              </ul>
              <Button variant="outline" className="w-full h-12 text-md font-bold border-gray-300 text-gray-700 hover:bg-gray-50 rounded-xl">Get Started</Button>
            </Card>
          </motion.div>
          
          {/* Tier 2 */}
          <motion.div initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: 0.1, duration: 0.5 }}>
            <div className="relative">
              <div className="absolute inset-0 bg-gradient-to-b from-brand-400 to-brand-600 rounded-2xl blur-xl opacity-30 animate-pulse" />
              <Card className="p-8 border-brand-500 shadow-2xl relative z-10 bg-white rounded-2xl md:scale-105">
                <div className="absolute -top-4 left-1/2 -translate-x-1/2 bg-gradient-to-r from-brand-500 to-brand-600 text-white px-4 py-1 text-xs font-extrabold rounded-full uppercase tracking-widest shadow-lg shadow-brand-500/30">
                  Most Popular
                </div>
                <h3 className="text-2xl font-bold text-gray-900 mb-2 mt-2">Team</h3>
                <p className="text-brand-600 text-sm mb-6 font-semibold">For mid-size publishers</p>
                <div className="mb-8"><span className="text-5xl font-extrabold text-gray-900">$399</span><span className="text-gray-500 font-medium">/month</span></div>
                <ul className="space-y-4 mb-8">
                  <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Unlimited titles & versions</li>
                  <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Competing Final Comparison</li>
                  <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Human Review Queue</li>
                  <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Priority support</li>
                </ul>
                <Button className="w-full h-12 text-md font-bold bg-brand-600 hover:bg-brand-700 text-white shadow-lg shadow-brand-500/25 rounded-xl transition-all hover:-translate-y-0.5">Start Free Trial</Button>
              </Card>
            </div>
          </motion.div>

          {/* Tier 3 */}
          <motion.div initial={{ opacity: 0, y: 30 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: 0.2, duration: 0.5 }}>
            <Card className="p-8 border-gray-200 shadow-xl shadow-gray-100 rounded-2xl bg-white hover:border-gray-300 transition-colors">
              <h3 className="text-2xl font-bold text-gray-900 mb-2">Enterprise</h3>
              <p className="text-gray-500 text-sm mb-6 font-medium">For global publishing houses</p>
              <div className="mb-8"><span className="text-5xl font-extrabold text-gray-900">Custom</span></div>
              <ul className="space-y-4 mb-8">
                <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Everything in Team</li>
                <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> On-premise deployment option</li>
                <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Custom AI training</li>
                <li className="flex items-center text-sm text-gray-700 font-medium"><Check className="w-5 h-5 text-brand-500 mr-3 flex-shrink-0" /> Dedicated account manager</li>
              </ul>
              <Button variant="outline" className="w-full h-12 text-md font-bold border-gray-300 text-gray-700 hover:bg-gray-50 rounded-xl">Contact Sales</Button>
            </Card>
          </motion.div>
        </div>
      </div>
    </section>
  );
};
