import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { FileUp, File, CheckCircle2, ChevronRight, Loader2, ListPlus } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { runPipeline } from '../lib/api';

export function UploadPage() {
  const navigate = useNavigate();
  const [files, setFiles] = useState<(window.File | null)[]>([null, null, null, null, null]);
  const [correctionsFile, setCorrectionsFile] = useState<window.File | null>(null);
  const [processing, setProcessing] = useState(false);
  const [step, setStep] = useState(0);
  const [activeFileIndex, setActiveFileIndex] = useState<number | null>(null);

  const correctionsInputRef = useRef<HTMLInputElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const steps = [
    "Normalizing Documents...",
    "Running LCS Alignment...",
    "Matching Corrections...",
    "Computing Confidence Scores...",
    "Comparing Final Candidates...",
    "Generating Trust Report..."
  ];

  const validateDocx = async (file: window.File): Promise<boolean> => {
    if (!file.name.toLowerCase().endsWith('.docx')) return true;
    return new Promise((resolve) => {
      const reader = new FileReader();
      reader.onloadend = (e) => {
        if (!e.target || !e.target.result) {
           resolve(false);
           return;
        }
        const arr = new Uint8Array(e.target.result as ArrayBuffer).subarray(0, 4);
        // PK\x03\x04 is [80, 75, 3, 4]
        if (arr.length >= 4 && arr[0] === 80 && arr[1] === 75 && arr[2] === 3 && arr[3] === 4) {
          resolve(true);
        } else {
          resolve(false);
        }
      };
      reader.onerror = () => resolve(false);
      reader.readAsArrayBuffer(file.slice(0, 4));
    });
  };

  const handleDrop = async (index: number, e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const file = e.dataTransfer.files[0];
      const isValid = await validateDocx(file);
      if (!isValid) {
        alert("File is not a valid DOCX — possibly a legacy .doc file or corrupted upload");
        return;
      }
      const newFiles = [...files];
      newFiles[index] = file;
      setFiles(newFiles);
    }
  };
  
  const handleCorrectionsDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setCorrectionsFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0 && activeFileIndex !== null) {
      const file = e.target.files[0];
      const isValid = await validateDocx(file);
      if (!isValid) {
        alert("File is not a valid DOCX — possibly a legacy .doc file or corrupted upload");
        e.target.value = '';
        return;
      }
      const newFiles = [...files];
      newFiles[activeFileIndex] = file;
      setFiles(newFiles);
      // Reset input so the same file can be selected again if needed
      e.target.value = '';
    }
  };

  const handleCorrectionsChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setCorrectionsFile(e.target.files[0]);
      e.target.value = '';
    }
  };

  const triggerFileInput = (index: number) => {
    setActiveFileIndex(index);
    if (fileInputRef.current) fileInputRef.current.click();
  };
  
  const mostRecentIndex = [...files].reduce((acc, curr, idx) => curr !== null ? idx : acc, -1);

  const handleRunPipeline = async () => {
    const validFiles = files.filter(f => f !== null) as window.File[];
    if (validFiles.length === 0) {
        alert("Please upload at least one version chain file.");
        return;
    }

    setProcessing(true);
    
    // Simulate steps purely for UI UX while API processes
    let currentStep = 0;
    const interval = setInterval(() => {
      currentStep++;
      if (currentStep < steps.length) {
        setStep(currentStep);
      }
    }, 1500);

    try {
        const report = await runPipeline(validFiles, correctionsFile);
        clearInterval(interval);
        setStep(steps.length - 1);
        setTimeout(() => {
            navigate('/dashboard', { state: { report } });
        }, 500);
    } catch (err: any) {
        console.error(err);
        clearInterval(interval);
        setProcessing(false);
        const errMsg = err.response?.data?.detail || err.message || "Pipeline failed.";
        alert(`Pipeline failed: ${errMsg}`);
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Version Chain Assembly</h1>
        <p className="text-gray-600">Click or drag and drop manuscript iterations and your corrections list to begin.</p>
      </div>

      <input 
        type="file" 
        className="hidden" 
        ref={correctionsInputRef} 
        onChange={handleCorrectionsChange} 
        accept=".json"
      />
      <input 
        type="file" 
        className="hidden" 
        ref={fileInputRef} 
        onChange={handleFileChange} 
        accept=".docx,.pdf,.idml"
      />

      <div 
        onClick={() => correctionsInputRef.current?.click()}
        onDragOver={(e) => e.preventDefault()}
        onDrop={handleCorrectionsDrop}
        className={`w-full max-w-lg mx-auto border-2 border-dashed rounded-xl flex flex-col items-center justify-center p-6 transition-colors cursor-pointer ${correctionsFile ? 'border-indigo-500 bg-indigo-50 hover:bg-indigo-100' : 'border-gray-300 hover:border-gray-400 bg-gray-50'}`}
      >
        <span className="text-sm font-semibold text-indigo-700 uppercase tracking-wider mb-2">Corrections List JSON (Optional)</span>
        {correctionsFile ? (
          <>
            <File className="w-10 h-10 text-indigo-500 mb-2" />
            <span className="text-sm font-medium text-center truncate w-full text-gray-700">{correctionsFile.name}</span>
          </>
        ) : (
          <>
            <ListPlus className="w-8 h-8 text-gray-400 mb-2" />
            <span className="text-sm text-gray-500 text-center">Click or drop corrections_list.json here</span>
          </>
        )}
      </div>

      <div className="flex items-center justify-between space-x-4 bg-white p-8 rounded-xl shadow-sm border border-gray-100 overflow-x-auto">
        {files.map((file, idx) => (
          <React.Fragment key={idx}>
            <div 
              onClick={() => triggerFileInput(idx)}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => handleDrop(idx, e)}
              className={`relative flex-shrink-0 w-48 h-48 border-2 border-dashed rounded-xl flex flex-col items-center justify-center p-4 transition-colors cursor-pointer ${file ? 'border-blue-500 bg-blue-50 hover:bg-blue-100' : 'border-gray-300 hover:border-gray-400 bg-gray-50'}`}
            >
              {idx === 0 && <span className="absolute -top-3 bg-gray-800 text-white text-xs px-2 py-1 rounded-full shadow-sm z-10">Earliest (V1)</span>}
              {idx === mostRecentIndex && idx !== 0 && <span className="absolute -top-3 bg-blue-600 text-white text-xs px-2 py-1 rounded-full shadow-sm z-10">Most Recent</span>}
              
              {file ? (
                <>
                  <File className="w-12 h-12 text-blue-500 mb-2" />
                  <span className="text-sm font-medium text-center truncate w-full text-gray-700" title={file.name}>{file.name}</span>
                  <CheckCircle2 className="absolute bottom-2 right-2 w-5 h-5 text-green-500" />
                </>
              ) : (
                <>
                  <FileUp className="w-8 h-8 text-gray-400 mb-2" />
                  <span className="text-sm text-gray-500 text-center">Click or drop V{idx + 1} here</span>
                </>
              )}
            </div>
            {idx < 4 && (
              <div className={`h-1 flex-1 min-w-[2rem] rounded-full transition-colors ${files[idx] && files[idx+1] ? 'bg-blue-500' : 'bg-gray-200'}`} />
            )}
          </React.Fragment>
        ))}
      </div>

      <div className="flex justify-end">
        <button 
          onClick={handleRunPipeline}
          disabled={!files[0] || processing}
          className="bg-blue-600 hover:bg-blue-700 text-white px-8 py-3 rounded-lg font-medium shadow-md transition-colors disabled:opacity-50 flex items-center cursor-pointer"
        >
          {processing ? 'Processing Pipeline...' : 'Run Reconciliation Engine'}
          {!processing && <ChevronRight className="w-5 h-5 ml-2" />}
        </button>
      </div>

      <AnimatePresence>
        {processing && (
          <motion.div 
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="fixed inset-0 bg-gray-900/40 backdrop-blur-sm flex items-center justify-center z-50"
          >
            <motion.div 
              initial={{ scale: 0.95 }} animate={{ scale: 1 }}
              className="bg-white p-8 rounded-2xl shadow-2xl max-w-md w-full"
            >
              <div className="flex items-center space-x-4 mb-6">
                <Loader2 className="w-8 h-8 text-blue-600 animate-spin" />
                <h2 className="text-xl font-semibold text-gray-900">Executing Pipeline</h2>
              </div>
              <div className="space-y-4">
                {steps.map((s, idx) => (
                  <div key={idx} className={`flex items-center transition-opacity duration-300 ${idx === step ? 'opacity-100 font-medium text-blue-700' : idx < step ? 'opacity-50 text-gray-500' : 'opacity-30 text-gray-400'}`}>
                    <div className={`w-3 h-3 rounded-full mr-3 ${idx === step ? 'bg-blue-600 animate-pulse' : idx < step ? 'bg-green-500' : 'bg-gray-300'}`} />
                    {s}
                    {idx < step && <CheckCircle2 className="w-4 h-4 text-green-500 ml-auto" />}
                  </div>
                ))}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
