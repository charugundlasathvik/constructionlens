import React, { useState } from 'react';
import { 
    ShieldCheck, 
    AlertTriangle, 
    AlertOctagon, 
    Info, 
    ChevronRight, 
    FileCheck, 
    RefreshCw, 
    ChevronDown, 
    ChevronUp, 
    Loader2,
    CheckCircle2,
    XCircle,
    FileText,
    HelpCircle
} from 'lucide-react';
import Card from '../components/Card';
import Badge from '../components/Badge';
import { complianceApi } from '../api/compliance';
import { useWorkspace } from '../context/WorkspaceContext';

export default function ComplianceAudits() {
    const { currentProject } = useWorkspace();
    const [specId, setSpecId] = useState('doc-spec-04');
    const [submittalId, setSubmittalId] = useState('doc-sub-03');
    const [loading, setLoading] = useState(false);
    const [auditResult, setAuditResult] = useState(null);
    const [error, setError] = useState(null);
    const [expandedFindings, setExpandedFindings] = useState({});
    const [activeFilter, setActiveFilter] = useState('All');
    const [auditTimestamp, setAuditTimestamp] = useState(null);

    const handleRunAudit = async () => {
        setLoading(true);
        setError(null);
        setAuditResult(null);
        try {
            const data = await complianceApi.analyze(specId, submittalId);
            setAuditResult(data);
            setAuditTimestamp(new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }));
            setExpandedFindings({});
        } catch (err) {
            console.error('Audit failed', err);
            setError('Failed to execute compliance audit. Please verify the document configuration.');
        } finally {
            setLoading(false);
        }
    };

    const toggleFinding = (idx) => {
        setExpandedFindings(prev => ({
            ...prev,
            [idx]: !prev[idx]
        }));
    };

    // Filter findings completely on the frontend
    const getFilteredFindings = () => {
        if (!auditResult || !auditResult.findings) return [];
        if (activeFilter === 'All') return auditResult.findings;
        return auditResult.findings.filter(f => f.compliance_status === activeFilter);
    };

    const filteredFindings = getFilteredFindings();

    // Stats calculations
    const getStats = () => {
        if (!auditResult || !auditResult.findings) return { passed: 0, warnings: 0, failed: 0 };
        const passed = auditResult.findings.filter(f => f.compliance_status === 'PASS').length;
        const warnings = auditResult.findings.filter(f => f.compliance_status === 'WARNING').length;
        const failed = auditResult.findings.filter(f => f.compliance_status === 'FAIL').length;
        return { passed, warnings, failed };
    };

    const { passed, warnings, failed } = getStats();

    return (
        <div className="space-y-8">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
                <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Compliance Intelligence</p>
                    <h1 className="mt-1 text-4xl font-black tracking-tight text-zinc-950 uppercase leading-none">Design Compliance Auditor</h1>
                    <p className="mt-2 max-w-2xl text-sm font-semibold text-zinc-500 font-mono">
                        Workspace: <strong className="text-brand-violet">{currentProject.name}</strong>
                    </p>
                </div>
            </div>

            <div className="grid gap-6 xl:grid-cols-[0.95fr_1.05fr]">
                <Card variant="light" className="p-6 space-y-5">
                    <div className="flex items-center justify-between">
                        <div>
                            <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">Audit Inputs</h2>
                            <p className="text-xs font-mono font-semibold text-zinc-500">Select baseline and submittal targets</p>
                        </div>
                        <ShieldCheck className="h-5 w-5 text-brand-violet" />
                    </div>

                    <div className="space-y-4">
                        <div className="space-y-1.5">
                            <label className="text-[10px] font-bold uppercase tracking-[0.28em] text-zinc-400">Baseline Design Specification</label>
                            <select
                                value={specId}
                                onChange={(e) => setSpecId(e.target.value)}
                                className="w-full rounded-xl border border-zinc-200 bg-white px-3.5 py-2.5 text-xs font-bold text-zinc-800 outline-none focus:border-brand-violet transition-colors"
                            >
                                <option value="doc-spec-04">specs_electrical.pdf (Electrical Requirements)</option>
                                <option value="doc-spec-hvac">specs_hvac.pdf (Mechanical/HVAC)</option>
                            </select>
                        </div>

                        <div className="space-y-1.5">
                            <label className="text-[10px] font-bold uppercase tracking-[0.28em] text-zinc-400">Contractor Submittal Drawing</label>
                            <select
                                value={submittalId}
                                onChange={(e) => setSubmittalId(e.target.value)}
                                className="w-full rounded-xl border border-zinc-200 bg-white px-3.5 py-2.5 text-xs font-bold text-zinc-800 outline-none focus:border-brand-violet transition-colors"
                            >
                                <option value="doc-sub-03">submittal_ups.pdf (Main UPS Specifications)</option>
                                <option value="doc-sub-chiller">submittal_chiller.pdf (Chiller Layout)</option>
                            </select>
                        </div>

                        <button
                            onClick={handleRunAudit}
                            disabled={loading}
                            className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-zinc-950 px-4 py-3 text-xs font-bold uppercase tracking-[0.28em] text-brand-lime hover:bg-zinc-800 disabled:opacity-50 transition-colors"
                        >
                            {loading ? (
                                <Loader2 className="h-4 w-4 animate-spin text-brand-lime" />
                            ) : (
                                <FileCheck className="h-4 w-4" />
                            )}
                            {loading ? 'Analyzing Drawings...' : 'Run Compliance Audit'}
                        </button>
                    </div>

                    <div className="rounded-2xl border border-zinc-200 bg-zinc-50 p-4 text-xs text-zinc-500">
                        <div className="font-bold uppercase tracking-[0.28em] text-zinc-400">Compliance Agent Insights</div>
                        <p className="mt-2 leading-relaxed">
                            Audits compare submittals against contractual criteria clauses, looking for threshold deviations, design omissions, and voltage/power configuration mismatches.
                        </p>
                    </div>
                </Card>

                <Card variant="light" className="p-6 space-y-5">
                    <div className="flex items-center justify-between">
                        <div>
                            <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">Audit Outputs</h2>
                            <p className="text-xs font-mono font-semibold text-zinc-500">Detected deviations, citations, and severities</p>
                        </div>
                    </div>

                    {loading ? (
                        <div className="rounded-2xl border border-zinc-200 bg-white p-8 flex flex-col items-center justify-center space-y-4 text-center min-h-[300px]">
                            <Loader2 className="h-10 w-10 animate-spin text-brand-violet" />
                            <div className="space-y-1">
                                <h3 className="text-sm font-black uppercase tracking-wider text-zinc-950">Analyzing project documents...</h3>
                                <p className="text-xs font-mono text-zinc-400 font-semibold">Running RAG clause check & design verification</p>
                            </div>
                        </div>
                    ) : error ? (
                        <div className="rounded-2xl border border-rose-100 bg-rose-50/50 p-6 flex items-start gap-3">
                            <AlertOctagon className="h-5 w-5 text-rose-500 shrink-0 mt-0.5" />
                            <div>
                                <h3 className="text-xs font-black uppercase tracking-wider text-rose-950">Audit Error Encountered</h3>
                                <p className="mt-1 text-xs font-semibold text-rose-700 font-mono leading-relaxed">{error}</p>
                            </div>
                        </div>
                    ) : !auditResult ? (
                        <div className="rounded-2xl border border-dashed border-zinc-200 p-12 text-center text-sm font-semibold text-zinc-400 font-mono">
                            Click "Run Compliance Audit" to analyze drawing specification compliance.
                        </div>
                    ) : (
                        <div className="space-y-6">
                            {/* Summary Dashboard Grid */}
                            <div className="grid gap-3 sm:grid-cols-2">
                                <div className="rounded-2xl bg-zinc-900 p-4 text-white flex flex-col justify-between space-y-2">
                                    <div className="flex items-center justify-between">
                                        <span className="text-[10px] font-bold uppercase tracking-widest text-zinc-400 font-mono">Compliance Score</span>
                                        <span className="text-2xl font-black text-brand-lime">{auditResult.compliance_score}%</span>
                                    </div>
                                    <div className="flex items-center justify-between text-[10px] font-mono text-zinc-400 font-bold border-t border-zinc-800 pt-2">
                                        <span>Risk Level:</span>
                                        <span className={`px-2 py-0.5 rounded-full border ${
                                            auditResult.risk_level === 'HIGH' ? 'bg-rose-500/10 border-rose-500/30 text-rose-400' :
                                            auditResult.risk_level === 'MEDIUM' ? 'bg-amber-500/10 border-amber-500/30 text-amber-400' :
                                            'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'
                                        }`}>
                                            {auditResult.risk_level}
                                        </span>
                                    </div>
                                </div>

                                <div className="rounded-2xl border border-zinc-200 bg-zinc-50 p-4 flex flex-col justify-between text-xs font-semibold text-zinc-600">
                                    <div className="grid grid-cols-2 gap-2 text-[10px] font-mono uppercase tracking-wider text-zinc-400">
                                        <div>Checks: <strong className="text-zinc-800">{auditResult.findings.length}</strong></div>
                                        <div>Passed: <strong className="text-emerald-600">{passed}</strong></div>
                                        <div>Warnings: <strong className="text-amber-600">{warnings}</strong></div>
                                        <div>Failed: <strong className="text-rose-600">{failed}</strong></div>
                                    </div>
                                    <div className="mt-3 border-t border-zinc-200 pt-2 text-[9px] font-mono text-zinc-400 flex justify-between items-center">
                                        <span>Last Audit:</span>
                                        <span className="font-bold">{auditTimestamp || 'Completed'}</span>
                                    </div>
                                </div>
                            </div>

                            {/* Concise Generated Executive Summary */}
                            <div className="rounded-2xl border border-zinc-200 bg-white p-4 space-y-1.5 shadow-sm">
                                <h3 className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono">Executive Summary</h3>
                                <p className="text-xs font-semibold text-zinc-700 leading-relaxed">
                                    {auditResult.executive_summary}
                                </p>
                            </div>

                            {/* Findings Filter Panel */}
                            {auditResult.findings.length > 0 && (
                                <div className="space-y-3">
                                    <div className="flex items-center justify-between border-b border-zinc-100 pb-2">
                                        <h3 className="text-xs font-black uppercase tracking-wider text-zinc-950 font-mono">Compliance Findings</h3>
                                        <div className="flex gap-1.5">
                                            {['All', 'PASS', 'WARNING', 'FAIL'].map((filter) => {
                                                const isActive = activeFilter === filter;
                                                return (
                                                    <button
                                                        key={filter}
                                                        onClick={() => setActiveFilter(filter)}
                                                        className={`rounded-full px-3 py-1 text-[9px] font-bold uppercase tracking-wider border transition-all ${
                                                            isActive 
                                                                ? 'bg-zinc-900 text-white border-zinc-900 shadow-sm' 
                                                                : 'bg-zinc-50 text-zinc-500 border-zinc-200 hover:bg-zinc-100'
                                                        }`}
                                                    >
                                                        {filter}
                                                    </button>
                                                );
                                            })}
                                        </div>
                                    </div>

                                    {/* Findings List */}
                                    {filteredFindings.length === 0 ? (
                                        <div className="rounded-2xl border border-dashed border-zinc-200 p-8 text-center text-xs font-bold text-zinc-400 font-mono">
                                            No compliance deviations detected matching the active filter.
                                        </div>
                                    ) : (
                                        <div className="space-y-3 max-h-[350px] overflow-y-auto pr-1">
                                            {filteredFindings.map((dev, idx) => {
                                                const isExpanded = !!expandedFindings[idx];
                                                return (
                                                    <div 
                                                        key={idx} 
                                                        className="rounded-2xl border border-zinc-200 bg-white p-4 hover:border-zinc-300 transition-all space-y-3"
                                                    >
                                                        {/* Header section clickable to toggle expand/collapse */}
                                                        <div 
                                                            onClick={() => toggleFinding(idx)}
                                                            className="flex items-start justify-between cursor-pointer group"
                                                        >
                                                            <div className="space-y-1">
                                                                <div className="text-[10px] font-bold font-mono text-zinc-400 flex items-center gap-1.5">
                                                                    <span className="text-brand-violet">{dev.finding_id || `FND-${idx + 1}`}</span>
                                                                    <span>·</span>
                                                                    <span>{dev.category}</span>
                                                                </div>
                                                                <div className="text-xs font-bold text-zinc-900 leading-snug group-hover:text-brand-violet transition-colors">
                                                                    {dev.requirement}
                                                                </div>
                                                            </div>
                                                            <div className="flex items-center gap-2 shrink-0">
                                                                <span className={`rounded px-2 py-0.5 text-[9px] font-black tracking-wider border ${
                                                                    dev.compliance_status === 'FAIL' ? 'bg-rose-50 border-rose-200 text-rose-700' :
                                                                    dev.compliance_status === 'WARNING' ? 'bg-amber-50 border-amber-200 text-amber-700' :
                                                                    'bg-emerald-50 border-emerald-200 text-emerald-700'
                                                                }`}>
                                                                    {dev.compliance_status}
                                                                </span>
                                                                {isExpanded ? <ChevronUp className="h-4 w-4 text-zinc-400" /> : <ChevronDown className="h-4 w-4 text-zinc-400" />}
                                                            </div>
                                                        </div>

                                                        {/* Expanded details */}
                                                        {isExpanded && (
                                                            <div className="pt-3 border-t border-zinc-100 space-y-4 text-xs font-semibold text-zinc-600 leading-relaxed">
                                                                {/* Traceability Grid */}
                                                                <div className="grid gap-2 sm:grid-cols-2 bg-zinc-50 rounded-xl p-3 border border-zinc-150 text-[10px] font-mono text-zinc-500">
                                                                    <div>
                                                                        <span className="uppercase text-zinc-400 block">Requirement ID</span>
                                                                        <strong className="text-zinc-700">{dev.req_id || 'N/A'}</strong>
                                                                    </div>
                                                                    <div>
                                                                        <span className="uppercase text-zinc-400 block">Requirement Source</span>
                                                                        <strong className="text-zinc-700">{dev.req_source || 'N/A'}</strong>
                                                                    </div>
                                                                    <div>
                                                                        <span className="uppercase text-zinc-400 block">Document Name</span>
                                                                        <strong className="text-zinc-700">{dev.doc_name || 'N/A'}</strong>
                                                                    </div>
                                                                    <div>
                                                                        <span className="uppercase text-zinc-400 block">Page Number</span>
                                                                        <strong className="text-zinc-700">{dev.page_number || 'N/A'}</strong>
                                                                    </div>
                                                                </div>

                                                                <div>
                                                                    <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono block mb-1">Contractor Proposal Response</span>
                                                                    <p className="text-zinc-800 bg-zinc-50/50 p-2.5 rounded-xl border border-zinc-100">{dev.vendor_response}</p>
                                                                </div>

                                                                <div>
                                                                    <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono block mb-1">AI Compliance Analysis</span>
                                                                    <p className="text-zinc-800">{dev.explanation}</p>
                                                                </div>

                                                                {dev.recommendation && (
                                                                    <div className="bg-zinc-50 rounded-xl p-3 border border-zinc-150">
                                                                        <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-400 font-mono block mb-1">Remediation Action</span>
                                                                        <p className="text-zinc-800 font-bold">{dev.recommendation}</p>
                                                                    </div>
                                                                )}

                                                                <div className="flex justify-between items-center pt-2 text-[10px] font-mono border-t border-zinc-100">
                                                                    <span className="text-zinc-400">Confidence Score: <strong className="text-zinc-700">{dev.confidence_score}%</strong></span>
                                                                    <span className="text-brand-violet font-bold truncate max-w-[200px]" title={dev.citation}>
                                                                        Citation: {dev.citation}
                                                                    </span>
                                                                </div>
                                                            </div>
                                                        )}
                                                    </div>
                                                );
                                            })}
                                        </div>
                                    )}
                                </div>
                            )}

                            {auditResult.findings.length === 0 && (
                                <div className="rounded-2xl border border-dashed border-zinc-200 p-12 text-center text-sm font-semibold text-zinc-400 font-mono">
                                    No compliance deviations detected.
                                </div>
                            )}
                        </div>
                    )}
                </Card>
            </div>
        </div>
    );
}
