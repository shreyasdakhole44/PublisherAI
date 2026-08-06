import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronDown } from 'lucide-react';

const faqs = [
  {
    q: "Which file formats do you support?",
    a: "PublisherTrust AI natively supports DOCX, PDF, EPUB, and Adobe InDesign (INDD) files. Our parsing engine automatically normalizes these formats into a unified semantic structure, allowing you to directly compare a manuscript DOCX against a typeset PDF."
  },
  {
    q: "How is this different from Word's Compare tool?",
    a: "Word's Compare is strictly character-based and breaks down completely across different formats. Our Semantic Diff engine understands the structure of your book, ignoring superficial formatting changes like pagination shifts or hyphenation, and flags only true textual discrepancies."
  },
  {
    q: "Does our manuscript data leave our servers?",
    a: "Security is paramount. On our Team tier, data is processed in isolated, ephemeral containers and immediately purged after your session. For Enterprise customers, we offer full on-premise deployment so your pre-publication manuscripts never leave your VPC."
  },
  {
    q: "How accurate is the AI matching?",
    a: "Our engine operates on confidence thresholds. 99% of semantic matches (like 'can not' to 'cannot') are auto-resolved. Anything below a 95% confidence score is pushed to the Human Review Queue, ensuring the AI never quietly overwrites a crucial editorial decision."
  },
  {
    q: "Can typesetters/vendors use this too?",
    a: "Yes. Many publishers require their external typesetting vendors to submit a PublisherTrust AI Trust Report alongside their final PDF deliveries. This proves that no text was accidentally dropped during the layout process."
  },
  {
    q: "Is there a free trial?",
    a: "We offer a 14-day free trial on our Team tier, which includes full access to the Correction Timeline and Human Review Queue. You can run unlimited audits during this period to see the ROI for yourself."
  }
];

export const Faq = () => {
  const [openIndex, setOpenIndex] = useState<number | null>(null);

  return (
    <section className="py-24 bg-white relative">
      <div className="container mx-auto px-6 max-w-4xl relative z-10">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-extrabold text-gray-900 mb-4 tracking-tight">Frequently Asked Questions</h2>
          <p className="text-xl text-gray-600 font-light">Everything you need to know about PublisherTrust AI.</p>
        </div>
        <div className="space-y-4">
          {faqs.map((faq, idx) => (
            <motion.div 
              key={idx} 
              initial={{ opacity: 0, y: 10 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: idx * 0.1 }}
              className="border border-gray-200 rounded-2xl overflow-hidden hover:border-brand-300 transition-colors bg-white shadow-sm"
            >
              <button 
                className="w-full px-8 py-6 flex justify-between items-center bg-white transition-colors text-left group"
                onClick={() => setOpenIndex(openIndex === idx ? null : idx)}
              >
                <span className={`font-semibold text-lg transition-colors ${openIndex === idx ? 'text-brand-600' : 'text-gray-900 group-hover:text-brand-600'}`}>{faq.q}</span>
                <ChevronDown className={`w-6 h-6 text-gray-400 transition-transform duration-300 ${openIndex === idx ? 'rotate-180 text-brand-600' : 'group-hover:text-brand-600'}`} />
              </button>
              <AnimatePresence>
                {openIndex === idx && (
                  <motion.div 
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: 'auto', opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="overflow-hidden"
                  >
                    <div className="px-8 pb-6 text-gray-600 leading-relaxed font-light">
                      {faq.a}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};
