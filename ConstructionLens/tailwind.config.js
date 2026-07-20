/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                brand: {
                    violet: '#7D39EB',
                    lime: '#C6FF33',
                    dark: '#0A0A0C',      // Deep rich black
                    cardDark: '#121216',  // Accent black for cards
                    lightBg: '#F3F4F6',   // Clean light gray page background
                    grayText: '#6B7280',  // Muted text
                    borderGray: '#E5E7EB',// Soft border for light theme cards
                }
            },
            fontFamily: {
                sans: ['"Inter"', 'sans-serif'],
                serif: ['"Playfair Display"', '"Merriweather"', 'serif'],
            }
        },
    },
    plugins: [],
}
