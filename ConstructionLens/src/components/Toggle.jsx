import React from 'react';

/**
 * Reusable Toggle component supporting both segmented list selector and single true/false switch.
 * @param {Object} props
 * @param {'switch' | 'segmented'} [props.type='switch']
 * @param {boolean} [props.checked] - For type='switch'
 * @param {function} [props.onChange]
 * @param {string[]} [props.options=[]] - For type='segmented'
 * @param {string} [props.value] - For type='segmented'
 * @param {string} [props.className='']
 */
export default function Toggle({
    type = 'switch',
    checked = false,
    onChange,
    options = [],
    value = '',
    className = ''
}) {
    if (type === 'segmented') {
        return (
            <div className={`inline-flex p-1 bg-zinc-200/80 backdrop-blur rounded-full border border-zinc-300/40 relative shadow-sm ${className}`}>
                {options.map((option) => {
                    const isSelected = value === option;
                    return (
                        <button
                            key={option}
                            type="button"
                            onClick={() => onChange && onChange(option)}
                            className={`relative z-10 px-5 py-2 text-xs font-semibold uppercase tracking-wider rounded-full transition-all duration-300 ${isSelected
                                    ? 'bg-brand-dark text-brand-lime shadow-inner'
                                    : 'text-zinc-600 hover:text-zinc-900'
                                }`}
                        >
                            {option}
                        </button>
                    );
                })}
            </div>
        );
    }

    // Otherwise, default switch toggle
    return (
        <button
            type="button"
            onClick={() => onChange && onChange(!checked)}
            className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-none ${checked ? 'bg-brand-violet' : 'bg-zinc-300'
                } ${className}`}
            role="switch"
            aria-checked={checked}
        >
            <span
                aria-hidden="true"
                className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition duration-200 ease-in-out ${checked ? 'translate-x-5' : 'translate-x-0'
                    }`}
            />
        </button>
    );
}
