import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Send, Bot, User, Loader2, AlertCircle } from 'lucide-react';
import { Card } from './ui/card';

interface Message {
  role: 'assistant' | 'user';
  content: string;
}

interface ReportAssistantProps {
  reportId: string;
}

export function ReportAssistant({ reportId }: ReportAssistantProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [errorState, setErrorState] = useState<'429' | '403' | 'other' | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const userId = localStorage.getItem('session_id') || 'demo-user-123';
  const API_URL = 'http://localhost:8000';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    const abortController = new AbortController();
    
    // Load history or generate brief
    const initChat = async () => {
      try {
        const res = await fetch(`${API_URL}/reports/${reportId}/assistant/history`, {
          headers: { 'x-user-id': userId },
          signal: abortController.signal
        });
        
        if (res.status === 403 || res.status === 404) {
          setErrorState('403');
          return;
        }

        const history = await res.json();
        
        if (history && history.length > 0) {
          setMessages(history);
        } else {
          // Generate brief
          setIsLoading(true);
          await streamResponse(`${API_URL}/reports/${reportId}/assistant/brief`, 'POST', {}, abortController.signal);
        }
      } catch (e: any) {
        if (e.name === 'AbortError') return;
        console.error(e);
        setErrorState('other');
      }
    };
    initChat();
    
    return () => {
      abortController.abort();
    };
  }, [reportId]);

  const streamResponse = async (url: string, method: string, bodyObj: any, signal?: AbortSignal) => {
    try {
      const res = await fetch(url, {
        method,
        headers: {
          'Content-Type': 'application/json',
          'x-user-id': userId
        },
        body: method === 'POST' ? JSON.stringify(bodyObj) : undefined,
        signal
      });

      if (res.status === 429) {
        setErrorState('429');
        setIsLoading(false);
        return;
      }
      if (res.status === 403 || res.status === 404) {
        setErrorState('403');
        setIsLoading(false);
        return;
      }

      const reader = res.body?.getReader();
      const decoder = new TextDecoder();
      
      setMessages(prev => [...prev, { role: 'assistant', content: '' }]);
      
      while (reader) {
        const { value, done } = await reader.read();
        if (done) break;
        
        const chunk = decoder.decode(value);
        const lines = chunk.split('\n\n');
        
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.substring(6));
              if (data.error) throw new Error(data.error);
              if (data.content) {
                setMessages(prev => {
                  const newMsgs = [...prev];
                  const lastIdx = newMsgs.length - 1;
                  newMsgs[lastIdx] = { 
                    ...newMsgs[lastIdx], 
                    content: newMsgs[lastIdx].content + data.content 
                  };
                  return newMsgs;
                });
              }
            } catch (e) {
              console.error("SSE parse error", e);
            }
          }
        }
      }
    } catch (e) {
      console.error(e);
      setErrorState('other');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSend = async (text: string) => {
    if (!text.trim() || isLoading) return;
    
    const userMsg = text.trim();
    setInput('');
    setErrorState(null);
    setMessages(prev => [...prev, { role: 'user', content: userMsg }]);
    setIsLoading(true);
    
    await streamResponse(`${API_URL}/reports/${reportId}/assistant/chat`, 'POST', {
      message: userMsg,
      history: messages
    });
  };

  const suggestions = [
    "Why was V4 chosen as most correct?",
    "What corrections were reverted?",
    "Compare V2 and V3 in detail",
    "What needs human review?"
  ];

  if (errorState === '403') {
    return (
      <Card className="mt-8 p-8 border-red-200 bg-red-50 text-center">
        <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h3 className="text-xl font-bold text-red-900 mb-2">Access Denied</h3>
        <p className="text-red-700">You do not have permission to view the assistant chat for this report, or the report does not exist.</p>
      </Card>
    );
  }

  return (
    <Card className="mt-8 flex flex-col h-[600px] border-slate-200 shadow-sm overflow-hidden bg-white">
      {/* Header */}
      <div className="px-6 py-4 border-b border-slate-100 bg-indigo-50/50 flex items-center">
        <Bot className="w-6 h-6 text-indigo-600 mr-3" />
        <div>
          <h3 className="font-bold text-slate-900">Ask the Editorial Assistant</h3>
          <p className="text-xs text-slate-500">Powered by NVIDIA NIM. Grounded exclusively in this report's data.</p>
        </div>
      </div>

      {/* Chat History */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-slate-50">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`flex max-w-[80%] ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
              <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${msg.role === 'user' ? 'bg-blue-100 ml-3' : 'bg-indigo-100 mr-3'}`}>
                {msg.role === 'user' ? <User className="w-4 h-4 text-blue-600" /> : <Bot className="w-4 h-4 text-indigo-600" />}
              </div>
              <div className={`px-4 py-3 rounded-2xl ${msg.role === 'user' ? 'bg-blue-600 text-white' : 'bg-white border border-slate-200 text-slate-800 shadow-sm'} prose prose-sm max-w-none`}>
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {msg.content}
                </ReactMarkdown>
              </div>
            </div>
          </div>
        ))}
        {isLoading && messages[messages.length-1]?.role !== 'assistant' && (
          <div className="flex justify-start">
            <div className="flex max-w-[80%] flex-row">
              <div className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 bg-indigo-100 mr-3">
                <Bot className="w-4 h-4 text-indigo-600" />
              </div>
              <div className="px-4 py-3 rounded-2xl bg-white border border-slate-200 flex items-center space-x-2">
                <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="p-4 border-t border-slate-200 bg-white">
        {errorState === '429' && (
          <div className="mb-3 text-sm text-amber-700 bg-amber-50 p-2 rounded flex items-center">
            <AlertCircle className="w-4 h-4 mr-2" />
            You're sending messages too quickly — please wait a moment.
          </div>
        )}
        {errorState === 'other' && (
          <div className="mb-3 text-sm text-red-700 bg-red-50 p-2 rounded flex items-center">
            <AlertCircle className="w-4 h-4 mr-2" />
            Assistant is temporarily unavailable.
          </div>
        )}
        
        <div className="flex flex-wrap gap-2 mb-4">
          {suggestions.map((s, i) => (
            <button
              key={i}
              onClick={() => handleSend(s)}
              disabled={isLoading}
              className="text-xs bg-slate-100 hover:bg-slate-200 text-slate-700 px-3 py-1.5 rounded-full transition-colors disabled:opacity-50"
            >
              {s}
            </button>
          ))}
        </div>
        <div className="flex items-center space-x-2">
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend(input)}
            placeholder="Ask about versions, corrections, or findings..."
            className="flex-1 border border-slate-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
            disabled={isLoading}
          />
          <button
            onClick={() => handleSend(input)}
            disabled={isLoading || !input.trim()}
            className="bg-indigo-600 hover:bg-indigo-700 text-white p-2 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
          </button>
        </div>
      </div>
    </Card>
  );
}
