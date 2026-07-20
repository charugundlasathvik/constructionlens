import React, { useState } from 'react';
import {
    Check,
    X,
    Sparkles,
    ShieldCheck,
    ArrowRight,
    HelpCircle,
    ChevronDown,
    Building2,
    Zap,
    Crown,
    Layers,
    Send,
    PhoneCall,
    Calendar,
    CheckCircle2
} from 'lucide-react';
import { PRICING_CONFIG } from '../data/pricingConfig';

export default function PricingSection({ onBookDemo }) {
    const [billingCycle, setBillingCycle] = useState('annual'); // 'monthly' | 'annual'
    const [expandedFaq, setExpandedFaq] = useState(0);
    const [demoModalOpen, setDemoModalOpen] = useState(false);
    const [demoModalType, setDemoModalType] = useState('Book Demo'); // 'Book Demo' | 'Talk to Sales'
    const [submitted, setSubmitted] = useState(false);

    const [formState, setFormState] = useState({
        fullName: '',
        email: '',
        company: '',
        projectCount: '1-5 Projects',
        message: ''
    });

    const handleOpenModal = (type) => {
        setDemoModalType(type);
        setSubmitted(false);
        setDemoModalOpen(true);
        if (onBookDemo) onBookDemo(type);
    };

    const handleFormSubmit = (e) => {
        e.preventDefault();
        setSubmitted(true);
        setTimeout(() => {
            // Auto close after 3 seconds
            setDemoModalOpen(false);
            setSubmitted(false);
        }, 3000);
    };

    return (
        <div className="w-full space-y-16 py-12">
            {/* 1. EDITORIAL HERO SECTION */}
            <div className="text-center max-w-4xl mx-auto space-y-5 px-4">
                <div className="inline-flex items-center gap-2 rounded-full border border-brand-violet/30 bg-brand-violet/10 px-4 py-1.5 text-[11px] font-bold uppercase tracking-[0.28em] text-brand-violet shadow-sm">
                    <Sparkles className="h-3.5 w-3.5 fill-brand-violet" />
                    {PRICING_CONFIG.hero.badge}
                </div>

                <h2 className="text-4xl sm:text-5xl md:text-6xl font-black tracking-tight text-zinc-950 leading-[0.95] uppercase font-mono">
                    {PRICING_CONFIG.hero.headline}
                </h2>

                <p className="max-w-2xl mx-auto text-base sm:text-lg text-zinc-600 font-medium leading-relaxed">
                    {PRICING_CONFIG.hero.subtitle}
                </p>

                {/* Billing Cycle Toggle */}
                <div className="pt-4 flex items-center justify-center gap-3">
                    <span className={`text-xs font-bold uppercase tracking-wider ${billingCycle === 'monthly' ? 'text-zinc-950 font-black' : 'text-zinc-500'}`}>
                        {PRICING_CONFIG.billingIntervals.monthly}
                    </span>
                    <button
                        onClick={() => setBillingCycle(billingCycle === 'monthly' ? 'annual' : 'monthly')}
                        className="relative w-14 h-7 rounded-full bg-zinc-900 p-1 transition-colors duration-300 focus:outline-none"
                    >
                        <div
                            className={`w-5 h-5 rounded-full bg-brand-lime shadow-md transform transition-transform duration-300 ${billingCycle === 'annual' ? 'translate-x-7' : 'translate-x-0'}`}
                        />
                    </button>
                    <span className={`text-xs font-bold uppercase tracking-wider flex items-center gap-1.5 ${billingCycle === 'annual' ? 'text-brand-violet font-black' : 'text-zinc-500'}`}>
                        {PRICING_CONFIG.billingIntervals.annual}
                        <span className="px-2 py-0.5 rounded-full bg-brand-lime text-zinc-950 font-black text-[9px]">20% OFF</span>
                    </span>
                </div>
            </div>

            {/* 2. ROI STATEMENT CARD */}
            <div className="max-w-5xl mx-auto px-4">
                <div className="relative overflow-hidden rounded-[2rem] border border-zinc-800 bg-zinc-950 p-6 sm:p-10 shadow-2xl text-white">
                    <div className="absolute top-0 right-0 -mt-8 -mr-8 h-48 w-48 rounded-full bg-brand-violet/20 blur-3xl pointer-events-none" />
                    <div className="absolute bottom-0 left-0 -mb-8 -ml-8 h-48 w-48 rounded-full bg-brand-lime/15 blur-3xl pointer-events-none" />

                    <div className="relative space-y-4">
                        <div className="inline-flex items-center gap-2 rounded-full border border-brand-lime/30 bg-brand-lime/10 px-3.5 py-1 text-[10px] font-bold uppercase tracking-[0.3em] text-brand-lime">
                            <ShieldCheck className="h-3.5 w-3.5" />
                            {PRICING_CONFIG.roiStatement.badge}
                        </div>

                        <h3 className="text-xl sm:text-2xl font-black tracking-tight uppercase text-white font-mono">
                            {PRICING_CONFIG.roiStatement.headline}
                        </h3>

                        <p className="font-serif italic text-lg sm:text-xl leading-relaxed text-zinc-200 border-l-2 border-brand-violet pl-4">
                            "{PRICING_CONFIG.roiStatement.quote}"
                        </p>

                        <p className="text-xs text-zinc-400 max-w-3xl leading-relaxed">
                            {PRICING_CONFIG.roiStatement.subtext}
                        </p>
                    </div>
                </div>
            </div>

            {/* 3. THREE PRICING CARDS */}
            <div className="max-w-7xl mx-auto px-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 items-stretch">
                {PRICING_CONFIG.plans.map((plan) => {
                    const price = billingCycle === 'annual' ? plan.priceAnnual : plan.priceMonthly;
                    return (
                        <div
                            key={plan.id}
                            className={`relative rounded-[2rem] flex flex-col justify-between p-8 transition-all duration-300 ${plan.isPopular
                                ? 'border-2 border-brand-violet bg-zinc-950 text-white shadow-[0_24px_60px_rgba(125,57,235,0.25)] scale-[1.02] z-10'
                                : 'border border-zinc-200 bg-white/90 text-zinc-950 shadow-lg hover:shadow-xl'
                                }`}
                        >
                            {plan.badge && (
                                <div className="absolute -top-3.5 left-1/2 -translate-x-1/2 px-4 py-1 rounded-full bg-brand-violet text-white text-[10px] font-black uppercase tracking-[0.25em] shadow-md">
                                    {plan.badge}
                                </div>
                            )}

                            <div className="space-y-6">
                                <div>
                                    <h3 className="text-2xl font-black uppercase tracking-wider font-mono">
                                        {plan.name}
                                    </h3>
                                    <p className={`text-xs mt-1 min-h-[32px] ${plan.isPopular ? 'text-zinc-400' : 'text-zinc-500'}`}>
                                        {plan.tagline}
                                    </p>
                                </div>

                                <div className="border-t border-b py-4 border-current/10 space-y-1">
                                    <div className="flex items-baseline gap-1">
                                        <span className="text-3xl sm:text-4xl font-black tracking-tight font-mono">{price}</span>
                                        <span className={`text-xs font-semibold ${plan.isPopular ? 'text-zinc-400' : 'text-zinc-500'}`}>{plan.period}</span>
                                    </div>
                                    <div className={`text-[10px] font-medium uppercase tracking-wider ${plan.isPopular ? 'text-brand-lime font-bold' : 'text-zinc-500'}`}>
                                        {plan.annualNote}
                                    </div>
                                </div>

                                <div className="space-y-3">
                                    <div className={`text-[10px] font-bold uppercase tracking-[0.25em] ${plan.isPopular ? 'text-zinc-400' : 'text-zinc-500'}`}>
                                        Included Capabilities:
                                    </div>
                                    <ul className="space-y-2.5 text-xs">
                                        {plan.features.map((feat, idx) => (
                                            <li key={idx} className="flex items-start gap-2.5">
                                                <div className={`p-0.5 rounded-full mt-0.5 shrink-0 ${plan.isPopular ? 'bg-brand-lime text-zinc-950' : 'bg-brand-violet text-white'}`}>
                                                    <Check className="h-3 w-3 stroke-[3]" />
                                                </div>
                                                <span className={plan.isPopular ? 'text-zinc-200' : 'text-zinc-700'}>{feat}</span>
                                            </li>
                                        ))}
                                    </ul>
                                </div>
                            </div>

                            <div className="pt-8">
                                <button
                                    onClick={() => handleOpenModal(plan.ctaText === 'Contact Sales' ? 'Talk to Sales' : 'Book Demo')}
                                    className={`w-full py-4 rounded-full text-xs font-black uppercase tracking-[0.25em] transition-all duration-300 shadow-md flex items-center justify-center gap-2 ${plan.isPopular
                                        ? 'bg-brand-lime text-zinc-950 hover:bg-white hover:text-zinc-950'
                                        : plan.id === 'enterprise'
                                            ? 'bg-brand-violet text-white hover:bg-brand-dark'
                                            : 'bg-zinc-950 text-white hover:bg-brand-violet'
                                        }`}
                                >
                                    {plan.ctaText}
                                    <ArrowRight className="h-4 w-4" />
                                </button>
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* 4. PLAN COMPARISON MATRIX TABLE */}
            <div className="max-w-6xl mx-auto px-4 space-y-6">
                <div className="text-center space-y-2">
                    <h3 className="text-2xl sm:text-3xl font-black uppercase tracking-tight text-zinc-950 font-mono">
                        Enterprise Capability Matrix
                    </h3>
                    <p className="text-xs text-zinc-500 uppercase tracking-widest font-bold">
                        Detailed Feature Breakdown Across All Subscription Tiers
                    </p>
                </div>

                <div className="overflow-x-auto rounded-[2rem] border border-zinc-200 bg-white/90 shadow-xl backdrop-blur">
                    <table className="w-full text-left text-xs border-collapse">
                        <thead>
                            <tr className="border-b border-zinc-200 bg-zinc-950 text-white">
                                <th className="p-4 sm:p-5 font-bold uppercase tracking-wider">Capability / Module</th>
                                <th className="p-4 sm:p-5 font-bold uppercase tracking-wider text-center w-1/5">Starter</th>
                                <th className="p-4 sm:p-5 font-bold uppercase tracking-wider text-center w-1/5 text-brand-lime font-mono">Growth</th>
                                <th className="p-4 sm:p-5 font-bold uppercase tracking-wider text-center w-1/5 text-brand-violet">Enterprise</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-zinc-200">
                            {PRICING_CONFIG.comparisonMatrix.map((row, idx) => (
                                <tr key={row.feature} className={idx % 2 === 0 ? 'bg-white' : 'bg-zinc-50/70'}>
                                    <td className="p-4 sm:p-5 font-bold text-zinc-900">{row.feature}</td>
                                    <td className="p-4 sm:p-5 text-center text-zinc-600 font-medium">{row.starter}</td>
                                    <td className="p-4 sm:p-5 text-center font-bold text-zinc-950 bg-amber-500/5">{row.growth}</td>
                                    <td className="p-4 sm:p-5 text-center font-bold text-brand-violet">{row.enterprise}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>

            {/* 5. ENTERPRISE ADD-ONS GRID */}
            <div className="max-w-6xl mx-auto px-4 space-y-6">
                <div className="text-center space-y-2">
                    <h3 className="text-2xl font-black uppercase tracking-tight text-zinc-950 font-mono">
                        Modular Enterprise Add-ons
                    </h3>
                    <p className="text-xs text-zinc-500">Customize your deployment with targeted modular capacity upgrades.</p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                    {PRICING_CONFIG.addOns.map((addon) => (
                        <div key={addon.title} className="rounded-2xl border border-zinc-200 bg-white/90 p-5 space-y-2 shadow-sm hover:shadow-md transition-shadow">
                            <div className="flex items-center justify-between">
                                <h4 className="text-sm font-extrabold uppercase tracking-wide text-zinc-950">{addon.title}</h4>
                                <span className="text-[11px] font-black text-brand-violet font-mono">{addon.price}</span>
                            </div>
                            <p className="text-xs text-zinc-500 leading-relaxed">{addon.description}</p>
                        </div>
                    ))}
                </div>
            </div>

            {/* 6. FREQUENTLY ASKED QUESTIONS */}
            <div className="max-w-4xl mx-auto px-4 space-y-6">
                <div className="text-center space-y-2">
                    <h3 className="text-2xl sm:text-3xl font-black uppercase tracking-tight text-zinc-950 font-mono flex items-center justify-center gap-2">
                        <HelpCircle className="h-6 w-6 text-brand-violet" /> Frequently Asked Questions
                    </h3>
                    <p className="text-xs text-zinc-500 uppercase tracking-wider font-bold">Enterprise Licensing & Deployment Clarifications</p>
                </div>

                <div className="space-y-3">
                    {PRICING_CONFIG.faqs.map((faq, idx) => {
                        const isOpen = expandedFaq === idx;
                        return (
                            <div
                                key={faq.question}
                                className="rounded-2xl border border-zinc-200 bg-white overflow-hidden shadow-sm transition-all"
                            >
                                <button
                                    onClick={() => setExpandedFaq(isOpen ? -1 : idx)}
                                    className="w-full p-5 text-left flex items-center justify-between font-bold text-sm text-zinc-950 hover:text-brand-violet transition-colors"
                                >
                                    <span>{faq.question}</span>
                                    <ChevronDown className={`h-4 w-4 shrink-0 transition-transform duration-300 ${isOpen ? 'rotate-180 text-brand-violet' : 'text-zinc-400'}`} />
                                </button>
                                {isOpen && (
                                    <div className="px-5 pb-5 pt-0 text-xs text-zinc-600 leading-relaxed border-t border-zinc-100">
                                        {faq.answer}
                                    </div>
                                )}
                            </div>
                        );
                    })}
                </div>
            </div>

            {/* 7. FINAL CTA CONVERSION BANNER */}
            <div className="max-w-5xl mx-auto px-4">
                <div className="relative overflow-hidden rounded-[2.5rem] border border-zinc-800 bg-zinc-950 p-8 sm:p-14 text-center text-white shadow-2xl space-y-6">
                    <div className="absolute -top-20 -left-20 h-64 w-64 rounded-full bg-brand-violet/30 blur-3xl pointer-events-none" />
                    <div className="absolute -bottom-20 -right-20 h-64 w-64 rounded-full bg-brand-lime/20 blur-3xl pointer-events-none" />

                    <h2 className="text-3xl sm:text-4xl md:text-5xl font-black uppercase tracking-tight font-mono leading-tight">
                        {PRICING_CONFIG.finalCta.headline}
                    </h2>

                    <p className="max-w-2xl mx-auto text-xs sm:text-sm text-zinc-400 leading-relaxed">
                        {PRICING_CONFIG.finalCta.subheadline}
                    </p>

                    <div className="pt-4 flex flex-col sm:flex-row items-center justify-center gap-4">
                        <button
                            onClick={() => handleOpenModal('Book Demo')}
                            className="w-full sm:w-auto px-8 py-4 rounded-full bg-brand-lime text-zinc-950 font-black text-xs uppercase tracking-[0.25em] hover:bg-white transition-all duration-300 shadow-xl"
                        >
                            {PRICING_CONFIG.finalCta.primaryButtonText}
                        </button>
                        <button
                            onClick={() => handleOpenModal('Talk to Sales')}
                            className="w-full sm:w-auto px-8 py-4 rounded-full border border-zinc-700 bg-zinc-900 text-white font-bold text-xs uppercase tracking-[0.25em] hover:bg-brand-violet hover:border-brand-violet transition-all duration-300"
                        >
                            {PRICING_CONFIG.finalCta.secondaryButtonText}
                        </button>
                    </div>
                </div>
            </div>

            {/* INTERACTIVE DEMO / SALES CONTACT MODAL */}
            {demoModalOpen && (
                <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
                    <div className="relative w-full max-w-lg rounded-3xl border border-zinc-800 bg-zinc-950 p-6 sm:p-8 text-white shadow-2xl space-y-6">
                        <button
                            onClick={() => setDemoModalOpen(false)}
                            className="absolute top-5 right-5 text-zinc-400 hover:text-white"
                        >
                            <X className="h-5 w-5" />
                        </button>

                        {submitted ? (
                            <div className="py-8 text-center space-y-3">
                                <div className="w-14 h-14 rounded-full bg-emerald-500/20 text-emerald-400 flex items-center justify-center mx-auto border border-emerald-500/30">
                                    <CheckCircle2 className="h-8 w-8" />
                                </div>
                                <h3 className="text-xl font-black uppercase tracking-wide">Request Submitted!</h3>
                                <p className="text-xs text-zinc-400">
                                    Thank you! Our senior EPC engineering consultant will contact you within 2 business hours.
                                </p>
                            </div>
                        ) : (
                            <>
                                <div>
                                    <div className="inline-flex items-center gap-2 text-brand-lime text-[10px] font-bold uppercase tracking-widest mb-1">
                                        <Calendar className="h-3.5 w-3.5" /> ConstructionLens Enterprise Consultation
                                    </div>
                                    <h3 className="text-2xl font-black uppercase tracking-tight font-mono">
                                        {demoModalType}
                                    </h3>
                                    <p className="text-xs text-zinc-400 mt-1">
                                        Schedule a custom 1-on-1 walkthrough tailored to your EPC project portfolio.
                                    </p>
                                </div>

                                <form onSubmit={handleFormSubmit} className="space-y-4">
                                    <div className="space-y-1">
                                        <label className="text-[10px] font-bold uppercase tracking-wider text-zinc-400">Full Name *</label>
                                        <input
                                            type="text"
                                            required
                                            placeholder="e.g. Vikram Sharma"
                                            value={formState.fullName}
                                            onChange={(e) => setFormState({ ...formState, fullName: e.target.value })}
                                            className="w-full rounded-xl bg-zinc-900 border border-zinc-800 px-3.5 py-2.5 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-brand-violet"
                                        />
                                    </div>

                                    <div className="space-y-1">
                                        <label className="text-[10px] font-bold uppercase tracking-wider text-zinc-400">Corporate Email *</label>
                                        <input
                                            type="email"
                                            required
                                            placeholder="e.g. v.sharma@epc-global.com"
                                            value={formState.email}
                                            onChange={(e) => setFormState({ ...formState, email: e.target.value })}
                                            className="w-full rounded-xl bg-zinc-900 border border-zinc-800 px-3.5 py-2.5 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-brand-violet"
                                        />
                                    </div>

                                    <div className="grid grid-cols-2 gap-3">
                                        <div className="space-y-1">
                                            <label className="text-[10px] font-bold uppercase tracking-wider text-zinc-400">Organization / Company</label>
                                            <input
                                                type="text"
                                                placeholder="e.g. Larsen & Toubro"
                                                value={formState.company}
                                                onChange={(e) => setFormState({ ...formState, company: e.target.value })}
                                                className="w-full rounded-xl bg-zinc-900 border border-zinc-800 px-3.5 py-2.5 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-brand-violet"
                                            />
                                        </div>

                                        <div className="space-y-1">
                                            <label className="text-[10px] font-bold uppercase tracking-wider text-zinc-400">Active EPC Projects</label>
                                            <select
                                                value={formState.projectCount}
                                                onChange={(e) => setFormState({ ...formState, projectCount: e.target.value })}
                                                className="w-full rounded-xl bg-zinc-900 border border-zinc-800 px-3.5 py-2.5 text-xs text-white focus:outline-none focus:border-brand-violet"
                                            >
                                                <option value="1 Project">1 Single Project</option>
                                                <option value="2-5 Projects">2-5 Projects</option>
                                                <option value="6-15 Projects">6-15 Projects</option>
                                                <option value="15+ Projects">15+ Enterprise Mega-Projects</option>
                                            </select>
                                        </div>
                                    </div>

                                    <div className="space-y-1">
                                        <label className="text-[10px] font-bold uppercase tracking-wider text-zinc-400">Specific Requirements / Notes</label>
                                        <textarea
                                            rows={2}
                                            placeholder="Tell us about your project standards, Primavera P6 integration, or custom compliance needs..."
                                            value={formState.message}
                                            onChange={(e) => setFormState({ ...formState, message: e.target.value })}
                                            className="w-full rounded-xl bg-zinc-900 border border-zinc-800 px-3.5 py-2.5 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-brand-violet"
                                        />
                                    </div>

                                    <button
                                        type="submit"
                                        className="w-full py-3.5 rounded-full bg-brand-lime text-zinc-950 font-black text-xs uppercase tracking-[0.25em] hover:bg-white transition-colors"
                                    >
                                        Submit Demonstration Request
                                    </button>
                                </form>
                            </>
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}
