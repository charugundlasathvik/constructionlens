import React from 'react';
import { ArrowUpRight, ArrowDownRight } from 'lucide-react';
import Card from './Card';

/**
 * Reusable KPIStat metric display component.
 * @param {Object} props
 * @param {string} props.title - Label for the metric
 * @param {string | number} props.value - Metric value/metric number
 * @param {'light' | 'dark' | 'glass'} [props.variant='light'] - Card theme
 * @param {string} [props.subtext=''] - Subtitle or helpful message
 * @param {number} [props.change] - Percentage change (e.g. +14, -5)
 * @param {boolean} [props.changeIsGood=true] - Toggle coloring of the change indicator
 * @param {React.ComponentType} [props.icon] - Optional Lucide Icon component
 */
export default function KPIStat({
    title,
    value,
    variant = 'light',
    subtext = '',
    change,
    changeIsGood = true,
    icon: Icon
}) {
    const isDark = variant === 'dark';

    return (
        <Card variant={variant} className="relative overflow-hidden p-6 group">
            {/* Accent Top Border for normal, or custom layouts */}
            <div className={`absolute top-0 left-0 right-0 h-1 transition-all duration-300 ${isDark ? 'bg-brand-lime' : 'bg-brand-violet'
                }`} />

            <div className="flex justify-between items-start">
                <div className="space-y-1">
                    <p className={`text-xs font-semibold uppercase tracking-wider ${isDark ? 'text-zinc-400' : 'text-zinc-500'
                        }`}>
                        {title}
                    </p>
                    <span className={`text-4xl font-extrabold tracking-tight ${isDark ? 'text-brand-lime' : 'text-brand-dark'
                        }`}>
                        {value}
                    </span>
                </div>

                {Icon && (
                    <div className={`p-2 rounded-xl border transition-all duration-300 ${isDark
                            ? 'bg-zinc-900 border-zinc-800 text-brand-lime group-hover:border-brand-lime/40'
                            : 'bg-zinc-50 border-zinc-100 text-brand-violet group-hover:border-brand-violet/30'
                        }`}>
                        <Icon className="h-5 w-5" />
                    </div>
                )}
            </div>

            {(subtext || typeof change === 'number') && (
                <div className="mt-4 flex items-center gap-2 text-xs">
                    {typeof change === 'number' && (
                        <span className={`inline-flex items-center gap-0.5 px-2 py-0.5 rounded-md font-medium ${changeIsGood
                                ? 'bg-emerald-500/10 text-emerald-600'
                                : 'bg-red-500/10 text-red-500'
                            }`}>
                            {change >= 0 ? '+' : ''}{change}%
                            {change >= 0 ? <ArrowUpRight className="h-3 w-3" /> : <ArrowDownRight className="h-3 w-3" />}
                        </span>
                    )}
                    <span className={isDark ? 'text-zinc-400' : 'text-zinc-500'}>
                        {subtext}
                    </span>
                </div>
            )}
        </Card>
    );
}
