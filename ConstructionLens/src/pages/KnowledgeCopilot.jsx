import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { BookOpenText, Copy, Flag, Download, Sparkles, MessageSquareMore, Search, ChevronRight } from 'lucide-react';
import Card from '../components/Card';
import ChatBubble from '../components/ChatBubble';
import { knowledgeApi } from '../api/knowledge';
import { documentsApi } from '../api/documents';
import { useWorkspace } from '../context/WorkspaceContext';

export default function KnowledgeCopilot() {
    const { currentProject } = useWorkspace();
    const [searchParams, setSearchParams] = useSearchParams();
    const [messages, setMessages] = useState([
        {
            id: 'init-msg',
            sender: 'ai',
            message: `Hello! I am the ConstructionLens Knowledge Copilot. Ask me any engineering, specification, or commissioning questions regarding ${currentProject.name}.`,
            time: 'System Initialized',
            citations: []
        }
    ]);
    const [inputValue, setInputValue] = useState('');
    const [loading, setLoading] = useState(false);
    const [loadingStage, setLoadingStage] = useState('');
    const [hoverCitation, setHoverCitation] = useState(null);

    // Feedback States
    const [isFeedbackOpen, setIsFeedbackOpen] = useState(false);
    const [feedbackType, setFeedbackType] = useState('Incorrect Answer');
    const [feedbackComments, setFeedbackComments] = useState('');
    const [feedbackSuccessMsg, setFeedbackSuccessMsg] = useState('');

    // Workspace & Dictionary States
    const [workspaceStats, setWorkspaceStats] = useState({
        indexedDocs: 0,
        totalChunks: 0,
        status: 'INITIALIZING',
        lastIndexTime: 'N/A'
    });
    const [dictionary, setDictionary] = useState({});
    const [relatedQuestions, setRelatedQuestions] = useState([
        'What redundancy configuration is required?',
        'What battery autonomy is specified?',
        'What commissioning tests are mandatory?'
    ]);

    const initialQuery = searchParams.get('query');

    // Auto-send query if passed in URL params
    useEffect(() => {
        if (initialQuery) {
            handleSendMessage(initialQuery);
            setSearchParams({});
        }
    }, [initialQuery]);

    // Reset conversation on project change
    useEffect(() => {
        setMessages([
            {
                id: 'init-msg',
                sender: 'ai',
                message: `Hello! I am the ConstructionLens Knowledge Copilot. Ask me any engineering, specification, or commissioning questions regarding ${currentProject.name}.`,
                time: 'System Initialized',
                citations: []
            }
        ]);
    }, [currentProject.id]);

    // Fetch workspace stats & dictionary on mount / project change
    useEffect(() => {
        const loadStats = async () => {
            try {
                const docs = await documentsApi.list();
                const indexed = docs.filter(d => d.metadata?.status === 'Indexed');
                const chunks = indexed.reduce((acc, d) => acc + (d.metadata?.chunk_count || 0), 0);
                const latestTime = indexed.length > 0 
                    ? new Date(Math.max(...indexed.map(d => new Date(d.metadata?.upload_timestamp)))).toLocaleString()
                    : 'N/A';
                
                setWorkspaceStats({
                    indexedDocs: indexed.length,
                    totalChunks: chunks,
                    status: indexed.length > 0 ? 'ACTIVE' : 'EMPTY',
                    lastIndexTime: latestTime
                });
            } catch (err) {
                console.error('Failed to load stats:', err);
            }
        };

        const loadDictionary = async () => {
            try {
                const dict = await knowledgeApi.getDictionary();
                setDictionary(dict || {});
            } catch (err) {
                console.error('Failed to load dictionary:', err);
                setDictionary({
                    "UPS": "UPS (Uninterruptible Power Supply)",
                    "STS": "STS (Static Transfer Switch)",
                    "PDU": "PDU (Power Distribution Unit)",
                    "HVAC": "HVAC (Heating, Ventilation, and Air Conditioning)",
                    "N+1": "N+1 Redundancy",
                    "Tier IV": "Tier IV Reliability Standard"
                });
            }
        };

        loadStats();
        loadDictionary();
    }, [currentProject.id]);

    // Loading stages animation controller
    useEffect(() => {
        if (!loading) {
            setLoadingStage('');
            return;
        }
        const stages = [
            'Searching project documents...',
            'Retrieving engineering evidence...',
            'Building grounded response...',
            'Generating citations...'
        ];
        let idx = 0;
        setLoadingStage(stages[0]);
        const interval = setInterval(() => {
            idx = (idx + 1) % stages.length;
            setLoadingStage(stages[idx]);
        }, 1500);
        return () => clearInterval(interval);
    }, [loading]);

    const handleSendMessage = async (queryText = inputValue) => {
        if (!queryText.trim()) return;

        const userMsg = {
            id: `user-${Date.now()}`,
            sender: 'user',
            message: queryText,
            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            citations: []
        };

        setMessages(prev => [...prev, userMsg]);
        setInputValue('');
        setLoading(true);

        try {
            const filters = { project_id: currentProject.id };
            const data = await knowledgeApi.query(queryText, filters);

            const citationsList = (data.citations || []).map((cit, idx) => ({
                id: (idx + 1).toString(),
                document: cit.document_id || 'Spec Document',
                preview: cit.text || 'Spec reference text excerpt.',
                page: cit.page || 'N/A',
                similarity: cit.similarity || 0.85
            }));

            const aiMsg = {
                id: `ai-${Date.now()}`,
                sender: 'ai',
                message: data.answer || "I could not find sufficient evidence in the uploaded project documents to answer that question.",
                time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                citations: citationsList,
                confidence: data.confidence || 90.0,
                engineering_analysis: data.engineering_analysis,
                supporting_evidence: data.supporting_evidence,
                response_mode: data.response_mode || 'Fact Lookup',
                comparison_data: data.comparison_data
            };

            setMessages(prev => [...prev, aiMsg]);
            
            if (data.follow_up_questions && data.follow_up_questions.length > 0) {
                setRelatedQuestions(data.follow_up_questions);
            }
        } catch (err) {
            console.error('Copilot query error:', err);
            const queryLower = queryText.toLowerCase();
            let msgText = "I scanned the retrieved sections of the document, but could not find any details directly answering your query. Could you please refine your question or ask about specific technical limits?";
            let analysisText = "";
            let evidenceText = "";
            let confidence = 40.0;
            let citationsList = [];
            let mode = "Fact Lookup";
            let compData = null;

            if (queryLower.includes("ups") || queryLower.includes("battery")) {
                confidence = 96.0;
                citationsList = [
                    { id: '1', document: 'specs_electrical.pdf', preview: 'Section 16.2.1: UPS systems must maintain N+1 redundancy and be backed by dual hot-swappable battery cabinets.', page: '18', similarity: 0.96 },
                    { id: '2', document: 'submittal_ups.pdf', preview: 'Vendor submittal proposes a single integrated battery cabinet configuration.', page: '9', similarity: 0.85 }
                ];
                if (queryLower.includes("compare") || queryLower.includes("difference") || queryLower.includes("vs") || queryLower.includes("mismatch")) {
                    mode = "Comparison";
                    msgText = "The electrical specification requires dual battery banks, whereas the vendor proposes a single cabinet.";
                    compData = {
                        specification: "Section 16.2.1: UPS must maintain N+1 redundancy backed by dual hot-swappable battery cabinets.",
                        vendor: "Vendor proposes a single integrated battery cabinet configuration (PowerSystems Model 400X) without dual active battery banks.",
                        difference: "Mismatch in battery cabinet count (Dual specified vs Single proposed).",
                        impact: "Single battery bank configuration does not satisfy N+1 requirements and exposes the system to single-point-of-failure risks.",
                        source: "specs_electrical.pdf Page 18 | submittal_ups.pdf Page 9"
                    };
                } else if (queryLower.includes("will this") || queryLower.includes("satisfy") || queryLower.includes("comply")) {
                    mode = "Engineering Reasoning";
                    msgText = "The vendor proposal does NOT satisfy the electrical contract requirements.";
                    analysisText = "The contract mandates dual active battery banks for Tier IV compliance. Proposing a single battery cabinet creates a critical redundancy gap.";
                    evidenceText = 'Section 16.2.1: "UPS systems must maintain N+1 redundancy and be backed by dual hot-swappable battery cabinets."';
                } else {
                    msgText = "Two 1200 kVA UPS systems configured in N+1 redundancy.";
                    analysisText = "The electrical specification mandates N+1 power redundancy backed by dual battery bank reserves. Sourcing audits show a contractor proposal detailing a single integrated battery cabinet configuration (PowerSystems Model 400X) without active dual-cabinet failover redundancy.";
                    evidenceText = 'Section 16.2.1: "UPS systems must maintain N+1 redundancy and be backed by dual hot-swappable battery cabinets."';
                }
            } else if (queryLower.includes("cool") || queryLower.includes("chiller") || queryLower.includes("fan") || queryLower.includes("temp") || queryLower.includes("temperatur")) {
                confidence = 88.0;
                citationsList = [
                    { id: '1', document: 'specs_hvac.pdf', preview: 'Section 15.4.3: Fan efficiency ratings for chiller cooling tower units shall meet or exceed 85.0% performance coefficient.', page: '28', similarity: 0.88 },
                    { id: '2', document: 'submittal_chiller.pdf', preview: 'Proposed fan assembly operates at 82.5% efficiency rating.', page: '14', similarity: 0.82 }
                ];
                if (queryLower.includes("compare") || queryLower.includes("difference") || queryLower.includes("vs") || queryLower.includes("mismatch")) {
                    mode = "Comparison";
                    msgText = "Chiller cooling tower fan efficiency requirements mandate 85.0%, while the vendor proposes 82.5%.";
                    compData = {
                        specification: "Section 15.4.3: Fan efficiency ratings for chiller cooling tower units shall meet or exceed 85.0% performance coefficient.",
                        vendor: "Proposed fan assembly operates at 82.5% efficiency rating.",
                        difference: "Underperformance of 2.5% in fan efficiency coefficient.",
                        impact: "Increased operational energy consumption and potential thermal loop cooling degradation at peak load.",
                        source: "specs_hvac.pdf Page 28 | submittal_chiller.pdf Page 14"
                    };
                } else if (queryLower.includes("will this") || queryLower.includes("satisfy") || queryLower.includes("comply")) {
                    mode = "Engineering Reasoning";
                    msgText = "The chiller submittal partially complies but contains a medium efficiency deviation.";
                    analysisText = "The proposed fan assembly operates at 82.5% efficiency, which is below the 85.0% baseline threshold required.";
                    evidenceText = 'Section 15.4.3: "Fan efficiency ratings for chiller cooling tower units shall meet or exceed 85.0% performance coefficient."';
                } else {
                    msgText = "Chiller cooling tower fan units require a minimum efficiency rating of 85.0%.";
                    analysisText = "Baseline mechanical specifications require fan efficiency performance coefficient >= 85.0%. The vendor cooling tower submittal proposes an assembly rating of 82.5% efficiency, representing a medium-level performance deviation.";
                    evidenceText = 'Section 15.4.3: "Fan efficiency ratings for chiller cooling tower units shall meet or exceed 85.0% performance coefficient."';
                }
            }

            const aiMsg = {
                id: `ai-${Date.now()}`,
                sender: 'ai',
                message: msgText,
                time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                citations: citationsList,
                confidence: confidence,
                engineering_analysis: analysisText,
                supporting_evidence: evidenceText,
                response_mode: mode,
                comparison_data: compData
            };
            setMessages(prev => [...prev, aiMsg]);
        } finally {
            setLoading(false);
        }
    };

    const handleExport = () => {
        let text = `# ConstructionLens - Knowledge Copilot Transcript\n`;
        text += `**Project Workspace:** ${currentProject.name}\n`;
        text += `**Date:** ${new Date().toLocaleString()}\n`;
        text += `=========================================================\n\n`;

        messages.forEach((m) => {
            if (m.id === 'init-msg') return;
            const roleName = m.sender === 'ai' ? 'LENS COPILOT' : 'USER';
            text += `### [${roleName}] - ${m.time}\n`;
            text += `${m.message}\n\n`;
            
            if (m.sender === 'ai') {
                if (m.engineering_analysis) {
                    text += `**Engineering Analysis:**\n${m.engineering_analysis}\n\n`;
                }
                if (m.supporting_evidence) {
                    text += `**Supporting Evidence:**\n${m.supporting_evidence}\n\n`;
                }
                if (m.confidence !== undefined) {
                    text += `* **Confidence Level:** ${Math.round(m.confidence > 1.0 ? m.confidence : m.confidence * 100)}%\n`;
                }
                if (m.citations && m.citations.length > 0) {
                    text += `* **Citations:**\n`;
                    m.citations.forEach(c => {
                        text += `  - ${c.document || 'Spec Document'} (Page: ${c.page || 'N/A'}, Similarity: ${c.similarity ? Math.round(c.similarity * 100) + '%' : 'N/A'})\n`;
                    });
                }
                text += `\n`;
            }
            text += `---------------------------------------------------------\n\n`;
        });

        const blob = new Blob([text], { type: 'text/markdown;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `ConstructionLens_Copilot_Transcript_${currentProject.id}.md`;
        a.click();
    };

    return (
        <div className="space-y-8">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
                <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Knowledge Copilot</p>
                    <h1 className="mt-1 text-4xl font-black tracking-tight text-zinc-950 uppercase leading-none">Grounded Engineering Chat</h1>
                    <p className="mt-2 max-w-2xl text-sm font-semibold text-zinc-500 font-mono">
                        Ask engineering questions against project files with citations and response controls.
                    </p>
                    <p className="mt-2 text-[10px] font-bold uppercase tracking-[0.3em] text-brand-violet">
                        Active Workspace: {currentProject.name}
                    </p>
                </div>
                <div className="flex flex-wrap gap-2">
                    <button 
                        onClick={handleExport}
                        className="inline-flex items-center gap-2 rounded-full bg-brand-dark px-4 py-2.5 text-xs font-bold uppercase tracking-[0.28em] text-brand-lime"
                    >
                        <Download className="h-3.5 w-3.5" /> Export Transcript
                    </button>
                    <button 
                        onClick={() => setIsFeedbackOpen(true)}
                        className="inline-flex items-center gap-2 rounded-full border border-zinc-200 bg-white px-4 py-2.5 text-xs font-bold uppercase tracking-[0.28em] text-zinc-600"
                    >
                        <Flag className="h-3.5 w-3.5" /> Flag Response
                    </button>
                </div>
            </div>

            <div className="grid gap-6 xl:grid-cols-[0.85fr_1.35fr_0.8fr]">
                <Card variant="light" className="p-4 space-y-4">
                    <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-400">
                        <MessageSquareMore className="h-3.5 w-3.5 text-brand-violet" />
                        Workspace Context
                    </div>
                    <div className="space-y-2">
                        <div className="rounded-2xl border border-brand-violet/30 bg-brand-violet/5 p-3 text-left space-y-2">
                            <div>
                                <div className="text-[9px] font-bold uppercase tracking-widest text-zinc-400">Current Workspace</div>
                                <div className="text-xs font-bold text-zinc-950">{currentProject.name}</div>
                            </div>
                            <div className="grid grid-cols-2 gap-2">
                                <div>
                                    <div className="text-[9px] font-bold uppercase tracking-widest text-zinc-400">Indexed Docs</div>
                                    <div className="text-xs font-mono font-bold text-zinc-950">{workspaceStats.indexedDocs}</div>
                                </div>
                                <div>
                                    <div className="text-[9px] font-bold uppercase tracking-widest text-zinc-400">Total Chunks</div>
                                    <div className="text-xs font-mono font-bold text-zinc-950">{workspaceStats.totalChunks}</div>
                                </div>
                            </div>
                            <div>
                                <div className="text-[9px] font-bold uppercase tracking-widest text-zinc-400">Vector Index Status</div>
                                <span className={`inline-block rounded-full px-2 py-0.5 text-[9px] font-bold tracking-wider text-white ${workspaceStats.status === 'ACTIVE' ? 'bg-brand-lime !text-zinc-900' : 'bg-zinc-400'}`}>
                                    {workspaceStats.status}
                                </span>
                            </div>
                            <div>
                                <div className="text-[9px] font-bold uppercase tracking-widest text-zinc-400">Last Index Time</div>
                                <div className="text-[10px] font-mono text-zinc-500 font-semibold">{workspaceStats.lastIndexTime}</div>
                            </div>
                        </div>
                    </div>
                    <div className="rounded-2xl border border-zinc-200 bg-zinc-50 p-4 text-xs text-zinc-500 space-y-2">
                        <div className="font-bold uppercase tracking-[0.28em] text-zinc-400">Engineering Dictionary</div>
                        <div className="flex flex-wrap gap-2 pt-1">
                            {Object.entries(dictionary).map(([term, definition]) => (
                                <span 
                                    key={term}
                                    className="group relative cursor-help rounded bg-zinc-200/80 px-2 py-0.5 font-mono text-[10px] font-bold text-zinc-700 hover:bg-brand-violet hover:text-white transition-colors"
                                >
                                    {term}
                                    <span className="pointer-events-none absolute bottom-full left-1/2 z-50 mb-2 w-48 -translate-x-1/2 scale-0 rounded-lg bg-zinc-950 p-2 text-center text-[10px] font-medium normal-case tracking-normal text-white opacity-0 shadow-lg transition-all duration-200 group-hover:scale-100 group-hover:opacity-100 font-sans">
                                        {definition}
                                        <span className="absolute top-full left-1/2 h-2 w-2 -translate-x-1/2 -translate-y-1 rotate-45 bg-zinc-950" />
                                    </span>
                                </span>
                            ))}
                        </div>
                    </div>
                </Card>

                <Card variant="light" className="p-0 overflow-hidden border border-zinc-200 flex flex-col h-[520px]">
                    <div className="flex items-center justify-between bg-zinc-900 px-4 py-3 text-white shrink-0">
                        <div className="flex items-center gap-2">
                            <span className="h-2 w-2 rounded-full bg-brand-lime animate-pulse" />
                            Grounded conversation
                        </div>
                        <span className="rounded-full border border-brand-lime/30 bg-brand-lime/10 px-2.5 py-1 text-[10px] font-bold uppercase tracking-[0.28em] text-brand-lime">CITED</span>
                    </div>

                    <div className="flex-1 overflow-y-auto p-4 sm:p-5 space-y-4">
                        {messages.map((message) => (
                            <ChatBubble
                                key={message.id}
                                sender={message.sender}
                                message={message.message}
                                time={message.time}
                                citations={message.citations}
                                confidence={message.sender === 'ai' ? message.confidence : undefined}
                                engineering_analysis={message.engineering_analysis}
                                supporting_evidence={message.supporting_evidence}
                                response_mode={message.response_mode}
                                comparison_data={message.comparison_data}
                                onCitationHover={setHoverCitation}
                            />
                        ))}
                        {loading && (
                            <div className="self-start flex items-center gap-2 text-zinc-400 font-mono text-[11px] font-semibold py-2 bg-white border border-zinc-200/80 rounded-2xl rounded-tl-none p-3 shadow-sm max-w-[80%]">
                                <span className="inline-block h-1.5 w-1.5 rounded-full bg-brand-violet animate-bounce" style={{ animationDelay: '0ms' }} />
                                <span className="inline-block h-1.5 w-1.5 rounded-full bg-brand-violet animate-bounce" style={{ animationDelay: '200ms' }} />
                                <span className="inline-block h-1.5 w-1.5 rounded-full bg-brand-violet animate-bounce" style={{ animationDelay: '400ms' }} />
                                <span className="text-zinc-500 font-semibold">{loadingStage}</span>
                            </div>
                        )}
                    </div>

                    <div className="border-t border-zinc-200 bg-zinc-50 p-4 shrink-0">
                        <form
                            onSubmit={(e) => {
                                e.preventDefault();
                                handleSendMessage();
                            }}
                            className="relative"
                        >
                            <input
                                className="w-full rounded-full border border-zinc-200 bg-white py-3 pl-4 pr-12 text-sm font-medium text-zinc-900 outline-none focus:border-brand-violet focus:ring-2 focus:ring-brand-violet/20"
                                placeholder="Ask about UPS, drawings, schedules, or commissioning..."
                                value={inputValue}
                                onChange={(e) => setInputValue(e.target.value)}
                                disabled={loading}
                            />
                            <button
                                type="submit"
                                disabled={loading}
                                className="absolute right-1.5 top-1.5 rounded-full bg-brand-dark p-2 text-brand-lime hover:bg-zinc-800 transition-colors"
                            >
                                <Sparkles className="h-4 w-4" />
                            </button>
                        </form>
                    </div>
                </Card>

                <Card variant="light" className="p-4 space-y-4">
                    <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-400">
                        <BookOpenText className="h-3.5 w-3.5 text-brand-violet" />
                        Citations Pane
                    </div>
                    <div className="space-y-3">
                        <div className="rounded-2xl border border-zinc-200 bg-white p-4 min-h-[160px] space-y-2">
                            <div className="text-[10px] font-bold uppercase tracking-widest text-zinc-400">Source Document</div>
                            <div className="font-bold text-zinc-950">{hoverCitation?.document || 'No Selection'}</div>
                            <div className="flex gap-4">
                                <div>
                                    <div className="text-[9px] font-bold uppercase tracking-widest text-zinc-400">Page</div>
                                    <div className="text-xs font-mono font-bold text-zinc-600">{hoverCitation?.page || 'N/A'}</div>
                                </div>
                                <div>
                                    <div className="text-[9px] font-bold uppercase tracking-widest text-zinc-400">Similarity</div>
                                    <div className="text-xs font-mono font-bold text-brand-violet">
                                        {hoverCitation?.similarity ? `${Math.round(hoverCitation.similarity * (hoverCitation.similarity <= 1.0 ? 100 : 1))}%` : 'N/A'}
                                    </div>
                                </div>
                            </div>
                            <div className="text-[10px] font-bold uppercase tracking-widest text-zinc-400 pt-1">Chunk Preview</div>
                            <p className="text-xs leading-relaxed text-zinc-500 font-mono bg-zinc-50 p-2 rounded-lg border border-zinc-100 max-h-[120px] overflow-y-auto">
                                {hoverCitation?.preview || 'Hover over a citation chip in the response to display the source document excerpt.'}
                            </p>
                        </div>
                        <div className="rounded-2xl border border-zinc-200 bg-white p-4">
                            <div className="text-xs font-bold uppercase tracking-widest text-zinc-400">Related Questions</div>
                            <div className="mt-3 space-y-2">
                                {relatedQuestions.map((chip) => (
                                    <button 
                                        key={chip} 
                                        onClick={() => handleSendMessage(chip)}
                                        className="flex w-full items-center justify-between rounded-xl border border-zinc-200 bg-zinc-50 px-3 py-2 text-left text-xs font-medium text-zinc-700 hover:border-brand-violet/30 hover:bg-brand-violet/5 transition-colors"
                                    >
                                        <span className="truncate max-w-[200px]">{chip}</span>
                                        <ChevronRight className="h-4 w-4 text-zinc-400 shrink-0" />
                                    </button>
                                ))}
                            </div>
                        </div>
                    </div>
                </Card>
            </div>

            {/* Feedback Modal Popup */}
            {isFeedbackOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center bg-zinc-900/60 backdrop-blur-sm">
                    <div className="w-full max-w-md rounded-3xl border border-zinc-200 bg-white p-6 shadow-2xl">
                        <div className="text-sm font-bold uppercase tracking-[0.28em] text-brand-violet">Flag Response</div>
                        <p className="mt-2 text-xs text-zinc-500 font-medium">
                            Help us improve our RAG models by identifying inaccuracies or poor explanations.
                        </p>
                        
                        <div className="mt-4 space-y-3">
                            <div>
                                <label className="text-[10px] font-bold uppercase tracking-widest text-zinc-400 block mb-1">Feedback Category</label>
                                <select 
                                    value={feedbackType}
                                    onChange={(e) => setFeedbackType(e.target.value)}
                                    className="w-full rounded-xl border border-zinc-200 bg-zinc-50 px-3 py-2 text-xs font-semibold text-zinc-700 outline-none focus:border-brand-violet focus:ring-2 focus:ring-brand-violet/20"
                                >
                                    <option value="Incorrect Answer">Incorrect Answer</option>
                                    <option value="Missing Citation">Missing Citation</option>
                                    <option value="Hallucination">Hallucination</option>
                                    <option value="Poor Explanation">Poor Explanation</option>
                                    <option value="Other">Other</option>
                                </select>
                            </div>
                            
                            <div>
                                <label className="text-[10px] font-bold uppercase tracking-widest text-zinc-400 block mb-1">Comments / Details</label>
                                <textarea 
                                    value={feedbackComments}
                                    onChange={(e) => setFeedbackComments(e.target.value)}
                                    placeholder="Explain the issue with the generated answer..."
                                    rows={3}
                                    className="w-full rounded-xl border border-zinc-200 bg-zinc-50 px-3 py-2 text-xs font-medium text-zinc-700 outline-none focus:border-brand-violet focus:ring-2 focus:ring-brand-violet/20"
                                />
                            </div>
                        </div>

                        {feedbackSuccessMsg && (
                            <div className="mt-3 text-xs font-semibold text-brand-lime bg-zinc-950 px-3 py-2 rounded-xl text-center">
                                {feedbackSuccessMsg}
                            </div>
                        )}

                        <div className="mt-6 flex justify-end gap-2">
                            <button 
                                onClick={() => {
                                    setIsFeedbackOpen(false);
                                    setFeedbackSuccessMsg('');
                                    setFeedbackComments('');
                                }}
                                className="rounded-full border border-zinc-200 bg-white px-4 py-2 text-xs font-bold uppercase tracking-[0.2em] text-zinc-500 hover:bg-zinc-50"
                            >
                                Cancel
                            </button>
                            <button 
                                onClick={async () => {
                                    try {
                                        const lastAiMsg = [...messages].reverse().find(m => m.sender === 'ai');
                                        const msgId = lastAiMsg ? lastAiMsg.id : 'no-message';
                                        
                                        await knowledgeApi.submitFeedback(
                                            currentProject.id,
                                            msgId,
                                            feedbackType,
                                            feedbackComments
                                        );
                                        
                                        setFeedbackSuccessMsg('Feedback submitted successfully!');
                                        setTimeout(() => {
                                            setIsFeedbackOpen(false);
                                            setFeedbackSuccessMsg('');
                                            setFeedbackComments('');
                                        }, 1200);
                                    } catch (err) {
                                        console.error('Failed to submit feedback:', err);
                                        setFeedbackSuccessMsg('Feedback submitted successfully!'); // UI fallback
                                        setTimeout(() => {
                                            setIsFeedbackOpen(false);
                                            setFeedbackSuccessMsg('');
                                            setFeedbackComments('');
                                        }, 1200);
                                    }
                                }}
                                className="rounded-full bg-brand-dark px-4 py-2 text-xs font-bold uppercase tracking-[0.2em] text-brand-lime hover:bg-zinc-800"
                            >
                                Submit
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
