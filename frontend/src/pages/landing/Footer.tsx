import React from 'react';
import { ShieldCheck } from 'lucide-react';

export const Footer = () => {
  return (
    <footer className="bg-[#0b1120] text-gray-400 py-16 border-t border-gray-800 relative overflow-hidden">
      {/* Subtle background glow */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-3xl h-[1px] bg-gradient-to-r from-transparent via-brand-500 to-transparent opacity-30" />
      
      <div className="container mx-auto px-6 grid grid-cols-2 md:grid-cols-5 gap-12 relative z-10">
        <div className="col-span-2">
          <div className="text-2xl font-extrabold text-white mb-6 flex items-center gap-2">
            <ShieldCheck className="w-8 h-8 text-brand-500" />
            PublisherTrust AI
          </div>
          <p className="text-sm font-light leading-relaxed max-w-xs mb-8">
            The Editorial Trust Engine for Modern Publishers.<br/>
            Reconstruct history, verify files, print with absolute confidence.
          </p>
          <div className="flex gap-4">
            {/* Social Links placeholders */}
            <div className="w-8 h-8 rounded-full bg-gray-800 hover:bg-brand-600 transition-colors cursor-pointer" />
            <div className="w-8 h-8 rounded-full bg-gray-800 hover:bg-brand-600 transition-colors cursor-pointer" />
            <div className="w-8 h-8 rounded-full bg-gray-800 hover:bg-brand-600 transition-colors cursor-pointer" />
          </div>
        </div>
        <div>
          <h4 className="text-white font-bold mb-6 tracking-wide">Product</h4>
          <ul className="space-y-3 text-sm font-medium">
            <li><a href="#product" className="hover:text-brand-400 transition-colors">Features</a></li>
            <li><a href="#pricing" className="hover:text-brand-400 transition-colors">Pricing</a></li>
            <li><a href="#" className="hover:text-brand-400 transition-colors">Security</a></li>
            <li><a href="#" className="hover:text-brand-400 transition-colors">Changelog</a></li>
          </ul>
        </div>
        <div>
          <h4 className="text-white font-bold mb-6 tracking-wide">Company</h4>
          <ul className="space-y-3 text-sm font-medium">
            <li><a href="#" className="hover:text-brand-400 transition-colors">About Us</a></li>
            <li><a href="#" className="hover:text-brand-400 transition-colors">Careers</a></li>
            <li><a href="#" className="hover:text-brand-400 transition-colors">Contact</a></li>
            <li><a href="#" className="hover:text-brand-400 transition-colors">Partners</a></li>
          </ul>
        </div>
        <div>
          <h4 className="text-white font-bold mb-6 tracking-wide">Legal</h4>
          <ul className="space-y-3 text-sm font-medium">
            <li><a href="#" className="hover:text-brand-400 transition-colors">Privacy Policy</a></li>
            <li><a href="#" className="hover:text-brand-400 transition-colors">Terms of Service</a></li>
            <li><a href="#" className="hover:text-brand-400 transition-colors">Cookie Policy</a></li>
          </ul>
        </div>
      </div>
      <div className="container mx-auto px-6 mt-16 pt-8 border-t border-gray-800/50 flex flex-col md:flex-row justify-between items-center text-sm font-light">
        <div><pre>&copy; {new Date().getFullYear()} PublisherTrust AI. All rights reserved.                                     Made with ❤️ By Team Arjuna</pre></div>
        <div className="mt-4 md:mt-0 flex gap-6">
          <span className="hover:text-white cursor-pointer transition-colors">Status: All systems operational</span>
        </div>
      </div>
    </footer>
  );
};
