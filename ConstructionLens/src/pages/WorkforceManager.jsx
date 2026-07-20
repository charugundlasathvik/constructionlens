import React from 'react';
import {
    Users,
    TrendingUp,
    Target,
    Activity,
    CheckCircle,
    Award,
    ChevronRight,
    TrendingDown
} from 'lucide-react';
import {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend
} from 'recharts';
import Card from '../components/Card';
import Badge from '../components/Badge';
import KPIStat from '../components/KPIStat';
import { useUser } from '../context/UserContext';
import { workforceKPIs, headcountTrend, contractorBreakdowns } from '../data/mockData';

export default function WorkforceManager() {
    const { role } = useUser();

    // Custom styled Tooltip for Recharts
    const CustomTooltip = ({ active, payload, label }) => {
        if (active && payload && payload.length) {
            return (
                <div className="bg-brand-dark text-white p-3.5 rounded-xl border border-zinc-800 shadow-xl text-xs font-mono">
                    <p className="font-bold border-b border-zinc-800 pb-1.5 mb-1.5 uppercase text-brand-lime tracking-wider">{label} Operations</p>
                    <p className="flex items-center justify-between gap-6">
                        <span className="text-zinc-400">Headcount:</span>
                        <span className="font-extrabold text-white text-sm">{payload[0].value} pax</span>
                    </p>
                    {payload[1] && (
                        <p className="flex items-center justify-between gap-6 mt-1">
                            <span className="text-zinc-400">Target Baseline:</span>
                            <span className="font-extrabold text-brand-violet text-sm">{payload[1].value} pax</span>
                        </p>
                    )}
                    {payload[0].payload.safetyScore && (
                        <p className="flex items-center justify-between gap-6 mt-1 border-t border-zinc-800 pt-1.5 text-[10px]">
                            <span className="text-zinc-500 font-bold uppercase">Zone Safety:</span>
                            <span className="text-emerald-400 font-bold font-sans">{payload[0].payload.safetyScore}% Rating</span>
                        </p>
                    )}
                </div>
            );
        }
        return null;
    };

    if (role && role !== 'WORKFORCE MANAGER') {
        return (
            <div className="max-w-2xl space-y-4">
                <h1 className="text-4xl font-extrabold text-zinc-950 tracking-tight uppercase leading-none">
                    WORKFORCE INTEL DESK
                </h1>
                <Card variant="light" className="p-6 border border-amber-200 bg-amber-50/70">
                    <p className="text-sm font-bold text-amber-800 uppercase tracking-wider">Workspace locked</p>
                    <p className="mt-2 text-sm text-amber-700">
                        This page is reserved for the Workforce Manager workspace. Switch roles from the login screen to view this dashboard.
                    </p>
                </Card>
            </div>
        );
    }

    return (
        <div className="space-y-8">
            {/* Page Header (Bold black headline + light gray subtitle) */}
            <div>
                <h1 className="text-4xl font-extrabold text-zinc-950 tracking-tight uppercase leading-none">
                    WORKFORCE INTEL DESK
                </h1>
                <p className="text-zinc-550 text-sm font-semibold mt-2.5 max-w-2xl font-mono">
                    Monitor subcontractor rosters, zone clearance logs, and actual vs target daily manpower.
                </p>
                <p className="mt-2 text-[10px] uppercase font-bold tracking-[0.28em] text-brand-violet">
                    Active workspace: Workforce Manager
                </p>
            </div>

            {/* Workforce KPIs */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <KPIStat
                    title="Daily Active Headcount"
                    value={`${workforceKPIs.dailyHeadcount} Pax`}
                    variant="light"
                    subtext="Day Shift / Zone 1-4 active"
                    change={6.2}
                    changeIsGood={true}
                    icon={Users}
                />

                {/* Dark Card / Lime numbers for crucial ratings */}
                <KPIStat
                    title="Avg Efficiency Rating"
                    value={workforceKPIs.efficiencyRating}
                    variant="dark"
                    subtext={workforceKPIs.efficiencySubtext}
                    change={1.4}
                    changeIsGood={true}
                    icon={Target}
                />

                <KPIStat
                    title="Safety Inductions Completed"
                    value={workforceKPIs.attendanceRate}
                    variant="light"
                    subtext="No incidents reported today"
                    change={0.8}
                    changeIsGood={true}
                    icon={Activity}
                />
            </div>

            {/* Line Chart & Roster Grid */}
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">

                {/* Manpower Trend Line Chart */}
                <Card variant="light" className="p-6 xl:col-span-2 space-y-6">
                    <div className="flex justify-between items-center">
                        <div>
                            <h2 className="text-lg font-black text-zinc-950 uppercase tracking-tight">Active Headcount Curve</h2>
                            <p className="text-xs text-zinc-500 font-semibold font-mono mt-0.5">Last 7 operational days tracking against site targets</p>
                        </div>
                        <span className="inline-flex items-center gap-1.5 px-3 py-1 bg-brand-violet/10 text-brand-violet border border-brand-violet/20 text-xs font-mono font-bold rounded-full">
                            ACTUAL VS PLAN
                        </span>
                    </div>

                    {/* Recharts Container */}
                    <div className="h-[300px] w-full text-xs">
                        <ResponsiveContainer width="100%" height="100%">
                            <LineChart
                                data={headcountTrend}
                                margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
                            >
                                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E5E7EB" />
                                <XAxis
                                    dataKey="day"
                                    tickLine={false}
                                    axisLine={false}
                                    stroke="#9CA3AF"
                                    style={{ fontSize: '10px', fontFamily: 'monospace', fontWeight: 'bold' }}
                                />
                                <YAxis
                                    tickLine={false}
                                    axisLine={false}
                                    stroke="#9CA3AF"
                                    style={{ fontSize: '10px', fontFamily: 'monospace', fontWeight: 'bold' }}
                                />
                                <Tooltip content={<CustomTooltip />} />
                                <Legend
                                    verticalAlign="top"
                                    height={36}
                                    iconType="circle"
                                    iconSize={8}
                                    wrapperStyle={{
                                        fontFamily: 'monospace',
                                        fontSize: '11px',
                                        fontWeight: 'bold',
                                        textTransform: 'uppercase'
                                    }}
                                />
                                <Line
                                    name="Actual Headcount"
                                    type="monotone"
                                    dataKey="headcount"
                                    stroke="#7D39EB"
                                    strokeWidth={3}
                                    dot={{ r: 4, strokeWidth: 2, fill: '#fff' }}
                                    activeDot={{ r: 6 }}
                                />
                                <Line
                                    name="Target Baseline"
                                    type="monotone"
                                    dataKey="target"
                                    stroke="#C6FF33"
                                    strokeWidth={2}
                                    strokeDasharray="5 5"
                                    dot={false}
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    </div>
                </Card>

                {/* Contractor Breakdown list */}
                <Card variant="light" className="p-6">
                    <div className="mb-6">
                        <h2 className="text-lg font-black text-zinc-950 uppercase tracking-tight">Contractor Allocations</h2>
                        <p className="text-xs text-zinc-500 font-semibold font-mono mt-0.5">Subcontractor zone access limits and on-site headcounts</p>
                    </div>

                    <div className="space-y-4">
                        {contractorBreakdowns.map((contractor) => (
                            <div
                                key={contractor.company}
                                className="p-3.5 rounded-xl border border-zinc-150 bg-zinc-50/50 hover:bg-white hover:border-zinc-200 transition-all duration-300"
                            >
                                <div className="flex justify-between items-start">
                                    <div>
                                        <h3 className="font-extrabold text-sm text-zinc-950 leading-tight">
                                            {contractor.company}
                                        </h3>
                                        <p className="text-[10px] text-zinc-400 font-mono font-bold mt-1 uppercase">
                                            Clearance: {contractor.zoneAccess}
                                        </p>
                                    </div>
                                    <span className={`h-2 w-2 rounded-full ${contractor.status === 'active' ? 'bg-brand-lime shadow-[0_0_10px_#C6FF33]' : 'bg-amber-400'
                                        }`}></span>
                                </div>

                                <div className="mt-3 pt-2.5 border-t border-zinc-100 flex justify-between items-center text-xs">
                                    <span className="text-zinc-550 font-medium">Headcount allocation:</span>
                                    <span className="font-black text-zinc-900 font-mono">{contractor.headcount} PX</span>
                                </div>
                            </div>
                        ))}
                    </div>
                </Card>
            </div>
        </div>
    );
}
