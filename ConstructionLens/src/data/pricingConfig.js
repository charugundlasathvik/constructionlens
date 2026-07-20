/**
 * Enterprise Plans & Pricing Configuration for ConstructionLens Marketing Website.
 * Shared configuration schema consumable by public pricing page, landing page, and future payment gateways.
 */

export const PRICING_CONFIG = {
    hero: {
        badge: "TRANSPARENT ENTERPRISE PRICING",
        headline: "Enterprise Plans built for EPC organizations.",
        subtitle: "ConstructionLens scales seamlessly from a single project team to enterprise-wide deployments across complex multi-site mega-projects.",
    },
    roiStatement: {
        badge: "CHIEF INTELLIGENCE INSIGHT",
        headline: "High-ROI Prevention Before Construction Begins",
        quote: "One specification mismatch can cost crores in rework. ConstructionLens is engineered to catch non-conformances and schedule conflicts before they reach the field.",
        subtext: "Enterprise customers achieve complete ROI within the first 60 days of deployment by eliminating manual compliance audits and vendor submittal discrepancies."
    },
    billingIntervals: {
        monthly: "Monthly",
        annual: "Annual (Save 20%)",
    },
    plans: [
        {
            id: "starter",
            name: "Starter",
            tagline: "Designed for small project teams & single-site setups.",
            priceMonthly: "₹25,000",
            priceAnnual: "₹20,000",
            period: "/month",
            annualNote: "billed annually",
            isPopular: false,
            badge: null,
            ctaText: "Get Started",
            ctaVariant: "secondary",
            features: [
                "1 Active Project",
                "All 5 Administration Roles Included",
                "Compliance Agent (AI Audit)",
                "RFI Knowledge Copilot",
                "Site Photo Management (Basic)",
                "Standard Document Volume (up to 50 PDFs)",
                "Standard Email Support",
            ],
            notIncluded: [
                "ESG Intelligence",
                "Schedule Risk Engine (CPM)",
                "Digital Twin Integration",
                "SAP & Primavera Integrations",
            ]
        },
        {
            id: "growth",
            name: "Growth",
            tagline: "Designed for organizations managing multiple EPC projects.",
            priceMonthly: "₹1,20,000",
            priceAnnual: "₹96,000",
            period: "/month",
            annualNote: "billed annually",
            isPopular: true,
            badge: "MOST POPULAR",
            ctaText: "Start Free Trial",
            ctaVariant: "primary",
            features: [
                "Everything in Starter, plus:",
                "Up to 5 Active Projects",
                "ESG Intelligence & Audit Reports",
                "Schedule Risk Engine (CPM Simulation)",
                "Digital Twin Visual Inspection",
                "Site Photo Management (Advanced)",
                "Priority 24/7 Technical Support",
                "Expanded Document Volume (up to 250 PDFs)",
            ],
            notIncluded: [
                "SAP & Primavera Direct Connectors",
                "Custom Dedicated Infrastructure",
            ]
        },
        {
            id: "enterprise",
            name: "Enterprise",
            tagline: "Designed for enterprise-scale EPC project portfolios.",
            priceMonthly: "Starting from ₹3,00,000",
            priceAnnual: "Starting from ₹2,40,000",
            period: "/month",
            annualNote: "billed annually or custom term",
            isPopular: false,
            badge: "CUSTOM SLA",
            ctaText: "Contact Sales",
            ctaVariant: "dark",
            features: [
                "Unlimited Active Projects",
                "Unlimited Document Processing Volume",
                "Primavera P6 Direct Integration",
                "SAP ERP Supply Chain Connector",
                "Full REST API & Webhook Access",
                "Dedicated Enterprise Account Manager",
                "99.9% Uptime Guarantee & SLA",
                "Custom On-Premise or Private Cloud Deployment",
            ],
            notIncluded: []
        }
    ],
    comparisonMatrix: [
        { feature: "Active Projects", starter: "1 Project", growth: "Up to 5 Projects", enterprise: "Unlimited" },
        { feature: "Administration Roles (All 5)", starter: "✓ Included", growth: "✓ Included", enterprise: "✓ Included" },
        { feature: "Compliance Agent", starter: "✓ Included", growth: "✓ Included", enterprise: "✓ Included" },
        { feature: "RFI Copilot", starter: "✓ Included", growth: "✓ Included", enterprise: "✓ Included" },
        { feature: "Site Photo Management", starter: "Basic", growth: "Advanced", enterprise: "Full Enterprise" },
        { feature: "AI Vector Search", starter: "✓ Included", growth: "✓ Included", enterprise: "✓ Included" },
        { feature: "ESG Module", starter: "—", growth: "✓ Included", enterprise: "✓ Included" },
        { feature: "Schedule Risk Engine (CPM)", starter: "—", growth: "✓ Included", enterprise: "✓ Included" },
        { feature: "Digital Twin", starter: "—", growth: "✓ Included", enterprise: "✓ Included" },
        { feature: "API & Webhook Access", starter: "—", growth: "—", enterprise: "✓ Full Access" },
        { feature: "SAP ERP Connector", starter: "—", growth: "—", enterprise: "✓ Included" },
        { feature: "Primavera P6 Integration", starter: "—", growth: "—", enterprise: "✓ Included" },
        { feature: "Dedicated Support & SLA", starter: "Email Support", growth: "Priority Support", enterprise: "Dedicated Manager + SLA" },
    ],
    addOns: [
        {
            title: "Additional Projects",
            price: "₹15,000 / mo per project",
            description: "Expand project capacity dynamically as new EPC site contracts are awarded."
        },
        {
            title: "Additional AI Queries",
            price: "₹10,000 / mo per 50k queries",
            description: "Higher query limits for heavy vector retrieval and multi-doc AI reasoning."
        },
        {
            title: "Extra User Seats",
            price: "₹2,500 / mo per seat",
            description: "Add additional sub-contractors, inspectors, or third-party auditors."
        },
        {
            title: "Compliance Audit Pack",
            price: "₹20,000 / mo",
            description: "Automated monthly ISO, OSHA, and NFPA compliance export packages."
        },
        {
            title: "Enterprise Onboarding",
            price: "Custom One-Time Quote",
            description: "On-site engineering training, document ingestion setup, and taxonomy tuning."
        },
        {
            title: "Custom Integrations",
            price: "Custom Quote",
            description: "Tailored connectors for Procore, Oracle Unifier, or proprietary ERP systems."
        }
    ],
    faqs: [
        {
            question: "Can our organization upgrade plans later as projects expand?",
            answer: "Yes, absolutely. You can upgrade from Starter to Growth or Enterprise at any point during your subscription. Prorated credits will be automatically applied."
        },
        {
            question: "How is pricing calculated for multi-year EPC contracts?",
            answer: "Pricing is calculated based on active projects and document volume tiers. We offer customized multi-year enterprise agreements with predictable fixed pricing throughout project lifecycle."
        },
        {
            question: "Is training included for site engineers and contractors?",
            answer: "Growth and Enterprise plans include virtual onboarding sessions for all 5 administration roles. Dedicated on-site training workshops can be added via Enterprise Onboarding."
        },
        {
            question: "Do you support on-premise or private cloud deployment?",
            answer: "Yes, our Enterprise plan supports air-gapped on-premise deployments or dedicated AWS/Azure private cloud VPCs to comply with strict data sovereignty standards."
        },
        {
            question: "Do you integrate with Primavera P6 and SAP?",
            answer: "Direct Primavera P6 XML/XER schedule connectors and SAP ERP procurement connectors are natively supported in the Enterprise plan."
        },
        {
            question: "Is technical support included in all plans?",
            answer: "All plans include standard technical support. Growth plans receive priority 24/7 assistance, and Enterprise plans include a dedicated Account Manager with custom SLAs."
        }
    ],
    finalCta: {
        headline: "Ready to modernize your EPC project delivery?",
        subheadline: "Schedule a personalized demonstration with our senior EPC engineering consultants.",
        primaryButtonText: "Book Demo",
        secondaryButtonText: "Talk to Sales",
    }
};
