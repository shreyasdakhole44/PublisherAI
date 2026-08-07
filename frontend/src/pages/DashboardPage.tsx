import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Download, FileText, FileCode, CheckCircle, AlertTriangle, ChevronDown, ChevronUp } from 'lucide-react';
import { ReportAssistant } from '../components/ReportAssistant';
import { API_URL } from '../lib/api';

const ExpandableText = ({ text, maxLength = 150 }: { text: string, maxLength?: number }) => {
  const [expanded, setExpanded] = useState(false);
  if (!text) return null;
  if (text.length <= maxLength) return <span>{text}</span>;
  return (
    <span>
      {expanded ? text : `${text.substring(0, maxLength)}...`}
      <button 
        onClick={() => setExpanded(!expanded)} 
        className="ml-2 text-blue-600 hover:text-blue-800 text-xs font-semibold inline-flex items-center cursor-pointer"
      >
        {expanded ? <><ChevronUp className="w-3 h-3 mr-1"/>Show less</> : <><ChevronDown className="w-3 h-3 mr-1"/>Show more</>}
      </button>
    </span>
  );
};

export function DashboardPage() {
  const [activeTab, setActiveTab] = useState(0);
  const [meaningfulSort, setMeaningfulSort] = useState('priority');
  const location = useLocation();
  const navigate = useNavigate();
  
  const report = location.state?.report;

  const handleExport = async (format: 'pdf' | 'html' | 'json') => {
    if (format === 'json') {
      const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(report, null, 2));
      const downloadAnchorNode = document.createElement('a');
      downloadAnchorNode.setAttribute("href",     dataStr);
      downloadAnchorNode.setAttribute("download", `trust_report_${report.report_id}.json`);
      document.body.appendChild(downloadAnchorNode);
      downloadAnchorNode.click();
      downloadAnchorNode.remove();
    } else {
      try {
        const response = await fetch(`${API_URL}/reports/${report.report_id}/export/${format}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(report)
        });
        if (!response.ok) throw new Error(`Export failed: ${response.statusText}`);
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `trust_report_${report.report_id}.${format}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
      } catch (err: any) {
        console.error("Export error", err);
        alert(`Failed to export ${format.toUpperCase()}: ${err.message}`);
      }
    }
  };

  if (!report) {
    return (
      <div className="text-center mt-20">
        <h2 className="text-2xl font-bold text-gray-800 mb-4">No Report Data Found</h2>
        <button onClick={() => navigate('/')} className="px-6 py-2 bg-blue-600 text-white rounded-lg cursor-pointer hover:bg-blue-700">Back to Upload</button>
      </div>
    );
  }

  const tabs = [
    "Chain Summary",
    "Corrections",
    "Meaningful Changes",
    "Final Recommendation",
    "Review Queue",
    "Audit Evidence",
    "Version Matrix",
    "Layout & Formatting"
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Editorial Trust Report</h1>
        <div className="flex space-x-3">
          <button 
            onClick={() => handleExport('pdf')}
            className="flex items-center px-4 py-2 bg-blue-600 border border-transparent rounded-md shadow-sm text-sm font-medium text-white hover:bg-blue-700 cursor-pointer"
          >
            <Download className="w-4 h-4 mr-2" />
            Download Trust Correction Report
          </button>
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="border-b border-gray-200 flex overflow-x-auto">
          {tabs.map((tab, idx) => (
            <button
              key={idx}
              onClick={() => setActiveTab(idx)}
              className={`px-6 py-4 text-sm font-medium whitespace-nowrap transition-colors cursor-pointer ${
                activeTab === idx 
                  ? 'border-b-2 border-blue-500 text-blue-600 bg-blue-50/50' 
                  : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50'
              }`}
            >
              {tab}
            </button>
          ))}
        </div>

        <div className="p-6 min-h-[400px]">
          {activeTab === 0 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold text-gray-900">Version-Chain Summary</h2>
              <div className="grid grid-cols-2 gap-4">
                <div className="p-4 bg-gray-50 rounded-lg border border-gray-100">
                  <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wider mb-2">Files Processed</h3>
                  <ul className="space-y-2 text-sm text-gray-800">
                    {report.section_1_summary.files_in_sequence.map((f: any, i: number) => (
                      <li key={i} className="flex items-center"><CheckCircle className="w-4 h-4 text-green-500 mr-2"/> {f.file_name}</li>
                    ))}
                  </ul>
                </div>
                {report.section_1_summary.extraction_warnings.length > 0 && (
                <div className="p-4 bg-yellow-50 rounded-lg border border-yellow-100">
                  <h3 className="text-sm font-medium text-yellow-800 uppercase tracking-wider mb-2 flex items-center">
                    <AlertTriangle className="w-4 h-4 mr-2"/> Extraction Warnings
                  </h3>
                  {report.section_1_summary.extraction_warnings.map((w: any, i: number) => (
                    <p key={i} className="text-sm text-yellow-700 mb-1">• {w.message || w}</p>
                  ))}
                </div>
                )}
              </div>
            </div>
          )}
          
          {activeTab === 1 && (
            <div className="space-y-4">
              <h2 className="text-xl font-semibold text-gray-900">Correction Timeline</h2>
              <table className="min-w-full divide-y divide-gray-200 border border-gray-200 rounded-lg overflow-hidden">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">ID</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Target Text</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">First Appearance</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Final Status</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {report.section_2_corrections.timeline_items.map((item: any, i: number) => {
                    const statusColors: any = {
                      'applied': 'bg-green-100 text-green-800',
                      'retained': 'bg-blue-100 text-blue-800',
                      'reverted': 'bg-red-100 text-red-800',
                      'not_found': 'bg-gray-100 text-gray-800',
                      'uncertain': 'bg-yellow-100 text-yellow-800',
                    };
                    return (
                      <tr key={i}>
                        <td className="px-6 py-4 text-sm text-gray-900 font-medium">{item.correction_id}</td>
                        <td className="px-6 py-4 text-sm text-gray-900">
                          {(() => {
                            if (!item.description) {
                              console.warn(`Correction ${item.correction_id} rendered with empty description!`);
                              return <span className="text-red-500 italic">No description provided</span>;
                            }
                            return item.description;
                          })()}
                        </td>
                        <td className="px-6 py-4 text-sm text-gray-500">"{item.target_text}"</td>
                        <td className="px-6 py-4 text-sm text-gray-500">{item.first_appeared_version || 'N/A'}</td>
                        <td className="px-6 py-4 whitespace-nowrap"><span className={`px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${statusColors[item.final_outcome] || 'bg-gray-100 text-gray-800'}`}>{item.final_outcome.toUpperCase()}</span></td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}

          {activeTab === 2 && (
            <div className="space-y-4">
               <div className="flex items-center justify-between">
                 <h2 className="text-xl font-semibold text-gray-900">Meaningful Changes ({report.section_3_meaningful_changes.total_meaningful_diffs})</h2>
                 <div className="flex space-x-2 text-sm">
                   <button 
                     onClick={() => setMeaningfulSort('priority')} 
                     className={`px-3 py-1 rounded border ${meaningfulSort === 'priority' ? 'bg-indigo-50 border-indigo-200 text-indigo-700 font-medium' : 'bg-white border-gray-200 text-gray-600 hover:bg-gray-50'}`}
                   >
                     Sort by Priority
                   </button>
                   <button 
                     onClick={() => setMeaningfulSort('version')} 
                     className={`px-3 py-1 rounded border ${meaningfulSort === 'version' ? 'bg-indigo-50 border-indigo-200 text-indigo-700 font-medium' : 'bg-white border-gray-200 text-gray-600 hover:bg-gray-50'}`}
                   >
                     Sort by Version
                   </button>
                 </div>
               </div>

               {/* Classification Legend */}
               <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 my-6 text-sm shadow-sm">
                 <h3 className="font-semibold text-gray-800 mb-3 uppercase tracking-wider text-xs">Diff Classification Rules</h3>
                 <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                   <div className="space-y-1">
                     <div className="flex items-center text-gray-700 font-medium mb-2">
                       <span className="w-3 h-3 bg-gray-300 rounded-full mr-2"></span>
                       Layout-only Changes
                     </div>
                     <p className="text-gray-500 text-xs">Whitespace differences, line wrapping, hyphenation changes, and formatting artifacts.</p>
                     <p className="text-gray-600 font-medium text-xs mt-2 bg-gray-200 px-2 py-1 rounded inline-block">Action: Suppressed</p>
                   </div>
                   
                   <div className="space-y-1 border-t md:border-t-0 md:border-l border-gray-200 pt-4 md:pt-0 md:pl-6">
                     <div className="flex items-center text-red-700 font-medium mb-2">
                       <span className="w-3 h-3 bg-red-500 rounded-full mr-2"></span>
                       Number / Reference
                     </div>
                     <p className="text-gray-500 text-xs">Dates, numerical values, citation numbers, Figure/Table references, and cross-references.</p>
                     <p className="text-red-700 font-medium text-xs mt-2 bg-red-100 px-2 py-1 rounded inline-block">Action: High Priority</p>
                   </div>

                   <div className="space-y-1 border-t md:border-t-0 md:border-l border-gray-200 pt-4 md:pt-0 md:pl-6">
                     <div className="flex items-center text-gray-700 font-medium mb-2">
                       <span className="w-3 h-3 bg-gray-500 rounded-full mr-2"></span>
                       Content Changes
                     </div>
                     <p className="text-gray-500 text-xs">Word substitutions, sentence additions/deletions, paragraph modifications, and rewrites.</p>
                     <p className="text-gray-600 font-medium text-xs mt-2 bg-gray-200 px-2 py-1 rounded inline-block">Action: Medium Priority</p>
                   </div>
                 </div>
               </div>
               
               {(() => {
                  const allDiffs = [
                    ...(report.section_3_meaningful_changes.high_priority_numeric_diffs || []).map((d: any) => ({...d, category: 'numeric'})),
                    ...(report.section_3_meaningful_changes.content_changes || []).map((d: any) => ({...d, category: 'content'})),
                    ...(report.section_3_meaningful_changes.relocated_blocks || []).map((d: any) => ({...d, category: 'relocated'}))
                  ];
                  
                  if (meaningfulSort === 'priority') {
                    const order: any = { 'numeric': 1, 'content': 2, 'relocated': 3 };
                    allDiffs.sort((a, b) => {
                      if (order[a.category] !== order[b.category]) return order[a.category] - order[b.category];
                      // For content, prioritize longer edits vs typos
                      if (a.category === 'content') {
                        const aWords = Math.abs((a.before_text || '').split(' ').length - (a.after_text || '').split(' ').length);
                        const bWords = Math.abs((b.before_text || '').split(' ').length - (b.after_text || '').split(' ').length);
                        return bWords - aWords; // Rewritten > Text Corrected
                      }
                      return 0;
                    });
                  } else {
                    allDiffs.sort((a, b) => {
                      if (a.source_version_id !== b.source_version_id) return a.source_version_id.localeCompare(b.source_version_id);
                      return a.target_version_id.localeCompare(b.target_version_id);
                    });
                  }
                  
                  return allDiffs.map((diff: any, i: number) => {
                    let label = "Content Modified";
                    let badgeClass = "bg-gray-100 text-gray-700 border-gray-300";
                    let cardClass = "bg-white border-gray-200 border-l-[6px] border-l-gray-400";
                    let summary = "Content was modified.";
                    
                    const beforeTokens = (diff.before_text || "").split(' ');
                    const afterTokens = (diff.after_text || "").split(' ');
                    
                    if (diff.category === 'numeric') {
                      label = "Number/Reference Changed";
                      badgeClass = "bg-red-100 text-red-800 border-red-300";
                      cardClass = "bg-white border-red-200 border-l-[6px] border-l-red-500";
                      
                      const oldNums = beforeTokens.filter((t: string) => /\d/.test(t) && !afterTokens.includes(t));
                      const newNums = afterTokens.filter((t: string) => /\d/.test(t) && !beforeTokens.includes(t));
                      
                      if (oldNums.length > 0 && newNums.length > 0) {
                        summary = `Number or reference changed from ${oldNums.join(', ')} to ${newNums.join(', ')}`;
                      } else if (newNums.length > 0) {
                        summary = `Number or reference added: ${newNums.join(', ')}`;
                      } else if (oldNums.length > 0) {
                        summary = `Number or reference removed: ${oldNums.join(', ')}`;
                      } else {
                         summary = "Numeric or reference value changed.";
                      }
                      
                    } else if (diff.category === 'content') {
                      const diffCount = Math.abs(beforeTokens.length - afterTokens.length) + beforeTokens.filter((t: string) => !afterTokens.includes(t)).length;
                      if (!diff.before_text) {
                        label = "Content Inserted";
                        summary = "New content was added.";
                      } else if (!diff.after_text) {
                        label = "Content Deleted";
                        summary = "Existing content was removed.";
                      } else if (diffCount > 8) {
                        label = "Content Rewritten";
                        summary = "Passage heavily reworded — meaning may have changed, review recommended.";
                      } else {
                        label = "Text Corrected";
                        badgeClass = "bg-yellow-50 text-yellow-800 border-yellow-300";
                        cardClass = "bg-white border-yellow-200 border-l-[6px] border-l-yellow-400";
                        const oldWords = beforeTokens.filter((t: string) => !afterTokens.includes(t));
                        const newWords = afterTokens.filter((t: string) => !beforeTokens.includes(t));
                        summary = `Corrected '${oldWords.slice(0, 3).join(' ')}' to '${newWords.slice(0, 3).join(' ')}'`;
                      }
                    } else if (diff.category === 'relocated') {
                      label = "Block Relocated";
                      badgeClass = "bg-blue-100 text-blue-800 border-blue-300";
                      cardClass = "bg-white border-blue-200 border-l-[6px] border-l-blue-500";
                      summary = `Content moved (Distance: ${diff.relocation_distance})`;
                    }
                    
                    // Simple token-based inline diffing
                    const renderInlineDiff = (oldText: string, newText: string) => {
                      if (!oldText || !newText) return <>{oldText || newText}</>;
                      const oldTok = oldText.split(/(\s+)/);
                      const newTok = newText.split(/(\s+)/);
                      
                      let res = [];
                      let i = 0, j = 0;
                      while (i < oldTok.length || j < newTok.length) {
                        if (i < oldTok.length && j < newTok.length && oldTok[i] === newTok[j]) {
                          res.push(<span key={`eq-${i}-${j}`}>{oldTok[i]}</span>);
                          i++; j++;
                        } else {
                          // Naive fallback: just show the rest as del/ins for now to avoid complex LCS in JS
                          // We'll scan ahead up to 5 tokens for a resync point
                          let found = false;
                          for (let lookahead = 1; lookahead < 5; lookahead++) {
                             if (i + lookahead < oldTok.length && j < newTok.length && oldTok[i+lookahead] === newTok[j]) {
                               for (let k = 0; k < lookahead; k++) res.push(<del key={`del-${i+k}`} className="bg-red-200 text-red-900 px-0.5 rounded line-through decoration-red-500">{oldTok[i+k]}</del>);
                               i += lookahead; found = true; break;
                             }
                             if (j + lookahead < newTok.length && i < oldTok.length && newTok[j+lookahead] === oldTok[i]) {
                               for (let k = 0; k < lookahead; k++) res.push(<ins key={`ins-${j+k}`} className="bg-green-200 text-green-900 px-0.5 rounded no-underline font-semibold">{newTok[j+k]}</ins>);
                               j += lookahead; found = true; break;
                             }
                          }
                          if (!found) {
                            if (i < oldTok.length) { res.push(<del key={`del-${i}`} className="bg-red-200 text-red-900 px-0.5 rounded line-through decoration-red-500">{oldTok[i]}</del>); i++; }
                            if (j < newTok.length) { res.push(<ins key={`ins-${j}`} className="bg-green-200 text-green-900 px-0.5 rounded no-underline font-semibold">{newTok[j]}</ins>); j++; }
                          }
                        }
                      }
                      return res;
                    };
                    
                    return (
                      <div key={`diff-${i}`} className={`p-5 rounded-r-lg mt-4 shadow-sm border ${cardClass}`}>
                        <div className="flex justify-between items-start mb-3">
                          <div>
                            <span className={`text-[10px] font-bold uppercase tracking-widest px-2 py-1 rounded border ${badgeClass}`}>{label}</span>
                            <h4 className="font-bold text-gray-900 text-sm mt-3">{summary}</h4>
                          </div>
                          <div className="flex flex-col items-end gap-1">
                            <span className="text-[11px] text-gray-500 font-mono bg-gray-100 border border-gray-200 px-2 py-0.5 rounded shadow-inner">Block ID: {diff.source_block_id || diff.target_block_id}</span>
                            <span className="text-[11px] text-gray-500 font-medium">Versions: {diff.source_version_id} ➝ {diff.target_version_id}</span>
                          </div>
                        </div>
                        <div className="bg-gray-50 p-4 rounded border border-gray-200 text-sm text-gray-800 leading-relaxed font-serif shadow-inner">
                          {diff.before_text && diff.after_text 
                            ? renderInlineDiff(diff.before_text, diff.after_text)
                            : diff.after_text ? <span className="bg-green-100 text-green-800 p-1 rounded font-semibold">{diff.after_text}</span> 
                            : <span className="bg-red-100 text-red-800 p-1 rounded line-through">{diff.before_text}</span>}
                        </div>
                      </div>
                    );
                  });
               })()}
            </div>
          )}

           {activeTab === 3 && (
             <div className="space-y-4">
                <h2 className="text-xl font-semibold text-gray-900">Final File Recommendation</h2>
                {report.section_4_recommendation.competing_finals_analyzed ? (
                  <div className="space-y-6">
                    <div className="p-6 bg-green-50 border border-green-200 rounded-xl shadow-sm">
                      <div className="flex items-center space-x-3 mb-2">
                        <CheckCircle className="w-8 h-8 text-green-600" />
                        <h3 className="text-2xl font-bold text-green-800">{report.section_4_recommendation.headline_summary}</h3>
                      </div>
                      <p className="text-green-700 font-medium mb-4">Recommended Final: {report.section_4_recommendation.recommended_candidate} (Score: {report.section_4_recommendation.compliance_score?.toFixed(1)}%)</p>
                      <ul className="list-disc pl-8 space-y-2 text-green-900 text-sm">
                        {report.section_4_recommendation.reasoning_bullets.map((b: string, i: number) => (
                          <li key={i}>{b}</li>
                        ))}
                      </ul>
                    </div>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      {[report.section_4_recommendation.candidate_a, report.section_4_recommendation.candidate_b].map((cand: any, idx: number) => {
                        if (!cand) return null;
                        const isRecommended = cand.candidate_id === report.section_4_recommendation.recommended_candidate;
                        return (
                          <div key={idx} className={`p-5 rounded-xl border ${isRecommended ? 'bg-green-50 border-green-300 shadow-md' : 'bg-white border-gray-200 shadow-sm'}`}>
                            <div className="flex justify-between items-center mb-4 border-b pb-2">
                              <h4 className="font-bold text-lg text-gray-900 truncate" title={cand.filename}>{cand.filename}</h4>
                              <span className={`px-3 py-1 rounded-full text-sm font-bold ${isRecommended ? 'bg-green-200 text-green-800' : 'bg-gray-100 text-gray-700'}`}>
                                Score: {(cand.score * 100).toFixed(1)}%
                              </span>
                            </div>
                            
                            <div className="space-y-4">
                              <div>
                                <h5 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Missing/Reverted Corrections</h5>
                                {cand.missing_corrections.length === 0 && cand.reverted_corrections.length === 0 ? (
                                  <p className="text-sm text-green-600 font-medium">None! Perfect retention.</p>
                                ) : (
                                  <ul className="list-disc pl-5 text-sm text-red-600 space-y-1">
                                    {cand.missing_corrections.map((c: string, i: number) => <li key={`m-${i}`}>Missing: {c}</li>)}
                                    {cand.reverted_corrections.map((c: string, i: number) => <li key={`r-${i}`}>Reverted: {c}</li>)}
                                  </ul>
                                )}
                              </div>
                              
                              <div>
                                <h5 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-2">Unexplained Changes</h5>
                                {cand.unexplained_changes.length === 0 ? (
                                  <p className="text-sm text-green-600 font-medium">None detected.</p>
                                ) : (
                                  <ul className="list-disc pl-5 text-sm text-yellow-600 space-y-1">
                                    {cand.unexplained_changes.map((u: any, i: number) => (
                                      <li key={`u-${i}`}>{u.description} ({u.diff_type})</li>
                                    ))}
                                  </ul>
                                )}
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ) : (
                  <div className="p-8 bg-blue-50 border border-blue-200 rounded-xl text-center shadow-sm flex flex-col items-center">
                    <FileText className="w-16 h-16 text-blue-400 mb-4" />
                    <h3 className="text-xl font-bold text-blue-900 mb-2">Single Final Version Chain</h3>
                    <p className="text-blue-700 max-w-lg mb-6">{report.section_4_recommendation.headline_summary}</p>
                    <button 
                      onClick={() => navigate('/upload')}
                      className="px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium shadow-md transition-colors"
                    >
                      Upload a second candidate final file to compare
                    </button>
                  </div>
                )}
             </div>
           )}

          {activeTab === 4 && (
            <div className="space-y-4">
               <h2 className="text-xl font-semibold text-gray-900">Human-Review Queue</h2>
               {!report.section_5_review_queue.requires_human_attention ? (
                   <p className="text-green-600">No items require human review. All findings meet high confidence thresholds.</p>
               ) : (
                   <div className="grid grid-cols-1 gap-4">
                     {report.section_5_review_queue.queue_items.map((item: any, i: number) => {
                       const confScore = (item.confidence.composite_score * 100).toFixed(0);
                       const barColor = item.confidence.composite_score > 0.7 ? 'bg-green-500' : item.confidence.composite_score > 0.4 ? 'bg-yellow-500' : 'bg-red-500';
                       return (
                         <div key={i} className="p-4 bg-white border border-gray-200 shadow-sm rounded-lg flex flex-col md:flex-row md:justify-between md:items-start gap-4">
                           <div className="flex-1">
                             <div className="flex items-center space-x-3 mb-2">
                               <span className="bg-red-100 text-red-800 text-xs font-bold px-2 py-1 rounded uppercase tracking-wider">{item.confidence.tier.replace('_', ' ')}</span>
                               <span className="text-xs font-mono text-gray-500">ID: {item.finding_id}</span>
                             </div>
                             <h4 className="font-bold text-gray-900 text-lg">{item.resolved_label || `Finding ID: ${item.finding_id}`}</h4>
                             <p className="text-sm text-gray-600 mt-1">{item.routing_reason}</p>
                             
                             {/* Evidence rendering */}
                             {item.raw_finding && (item.raw_finding.before_text || item.raw_finding.after_text || item.raw_finding.target_text) && (
                               <div className="mt-3 bg-gray-50 p-3 rounded border border-gray-200 grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
                                 {(item.raw_finding.before_text || item.raw_finding.target_text) && (
                                   <div>
                                     <span className="font-semibold text-gray-700 text-xs uppercase block mb-1">Before / Target:</span>
                                     <span className="line-through text-red-500 bg-red-50 px-1"><ExpandableText text={item.raw_finding.before_text || item.raw_finding.target_text} maxLength={100} /></span>
                                   </div>
                                 )}
                                 {item.raw_finding.after_text && (
                                   <div>
                                     <span className="font-semibold text-gray-700 text-xs uppercase block mb-1">After:</span>
                                     <span className="text-green-700 bg-green-50 px-1"><ExpandableText text={item.raw_finding.after_text} maxLength={100} /></span>
                                   </div>
                                 )}
                               </div>
                             )}
                           </div>
                           
                           <div className="flex flex-col items-end space-y-3 min-w-[150px]">
                             <div className="w-full">
                               <div className="flex justify-between text-xs mb-1">
                                 <span className="font-semibold text-gray-600">Confidence</span>
                                 <span className="font-bold text-gray-900">{confScore}%</span>
                               </div>
                               <div className="w-full bg-gray-200 rounded-full h-2">
                                 <div className={`${barColor} h-2 rounded-full`} style={{ width: `${confScore}%` }}></div>
                               </div>
                             </div>
                             <div className="flex space-x-2 w-full justify-end">
                               <button className="px-3 py-1 bg-green-50 text-green-700 border border-green-200 rounded text-sm font-medium hover:bg-green-100 cursor-pointer flex-1 md:flex-none">Approve</button>
                               <button className="px-3 py-1 bg-gray-50 text-gray-700 border border-gray-200 rounded text-sm font-medium hover:bg-gray-100 cursor-pointer flex-1 md:flex-none">Dismiss</button>
                             </div>
                           </div>
                         </div>
                       );
                     })}
                   </div>
               )}
            </div>
          )}

          {activeTab === 5 && (
            <div className="space-y-4">
               <h2 className="text-xl font-semibold text-gray-900">Evidence & Audit Trail</h2>
               <div className="p-4 bg-gray-900 rounded-lg font-mono text-sm text-gray-300 overflow-x-auto leading-relaxed h-96 overflow-y-auto">
                 {report.section_6_evidence.audit_trail.map((item: any, i: number) => (
                 <div key={i} className="mb-4">
                    <span className="text-yellow-400">[{item.tier.toUpperCase()}]</span> <span className="font-bold text-white">{item.finding_id}</span>: {item.explanation} (Score: {item.confidence_score.toFixed(2)})
                 </div>
                 ))}
               </div>
            </div>
          )}

          {activeTab === 6 && report.section_7_version_matrix && (
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-semibold text-gray-900">Version Comparison Matrix & Scoring</h2>
              </div>
              <div className="bg-indigo-50 border border-indigo-100 p-4 rounded-xl flex items-start space-x-4">
                <div className="bg-indigo-500 rounded-full p-2 text-white"><CheckCircle className="w-5 h-5"/></div>
                <div>
                  <h3 className="font-bold text-indigo-900 mb-1">Most Correct Version: {report.section_7_version_matrix.most_correct_version}</h3>
                  <p className="text-sm text-indigo-800">{report.section_7_version_matrix.rationale}</p>
                </div>
              </div>
              
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                {report.section_7_version_matrix.per_version_scores.map((score: any, i: number) => (
                  <div key={i} className={`p-4 border rounded-xl shadow-sm ${score.version_id === report.section_7_version_matrix.most_correct_version ? 'bg-indigo-500 border-indigo-600 text-white' : 'bg-white border-gray-200'}`}>
                    <div className="text-xs font-bold uppercase tracking-wider mb-2 opacity-80">{score.version_id}</div>
                    <div className="text-3xl font-bold">{score.score.toFixed(0)}<span className="text-sm font-normal opacity-75">/100</span></div>
                  </div>
                ))}
              </div>

              <div className="overflow-x-auto border border-gray-200 rounded-xl shadow-sm">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase sticky left-0 bg-gray-50 z-10 min-w-[200px]">Finding</th>
                      {report.section_7_version_matrix.versions.map((v: string, i: number) => (
                        <th key={i} className="px-4 py-3 text-center text-xs font-medium text-gray-500 uppercase whitespace-nowrap">
                          {v}
                          {i === 0 && <span className="block text-[10px] text-indigo-500 font-bold mt-1">(Baseline)</span>}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {report.section_7_version_matrix.rows.map((row: any, i: number) => (
                      <tr key={i} className="hover:bg-gray-50 group">
                        <td className="px-4 py-4 text-sm text-gray-900 sticky left-0 bg-white group-hover:bg-gray-50 border-r border-gray-100 z-10">
                          <span className={`inline-block px-2 py-1 text-[10px] font-bold uppercase rounded mb-2 ${row.row_type === 'correction' ? 'bg-purple-100 text-purple-800' : 'bg-blue-100 text-blue-800'}`}>{row.row_type}</span>
                          <div className="font-medium"><ExpandableText text={row.label} maxLength={60}/></div>
                        </td>
                        {report.section_7_version_matrix.versions.map((v: string, j: number) => {
                          const cell = row.cells[v] || '-';
                          let badgeClass = 'bg-gray-100 text-gray-500';
                          if (cell.includes('Applied') || cell.includes('Retained')) badgeClass = 'bg-green-100 text-green-800';
                          else if (cell.includes('Reverted')) badgeClass = 'bg-red-100 text-red-800';
                          else if (cell.includes('Uncertain')) badgeClass = 'bg-yellow-100 text-yellow-800';
                          
                          return (
                            <td key={j} className="px-4 py-4 text-center whitespace-nowrap">
                              {cell === '-' ? (
                                <span className="text-gray-400 font-bold">-</span>
                              ) : (
                                <span className={`badge ${badgeClass}`}>{cell}</span>
                              )}
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {activeTab === 7 && report.section_8_layout_formatting && (
            <div className="space-y-4">
               <h2 className="text-xl font-semibold text-gray-900">Layout & Formatting Differences</h2>
               <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-lg text-sm text-yellow-800 flex items-start mb-6">
                 <AlertTriangle className="w-5 h-5 mr-3 flex-shrink-0" />
                 <p>These are layout/formatting differences only — they do not affect tracked corrections or content accuracy, shown here for production/typesetting QA purposes.</p>
               </div>
               
               {report.section_8_layout_formatting.findings.length === 0 ? (
                 <p className="text-green-600 font-medium">No layout or formatting differences detected relative to the baseline.</p>
               ) : (
                 <div className="overflow-x-auto border border-gray-200 rounded-xl shadow-sm">
                   <table className="min-w-full divide-y divide-gray-200">
                     <thead className="bg-gray-50">
                       <tr>
                         <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Version</th>
                         <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Page / Section</th>
                         <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Field</th>
                         <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Baseline Value</th>
                         <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">This Version Value</th>
                         <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Change Type</th>
                       </tr>
                     </thead>
                     <tbody className="bg-white divide-y divide-gray-200">
                       {report.section_8_layout_formatting.findings.map((f: any, i: number) => (
                         <tr key={i} className="hover:bg-gray-50">
                           <td className="px-6 py-4 text-sm font-medium text-gray-900">{f.version}</td>
                           <td className="px-6 py-4 text-sm text-gray-500">{f.page}</td>
                           <td className="px-6 py-4 text-sm text-gray-500 font-mono bg-gray-50">{f.field}</td>
                           <td className="px-6 py-4 text-sm text-gray-500"><pre className="text-[10px] m-0">{JSON.stringify(f.baseline_value)}</pre></td>
                           <td className="px-6 py-4 text-sm text-gray-500"><pre className="text-[10px] m-0 text-blue-600">{JSON.stringify(f.this_version_value)}</pre></td>
                           <td className="px-6 py-4 whitespace-nowrap"><span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-blue-100 text-blue-800">{f.change_type.replace(/_/g, ' ').toUpperCase()}</span></td>
                         </tr>
                       ))}
                     </tbody>
                   </table>
                 </div>
               )}
            </div>
          )}
        </div>
      </div>

      {/* AI Assistant Chat Panel */}
      <ReportAssistant reportId={report.report_id} />
    </div>
  );
}
