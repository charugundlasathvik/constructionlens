import React, { useState } from 'react';
import {
    FileText,
    Download,
    Share2,
    ShieldAlert,
    TrendingUp,
    Sparkles,
    HelpCircle,
    CheckCircle,
    AlertTriangle,
    Lightbulb,
    Droplets,
    HardHat
} from 'lucide-react';
import Card from '../components/Card';
import Badge from '../components/Badge';
import KPIStat from '../components/KPIStat';
import { execSummaryStats, recommendationsList } from '../data/mockData';

export default function Reports() {
    const [downloading, setDownloading] = useState(false);
    const [sharing, setSharing] = useState(false);

    const triggerDownload = () => {
        setDownloading(true);
        setTimeout(() => {
            setDownloading(false);
            alert("Success: PDF Operational Analysis report exported to downloads.");
        }, 1500);
    };

    const triggerShare = () => {
        setSharing(true);
        setTimeout(() => {
            setSharing(false);
            alert("A secure link was copied to clipboard: https://cl.intel/share/secure-q3-report-2026");
        }, 1200);
    };

    return (
        <div className="space-y-8">
            {/* Top Header Grid with Export Actions */}
            <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
                {/* Bold black headline + light gray subtitle */}
                <div>
                    <h1 className="text-4xl font-extrabold text-zinc-950 tracking-tight uppercase leading-none">
                        {execSummaryStats.quarterLabel} Operational Analysis
                    </h1>
                    <p className="text-zinc-550 text-sm font-semibold mt-2.5 max-w-2xl font-mono">
                        Platform AI executive intelligence summary and compliance audit risk reports.
                    </p>
                </div>

                {/* Export Options Panel */}
                <div className="flex gap-2">
                    <button
                        onClick={triggerDownload}
                        disabled={downloading}
                        className="inline-flex items-center gap-2 px-5 py-2.5 bg-brand-dark text-brand-lime text-xs font-bold font-mono tracking-wider rounded-full hover:bg-brand-violet hover:text-white transition-all duration-300 disabled:opacity-50"
                    >
                        <Download className="h-4 w-4" />
                        {downloading ? 'DOWNLOADING...' : 'DOWNLOAD PDF'}
                    </button>

                    <button
                        onClick={triggerShare}
                        disabled={sharing}
                        className="inline-flex items-center gap-2 px-5 py-2.5 bg-zinc-200 text-zinc-800 border border-zinc-300 text-xs font-bold font-mono tracking-wider rounded-full hover:bg-zinc-900 hover:text-white transition-all duration-300 disabled:opacity-50"
                    >
                        <Share2 className="h-4 w-4" />
                        {sharing ? 'CREATING SECURE LINK...' : 'SHARE SECURE LINK'}
                    </button>
                </div>
            </div>

            {/* KPI Stats deck */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <KPIStat
                    title="Safety Performance"
                    value={execSummaryStats.safetyScore}
                    variant="light"
                    subtext="Total hours without incidents"
                    change={0.2}
                    changeIsGood={true}
                    icon={HardHat}
                />

                {/* Dark Card highlight for cost variance */}
                <KPIStat
                    title="Cost Variance"
                    value={execSummaryStats.costVariance}
                    variant="dark"
                    subtext="Contingency balances intact"
                    change={12.4}
                    changeIsGood={true}
                    icon={TrendingUp}
                />

                <KPIStat
                    title="Active ESG/Compliance Risks"
                    value={execSummaryStats.activeRisks}
                    variant="light"
                    subtext="Requires executive intervention"
                    change={-20}
                    changeIsGood={true}
                    icon={AlertTriangle}
                />

                <KPIStat
                    title="Consolidated Track Status"
                    value={execSummaryStats.timelineStatus}
                    variant="light"
                    subtext="Stage 2 Commissioning timeline"
                    change={null}
                    icon={CheckCircle}
                />
            </div>

            {/* Chief Intelligence Insight Box */}
            <Card variant="light" className="p-6 border-l-4 border-l-brand-violet relative overflow-hidden bg-brand-violet/5">
                <div className="flex gap-4">
                    <div className="p-2.5 rounded-xl bg-brand-violet/10 text-brand-violet shrink-0 h-10 w-10 flex items-center justify-center">
                        <Sparkles className="h-5 w-5 fill-brand-violet/20" />
                    </div>
                    <div className="space-y-2">
                        <h3 className="font-extrabold text-sm uppercase tracking-wider text-brand-violet font-mono">
                            Chief Intelligence Insight
                        </h3>
                        <p className="font-serif italic text-base leading-relaxed text-zinc-800">
                            "Critical electrical step audits (M3 Substation Energization) remain on track for August 4th, provided the Eaton UPS Unit U-14 capacity discrepancies are reconciled in the next 10 days. The liquid cooling mechanical loop validation presents a minor risk window but is mitigated by vendor crew overlays."
                        </p>
                    </div>
                </div>
            </Card>

            {/* The 5 Key Summary sections */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

                {/* 1. Compliance Summary */}
                <Card variant="light" className="p-6 space-y-4">
                    <div className="flex items-center gap-2 border-b border-zinc-150 pb-3">
                        <CheckCircle className="h-5 w-5 text-brand-violet" />
                        <h3 className="font-black text-base text-zinc-950 uppercase tracking-tight">
                            1. Compliance Summary
                        </h3>
                    </div>
                    <p className="text-xs text-zinc-650 leading-relaxed font-semibold">
                        Technical submittal audits indicate minor gaps. Switchgear SG-01-A acoustic sound pressure ratings lack Eaton laboratory safety certificates. Most critically, UPS Unit U-14 is flagged with a 50kVA performance mismatch. Submittal documents specify a maximum yield of 450kVA, contrary to our 500kVA site standards. Action is required to initiate manufacture test revisions.
                    </p>
                </Card>

                {/* 2. Delivery Summary */}
                <Card variant="light" className="p-6 space-y-4">
                    <div className="flex items-center gap-2 border-b border-zinc-150 pb-3">
                        <AlertTriangle className="h-5 w-5 text-brand-violet" />
                        <h3 className="font-black text-base text-zinc-950 uppercase tracking-tight">
                            2. Delivery Summary
                        </h3>
                    </div>
                    <p className="text-xs text-zinc-650 leading-relaxed font-semibold">
                        Lead times in supply chains remain volatile for power generation and conditioning layouts. The Caterpillar 3MW Generator set is currently 14 days overdue, generating a critical path risk for electrical load banks. Schneider Switchgear SG-03 reports 6 days lead latency. Vertiv continuous-flow loop lines are stable and currently undergoing field offload tests.
                    </p>
                </Card>

                {/* 3. Workforce Summary */}
                <Card variant="light" className="p-6 space-y-4">
                    <div className="flex items-center gap-2 border-b border-zinc-150 pb-3">
                        <HardHat className="h-5 w-5 text-brand-violet" />
                        <h3 className="font-black text-base text-zinc-950 uppercase tracking-tight">
                            3. Workforce Summary
                        </h3>
                    </div>
                    <p className="text-xs text-zinc-650 leading-relaxed font-semibold">
                        On-site headcount peaked at 384 active personnel, led by Apex Electrical. Contractor performance registers at 92.6% efficiency, comfortably clear of our 90% benchmark target. All personnel have completed safety clearances, maintaining a spotless record with zero incidents logged during substation preparation.
                    </p>
                </Card>

                {/* 4. ESG Summary (Environmental / cooling type risk flags) */}
                <Card variant="light" className="p-6 space-y-4 border border-brand-lime/50 bg-white hover:border-brand-lime">
                    <div className="flex items-center gap-2 border-b border-zinc-150 pb-3">
                        <Droplets className="h-5 w-5 text-brand-violet" />
                        <div className="flex-1 flex justify-between items-center">
                            <h3 className="font-black text-base text-zinc-950 uppercase tracking-tight">
                                4. ESG Summary — Site Water & Cooling Integrity
                            </h3>
                            <span className="bg-brand-lime text-brand-dark px-2.5 py-0.5 rounded-full text-[9px] font-mono font-bold border border-brand-lime/10 tracking-widest uppercase">
                                DIFFERENTIATOR ALERT
                            </span>
                        </div>
                    </div>
                    <p className="text-xs text-zinc-650 leading-relaxed font-semibold">
                        Site-B is located in a high-stress water basin. Regulations require absolute closed-loop operations for the Vertiv chillers config, limiting total evaporative release. Ambient-air cooling limits operations when atmospheric humidity crosses 75%. Lens AI flagged <strong>1 environmental audit flag</strong> on CT-02 cooling towers due to municipal sewer replenishment pipe routing.
                    </p>
                </Card>

                {/* 5. Recommendations List */}
                <Card variant="light" className="p-6 space-y-4 lg:col-span-2">
                    <div className="flex items-center gap-2 border-b border-zinc-150 pb-3">
                        <Lightbulb className="h-5 w-5 text-brand-violet" />
                        <h3 className="font-black text-base text-zinc-950 uppercase tracking-tight">
                            5. Recommendations & Corrective Index
                        </h3>
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {recommendationsList.map((rec, index) => (
                            <div
                                key={index}
                                className="flex gap-3 items-start p-3 bg-zinc-50 border border-zinc-200 rounded-xl"
                            >
                                <span className="h-5 w-5 rounded-full bg-brand-violet text-white flex items-center justify-center font-bold text-xs font-mono shrink-0">
                                    {index + 1}
                                </span>
                                <p className="text-xs text-zinc-700 leading-normal font-semibold">
                                    {rec}
                                </p>
                            </div>
                        ))}
                    </div>
                </Card>

            </div>
        </div>
    );
}
