import React, { useState } from 'react';
import {
    MessageSquare,
    Plus,
    Send,
    Compass,
    MapPin,
    TrendingUp,
    ShieldCheck,
    Clock,
    CheckCircle2,
    FileText
} from 'lucide-react';
import Card from '../components/Card';
import ChatBubble from '../components/ChatBubble';
import { recentChats, fullChatExchange, aiChatContextStats } from '../data/mockData';

export default function AIChat() {
    const [conversations, setConversations] = useState(fullChatExchange);
    const [activeChat, setActiveChat] = useState('chat1');
    const [inputValue, setInputValue] = useState('');
    const [isAiAnswering, setIsAiAnswering] = useState(false);

    const handleSend = (e) => {
        e.preventDefault();
        if (!inputValue.trim()) return;

        const userMessage = {
            id: `usr-${Date.now()}`,
            sender: 'user',
            message: inputValue,
            time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        };

        setConversations(prev => [...prev, userMessage]);
        setInputValue('');
        setIsAiAnswering(true);

        setTimeout(() => {
            setIsAiAnswering(false);
            const aiMessage = {
                id: `ai-${Date.now()}`,
                sender: 'ai',
                message: "Analysis synthesis confirmed for Zone 3 battery cabinets. Grounding conductor calculations comply with IEEE-142 specifications. Review submittal battery rack Rev 4 to verify that the venting clearance matches thermal runway barriers exactly. Recommended action: Approve submittal with conditions noted in Section 5.4.",
                time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                citations: [
                    { label: "IEEE-142_GROUNDING_STD", id: "CIT-IEEE" },
                    { label: "BATT_SPEC_SEC_5.4", id: "CIT-BATT" }
                ]
            };
            setConversations(prev => [...prev, aiMessage]);
        }, 1500);
    };

    return (
        <div className="h-full flex flex-col space-y-6">

            {/* Header (Bold black headline + light gray subtitle) */}
            <div>
                <h1 className="text-4xl font-extrabold text-zinc-950 tracking-tight uppercase leading-none">
                    LENS INTELLIGENCE CONSOLE
                </h1>
                <p className="text-zinc-550 text-sm font-semibold mt-2.5 max-w-2xl font-mono">
                    Query cross-referenced specifications, manufacturer sheets, and RFI databases.
                </p>
            </div>

            {/* Main chat UI */}
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 items-stretch flex-1" style={{ minHeight: '520px' }}>

                {/* Left Side: Recent Chats */}
                <div className="lg:col-span-1">
                    <Card variant="light" className="p-4 h-full flex flex-col justify-between border border-zinc-200">
                        <div className="space-y-4">
                            <button className="w-full inline-flex items-center justify-center gap-2 py-2.5 px-4 bg-brand-dark text-brand-lime text-xs font-bold font-mono tracking-wider rounded-full hover:bg-brand-violet hover:text-white transition-all duration-200">
                                <Plus className="h-4 w-4" />
                                INITIATE AUDIT
                            </button>

                            <div className="space-y-1">
                                <span className="text-[10px] uppercase font-bold text-zinc-400 tracking-wider block px-2 mb-2 font-mono">
                                    Recent Contexts
                                </span>

                                {recentChats.map((chat) => (
                                    <button
                                        key={chat.id}
                                        onClick={() => setActiveChat(chat.id)}
                                        className={`w-full text-left p-3 rounded-xl transition-all duration-200 flex flex-col gap-1 ${activeChat === chat.id
                                                ? 'bg-zinc-100 border border-zinc-200'
                                                : 'hover:bg-zinc-50 border border-transparent'
                                            }`}
                                    >
                                        <span className="text-xs font-bold text-zinc-900 leading-tight flex items-center gap-1.5 truncate">
                                            <MessageSquare className="h-3.5 w-3.5 text-brand-violet" />
                                            {chat.title}
                                        </span>
                                        <span className="text-[10px] text-zinc-400 font-medium font-mono pl-5">{chat.date}</span>
                                    </button>
                                ))}
                            </div>
                        </div>

                        <div className="p-3 bg-zinc-50 rounded-xl border border-zinc-150 text-[10px] text-zinc-500 font-semibold font-mono text-center">
                            LLM Model: <strong className="text-brand-violet font-bold">LENS-HYPERION-V1</strong>
                        </div>
                    </Card>
                </div>

                {/* Center: Message Thread */}
                <div className="lg:col-span-2">
                    <Card variant="light" className="p-0 h-full flex flex-col justify-between border border-zinc-200 overflow-hidden">
                        {/* Header Status */}
                        <div className="bg-zinc-950 text-white p-4 flex justify-between items-center">
                            <div className="flex items-center gap-2">
                                <span className="h-2 w-2 rounded-full bg-brand-lime animate-pulse"></span>
                                <span className="font-extrabold text-xs uppercase font-mono tracking-widest text-zinc-200">
                                    Site-B RFI Synthesis
                                </span>
                            </div>
                            <span className="text-[9px] bg-brand-lime/10 border border-brand-lime text-brand-lime px-2 py-0.5 rounded-full font-bold font-mono">
                                COMPLIANCE AGENT
                            </span>
                        </div>

                        {/* Message Pane */}
                        <div className="p-4 space-y-6 overflow-y-auto flex-1 flex flex-col justify-start" style={{ maxHeight: '420px', minHeight: '380px' }}>
                            {conversations.map((msg) => (
                                <ChatBubble
                                    key={msg.id}
                                    sender={msg.sender}
                                    message={msg.message}
                                    time={msg.time}
                                    citations={msg.citations}
                                />
                            ))}

                            {isAiAnswering && (
                                <div className="self-start flex items-center gap-2 text-zinc-400 font-mono text-[11px] font-semibold py-2">
                                    <span className="inline-block h-1.5 w-1.5 rounded-full bg-brand-violet animate-bounce" style={{ animationDelay: '0ms' }} />
                                    <span className="inline-block h-1.5 w-1.5 rounded-full bg-brand-violet animate-bounce" style={{ animationDelay: '200ms' }} />
                                    <span className="inline-block h-1.5 w-1.5 rounded-full bg-brand-violet animate-bounce" style={{ animationDelay: '400ms' }} />
                                    <span>Synthesizing submittal compliance history...</span>
                                </div>
                            )}
                        </div>

                        {/* Input form */}
                        <form onSubmit={handleSend} className="p-4 border-t border-zinc-150 bg-zinc-50/70">
                            <div className="relative">
                                <input
                                    type="text"
                                    value={inputValue}
                                    onChange={(e) => setInputValue(e.target.value)}
                                    placeholder="Query UPS capacity specs, CRAC flow rules, or generator lags..."
                                    className="w-full text-xs font-semibold py-3.5 pl-4 pr-12 bg-white border border-zinc-200 rounded-full focus:outline-none focus:ring-2 focus:ring-brand-violet focus:border-transparent text-zinc-900"
                                />
                                <button
                                    type="submit"
                                    disabled={!inputValue.trim()}
                                    className="absolute right-1.5 top-1.5 p-2 bg-brand-dark text-brand-lime rounded-full hover:bg-brand-violet hover:text-white transition-all duration-200 disabled:opacity-30 disabled:hover:bg-brand-dark"
                                >
                                    <Send className="h-4.5 w-4.5" />
                                </button>
                            </div>
                        </form>
                    </Card>
                </div>

                {/* Right Side: Context Metadata sidebar */}
                <div className="lg:col-span-1">
                    <Card variant="light" className="p-5 h-full flex flex-col justify-between border border-zinc-200 space-y-6">

                        {/* Top Stats */}
                        <div className="space-y-5">
                            <h2 className="text-xs uppercase font-extrabold tracking-widest text-zinc-450 font-mono pb-2 border-b border-zinc-150">
                                Audit Telemetry Context
                            </h2>

                            <div className="space-y-4">
                                <div className="flex justify-between items-start">
                                    <div>
                                        <span className="text-[10px] text-zinc-400 uppercase tracking-wider block font-bold font-mono">
                                            Project Completeness
                                        </span>
                                        <strong className="text-lg font-black text-zinc-950 font-mono">
                                            {aiChatContextStats.projectProgress}
                                        </strong>
                                    </div>
                                    <TrendingUp className="h-4.5 w-4.5 text-brand-violet" />
                                </div>

                                <div className="flex justify-between items-start">
                                    <div>
                                        <span className="text-[10px] text-zinc-400 uppercase tracking-wider block font-bold font-mono">
                                            Upcoming Target Milestone
                                        </span>
                                        <strong className="text-xs font-extrabold text-zinc-950 block leading-tight mt-1">
                                            {aiChatContextStats.milestoneName}
                                        </strong>
                                        <span className="text-[10px] text-brand-violet font-semibold font-mono block mt-0.5">
                                            {aiChatContextStats.daysToMilestone} days remaining
                                        </span>
                                    </div>
                                    <Clock className="h-4.5 w-4.5 text-zinc-400" />
                                </div>

                                <div className="flex justify-between items-start">
                                    <div>
                                        <span className="text-[10px] text-zinc-400 uppercase tracking-wider block font-bold font-mono">
                                            Integrity Check Ratio
                                        </span>
                                        <strong className="text-lg font-black text-brand-violet font-mono block">
                                            {aiChatContextStats.equipmentIntegrityScore}
                                        </strong>
                                    </div>
                                    <ShieldCheck className="h-4.5 w-4.5 text-emerald-500" />
                                </div>
                            </div>
                        </div>

                        {/* Bottom Location Coordinates */}
                        <div className="p-3.5 bg-zinc-950 text-white rounded-xl space-y-2 border border-zinc-800">
                            <div className="flex items-center gap-1.5 text-[9px] font-bold text-zinc-400 font-mono uppercase tracking-widest">
                                <MapPin className="h-3.5 w-3.5 text-brand-lime" />
                                Audited GPS Zone
                            </div>
                            <p className="text-xs font-extrabold text-white">Zone 3 - Battery Systems</p>
                            <div className="h-1 text-[9px] font-mono text-zinc-500 font-bold uppercase tracking-tighter">
                                LAT: 45.9084° N // LONG: 12.4410° W
                            </div>
                        </div>

                    </Card>
                </div>

            </div>
        </div>
    );
}
