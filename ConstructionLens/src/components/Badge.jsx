import React from 'react';

/**
 * Reusable Badge component for status highlights.
 * @param {Object} props
 * @param {'critical' | 'major' | 'minor' | 'compliant' | string} props.state
 * @param {string} [props.className='']
 */
export default function Badge({ state, className = '' }) {
    const normState = state?.toLowerCase() || 'compliant';

    const config = {
        critical: {
            bg: 'bg-red-500/10 text-red-500 border border-red-500/30',
            tag: 'Critical',
            dot: 'bg-red-500 animate-pulse'
        },
        major: {
            bg: 'bg-orange-500/10 text-orange-500 border border-orange-500/30',
            tag: 'Major',
            dot: 'bg-orange-500'
        },
        minor: {
            bg: 'bg-zinc-100 text-zinc-600 border border-zinc-200',
            tag: 'Minor',
            dot: 'bg-zinc-400'
        },
        compliant: {
            bg: 'bg-emerald-500/15 text-emerald-600 border border-emerald-500/30',
            tag: 'Compliant',
            dot: 'bg-emerald-500'
        },
        reviewed: { // Let's also support 'reviewed' / 'in review' since it fits the prompt's data: "IN REVIEW" or "UNDER REVIEW"
            bg: 'bg-brand-violet/10 text-brand-violet border border-brand-violet/20',
            tag: 'In Review',
            dot: 'bg-brand-violet'
        },
        high: {
            bg: 'bg-orange-500/10 text-orange-500 border border-orange-500/30',
            tag: 'High',
            dot: 'bg-orange-500'
        },
        medium: {
            bg: 'bg-amber-500/10 text-amber-600 border border-amber-500/30',
            tag: 'Medium',
            dot: 'bg-amber-500'
        },
        low: {
            bg: 'bg-zinc-100 text-zinc-600 border border-zinc-200',
            tag: 'Low',
            dot: 'bg-zinc-400'
        }
    };

    const current = config[normState] || {
        bg: 'bg-zinc-100 text-zinc-600 border border-zinc-200',
        tag: state,
        dot: 'bg-zinc-400'
    };

    return (
        <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold font-mono tracking-tight ${current.bg} ${className}`}>
            <span className={`h-1.5 w-1.5 rounded-full ${current.dot}`}></span>
            {current.tag}
        </span>
    );
}
