import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ShieldCheck, Mail, KeyRound, ArrowRight, Sparkles, Shield, Radar, Workflow, BarChart3, ArrowUpRight, Users, FileSearch, ChevronRight } from 'lucide-react';
import Toggle from '../components/Toggle';
import Card from '../components/Card';
import PricingSection from '../components/PricingSection';
import { useUser } from '../context/UserContext';

export default function LandingLogin() {
    const navigate = useNavigate();
    const { setRole } = useUser();
    const [selectedRole, setSelectedRole] = useState('PROJECT DIRECTOR');
    const [email, setEmail] = useState('epc-admin@constructionlens.ai');
    const [token, setToken] = useState('CL-SECRET-TOKEN-2026');
    const [errorFlag, setErrorFlag] = useState(false);

    const rolesList = ['PROJECT DIRECTOR', 'PROJECT MANAGER', 'PLANNING ENGINEER', 'QA/QC ENGINEER', 'COMMISSIONING ENGINEER'];
    const featureCards = [
        {
            number: '01',
            label: 'DISCOVER',
            title: 'Executive readiness, risk, and handover at a glance',
            tone: 'dark',
            accent: 'from-zinc-900 to-zinc-800',
            meta: ['EXECUTIVE', 'READINESS', 'SITE-B'],
        },
        {
            number: '02',
            label: 'DIRECTION',
            title: 'Project control, schedule, compliance, and supply summaries',
            tone: 'light',
            accent: 'from-white to-zinc-100',
            meta: ['PROJECT', 'SCHEDULE', 'SUPPLY'],
        },
        {
            number: '03',
            label: 'DESIGN',
            title: 'Focused discipline dashboards with strict access boundaries',
            tone: 'dark',
            accent: 'from-zinc-950 to-zinc-900',
            meta: ['ROLES', 'GUARDS', 'BOUNDARIES'],
        },
        {
            number: '04',
            label: 'METRICS',
            title: 'Reports, citations, readiness trees, and confidence signals',
            tone: 'light',
            accent: 'from-white to-zinc-50',
            meta: ['REPORTS', 'CITATIONS', 'QA'],
        },
    ];

    const capabilityRows = [
        { icon: Shield, title: 'Executive dashboard', detail: 'Global KPIs, readiness score, and handover health.' },
        { icon: Radar, title: 'Schedule engine', detail: 'Critical path, slack, and what-if delay simulation.' },
        { icon: Users, title: 'Project control', detail: 'Active delays, workloads, and cross-module summaries.' },
        { icon: FileSearch, title: 'Audit views', detail: 'Split-screen compliance and source-backed citations.' },
        { icon: Workflow, title: 'Commissioning QA', detail: 'Tree browser, test inputs, readiness, and punch list.' },
        { icon: BarChart3, title: 'Supply chain risk', detail: 'Pipeline flow, ranking, and alternate sourcing.' },
    ];

    const handleLaunch = (e) => {
        e.preventDefault();
        if (!email || !token) {
            setErrorFlag(true);
            return;
        }

        setRole(selectedRole);

        const roleRoutes = {
            'PROJECT DIRECTOR': '/executive-dashboard',
            'PROJECT MANAGER': '/project-manager',
            'PLANNING ENGINEER': '/schedule-risk-engine',
            'QA/QC ENGINEER': '/compliance-audits',
            'COMMISSIONING ENGINEER': '/commissioning-qa',
        };

        navigate(roleRoutes[selectedRole] || '/executive-dashboard');
    };

    return (
        <div className="relative min-h-screen overflow-hidden bg-[radial-gradient(circle_at_top_left,_rgba(125,57,235,0.14),_transparent_32%),radial-gradient(circle_at_top_right,_rgba(198,255,51,0.12),_transparent_28%),linear-gradient(180deg,_#f7f7f5_0%,_#ecebe7_100%)] flex flex-col justify-between overflow-x-hidden">
            <div className="pointer-events-none absolute inset-0 opacity-50 bg-[linear-gradient(rgba(0,0,0,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(0,0,0,0.03)_1px,transparent_1px)] bg-[size:72px_72px]" />
            <div className="pointer-events-none absolute -top-32 left-[-8%] h-80 w-80 rounded-full bg-brand-violet/20 blur-[120px] animate-[floatSlow_12s_ease-in-out_infinite]" />
            <div className="pointer-events-none absolute top-10 right-[-6%] h-72 w-72 rounded-full bg-brand-lime/15 blur-[110px] animate-[floatSlow_16s_ease-in-out_infinite_reverse]" />
            <div className="pointer-events-none absolute bottom-[-10%] left-[18%] h-96 w-96 rounded-full bg-black/5 blur-[120px] animate-[floatSlow_18s_ease-in-out_infinite]" />

            {/* Header Bar */}
            <header className="relative z-10 mx-auto flex w-full max-w-7xl items-center justify-between px-4 py-4 sm:px-6 sm:py-6 shrink-0">
                <div className="flex items-center gap-3">
                    <img src="/Logo.jpg" alt="Logo" className="h-9 w-9 rounded-xl border border-zinc-200 bg-white object-contain p-1 shadow-sm sm:h-10 sm:w-10" />
                    <div>
                        <span className="font-extrabold text-sm tracking-[0.2em] leading-none text-zinc-950 sm:text-base">
                            CONSTRUCTION<span className="text-brand-violet font-black">LENS</span>
                        </span>
                        <p className="mt-0.5 font-mono text-[9px] uppercase tracking-[0.28em] text-zinc-500 sm:text-[10px] sm:tracking-[0.35em]">AI EPC PLATFORM</p>
                    </div>
                </div>
                {/* Public Navigation Links */}
                <nav className="hidden lg:flex items-center gap-6 text-xs font-bold uppercase tracking-[0.25em] text-zinc-600">
                    <a href="#feature-stack" className="hover:text-brand-violet transition-colors">Platform</a>
                    <a href="#feature-grid" className="hover:text-brand-violet transition-colors">Solutions</a>
                    <a href="#feature-stack" className="hover:text-brand-violet transition-colors">Intelligence</a>
                    <button
                        type="button"
                        onClick={() => {
                            const el = document.getElementById('pricing');
                            if (el) el.scrollIntoView({ behavior: 'smooth' });
                        }}
                        className="hover:text-brand-violet transition-colors"
                    >
                        Pricing
                    </button>
                </nav>

                <div className="flex items-center gap-3">
                    <button
                        type="button"
                        onClick={() => {
                            const el = document.getElementById('pricing');
                            if (el) el.scrollIntoView({ behavior: 'smooth' });
                        }}
                        className="hidden sm:inline-flex items-center gap-2 rounded-full bg-brand-violet px-4 py-2 text-xs font-bold text-white uppercase tracking-wider hover:bg-brand-dark transition-all"
                    >
                        Book Demo
                    </button>

                    <button
                        type="button"
                        onClick={() => {
                            setSelectedRole('PROJECT DIRECTOR');
                            const el = document.getElementById('login-section');
                            if (el) el.scrollIntoView({ behavior: 'smooth' });
                        }}
                        className="inline-flex items-center gap-2 rounded-full border border-brand-violet/40 px-4 py-2 text-xs font-bold text-brand-violet transition-all duration-300 hover:bg-brand-violet hover:text-white"
                    >
                        <ShieldCheck className="h-3.5 w-3.5" />
                        CONSOLE LOGIN
                    </button>
                </div>
            </header>

            {/* Hero Section */}
            <main className="relative z-10 mx-auto flex w-full max-w-7xl flex-1 flex-col items-center gap-10 px-4 py-8 sm:px-6 sm:py-10 md:gap-14 md:py-16">
                <section className="grid w-full items-center gap-10 lg:grid-cols-[1.05fr_0.95fr] xl:gap-16">
                    <div className="max-w-3xl space-y-7">
                        <div className="inline-flex items-center gap-2 rounded-full border border-white/80 bg-white/85 px-3 py-1.5 text-[11px] font-bold uppercase tracking-[0.28em] text-brand-violet shadow-sm backdrop-blur">
                            <Sparkles className="h-3.5 w-3.5 animate-spin fill-brand-lime text-brand-lime" />
                            Empowering site intelligence and compliance
                        </div>

                        <div className="space-y-4">
                            <h1 className="max-w-4xl text-4xl font-black leading-[0.93] tracking-tight text-zinc-950 sm:text-5xl md:text-7xl xl:text-[5.5rem]">
                                See the site
                                <span className="block bg-gradient-to-r from-brand-violet via-zinc-900 to-brand-dark bg-clip-text text-transparent">
                                    as a living system.
                                </span>
                            </h1>
                            <p className="max-w-2xl text-lg font-medium tracking-wide text-zinc-600 sm:text-xl md:text-2xl">
                                Five focused roles, strict route guards, citations, schedule risk, compliance, commissioning, and executive visibility.
                            </p>
                            <p className="max-w-xl text-sm leading-7 text-zinc-500 md:text-base">
                                ConstructionLens combines project control, document intelligence, schedule simulation, supply-chain risk, and commissioning readiness into a single motion-rich frontend.
                            </p>
                        </div>

                        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
                            <button
                                onClick={() => {
                                    const el = document.getElementById('login-section');
                                    if (el) el.scrollIntoView({ behavior: 'smooth' });
                                }}
                                className="inline-flex items-center justify-center gap-2 rounded-full bg-brand-violet px-7 py-3.5 text-xs font-bold uppercase tracking-[0.28em] text-white shadow-[0_14px_30px_rgba(125,57,235,0.3)] transition-all duration-300 hover:-translate-y-0.5 hover:bg-brand-dark hover:shadow-[0_18px_36px_rgba(10,10,12,0.22)]"
                            >
                                Try the workspace
                                <ArrowUpRight className="h-4 w-4" />
                            </button>
                            <a
                                href="#feature-stack"
                                className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-[0.28em] text-zinc-600 transition-colors duration-200 hover:text-brand-violet"
                            >
                                View feature stack <ChevronRight className="h-4 w-4" />
                            </a>
                        </div>

                        <div className="grid max-w-2xl grid-cols-1 gap-3 pt-2 sm:grid-cols-3">
                            <div className="rounded-2xl border border-white/70 bg-white/85 p-4 shadow-[0_20px_45px_rgba(0,0,0,0.06)] backdrop-blur animate-[cardRise_0.8s_ease-out_both]">
                                <div className="text-[10px] font-bold uppercase tracking-[0.3em] text-zinc-400">Core modules</div>
                                <div className="mt-2 text-3xl font-black text-zinc-950">05</div>
                                <div className="mt-1 text-xs font-medium text-zinc-500">Project Director, PM, Planning, QA/QC, Commissioning.</div>
                            </div>
                            <div className="rounded-2xl border border-zinc-900 bg-zinc-900 p-4 shadow-[0_20px_45px_rgba(0,0,0,0.14)] animate-[cardRise_0.8s_ease-out_0.12s_both]">
                                <div className="text-[10px] font-bold uppercase tracking-[0.3em] text-zinc-500">Live signals</div>
                                <div className="mt-2 text-3xl font-black text-brand-lime">7 modules</div>
                                <div className="mt-1 text-xs font-medium text-zinc-300">Dashboard, portfolio, documents, copilot, audits, schedule, supply, QA.</div>
                            </div>
                            <div className="rounded-2xl border border-brand-violet/20 bg-white/90 p-4 shadow-[0_20px_45px_rgba(0,0,0,0.06)] backdrop-blur animate-[cardRise_0.8s_ease-out_0.24s_both]">
                                <div className="text-[10px] font-bold uppercase tracking-[0.3em] text-zinc-400">Role control</div>
                                <div className="mt-2 text-3xl font-black text-brand-violet">403</div>
                                <div className="mt-1 text-xs font-medium text-zinc-500">Unauthorized routes render a forbidden view.</div>
                            </div>
                        </div>
                    </div>

                    {/* Feature stack inspired by the reference deck */}
                    <section id="feature-stack" className="relative mx-auto w-full max-w-[620px] pt-4 lg:pt-0">
                        <div className="absolute inset-0 -z-10 rounded-[2rem] bg-gradient-to-br from-white/60 via-transparent to-brand-violet/10 blur-3xl" />

                        <div className="grid gap-4 lg:hidden">
                            {featureCards.map((card, index) => (
                                <article
                                    key={card.number}
                                    className={`overflow-hidden rounded-[1.6rem] border shadow-[0_18px_44px_rgba(10,10,12,0.14)] ${card.tone === 'dark' ? 'border-zinc-800 bg-zinc-950 text-white' : 'border-white/70 bg-white/90 text-zinc-950'}`}
                                >
                                    <div className={`h-1.5 w-full bg-gradient-to-r ${card.accent}`} />
                                    <div className="flex items-start justify-between px-4 py-3 text-[10px] font-bold uppercase tracking-[0.32em] opacity-85">
                                        <span>{card.label}</span>
                                        <span>0{index + 1}</span>
                                    </div>
                                    <div className="grid gap-4 px-4 pb-4 sm:grid-cols-[1.15fr_0.85fr]">
                                        <div className="space-y-3">
                                            <div className={`text-[11px] font-semibold uppercase tracking-[0.32em] ${card.tone === 'dark' ? 'text-zinc-400' : 'text-zinc-500'}`}>
                                                METRICS
                                            </div>
                                            <div className="text-2xl font-black leading-[0.98] tracking-tight sm:text-3xl">
                                                {card.title}
                                            </div>
                                            <div className={`flex flex-wrap gap-2 text-[10px] font-bold uppercase tracking-[0.26em] ${card.tone === 'dark' ? 'text-zinc-300' : 'text-zinc-500'}`}>
                                                {card.meta.map((item) => (
                                                    <span key={item} className={`rounded-full border px-2.5 py-1 ${card.tone === 'dark' ? 'border-white/15 bg-white/5' : 'border-zinc-200 bg-white/75'}`}>
                                                        {item}
                                                    </span>
                                                ))}
                                            </div>
                                        </div>

                                        <div className={`rounded-[1.15rem] border p-3.5 ${card.tone === 'dark' ? 'border-white/10 bg-white/5' : 'border-zinc-200 bg-zinc-50/70'}`}>
                                            <div className="mb-3 flex items-center justify-between text-[10px] font-bold uppercase tracking-[0.28em] opacity-75">
                                                <span>FEATURES</span>
                                                <span>LIVE</span>
                                            </div>
                                            <div className="space-y-2.5">
                                                <div className="flex items-center justify-between">
                                                    <span className="text-xs font-bold">Compliance</span>
                                                    <span className="text-[11px] font-black text-brand-lime">92%</span>
                                                </div>
                                                <div className="h-2 rounded-full bg-current/10">
                                                    <div className="h-2 w-[92%] rounded-full bg-brand-violet" />
                                                </div>
                                                <div className="flex items-center justify-between">
                                                    <span className="text-xs font-bold">AI Chat</span>
                                                    <span className="text-[11px] font-black text-brand-lime">24</span>
                                                </div>
                                                <div className="h-2 rounded-full bg-current/10">
                                                    <div className="h-2 w-[78%] rounded-full bg-brand-lime" />
                                                </div>
                                            </div>
                                        </div>
                                    </div>
                                </article>
                            ))}
                        </div>

                        <div className="relative hidden min-h-[760px] lg:block sm:min-h-[860px]">
                            {featureCards.map((card, index) => {
                                const tiltStyles = [
                                    'rotate-[-11deg] translate-x-0 translate-y-0 scale-[1]',
                                    'rotate-[-6deg] translate-x-[18px] translate-y-[128px] scale-[0.97]',
                                    'rotate-[-13deg] translate-x-[24px] translate-y-[292px] scale-[0.95]',
                                    'rotate-[-8deg] translate-x-[42px] translate-y-[468px] scale-[0.93]',
                                ];

                                return (
                                    <article
                                        key={card.number}
                                        className={`absolute left-1/2 top-0 w-[min(92vw,520px)] -translate-x-1/2 rounded-[1.8rem] border shadow-[0_24px_60px_rgba(10,10,12,0.18)] backdrop-blur-xl transition-all duration-500 hover:-translate-y-2 hover:shadow-[0_30px_80px_rgba(10,10,12,0.24)] motion-safe:animate-[floatCard_8s_ease-in-out_infinite] ${card.tone === 'dark' ? 'border-zinc-800 bg-zinc-950 text-white' : 'border-white/70 bg-white/90 text-zinc-950'} ${tiltStyles[index]}`}
                                        style={{ animationDelay: `${index * 0.45}s` }}
                                    >
                                        <div className={`absolute inset-0 rounded-[1.8rem] bg-gradient-to-br ${card.accent} pointer-events-none ${card.tone === 'dark' ? 'opacity-100' : 'opacity-70'}`} />
                                        <div className="relative overflow-hidden rounded-[1.8rem]">
                                            <div className="flex items-start justify-between border-b border-current/10 px-5 py-4 text-[10px] font-bold uppercase tracking-[0.32em] opacity-90">
                                                <span>{card.label}</span>
                                                <span>0{index + 1}</span>
                                            </div>
                                            <div className="grid gap-5 px-5 py-6 sm:grid-cols-[1.15fr_0.85fr]">
                                                <div className="space-y-4">
                                                    <div className={`text-[11px] font-semibold uppercase tracking-[0.32em] ${card.tone === 'dark' ? 'text-zinc-400' : 'text-zinc-500'}`}>
                                                        METRICS
                                                    </div>
                                                    <div className="max-w-md text-4xl font-black leading-[0.98] tracking-tight sm:text-5xl">
                                                        {card.title}
                                                    </div>
                                                    <div className={`flex flex-wrap gap-2 text-[10px] font-bold uppercase tracking-[0.26em] ${card.tone === 'dark' ? 'text-zinc-300' : 'text-zinc-500'}`}>
                                                        {card.meta.map((item) => (
                                                            <span key={item} className={`rounded-full border px-2.5 py-1 ${card.tone === 'dark' ? 'border-white/15 bg-white/5' : 'border-zinc-200 bg-white/75'}`}>
                                                                {item}
                                                            </span>
                                                        ))}
                                                    </div>
                                                </div>

                                                <div className={`rounded-[1.35rem] border p-4 ${card.tone === 'dark' ? 'border-white/10 bg-white/5' : 'border-zinc-200 bg-zinc-50/70'}`}>
                                                    <div className="mb-4 flex items-center justify-between text-[10px] font-bold uppercase tracking-[0.28em] opacity-75">
                                                        <span>FEATURES</span>
                                                        <span>LIVE</span>
                                                    </div>
                                                    <div className="space-y-3">
                                                        <div className="flex items-center justify-between">
                                                            <span className="text-sm font-bold">Compliance</span>
                                                            <span className="text-xs font-black text-brand-lime">92%</span>
                                                        </div>
                                                        <div className="h-2 rounded-full bg-current/10">
                                                            <div className="h-2 w-[92%] rounded-full bg-brand-violet" />
                                                        </div>
                                                        <div className="flex items-center justify-between">
                                                            <span className="text-sm font-bold">AI Chat</span>
                                                            <span className="text-xs font-black text-brand-lime">24</span>
                                                        </div>
                                                        <div className="h-2 rounded-full bg-current/10">
                                                            <div className="h-2 w-[78%] rounded-full bg-brand-lime" />
                                                        </div>
                                                    </div>
                                                </div>
                                            </div>
                                        </div>
                                    </article>
                                );
                            })}
                        </div>
                    </section>
                </section>

                {/* Feature line items */}
                <section id="feature-grid" className="w-full max-w-7xl rounded-[2rem] border border-white/70 bg-white/75 p-5 shadow-[0_24px_60px_rgba(0,0,0,0.08)] backdrop-blur-xl sm:p-6 md:p-8">
                    <div className="flex flex-col gap-2 md:flex-row md:items-end md:justify-between">
                        <div>
                            <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-zinc-400">FEATURE GRID</p>
                            <h2 className="mt-1 text-2xl font-black tracking-tight text-zinc-950 md:text-3xl">Everything the console needs to feel premium.</h2>
                        </div>
                        <p className="max-w-2xl text-sm text-zinc-500">
                            Motion, hierarchy, and clear workspace scoping are layered into one frontend experience.
                        </p>
                    </div>

                    <div className="mt-6 grid gap-3 md:grid-cols-2 xl:grid-cols-3">
                        {capabilityRows.map((item, index) => {
                            const Icon = item.icon;
                            return (
                                <div
                                    key={item.title}
                                    className="group rounded-2xl border border-zinc-200 bg-white/90 p-4 shadow-sm transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_18px_34px_rgba(10,10,12,0.09)]"
                                    style={{ animationDelay: `${index * 0.08}s` }}
                                >
                                    <div className="flex items-start gap-3">
                                        <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-brand-dark text-brand-lime transition-transform duration-300 group-hover:scale-105">
                                            <Icon className="h-5 w-5" />
                                        </div>
                                        <div>
                                            <div className="text-sm font-extrabold uppercase tracking-wide text-zinc-950">{item.title}</div>
                                            <p className="mt-1 text-sm leading-6 text-zinc-500">{item.detail}</p>
                                        </div>
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                </section>

                {/* Enterprise Plans & Pricing Section */}
                <section id="pricing" className="w-full max-w-7xl scroll-mt-24">
                    <PricingSection />
                </section>

                {/* Login Area */}
                <section id="login-section" className="w-full max-w-2xl scroll-mt-24">
                    <Card variant="light" className="space-y-8 border border-zinc-200/80 bg-white/92 p-5 shadow-[0_26px_60px_rgba(0,0,0,0.08)] backdrop-blur-xl sm:p-8">
                        <div className="text-center space-y-1.5">
                            <h2 className="text-3xl font-black tracking-tight text-zinc-950 uppercase">Console Launch</h2>
                            <p className="text-xs font-semibold text-zinc-500">Select your administration workspace role below</p>
                        </div>

                        <form onSubmit={handleLaunch} className="space-y-6">
                            {/* Role Toggle Selector */}
                            <div className="flex flex-col items-center gap-2">
                                <span className="self-start text-[10px] uppercase font-extrabold tracking-widest text-zinc-400">
                                    Administration Role
                                </span>
                                <Toggle
                                    type="segmented"
                                    options={rolesList}
                                    value={selectedRole}
                                    onChange={(val) => setSelectedRole(val)}
                                    className="w-full justify-between"
                                />
                            </div>

                            {/* Email and Token Inputs */}
                            <div className="grid gap-4 md:grid-cols-2">
                                <div className="space-y-1.5">
                                    <label className="block text-[10px] uppercase font-extrabold tracking-widest text-zinc-400">
                                        Corporate Email
                                    </label>
                                    <div className="relative">
                                        <Mail className="absolute left-3.5 top-3.5 h-4.5 w-4.5 text-zinc-400" />
                                        <input
                                            type="email"
                                            value={email}
                                            onChange={(e) => {
                                                setEmail(e.target.value);
                                                setErrorFlag(false);
                                            }}
                                            className="w-full rounded-full border border-zinc-200 bg-zinc-50/50 py-3 pl-11 pr-4 text-xs font-semibold text-zinc-900 transition-all duration-200 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-brand-violet"
                                            placeholder="e.g. pm-admin@cl.intel"
                                        />
                                    </div>
                                </div>

                                <div className="space-y-1.5">
                                    <label className="block text-[10px] uppercase font-extrabold tracking-widest text-zinc-400">
                                        Workspace Access Token
                                    </label>
                                    <div className="relative">
                                        <KeyRound className="absolute left-3.5 top-3.5 h-4.5 w-4.5 text-zinc-400" />
                                        <input
                                            type="password"
                                            value={token}
                                            onChange={(e) => {
                                                setToken(e.target.value);
                                                setErrorFlag(false);
                                            }}
                                            className="w-full rounded-full border border-zinc-200 bg-zinc-50/50 py-3 pl-11 pr-4 text-xs font-semibold text-zinc-900 transition-all duration-200 focus:border-transparent focus:outline-none focus:ring-2 focus:ring-brand-violet"
                                            placeholder="Enter security voucher token"
                                        />
                                    </div>
                                </div>
                            </div>

                            {errorFlag && (
                                <div className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-center text-xs font-medium text-red-500">
                                    Please fill in active corporate coordinates to secure access.
                                </div>
                            )}

                            {/* Launch Button */}
                            <button
                                type="submit"
                                className="inline-flex w-full items-center justify-center gap-2 rounded-full bg-brand-dark px-6 py-4 text-xs font-bold uppercase tracking-[0.32em] text-brand-lime transition-all duration-300 hover:-translate-y-0.5 hover:bg-brand-violet hover:text-white hover:shadow-[0_18px_32px_rgba(10,10,12,0.14)]"
                            >
                                Launch Console
                                <ArrowRight className="h-4.5 w-4.5" />
                            </button>
                        </form>
                    </Card>
                </section>
            </main>

            {/* Footer */}
            <footer className="relative z-10 mt-12 w-full shrink-0 border-t border-zinc-200 bg-white/75 py-8 text-center font-mono text-xs font-semibold text-zinc-400 backdrop-blur">
                <p>© 2026 ConstructionLens Platform. Built for Data Centre EPC Audits.</p>
                <p className="mt-1 text-[10px]">Security Voucher Level 3 Encryption Enabled.</p>
            </footer>
        </div>
    );
}
