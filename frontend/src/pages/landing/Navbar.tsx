import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { useAuth } from '../../context/AuthContext';
import { LogOut, User } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const Navbar = () => {
  const [isScrolled, setIsScrolled] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 20);
    };
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <motion.nav 
      className={`fixed top-0 w-full z-50 transition-all duration-300 ${isScrolled ? 'backdrop-blur-md bg-white/70 border-b border-gray-200/50 shadow-[0_4px_30px_rgba(0,0,0,0.03)]' : 'bg-transparent'}`}
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <div className="container mx-auto px-6 py-4 flex items-center justify-between">
        <div className="text-2xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-brand-900 to-brand-600 tracking-tight">PublisherTrust AI</div>
        <div className="hidden md:flex space-x-8 font-semibold text-sm tracking-wide">
          <a href="#product" className="text-gray-900 hover:text-brand-600 transition-colors">Product</a>
          <a href="#how-it-works" className="text-gray-900 hover:text-brand-600 transition-colors">How it Works</a>
          <a href="#pricing" className="text-gray-900 hover:text-brand-600 transition-colors">Pricing</a>
          <a href="#docs" className="text-gray-900 hover:text-brand-600 transition-colors">Docs</a>
        </div>
        <div className="flex space-x-4">
          {user ? (
            <>
              <Button variant="ghost" className="font-semibold text-gray-700 hover:text-brand-700 hover:bg-brand-50" onClick={() => navigate('/upload')}>
                <User className="w-4 h-4 mr-2" /> Dashboard
              </Button>
              <Button variant="outline" className="font-semibold text-red-600 border-red-200 hover:bg-red-50 transition-all" onClick={handleLogout}>
                <LogOut className="w-4 h-4 mr-2" /> Log Out
              </Button>
            </>
          ) : (
            <>
              <a href="/auth"><Button variant="ghost" className="font-semibold text-gray-700 hover:text-brand-700 hover:bg-brand-50">Log In</Button></a>
              <a href="/auth"><Button className="bg-brand-600 hover:bg-brand-700 text-white font-semibold shadow-lg shadow-brand-500/30 transition-all hover:-translate-y-0.5">Start Free Audit</Button></a>
            </>
          )}
        </div>
      </div>
    </motion.nav>
  );
};
