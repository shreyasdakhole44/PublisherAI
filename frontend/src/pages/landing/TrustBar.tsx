import React from 'react';

export const TrustBar = () => {
  return (
    <section className="py-10 border-y border-slate-200 bg-white">
      <div className="container mx-auto px-6 text-center">
        <p className="text-sm font-medium text-slate-500 mb-6 uppercase tracking-widest">
          Trusted by editorial teams at
        </p>
        <div className="flex flex-wrap justify-center gap-12 opacity-50 grayscale">
          <div className="text-xl font-bold font-serif flex items-center">Globe Press</div>
          <div className="text-xl font-bold font-serif flex items-center">Pinnacle Publishing</div>
          <div className="text-xl font-bold font-serif flex items-center">Nexus Books</div>
          <div className="text-xl font-bold font-serif flex items-center">Meridian Editorial</div>
          <div className="text-xl font-bold font-serif flex items-center">Horizon Media</div>
        </div>
      </div>
    </section>
  );
};
