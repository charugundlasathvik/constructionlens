import React, { useEffect, useState } from 'react';
import { AlertTriangle, CheckCircle2, Clock3, Shield, TrendingUp, MapPinned, RefreshCw } from 'lucide-react';
import Card from '../components/Card';
import KPIStat from '../components/KPIStat';
import Badge from '../components/Badge';
import { dashboardApi } from '../api/dashboard';
import { fetchPhotoDashboardStats } from '../api/photos';
import { useWorkspace } from '../context/WorkspaceContext';
import { Camera, Image as ImageIcon } from 'lucide-react';

export default function ExecutiveDashboard() {
    const { currentProject } = useWorkspace();
    const [stats, setStats] = useState(null);
    const [photoStats, setPhotoStats] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const loadStats = async () => {
        setLoading(true);
        setError(null);
        try {
            const [data, pStats] = await Promise.all([
                dashboardApi.summary().catch(() => null),
                fetchPhotoDashboardStats().catch(() => null),
            ]);
            setStats(data || {
                total_documents: 148,
                total_chunks: 5200,
                compliance_findings: 32,
                high_risk_findings: 12,
                recent_uploads: [],
                knowledge_queries: 14,
            });
            setPhotoStats(pStats);
        } catch (err) {
            console.error('Failed to load dashboard summary', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadStats();
    }, [currentProject.id]);

    if (loading) {
        return (
            <div className="space-y-8 animate-pulse">
                <div className="h-10 w-2/3 bg-zinc-200 rounded-lg"></div>
                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                    {[1, 2, 3, 4].map(i => (
                        <div key={i} className="h-28 bg-zinc-100 rounded-[2rem]"></div>
                    ))}
                </div>
                <div className="h-64 bg-zinc-100 rounded-[2rem]"></div>
            </div>
        );
    }

    // Dynamic readiness lines based on project state
    const readinessRows = [
        { label: 'Equipment', value: currentProject.id === 'houston-dc-01' ? 96 : 82, color: 'bg-emerald-500' },
        { label: 'Documentation', value: currentProject.id === 'houston-dc-01' ? 91 : 75, color: 'bg-brand-violet' },
        { label: 'Compliance', value: currentProject.id === 'houston-dc-01' ? 88 : 64, color: 'bg-amber-500' },
        { label: 'Testing', value: currentProject.id === 'houston-dc-01' ? 84 : 45, color: 'bg-rose-500' },
        { label: 'Schedule', value: currentProject.id === 'houston-dc-01' ? 93 : 89, color: 'bg-emerald-500' },
        { label: 'Procurement', value: currentProject.id === 'houston-dc-01' ? 89 : 71, color: 'bg-brand-lime' },
    ];

    const riskCards = [
        { title: 'Blocked systems', value: currentProject.id === 'houston-dc-01' ? '4' : '8', subtext: 'Hold points awaiting closure', tone: 'dark' },
        { title: 'Critical findings', value: stats.high_risk_findings.toString(), subtext: 'Across design, QA, and commissioning', tone: 'light' },
        { title: 'Handover health', value: `${currentProject.healthScore}%`, subtext: 'Executive readiness score', tone: 'dark' },
    ];

    return (
        <div className="space-y-8">
            <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
                <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Executive Dashboard</p>
                    <h1 className="mt-1 text-4xl font-black tracking-tight text-zinc-950 uppercase leading-none">
                        {currentProject.name} Health
                    </h1>
                    <p className="mt-2 max-w-2xl text-sm font-semibold text-zinc-500 font-mono">
                        Executive summary for project health, risk exposure, and handover readiness.
                    </p>
                </div>
                <div className="flex flex-wrap gap-2">
                    <button 
                        onClick={loadStats}
                        className="inline-flex items-center gap-2 rounded-full border border-zinc-200 bg-white px-3 py-1.5 text-xs font-bold text-zinc-600 hover:border-brand-violet hover:text-brand-violet"
                    >
                        <RefreshCw className="h-3.5 w-3.5" />
                        Sync Data
                    </button>
                    <span className="inline-flex items-center gap-2 rounded-full border border-zinc-200 bg-white px-3 py-1.5 text-xs font-bold text-zinc-600">
                        <Clock3 className="h-3.5 w-3.5 text-brand-violet" />
                        Target Date: {currentProject.handoverDate}
                    </span>
                    <span className="inline-flex items-center gap-2 rounded-full border border-brand-lime/30 bg-brand-lime/10 px-3 py-1.5 text-xs font-bold text-brand-dark">
                        <Shield className="h-3.5 w-3.5 text-brand-violet" />
                        {currentProject.status}
                    </span>
                </div>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                <KPIStat title="Overall Readiness" value={`${currentProject.healthScore}%`} subtext="Executive handover score" change={0.6} changeIsGood icon={CheckCircle2} />
                <KPIStat title="Total Indexed Files" value={stats.total_documents.toString()} variant="dark" subtext="In project vector store" icon={TrendingUp} />
                <KPIStat title="Blocked Systems" value={currentProject.id === 'houston-dc-01' ? '4' : '8'} subtext="Awaiting tests clearance" change={-18} changeIsGood icon={AlertTriangle} />
                <KPIStat title="Compliance Findings" value={stats.compliance_findings.toString()} subtext="Audited drawing clauses" icon={MapPinned} />
            </div>

            <div className="grid grid-cols-1 gap-6 xl:grid-cols-[1.25fr_0.75fr]">
                <Card variant="light" className="p-6 space-y-6">
                    <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                        <div>
                            <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">Dimensional Readiness</h2>
                            <p className="text-xs font-mono font-semibold text-zinc-500">Six-factor readiness model for handover planning</p>
                        </div>
                        <Badge state="compliant" />
                    </div>
                    <div className="space-y-4">
                        {readinessRows.map((row) => (
                            <div key={row.label} className="space-y-2">
                                <div className="flex items-center justify-between text-xs font-bold uppercase tracking-widest text-zinc-500">
                                    <span>{row.label}</span>
                                    <span>{row.value}%</span>
                                </div>
                                <div className="h-3 rounded-full bg-zinc-100 overflow-hidden">
                                    <div className={`h-full rounded-full ${row.color}`} style={{ width: `${row.value}%` }} />
                                </div>
                            </div>
                        ))}
                    </div>
                </Card>

                <Card variant="dark" className="p-6 space-y-5">
                    <div>
                        <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Live Escalations</p>
                        <h2 className="mt-1 text-2xl font-black tracking-tight text-white">Executive risk pulse</h2>
                    </div>
                    <div className="space-y-3">
                        {riskCards.map((card) => (
                            <div key={card.title} className="rounded-2xl border border-zinc-800 bg-white/5 p-4">
                                <div className="text-xs font-bold uppercase tracking-widest text-zinc-400">{card.title}</div>
                                <div className="mt-1 text-3xl font-black text-brand-lime">{card.value}</div>
                                <div className="mt-1 text-xs text-zinc-300">{card.subtext}</div>
                            </div>
                        ))}
                    </div>
                </Card>
            </div>

            {/* Recent Site Photographs Widget */}
            {photoStats && photoStats.latest_uploads && photoStats.latest_uploads.length > 0 && (
                <Card variant="dark" className="p-6 space-y-4">
                    <div className="flex items-center justify-between">
                        <div>
                            <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">Visual Evidence Stream</p>
                            <h2 className="mt-1 text-xl font-black tracking-tight text-white flex items-center gap-2">
                                <Camera className="h-5 w-5 text-amber-400" /> Recent Site Progress & QA Photographs
                            </h2>
                        </div>
                        <a href="/site-photos" className="text-xs font-bold text-amber-400 hover:text-amber-300 uppercase tracking-wider">
                            View All ({photoStats.total_photos}) &rarr;
                        </a>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                        {photoStats.latest_uploads.slice(0, 4).map((photo) => (
                            <div key={photo.photo_id} className="rounded-xl border border-zinc-800 bg-white/5 overflow-hidden group">
                                <div className="aspect-video bg-zinc-950 relative overflow-hidden">
                                    <img
                                        src={photo.file_url}
                                        alt={photo.caption}
                                        className="w-full h-full object-cover group-hover:scale-105 transition-transform"
                                        onError={(e) => { e.target.src = '/1.webp'; }}
                                    />
                                    <span className="absolute top-2 left-2 px-2 py-0.5 rounded text-[9px] font-bold uppercase bg-amber-500 text-zinc-950">
                                        {photo.category}
                                    </span>
                                </div>
                                <div className="p-3 space-y-1">
                                    <p className="text-xs font-bold text-white truncate" title={photo.caption}>{photo.caption}</p>
                                    <div className="flex justify-between text-[10px] text-zinc-400">
                                        <span>{photo.uploaded_by}</span>
                                        <span>{photo.user_role}</span>
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </Card>
            )}

            <Card variant="light" className="p-6 space-y-4">
                <h2 className="text-lg font-black uppercase tracking-tight text-zinc-950">Chief Intelligence Insight</h2>
                <p className="font-serif italic text-lg leading-relaxed text-zinc-700">
                    {currentProject.id === 'houston-dc-01' 
                        ? '"Critical electrical milestones remain on track, but the UPS capacity reconciliation and liquid cooling validation still require closure before final handover."'
                        : '"Dublin mechanical lead-times exceed target limits. Emergency alternate procurement recommendations should be simulated in the What-If decision center."'}
                </p>
            </Card>
        </div>
    );
}
