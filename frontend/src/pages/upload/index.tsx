import React, { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { UploadCloud, File, X, CheckCircle, Plus, FileText, Download, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';
import { useNavigate } from 'react-router-dom';
import { runPipeline } from '../../lib/api';

interface ChainNode {
  id: string;
  file: globalThis.File | null;
  fileType: string;
  label: string;
  error: string | null;
}

const SUPPORTED_TYPES = ['DOCX', 'PDF', 'EPUB', 'INDD', 'IDML', 'TXT'];

export default function UploadPage() {
  const navigate = useNavigate();
  const [nodes, setNodes] = useState<ChainNode[]>(
    Array.from({ length: 5 }).map((_, i) => ({
      id: String(i + 1),
      file: null,
      fileType: '',
      label: '',
      error: null
    }))
  );
  
  const [correctionsFile, setCorrectionsFile] = useState<globalThis.File | null>(null);
  const [isReconciling, setIsReconciling] = useState(false);
  const [step, setStep] = useState(0);

  const steps = [
    "Normalizing Documents...",
    "Running LCS Alignment...",
    "Matching Corrections...",
    "Computing Confidence Scores...",
    "Comparing Final Candidates...",
    "Generating Trust Report..."
  ];

  // Derive state
  const filledNodesCount = nodes.filter(n => n.file).length;
  const isMinimumMet = filledNodesCount >= 2;
  const lastFilledIndex = nodes.map(n => !!n.file).lastIndexOf(true);
  
  const validateDocx = async (file: globalThis.File): Promise<boolean> => {
    if (!file.name.toLowerCase().endsWith('.docx')) return true;
    return new Promise((resolve) => {
      const reader = new FileReader();
      reader.onloadend = (e) => {
        if (!e.target || !e.target.result) {
           resolve(false);
           return;
        }
        const arr = new Uint8Array(e.target.result as ArrayBuffer).subarray(0, 4);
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

  const handleDrop = (e: React.DragEvent, index: number) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      processFile(e.dataTransfer.files[0], index);
    }
  };

  const processFile = async (file: globalThis.File, index: number) => {
    const ext = file.name.split('.').pop()?.toUpperCase() || '';
    let error = null;
    let fileType = '';

    if (SUPPORTED_TYPES.includes(ext)) {
      fileType = ext;
    } else {
      error = "Unsupported format — please upload DOCX, PDF, EPUB, or INDD";
    }

    if (!error) {
      const isValid = await validateDocx(file);
      if (!isValid) {
        error = "File is not a valid DOCX — possibly a legacy .doc file or corrupted upload";
      }
    }

    setNodes(prev => {
      const newNodes = [...prev];
      newNodes[index] = {
        ...newNodes[index],
        file: error ? null : file,
        fileType,
        error
      };
      return newNodes;
    });
  };

  const removeFile = (index: number) => {
    setNodes(prev => {
      const newNodes = [...prev];
      newNodes[index] = {
        ...newNodes[index],
        file: null,
        fileType: '',
        error: null
      };
      return newNodes;
    });
  };

  const updateNode = (index: number, field: keyof ChainNode, value: string) => {
    setNodes(prev => {
      const newNodes = [...prev];
      newNodes[index] = { ...newNodes[index], [field]: value };
      return newNodes;
    });
  };

  const addNode = () => {
    setNodes(prev => [
      ...prev,
      { id: String(prev.length + 1), file: null, fileType: '', label: '', error: null }
    ]);
  };

  const handleCorrectionsDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setCorrectionsFile(e.dataTransfer.files[0]);
    }
  };

  const handleRunReconciliation = async () => {
    const validFiles = nodes.map(n => n.file).filter(f => f !== null) as globalThis.File[];
    setIsReconciling(true);
    setStep(0);
    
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
        setIsReconciling(false);
        const errMsg = err.response?.data?.detail || err.message || "Pipeline failed.";
        alert(`Pipeline failed: ${errMsg}`);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-900 pb-32">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-40">
        <div className="container mx-auto px-6 py-4 flex items-center justify-between">
          <div className="font-bold text-xl text-slate-900">PublisherTrust AI</div>
          <div className="flex items-center space-x-4">
            <Badge variant="secondary" className="text-sm font-medium">Step 1 of 2 — Upload Versions</Badge>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-6 py-12 max-w-7xl">
        {/* Page Title */}
        <div className="mb-12">
          <h1 className="text-3xl font-bold text-slate-900 mb-2">Build Your Version Chain</h1>
          <p className="text-slate-600">
            Upload your files in chronological order (left to right). The timeline is processed sequentially to reconstruct the editorial history.
          </p>
        </div>

        {/* Chain Visualization */}
        <div className="mb-8 overflow-x-auto pb-8">
          <div className="flex flex-col md:flex-row items-start md:items-stretch gap-6 md:gap-0 relative min-w-max md:min-w-0">
            {nodes.map((node, i) => {
              const isRequired = i < 2;
              const isFilled = !!node.file;
              const hasLeftNeighbor = i > 0 && !!nodes[i - 1].file;
              const connectorActive = isFilled && hasLeftNeighbor;

              return (
                <div key={node.id} className="relative flex-1 flex flex-col items-center group w-full md:w-auto min-w-[240px]">
                  {/* Connector Line (Desktop) */}
                  {i > 0 && (
                    <div className="hidden md:block absolute top-[100px] left-[-50%] w-full h-1 -z-10 -translate-y-1/2 overflow-hidden">
                      <div className="w-full h-full border-t-2 border-dashed border-slate-300 absolute"></div>
                      <motion.div 
                        className="h-full bg-indigo-500 absolute top-0 left-0"
                        initial={{ width: 0 }}
                        animate={{ width: connectorActive ? '100%' : '0%' }}
                        transition={{ duration: 0.5, ease: "easeInOut" }}
                      />
                    </div>
                  )}
                  {/* Connector Line (Mobile) */}
                  {i > 0 && (
                    <div className="md:hidden absolute top-[-24px] left-[50%] w-0.5 h-6 -z-10 -translate-x-1/2 overflow-hidden">
                      <div className="w-full h-full border-l-2 border-dashed border-slate-300 absolute"></div>
                      <motion.div 
                        className="w-full bg-indigo-500 absolute top-0 left-0"
                        initial={{ height: 0 }}
                        animate={{ height: connectorActive ? '100%' : '0%' }}
                        transition={{ duration: 0.5, ease: "easeInOut" }}
                      />
                    </div>
                  )}

                  {/* Badges (Earliest / Most Recent) */}
                  <div className="h-6 mb-2 w-full flex justify-center">
                    {i === 0 && <Badge variant="secondary" className="bg-slate-200 text-slate-700 text-[10px] uppercase tracking-wider">Earliest</Badge>}
                    {i > 0 && i === lastFilledIndex && <Badge className="bg-indigo-100 text-indigo-700 hover:bg-indigo-100 text-[10px] uppercase tracking-wider">Most Recent</Badge>}
                  </div>

                  {/* Dropzone Card */}
                  <div className="w-full px-2 mb-4">
                    <Card 
                      className={cn(
                        "h-[160px] border-2 border-dashed transition-all relative overflow-hidden group-hover:border-indigo-400 group-hover:bg-indigo-50/30",
                        isFilled ? "border-indigo-500 bg-indigo-50/10 border-solid" : "border-slate-300 bg-white",
                        !isRequired && !isFilled ? "opacity-60 hover:opacity-100" : ""
                      )}
                      onDragOver={(e) => e.preventDefault()}
                      onDrop={(e) => handleDrop(e, i)}
                    >
                      <AnimatePresence mode="wait">
                        {!isFilled ? (
                          <motion.div 
                            key="empty"
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            className="absolute inset-0 flex flex-col items-center justify-center p-4 text-center cursor-pointer"
                            onClick={() => {
                              const input = document.createElement('input');
                              input.type = 'file';
                              input.onchange = (e: any) => {
                                if (e.target.files && e.target.files.length > 0) {
                                  processFile(e.target.files[0], i);
                                }
                              };
                              input.click();
                            }}
                          >
                            <UploadCloud className="w-8 h-8 text-slate-400 mb-2 group-hover:text-indigo-500 group-hover:scale-110 transition-transform" />
                            <div className="text-sm font-medium text-slate-700">V{node.id}</div>
                            <div className="text-xs text-slate-500 mt-1">Drop file or click</div>
                            {!isRequired && <div className="text-[10px] text-slate-400 uppercase tracking-widest mt-2 font-semibold">Optional</div>}
                          </motion.div>
                        ) : (
                          <motion.div 
                            key="filled"
                            initial={{ scale: 0.9, opacity: 0 }}
                            animate={{ scale: 1, opacity: 1 }}
                            className="absolute inset-0 flex flex-col items-center justify-center p-4 bg-white"
                          >
                            <button 
                              onClick={() => removeFile(i)}
                              className="absolute top-2 right-2 p-1 rounded-full text-slate-400 hover:text-red-500 hover:bg-red-50 transition-colors"
                            >
                              <X className="w-4 h-4" />
                            </button>
                            <CheckCircle className="w-8 h-8 text-green-500 mb-2" />
                            <div className="text-sm font-semibold text-slate-900 w-full truncate text-center" title={node.file?.name}>
                              {node.file?.name}
                            </div>
                            <div className="text-xs text-slate-500 mt-1">
                              {(node.file!.size / 1024 / 1024).toFixed(2)} MB
                            </div>
                            <Badge variant="outline" className="mt-2 text-[10px] bg-slate-50">
                              {node.fileType}
                            </Badge>
                          </motion.div>
                        )}
                      </AnimatePresence>
                    </Card>
                    
                    {/* Error Toast Inline */}
                    <AnimatePresence>
                      {node.error && (
                        <motion.div 
                          initial={{ opacity: 0, y: -10, height: 0 }}
                          animate={{ opacity: 1, y: 0, height: 'auto' }}
                          exit={{ opacity: 0, height: 0 }}
                          className="text-xs text-red-600 bg-red-50 p-2 rounded border border-red-100 mt-2 text-center"
                        >
                          {node.error}
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>

                  {/* Metadata Inputs */}
                  <div className={cn("w-full px-2 space-y-3 transition-opacity", isFilled ? "opacity-100" : "opacity-30 pointer-events-none")}>
                    <div>
                      <label className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-1 block">File Type</label>
                      <select 
                        className="w-full text-sm border-slate-200 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 bg-white border p-2"
                        value={node.fileType}
                        onChange={(e) => updateNode(i, 'fileType', e.target.value)}
                      >
                        <option value="">Select...</option>
                        <option value="DOCX">DOCX</option>
                        <option value="PDF">PDF</option>
                        <option value="EPUB">EPUB</option>
                        <option value="INDD">INDD / IDML</option>
                        <option value="TXT">TXT</option>
                      </select>
                    </div>
                    <div>
                      <label className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider mb-1 block">Label (Optional)</label>
                      <input 
                        type="text" 
                        placeholder="e.g. Editor Pass"
                        className="w-full text-sm border-slate-200 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 border p-2"
                        value={node.label}
                        onChange={(e) => updateNode(i, 'label', e.target.value)}
                      />
                    </div>
                  </div>
                </div>
              );
            })}
            
            {/* Add Node Button */}
            <div className="flex items-center justify-center min-w-[240px] px-2 pt-[30px] md:pt-0">
              <Button 
                variant="ghost" 
                className="h-[160px] w-full border-2 border-dashed border-slate-200 text-slate-400 hover:text-indigo-600 hover:border-indigo-300 hover:bg-indigo-50/50 flex flex-col"
                onClick={addNode}
              >
                <Plus className="w-8 h-8 mb-2" />
                <span>Add another version</span>
              </Button>
            </div>
          </div>
        </div>

        {/* Validation Status Strip */}
        <div className="mb-12 flex justify-center">
          <div className={cn(
            "px-6 py-3 rounded-full text-sm font-medium flex items-center transition-colors",
            isMinimumMet ? "bg-green-100 text-green-800" : "bg-slate-100 text-slate-600"
          )}>
            {isMinimumMet ? (
              <><CheckCircle className="w-5 h-5 mr-2" /> Chain ready — {filledNodesCount} versions, minimum met.</>
            ) : (
              <>{filledNodesCount} of {nodes.length} slots filled — {Math.max(0, 2 - filledNodesCount)} more required.</>
            )}
          </div>
        </div>

        {/* Corrections List Upload */}
        <div className="max-w-2xl mx-auto mb-20">
          <Card className="p-8 border-slate-200 shadow-sm bg-white">
            <div className="flex flex-col md:flex-row gap-8 items-start">
              <div className="flex-1">
                <h3 className="text-lg font-bold text-slate-900 mb-2">Intended Corrections List</h3>
                <p className="text-sm text-slate-600 mb-4">
                  List the fixes you expect to see applied — we'll trace each one across your version chain.
                </p>
                <a href="#" className="text-sm text-indigo-600 font-medium flex items-center hover:underline">
                  <Download className="w-4 h-4 mr-1" /> Download template
                </a>
              </div>
              <div className="flex-1 w-full">
                <input
                  type="file"
                  className="hidden"
                  id="corrections-upload"
                  accept=".csv,.json"
                  onChange={(e) => {
                    if (e.target.files && e.target.files.length > 0) {
                      setCorrectionsFile(e.target.files[0]);
                      e.target.value = '';
                    }
                  }}
                />
                <label 
                  htmlFor="corrections-upload"
                  className={cn(
                    "border-2 border-dashed rounded-xl p-6 flex flex-col items-center justify-center text-center cursor-pointer transition-colors w-full h-full",
                    correctionsFile ? "border-green-400 bg-green-50" : "border-slate-300 hover:border-indigo-400 hover:bg-indigo-50/50 bg-slate-50"
                  )}
                  onDragOver={(e) => e.preventDefault()}
                  onDrop={handleCorrectionsDrop}
                >
                  {correctionsFile ? (
                    <>
                      <FileText className="w-8 h-8 text-green-500 mb-2" />
                      <div className="text-sm font-semibold text-slate-900">{correctionsFile.name}</div>
                      <button 
                        onClick={(e) => { e.stopPropagation(); setCorrectionsFile(null); }}
                        className="text-xs text-red-500 mt-2 hover:underline"
                      >
                        Remove file
                      </button>
                    </>
                  ) : (
                    <>
                      <UploadCloud className="w-8 h-8 text-slate-400 mb-2" />
                      <div className="text-sm font-medium text-slate-700">Drop CSV or JSON</div>
                      <div className="text-xs text-slate-500 mt-1">or click to browse</div>
                    </>
                  )}
                </label>
              </div>
            </div>
          </Card>
        </div>
      </main>

      {/* Primary Action Sticky Band */}
      <div className="fixed bottom-0 left-0 w-full bg-white border-t border-slate-200 p-4 shadow-[0_-10px_40px_rgba(0,0,0,0.05)] z-50">
        <div className="container mx-auto px-6 flex flex-col sm:flex-row items-center justify-between max-w-7xl">
          <div className="text-sm text-slate-500 mb-4 sm:mb-0">
            {!isMinimumMet && "Upload at least 2 versions to continue. (Corrections list optional)"}
            {isMinimumMet && "Minimum requirements met. Ready to process."}
          </div>
          <Button 
            size="lg" 
            className="w-full sm:w-auto px-12 py-6 text-lg rounded-full font-bold relative overflow-hidden"
            disabled={!isMinimumMet || isReconciling}
            onClick={handleRunReconciliation}
          >
            <AnimatePresence mode="wait">
              {isReconciling ? (
                <motion.div 
                  key="loading"
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  className="flex items-center"
                >
                  <Loader2 className="w-5 h-5 mr-2 animate-spin" /> Processing Chain...
                </motion.div>
              ) : (
                <motion.div
                  key="idle"
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                >
                  Run Reconciliation
                </motion.div>
              )}
            </AnimatePresence>
          </Button>
        </div>
      </div>

      <AnimatePresence>
        {isReconciling && (
          <motion.div 
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm flex items-center justify-center z-[100]"
          >
            <motion.div 
              initial={{ scale: 0.95 }} animate={{ scale: 1 }}
              className="bg-white p-8 rounded-2xl shadow-2xl max-w-md w-full"
            >
              <div className="flex items-center space-x-4 mb-6">
                <Loader2 className="w-8 h-8 text-indigo-600 animate-spin" />
                <h2 className="text-xl font-semibold text-slate-900">Executing Pipeline</h2>
              </div>
              <div className="space-y-4">
                {steps.map((s, idx) => (
                  <div key={idx} className={`flex items-center transition-opacity duration-300 ${idx === step ? 'opacity-100 font-medium text-indigo-700' : idx < step ? 'opacity-50 text-slate-500' : 'opacity-30 text-slate-400'}`}>
                    <div className={`w-3 h-3 rounded-full mr-3 flex-shrink-0 ${idx === step ? 'bg-indigo-600 animate-pulse' : idx < step ? 'bg-green-500' : 'bg-slate-300'}`} />
                    <span className="text-sm">{s}</span>
                    {idx < step && <CheckCircle className="w-4 h-4 text-green-500 ml-auto flex-shrink-0" />}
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
