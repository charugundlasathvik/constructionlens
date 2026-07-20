import React, { useState } from 'react';
import {
    ShieldAlert,
    Clock,
    Send,
    Layers,
    CheckCircle2,
    ArrowRight,
    TrendingDown,
    Building2,
    Calendar,
    Zap,
    HelpCircle,
    FileText
} from 'lucide-react';
import Card from '../components/Card';
import Badge from '../components/Badge';
import KPIStat from '../components/KPIStat';
import ChatBubble from '../components/ChatBubble';
import { useUser } from '../context/UserContext';
import { pmKPIs, complianceFlags, delayAlerts, initialChatExchange } from '../data/mockData';

export default function ProjectManager() {
    const { role } = useUser();
    const [flags, setFlags] = useState(complianceFlags);
    const [chatMessages, setChatMessages] = useState([
        {
            id: 'init-usr',
            sender: 'user',
            message: initialChatExchange.question,
            time: '11:42 AM'
        },
        {
            id: 'init-ai',
            sender: 'ai',
            message: initialChatExchange.answer,
            time: '11:43 AM',
            citations: initialChatExchange.citations
        }
    ]);
    const [inputVal, setInputVal] = useState('');
    const [isTyping, setIsTyping] = useState(false);

    // Stats mapped to Lucide Icons
    const statIcons = [
        Zap,          // Equipment Expected vs Arrived
        ShieldAlert,  // Open Compliance Flags
        Clock,        // Active Delay Alerts
        TrendingDown, // Workforce On-Site (using Trend index or similar, let's use Building2 or users instead)
        Layers        // ESG Risk Flags
    ];

    const handleSendChat = (e) => {
        e.preventDefault();
        if (!inputVal.trim()) return;

        const userMsg = {
            id: `msg-${Date.now()}`,
            sender: 'user',
            message: inputVal,
            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };

        setChatMessages(prev => [...prev, userMsg]);
        setInputVal('');
        setIsTyping(true);

        // Simulate AI response response
        setTimeout(() => {
            setIsTyping(false);
            const aiResponse = {
                id: `msg-${Date.now() + 1}`,
                sender: 'ai',
                message: "Acknowledged. Query matches specifications in Zone 3 battery systems and cooling arrangements. I've scanned submittals for UPS systems and noted the cooling tower CT-02's seismic files are being processed under review. Let me know if you would like me to draft an official RFI document.",
                time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                citations: [
                    { label: "UPS_SPEC_SECTION_4.2", id: "CIT-UPS-4.2" },
                    { label: "CRAC_TOWERS_VENDOR_RFI", id: "CIT-CRAC-RFI" }
                ]
            };
            setChatMessages(prev => [...prev, aiResponse]);
        }, 1500);
    };

    const activeDelayCount = delayAlerts.filter(d => d.status === 'critical' || d.status === 'major').length;

    if (role && role !== 'PROJECT MANAGER') {
        return (
            <div className="max-w-2xl space-y-4">
                <h1 className="text-4xl font-extrabold text-zinc-950 tracking-tight uppercase leading-none">
                    PROJECT CONTROL CONSOLE
                </h1>
                <Card variant="light" className="p-6 border border-amber-200 bg-amber-50/70">
                    <p className="text-sm font-bold text-amber-800 uppercase tracking-wider">Workspace locked</p>
                    <p className="mt-2 text-sm text-amber-700">
                        This page is reserved for the Project Manager workspace. Switch roles from the login screen to view this dashboard.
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
                    PROJECT CONTROL CONSOLE
                </h1>
                <p className="text-zinc-550 text-sm font-semibold mt-2.5 max-w-2xl font-mono">
                    Real-time compliance monitoring, delay tracking and intelligent document audits for Site-B.
                </p>
                <p className="mt-2 text-[10px] uppercase font-bold tracking-[0.28em] text-brand-violet">
                    Active workspace: Project Manager
                </p>
            </div>

            {/* KPI Stats Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
                {pmKPIs.map((kpi, idx) => {
                    const IconComponent = statIcons[idx] || HelpCircle;

                    // Style ESG and Delay flags in black card + lime font for visual contrast matching description!
                    const isDarkVariant = idx === 1 || idx === 2 || idx === 4;

                    return (
                        <KPIStat
                            key={kpi.title}
                            title={kpi.title}
                            value={kpi.value}
                            variant={isDarkVariant ? 'dark' : 'light'}
                            subtext={kpi.subtext}
                            change={kpi.change}
                            changeIsGood={kpi.changeIsGood}
                            icon={IconComponent}
                        />
                    );
                })}
            </div>

            {/* Main Grid Content */}
            <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">

                {/* Left Column: Compliance and Delays */}
                <div className="xl:col-span-2 space-y-6">

                    {/* Compliance Flags Card */}
                    <Card variant="light" className="p-6">
                        <div className="flex justify-between items-center mb-6">
                            <div>
                                <h2 className="text-lg font-black text-zinc-950 uppercase tracking-tight">Compliance Flags</h2>
                                <p className="text-xs text-zinc-500 font-semibold font-mono mt-0.5">Critical equipment specs discrepency log</p>
                            </div>
                            <span className="px-3 py-1 bg-red-500/10 text-red-600 border border-red-550/20 text-xs font-mono font-bold rounded-full">
                                {flags.filter(f => f.status === 'critical' || f.status === 'major').length} RED ALERTS
                            </span>
                        </div>

                        <div className="overflow-x-auto">
                            <table className="w-full text-left border-collapse">
                                <thead>
                                    <tr className="border-b border-zinc-150 text-[10px] uppercase font-bold text-zinc-400 font-mono tracking-wider">
                                        <th className="pb-3 pr-4">Equipment Unit</th>
                                        <th className="pb-3 px-4">Compliance Summary Issue</th>
                                        <th className="pb-3 px-4">Category</th>
                                        <th className="pb-3 pl-4 text-right">Status Flag</th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y divide-zinc-100 text-xs font-medium">
                                    {flags.map((item) => (
                                        <tr key={item.id} className="hover:bg-zinc-50/50 transition-colors">
                                            <td className="py-4 pr-4 font-bold text-zinc-950 font-mono">
                                                {item.equipment}
                                            </td>
                                            <td className="py-4 px-4 text-zinc-640">
                                                {item.issue}
                                            </td>
                                            <td className="py-4 px-4 text-[11px] font-mono text-zinc-400">
                                                {item.category}
                                            </td>
                                            <td className="py-4 pl-4 text-right">
                                                <Badge state={item.status} />
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </Card>

                    {/* Delay Alerts Panel */}
                    <Card variant="light" className="p-6">
                        <div className="flex justify-between items-center mb-6">
                            <div>
                                <h2 className="text-lg font-black text-zinc-950 uppercase tracking-tight">Delay Alerts</h2>
                                <p className="text-xs text-zinc-500 font-semibold font-mono mt-0.5">Vendor shipping timeline and committed lead milestones</p>
                            </div>
                            <span className="px-3 py-1 bg-amber-500/10 text-amber-600 border border-amber-550/20 text-xs font-mono font-bold rounded-full">
                                {activeDelayCount} OVERDUE ITEMS
                            </span>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {delayAlerts.map((alert) => (
                                <div
                                    key={alert.id}
                                    className={`p-4 rounded-xl border flex flex-col justify-between gap-3 transition-all duration-300 ${alert.status === 'critical'
                                            ? 'bg-red-500/5 border-red-200/60'
                                            : alert.status === 'major'
                                                ? 'bg-orange-500/5 border-orange-200/60'
                                                : 'bg-zinc-50/50 border-zinc-200/60'
                                        }`}
                                >
                                    <div className="flex justify-between items-start">
                                        <div>
                                            <span className="text-[10px] font-bold text-zinc-400 font-mono uppercase tracking-wider block">
                                                {alert.vendor}
                                            </span>
                                            <h3 className="font-extrabold text-sm text-zinc-950 font-mono mt-0.5">
                                                {alert.equipment}
                                            </h3>
                                        </div>
                                        <Badge state={alert.status} />
                                    </div>

                                    <div className="flex justify-between items-center text-xs font-mono pt-2 border-t border-zinc-150">
                                        <span className="text-zinc-500 flex items-center gap-1">
                                            <Calendar className="h-3.5 w-3.5" />
                                            Committed: {alert.committedDate}
                                        </span>
                                        <span className={`font-bold ${alert.status === 'critical' ? 'text-red-650' : 'text-zinc-800'
                                            }`}>
                                            {alert.daysOverdue} days overdue
                                        </span>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </Card>

                </div>

                {/* Right Column: AI Chat Panel (Lens Intelligence) */}
                <div>
                    <Card variant="light" className="h-full flex flex-col justify-between border border-zinc-200" style={{ minHeight: '600px' }}>
                        {/* Chat Header */}
                        <div className="p-4 border-b border-zinc-150 flex items-center justify-between bg-zinc-900 text-white rounded-t-2xl">
                            <div className="flex items-center gap-2">
                                <div className="h-2 w-2 rounded-full bg-brand-lime animate-pulse"></div>
                                <span className="font-extrabold tracking-wider text-xs uppercase font-mono">
                                    Lens Intelligence GPT
                                </span>
                            </div>
                            <span className="text-[9px] bg-brand-violet/20 border border-brand-violet text-brand-lime font-mono px-2 py-0.5 rounded-full">
                                SITE INTEL V1.4
                            </span>
                        </div>

                        {/* Chat Body */}
                        <div className="p-4 flex-1 overflow-y-auto space-y-4 flex flex-col justify-start" style={{ maxHeight: '460px' }}>
                            {chatMessages.map((msg) => (
                                <ChatBubble
                                    key={msg.id}
                                    sender={msg.sender}
                                    message={msg.message}
                                    time={msg.time}
                                    citations={msg.citations}
                                />
                            ))}

                            {isTyping && (
                                <div className="self-start flex items-center gap-2 text-zinc-400 font-mono text-[11px] font-semibold py-2">
                                    <span className="inline-block h-1.5 w-1.5 rounded-full bg-brand-violet animate-bounce" style={{ animationDelay: '0ms' }} />
                                    <span className="inline-block h-1.5 w-1.5 rounded-full bg-brand-violet animate-bounce" style={{ animationDelay: '200ms' }} />
                                    <span className="inline-block h-1.5 w-1.5 rounded-full bg-brand-violet animate-bounce" style={{ animationDelay: '400ms' }} />
                                    <span>Lens is synthesizing submittals...</span>
                                </div>
                            )}
                        </div>

                        {/* Chat Input */}
                        <form onSubmit={handleSendChat} className="p-4 border-t border-zinc-150 bg-zinc-50/80 rounded-b-2xl">
                            <div className="relative">
                                <input
                                    type="text"
                                    value={inputVal}
                                    onChange={(e) => setInputVal(e.target.value)}
                                    placeholder="Ask Lens about mechanical submittals, UPS, RFI data..."
                                    className="w-full text-xs font-semibold py-3 pl-4 pr-12 bg-white rounded-full border border-zinc-205 focus:outline-none focus:ring-2 focus:ring-brand-violet focus:border-transparent text-zinc-900"
                                />
                                <button
                                    type="submit"
                                    className="absolute right-1.5 top-1.5 p-1.5 bg-brand-dark text-brand-lime rounded-full hover:bg-brand-violet hover:text-white transition-all duration-200"
                                >
                                    <Send className="h-4.5 w-4.5" />
                                </button>
                            </div>
                        </form>
                    </Card>
                </div>

            </div>
        </div>
    );
}
