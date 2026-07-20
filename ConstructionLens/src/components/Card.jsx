import React from 'react';

/**
 * Reusable Card component for ConstructionLens
 * @param {Object} props
 * @param {'glass' | 'light' | 'dark'} [props.variant='light'] - Visual appearance of the card
 * @param {string} [props.className=''] - Additional glass/border/color modifier classes
 * @param {React.ReactNode} props.children
 */
export default function Card({ variant = 'light', className = '', children, ...props }) {
    const baseStyle = 'rounded-2xl border transition-all duration-300 shadow-sm';

    const variants = {
        light: 'bg-white border-zinc-100 hover:shadow-md hover:border-zinc-200/80 text-zinc-950',
        dark: 'bg-brand-cardDark border-zinc-800/80 text-white hover:border-zinc-700/50 hover:shadow-lg',
        glass: 'bg-white/70 backdrop-blur-md border-white/40 hover:bg-white/80 hover:shadow-md text-zinc-950',
    };

    return (
        <div
            className={`${baseStyle} ${variants[variant]} ${className}`}
            {...props}
        >
            {children}
        </div>
    );
}
