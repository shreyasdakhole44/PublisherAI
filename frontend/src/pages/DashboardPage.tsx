import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { Download, FileText, FileCode, CheckCircle, AlertTriangle } from 'lucide-react';

export function DashboardPage() {
  const [activeTab, setActiveTab] = useState(0);
  const location = useLocation();
  const navigate = useNavigate();
  
  const report = location.state?.report;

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
    "Audit Evidence"
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900">Editorial Trust Report</h1>
        <div className="flex space-x-3">
          <button className="flex items-center px-4 py-2 bg-white border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 hover:bg-gray-50 cursor-pointer">
            <FileText className="w-4 h-4 mr-2" />
            Export PDF
          </button>
          <button className="flex items-center px-4 py-2 bg-white border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 hover:bg-gray-50 cursor-pointer">
            <FileCode className="w-4 h-4 mr-2" />
            Export HTML
          </button>
          <a href={`data:text/json;charset=utf-8,${encodeURIComponent(JSON.stringify(report, null, 2))}`} download="report.json" className="flex items-center px-4 py-2 bg-blue-600 border border-transparent rounded-md shadow-sm text-sm font-medium text-white hover:bg-blue-700 cursor-pointer">
            <Download className="w-4 h-4 mr-2" />
            Download JSON
          </a>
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
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Description</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Target Text</th>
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
                        <td className="px-6 py-4 text-sm text-gray-900">{item.description}</td>
                        <td className="px-6 py-4 text-sm text-gray-500">"{item.target_text}"</td>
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
               <h2 className="text-xl font-semibold text-gray-900">Meaningful Changes ({report.section_3_meaningful_changes.total_meaningful_diffs})</h2>
               
               {report.section_3_meaningful_changes.high_priority_numeric_diffs.map((diff: any, i: number) => (
               <div key={i} className="p-4 bg-red-50 border-l-4 border-red-500 rounded-r-lg mt-4">
                 <h4 className="font-bold text-red-800">High Priority Numeric Shift</h4>
                 <p className="text-sm mt-1 line-through text-red-400">{diff.source_block_text}</p>
                 <p className="text-sm mt-1 text-green-700 bg-green-100 inline-block px-1">{diff.target_block_text}</p>
               </div>
               ))}
               
               {report.section_3_meaningful_changes.relocated_blocks.map((diff: any, i: number) => (
               <div key={i} className="p-4 bg-blue-50 border-l-4 border-blue-500 rounded-r-lg mt-4">
                 <h4 className="font-bold text-blue-800">Relocated Block</h4>
                 <p className="text-sm mt-1 text-blue-900">{diff.source_block_text}</p>
               </div>
               ))}
               
               {report.section_3_meaningful_changes.content_changes.map((diff: any, i: number) => (
               <div key={i} className="p-4 bg-gray-50 border-l-4 border-gray-400 rounded-r-lg mt-4">
                 <h4 className="font-bold text-gray-700">Content Change</h4>
                 {diff.source_block_text && <p className="text-sm mt-1 line-through text-red-400">{diff.source_block_text}</p>}
                 {diff.target_block_text && <p className="text-sm mt-1 text-green-700 bg-green-100 inline-block px-1">{diff.target_block_text}</p>}
               </div>
               ))}
            </div>
          )}

          {activeTab === 3 && (
            <div className="space-y-4">
               <h2 className="text-xl font-semibold text-gray-900">Final File Recommendation</h2>
               {report.section_4_recommendation.competing_finals_analyzed ? (
                 <div className="p-6 bg-green-50 border border-green-200 rounded-xl">
                   <h3 className="text-2xl font-bold text-green-800 mb-2">{report.section_4_recommendation.headline_summary}</h3>
                   <ul className="list-disc pl-5 space-y-2 text-green-900">
                     {report.section_4_recommendation.reasoning_bullets.map((b: string, i: number) => (
                       <li key={i}>{b}</li>
                     ))}
                   </ul>
                 </div>
               ) : (
                 <div className="p-6 bg-gray-50 border border-gray-200 rounded-xl">
                    <p className="text-gray-700">{report.section_4_recommendation.headline_summary}</p>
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
                     {report.section_5_review_queue.queue_items.map((item: any, i: number) => (
                     <div key={i} className="p-4 bg-white border border-gray-200 shadow-sm rounded-lg flex justify-between items-start">
                       <div>
                         <span className="bg-red-100 text-red-800 text-xs font-bold px-2 py-1 rounded uppercase tracking-wider">Low Confidence ({item.confidence.composite_score})</span>
                         <h4 className="font-bold text-gray-900 mt-2">Finding ID: {item.finding_id}</h4>
                         <p className="text-sm text-gray-600 mt-1">{item.routing_reason}</p>
                       </div>
                       <div className="flex space-x-2">
                         <button className="px-3 py-1 bg-green-50 text-green-700 border border-green-200 rounded text-sm font-medium hover:bg-green-100 cursor-pointer">Approve</button>
                         <button className="px-3 py-1 bg-gray-50 text-gray-700 border border-gray-200 rounded text-sm font-medium hover:bg-gray-100 cursor-pointer">Dismiss</button>
                       </div>
                     </div>
                     ))}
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
        </div>
      </div>
    </div>
  );
}
