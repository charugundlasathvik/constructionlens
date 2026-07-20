import React, { useMemo, useState } from 'react';
import { Eye, FileText } from 'lucide-react';

/**
 * Reusable ChatBubble component
 * @param {Object} props
 * @param {'user' | 'ai'} props.sender - Sender of the message
 * @param {string} props.message - The text message
 * @param {string} [props.time] - Timestamp
 * @param {Array<{id: string, label: string}>} [props.citations=[]] - Documents referenced
 * @param {function} [props.onCitationClick] - Triggered when citation is clicked
 */
export default function ChatBubble({
    sender = 'user',
    message = '',
    time = '',
    citations = [],
    onCitationClick,
    onCitationHover,
    streaming = false,
    confidence,
    engineering_analysis = '',
    supporting_evidence = '',
    response_mode = 'Fact Lookup',
    comparison_data = null
}) {
    const isAI = sender === 'ai';
    const [hoverCitation, setHoverCitation] = useState(null);
    const displayMessage = useMemo(() => (streaming && isAI ? `${message} ▌` : message), [streaming, isAI, message]);

    return (
        <div className={`flex flex-col gap-1.5 max-w-[85%] ${isAI ? 'self-start' : 'self-end items-end'}`}>
            {/* Sender Header */}
            <div className="flex items-center gap-2 px-1 text-[11px] font-semibold text-zinc-400 uppercase tracking-widest">
                {isAI ? (
                    <span className="flex items-center gap-1 text-brand-violet">
                        <span className="h-1.5 w-1.5 rounded-full bg-brand-violet animate-pulse"></span>
                        LENS INTELLIGENCE
                    </span>
                ) : (
                    <span>YOU</span>
                )}
                {time && <span>• {time}</span>}
            </div>

            {/* Bubble Container */}
            <div
                className={`p-4 rounded-2xl shadow-sm ${isAI
                        ? 'bg-white border border-zinc-200/80 rounded-tl-none text-zinc-900'
                        : 'bg-brand-dark text-white rounded-tr-none'
                    }`}
            >
                {isAI ? (
                    <div className="space-y-4">
                        {/* Comparison Response Mode */}
                        {response_mode === 'Comparison' && comparison_data ? (
                            <div className="space-y-3.5">
                                <div className="text-[10px] font-bold uppercase tracking-[0.2em] text-brand-violet">Specification vs Vendor Comparison</div>
                                <div className="grid grid-cols-2 gap-3.5">
                                    <div className="bg-zinc-50 p-2.5 rounded-xl border border-zinc-100 text-xs">
                                        <span className="font-bold text-zinc-500 block mb-1 uppercase tracking-wider text-[9px]">Design Specification</span>
                                        <p className="text-zinc-800 leading-relaxed font-sans">{comparison_data.specification}</p>
                                    </div>
                                    <div className="bg-zinc-50 p-2.5 rounded-xl border border-zinc-100 text-xs">
                                        <span className="font-bold text-brand-violet block mb-1 uppercase tracking-wider text-[9px]">Vendor Proposed</span>
                                        <p className="text-zinc-800 leading-relaxed font-sans">{comparison_data.vendor}</p>
                                    </div>
                                </div>
                                <div className="bg-brand-violet/5 p-2.5 rounded-xl border border-brand-violet/10 text-xs">
                                    <span className="font-bold text-brand-violet block mb-1 uppercase tracking-wider text-[9px]">Deviation Description</span>
                                    <p className="text-zinc-800 leading-relaxed font-mono font-medium">{comparison_data.difference}</p>
                                </div>
                                {comparison_data.impact && (
                                    <div className="bg-red-50/50 p-2.5 rounded-xl border border-red-100/80 text-xs">
                                        <span className="font-bold text-red-600 block mb-1 uppercase tracking-wider text-[9px]">Operational Impact</span>
                                        <p className="text-zinc-700 leading-relaxed font-sans font-medium">{comparison_data.impact}</p>
                                    </div>
                                )}
                            </div>
                        ) : response_mode === 'Engineering Reasoning' ? (
                            <div className="space-y-4">
                                <div>
                                    <div className="text-[10px] font-bold uppercase tracking-[0.2em] text-brand-violet">Conclusion</div>
                                    <p className="mt-1 font-serif text-base leading-relaxed text-zinc-950 font-bold">
                                        {displayMessage}
                                    </p>
                                </div>
                                
                                {engineering_analysis && (
                                    <div>
                                        <div className="text-[10px] font-bold uppercase tracking-[0.2em] text-zinc-400">Technical Rationale & Reasoning</div>
                                        <p className="mt-1 text-xs font-mono text-zinc-700 leading-relaxed bg-zinc-50/50 p-2 rounded-xl border border-zinc-100">
                                            {engineering_analysis}
                                        </p>
                                    </div>
                                )}
                                
                                {supporting_evidence && (
                                    <div>
                                        <div className="text-[10px] font-bold uppercase tracking-[0.2em] text-zinc-400">Supporting Evidence</div>
                                        <p className="mt-1 italic text-xs text-zinc-600 bg-brand-violet/5 p-2 rounded-xl border border-brand-violet/10 font-mono">
                                            {supporting_evidence}
                                        </p>
                                    </div>
                                )}
                            </div>
                        ) : (
                            /* Fact Lookup or General Summary Mode */
                            <div className="space-y-3.5">
                                <div>
                                    <div className="text-[10px] font-bold uppercase tracking-[0.2em] text-zinc-400">Answer</div>
                                    <p className="mt-1 font-serif text-base leading-relaxed text-zinc-950 font-bold">
                                        {displayMessage}
                                    </p>
                                </div>
                                
                                {supporting_evidence && (
                                    <div>
                                        <div className="text-[10px] font-bold uppercase tracking-[0.2em] text-zinc-400">Supporting Evidence</div>
                                        <p className="mt-1 italic text-xs text-zinc-600 bg-brand-violet/5 p-2 rounded-xl border border-brand-violet/10 font-mono">
                                            {supporting_evidence}
                                        </p>
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                ) : (
                    <p className="text-sm font-sans font-medium">
                        {displayMessage}
                    </p>
                )}

                {isAI && typeof confidence === 'number' && (
                    <div className="mt-3 inline-flex items-center gap-2 rounded-full border border-brand-violet/20 bg-brand-violet/5 px-2.5 py-1 text-[10px] font-bold uppercase tracking-[0.28em] text-brand-violet">
                        <span className="h-2 w-2 rounded-full bg-brand-lime" /> Confidence {Math.round(confidence > 1.0 ? confidence : confidence * 100)}%
                    </div>
                )}

                {/* Citation Chips */}
                {isAI && citations && citations.length > 0 && (
                    <div className="mt-3.5 pt-3 border-t border-zinc-100 flex flex-wrap gap-2">
                        <span className="text-[10px] uppercase tracking-wider text-zinc-500 font-bold block w-full mb-1">
                            CITATIONS:
                        </span>
                        {citations.map((cit, idx) => (
                            <button
                                key={idx}
                                onClick={() => onCitationClick && onCitationClick(cit)}
                                onMouseEnter={() => {
                                    setHoverCitation(cit);
                                    onCitationHover && onCitationHover(cit);
                                }}
                                onMouseLeave={() => setHoverCitation(null)}
                                className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-mono font-bold tracking-tight text-zinc-900 border border-brand-lime bg-brand-lime/10 hover:bg-brand-lime/25 transition-all duration-200"
                                title={`View ${cit.document || cit.label || (typeof cit === 'string' ? cit : 'Spec Document')}`}
                            >
                                <FileText className="h-3 w-3 text-brand-violet" />
                                <span>{cit.document || cit.label || (typeof cit === 'string' ? cit : 'Spec Document')}</span>
                            </button>
                        ))}
                    </div>
                )}

                {isAI && hoverCitation && (
                    <div className="mt-3 rounded-2xl border border-zinc-200 bg-zinc-50 p-3 text-xs text-zinc-600">
                        <div className="font-bold uppercase tracking-[0.28em] text-zinc-400">Preview</div>
                        <p className="mt-1">{hoverCitation.preview || hoverCitation.label || 'Source citation preview'}</p>
                    </div>
                )}
            </div>
        </div>
    );
}
