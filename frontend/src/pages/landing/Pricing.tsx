import React from 'react';
import { motion } from 'framer-motion';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Check } from 'lucide-react';

export const Pricing = () => {
  return (
    <section id="pricing" className="py-24 bg-slate-50">
      <div className="container mx-auto px-6">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold text-slate-900 mb-4">Transparent Pricing</h2>
          <p className="text-lg text-slate-600">Scale your editorial trust as you grow.</p>
        </div>
        <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto items-center">
          {/* Tier 1 */}
          <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }}>
            <Card className="p-8 border-slate-200">
              <h3 className="text-xl font-semibold text-slate-900 mb-2">Pay-Per-Title</h3>
              <p className="text-slate-500 text-sm mb-6">For indie and small presses</p>
              <div className="mb-6"><span className="text-4xl font-bold">$49</span><span className="text-slate-500">/title</span></div>
              <ul className="space-y-4 mb-8">
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Up to 5 versions per title</li>
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Standard semantic diffing</li>
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Basic Trust Report export</li>
              </ul>
              <Button variant="outline" className="w-full">Get Started</Button>
            </Card>
          </motion.div>
          
          {/* Tier 2 */}
          <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: 0.1 }}>
            <Card className="p-8 border-indigo-500 shadow-xl relative scale-105 z-10">
              <div className="absolute top-0 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-indigo-500 text-white px-3 py-1 text-xs font-bold rounded-full uppercase tracking-wider">
                Most Popular
              </div>
              <h3 className="text-xl font-semibold text-slate-900 mb-2">Team</h3>
              <p className="text-slate-500 text-sm mb-6">For mid-size publishers</p>
              <div className="mb-6"><span className="text-4xl font-bold">$399</span><span className="text-slate-500">/month</span></div>
              <ul className="space-y-4 mb-8">
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Unlimited titles & versions</li>
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Competing Final Comparison</li>
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Human Review Queue</li>
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Priority support</li>
              </ul>
              <Button className="w-full">Start Free Trial</Button>
            </Card>
          </motion.div>

          {/* Tier 3 */}
          <motion.div initial={{ opacity: 0, y: 20 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }} transition={{ delay: 0.2 }}>
            <Card className="p-8 border-slate-200">
              <h3 className="text-xl font-semibold text-slate-900 mb-2">Enterprise</h3>
              <p className="text-slate-500 text-sm mb-6">For global publishing houses</p>
              <div className="mb-6"><span className="text-4xl font-bold">Custom</span></div>
              <ul className="space-y-4 mb-8">
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Everything in Team</li>
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> On-premise deployment option</li>
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Custom AI training</li>
                <li className="flex items-center text-sm text-slate-600"><Check className="w-4 h-4 text-green-500 mr-2 flex-shrink-0" /> Dedicated account manager</li>
              </ul>
              <Button variant="outline" className="w-full">Contact Sales</Button>
            </Card>
          </motion.div>
        </div>
      </div>
    </section>
  );
};
