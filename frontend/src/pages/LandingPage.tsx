import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, ShieldCheck, FileSearch, CheckCircle } from 'lucide-react';

export function LandingPage() {
  const navigate = useNavigate();

  return (
    <div className="flex flex-col items-center justify-center min-h-[80vh] text-center px-4">
      <div className="mb-8">
        <ShieldCheck className="w-24 h-24 text-blue-600 mx-auto mb-6" />
        <h1 className="text-5xl font-extrabold text-gray-900 tracking-tight mb-4">
          Publisher<span className="text-blue-600">Trust AI</span>
        </h1>
        <p className="text-xl text-gray-600 max-w-2xl mx-auto leading-relaxed">
          The autonomous Editorial Trust Engine. Reconcile versions, track corrections, and verify print-ready finals with AI-powered confidence scoring.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-12 max-w-4xl w-full text-left">
        <div className="bg-white p-6 rounded-xl border border-gray-100 shadow-sm">
          <FileSearch className="w-8 h-8 text-blue-500 mb-4" />
          <h3 className="text-lg font-bold text-gray-900 mb-2">Meaningful Diffs</h3>
          <p className="text-gray-600 text-sm">Automatically ignores whitespace and layout noise to highlight critical semantic shifts like numbers and relocations.</p>
        </div>
        <div className="bg-white p-6 rounded-xl border border-gray-100 shadow-sm">
          <CheckCircle className="w-8 h-8 text-green-500 mb-4" />
          <h3 className="text-lg font-bold text-gray-900 mb-2">Correction Tracking</h3>
          <p className="text-gray-600 text-sm">Upload an optional list of editorial corrections and watch the AI trace their lifecycle across your version chain.</p>
        </div>
        <div className="bg-white p-6 rounded-xl border border-gray-100 shadow-sm">
          <ShieldCheck className="w-8 h-8 text-indigo-500 mb-4" />
          <h3 className="text-lg font-bold text-gray-900 mb-2">Safety Guaranteed</h3>
          <p className="text-gray-600 text-sm">Low-confidence ambiguous changes are never silently resolved. They are securely routed to a human review queue.</p>
        </div>
      </div>

      <button
        onClick={() => navigate('/upload')}
        className="group relative inline-flex items-center justify-center px-8 py-4 font-bold text-white bg-blue-600 rounded-full overflow-hidden transition-all hover:bg-blue-700 hover:scale-105 shadow-xl cursor-pointer"
      >
        <span className="mr-2 text-lg">Get Started</span>
        <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
      </button>
    </div>
  );
}
