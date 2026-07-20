import React from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { ShieldCheck, ArrowUpRight, Sparkles } from 'lucide-react';
import PricingSection from '../components/PricingSection';

export default function PricingPage() {
    const navigate = useNavigate();

    return (
        <div className="relative min-h-screen overflow-hidden bg-[radial-gradient(circle_at_top_left,_rgba(125,57,235,0.14),_transparent_32%),radial-gradient(circle_at_top_right,_rgba(198,255,51,0.12),_transparent_28%),linear-gradient(180deg,_#f7f7f5_0%,_#ecebe7_100%)] flex flex-col justify-between overflow-x-hidden">
            {/* Background Grid Accent */}
            <div className="pointer-events-none absolute inset-0 opacity-50 bg-[linear-gradient(rgba(0,0,0,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(0,0,0,0.03)_1px,transparent_1px)] bg-[size:72px_72px]" />
            <div className="pointer-events-none absolute -top-32 left-[-8%] h-80 w-80 rounded-full bg-brand-violet/20 blur-[120px]" />
            <div className="pointer-events-none absolute top-10 right-[-6%] h-72 w-72 rounded-full bg-brand-lime/15 blur-[110px]" />

            {/* Public Navigation Header */}
            <header className="relative z-10 mx-auto flex w-full max-w-7xl items-center justify-between px-4 py-4 sm:px-6 sm:py-6 shrink-0">
                <Link to="/" className="flex items-center gap-3">
                    <img src="/Logo.jpg" alt="Logo" className="h-9 w-9 rounded-xl border border-zinc-200 bg-white object-contain p-1 shadow-sm sm:h-10 sm:w-10" />
                    <div>
                        <span className="font-extrabold text-sm tracking-[0.2em] leading-none text-zinc-950 sm:text-base">
                            CONSTRUCTION<span className="text-brand-violet font-black">LENS</span>
                        </span>
                        <p className="mt-0.5 font-mono text-[9px] uppercase tracking-[0.28em] text-zinc-500 sm:text-[10px] sm:tracking-[0.35em]">AI EPC PLATFORM</p>
                    </div>
                </Link>

                {/* Public Navigation Links */}
                <nav className="hidden md:flex items-center gap-6 text-xs font-bold uppercase tracking-[0.25em] text-zinc-600">
                    <Link to="/" className="hover:text-brand-violet transition-colors">Platform</Link>
                    <Link to="/" className="hover:text-brand-violet transition-colors">Solutions</Link>
                    <Link to="/" className="hover:text-brand-violet transition-colors">Intelligence</Link>
                    <Link to="/pricing" className="text-brand-violet font-black border-b-2 border-brand-violet pb-0.5">Pricing</Link>
                </nav>

                <div className="flex items-center gap-3">
                    <Link
                        to="/pricing"
                        className="hidden sm:inline-flex items-center gap-2 rounded-full bg-brand-violet px-4 py-2 text-xs font-bold text-white uppercase tracking-wider hover:bg-brand-dark transition-all"
                    >
                        Book Demo
                    </Link>
                    <Link
                        to="/login"
                        className="inline-flex items-center gap-2 rounded-full border border-brand-violet/40 px-4 py-2 text-xs font-bold text-brand-violet transition-all hover:bg-brand-violet hover:text-white"
                    >
                        <ShieldCheck className="h-3.5 w-3.5" />
                        CONSOLE LOGIN
                    </Link>
                </div>
            </header>

            {/* Main Content Area */}
            <main className="relative z-10 mx-auto flex w-full max-w-7xl flex-1 flex-col items-center px-4 py-6">
                <PricingSection />
            </main>

            {/* Public Footer */}
            <footer className="relative z-10 mt-12 w-full shrink-0 border-t border-zinc-200 bg-white/75 py-8 text-center font-mono text-xs font-semibold text-zinc-400 backdrop-blur">
                <p>© 2026 ConstructionLens Platform. Built for Data Centre EPC Audits.</p>
                <p className="mt-1 text-[10px]">Enterprise Plans & Pricing. Security Voucher Encryption Enabled.</p>
            </footer>
        </div>
    );
}
