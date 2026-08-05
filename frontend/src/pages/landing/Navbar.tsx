import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';

export const Navbar = () => {
  const [isScrolled, setIsScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 20);
    };
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <motion.nav 
      className={`fixed top-0 w-full z-50 transition-colors duration-300 ${isScrolled ? 'bg-white shadow-sm' : 'bg-transparent'}`}
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className="container mx-auto px-6 py-4 flex items-center justify-between">
        <div className="text-xl font-bold text-slate-900">PublisherTrust AI</div>
        <div className="hidden md:flex space-x-8">
          <a href="#product" className="text-slate-600 hover:text-slate-900 transition-colors">Product</a>
          <a href="#how-it-works" className="text-slate-600 hover:text-slate-900 transition-colors">How it Works</a>
          <a href="#pricing" className="text-slate-600 hover:text-slate-900 transition-colors">Pricing</a>
          <a href="#docs" className="text-slate-600 hover:text-slate-900 transition-colors">Docs</a>
        </div>
        <div className="flex space-x-4">
          <a href="/upload"><Button variant="ghost">Log In</Button></a>
          <a href="/upload"><Button>Book a Demo</Button></a>
        </div>
      </div>
    </motion.nav>
  );
};
