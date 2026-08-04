import React from 'react';
import { Navbar } from './Navbar';
import { Hero } from './Hero';
import { TrustBar } from './TrustBar';
import { ProblemSection } from './ProblemSection';
import { HowItWorks } from './HowItWorks';
import { ProductShowcase } from './ProductShowcase';
import { WhoItsFor } from './WhoItsFor';
import { Pricing } from './Pricing';
import { Faq } from './Faq';
import { FinalCta } from './FinalCta';
import { Footer } from './Footer';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white font-sans text-slate-900 overflow-x-hidden">
      <Navbar />
      <main>
        <Hero />
        <TrustBar />
        <ProblemSection />
        <HowItWorks />
        <ProductShowcase />
        <WhoItsFor />
        <Pricing />
        <Faq />
        <FinalCta />
      </main>
      <Footer />
    </div>
  );
}
