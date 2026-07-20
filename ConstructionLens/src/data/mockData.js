/**
 * Mock Data for ConstructionLens Platform
 * Containing realistic, detailed data centre EPC information.
 */

// 1. PROJECT MANAGER DASHBOARD DATA
export const pmKPIs = [
    {
        title: "Equipment Expected vs Arrived",
        value: "42 / 48 Units",
        subtext: "6 deliveries pending this week",
        change: 14,
        changeIsGood: true,
    },
    {
        title: "Open Compliance Flags",
        value: "3 Flags",
        subtext: "1 Critical, 2 Active Review",
        change: -40,
        changeIsGood: true,
    },
    {
        title: "Active Delay Alerts",
        value: "4 Alerts",
        subtext: "Critical path impacted",
        change: 8,
        changeIsGood: false,
    },
    {
        title: "Workforce On-Site",
        value: "384 Pax",
        subtext: "Shift active (Day Shift)",
        change: 5,
        changeIsGood: true,
    },
    {
        title: "ESG Risk Flags",
        value: "1 Flag",
        subtext: "High water stress zone audit",
        change: 0,
        changeIsGood: true,
    }
];

export const complianceFlags = [
    {
        id: "COMP-001",
        equipment: "UPS Unit U-14",
        issue: "Capacity mismatch: submitted 450kVA vs spec 500kVA",
        status: "critical",
        category: "Electrical Subsystem"
    },
    {
        id: "COMP-002",
        equipment: "Cooling Tower CT-02",
        issue: "Minor documentation gap in seismic analysis report",
        status: "reviewed",
        category: "Mechanical Cooling"
    },
    {
        id: "COMP-054",
        equipment: "Switchgear SG-01-A",
        issue: "Acoustic chamber testing certification missing",
        status: "major",
        category: "Power Distribution"
    },
    {
        id: "COMP-108",
        equipment: "Battery Rack B-CR-04",
        issue: "Thermal runaway ventilation safety clearance matches specifications exactly",
        status: "compliant",
        category: "Energy Storage"
    },
    {
        id: "COMP-220",
        equipment: "CRAC Unit CRAC-09",
        issue: "Dual-infeed control valve valve seal rating checked and approved",
        status: "compliant",
        category: "Mechanical Cooling"
    }
];

export const delayAlerts = [
    {
        id: "DLY-01",
        equipment: "3MW Generator Set G-4",
        vendor: "Caterpillar / Mustang Power",
        committedDate: "2026-07-02",
        daysOverdue: 14,
        status: "critical",
        rfiReference: "RFI-GEN-044"
    },
    {
        id: "DLY-02",
        equipment: "Medium Voltage Switchgear SG-03",
        vendor: "Schneider Electric",
        committedDate: "2026-07-10",
        daysOverdue: 6,
        status: "major",
        rfiReference: "RFI-SWG-090"
    },
    {
        id: "DLY-03",
        equipment: "PDU-08 & PDU-09 A/B",
        vendor: "Eaton Power Quality",
        committedDate: "2026-07-12",
        daysOverdue: 4,
        status: "minor",
        rfiReference: "RFI-PDU-101"
    },
    {
        id: "DLY-04",
        equipment: "Liquid Cooling CRAC Loop",
        vendor: "Vertiv Co.",
        committedDate: "2026-07-15",
        daysOverdue: 1,
        status: "minor",
        rfiReference: "RFI-CRAC-088"
    }
];

export const initialChatExchange = {
    question: "What's the compliance status of Switchgear SG-01-A? I saw a flag on the acoustic testing.",
    answer: "Switchgear SG-01-A currently has a Major Compliance Flag. According to the Eaton Submittal Documents and our RFI checks, the acoustic chamber testing certification was not attached to vendor submittal Rev 3. Section 9.2 of the Switchgear standard requires <65dB ambient emissions. We have requested Schneider Electric to deliver the certified lab reports, but it is currently holding up physical sign-off in Zone 1. Recommended action is to fast-track RFI-SWG-090 to Eaton or Schneider.",
    citations: [
        { label: "SWITCHGEAR_SPEC_SEC_9.2", id: "CIT-SWG-01" },
        { label: "SUBMITTAL_REV_3_PART_D", id: "CIT-SUB-03" },
        { label: "RFI-SWG-090_FINAL", id: "CIT-RFI-090" }
    ]
};


// 2. SYSTEM MANAGER DASHBOARD DATA
export const vendorEquipmentData = [
    {
        id: "VND-4081",
        vendor: "Schneider Electric",
        equipmentType: "Switchgear",
        serialNo: "SG-309-8802",
        status: "Arrived",
        arrivedToday: true,
    },
    {
        id: "VND-2289",
        vendor: "Vertiv Co.",
        equipmentType: "Cooling Tower/CRAC",
        serialNo: "CRAC-LV-4091",
        status: "Pending Delivery",
        arrivedToday: false,
    },
    {
        id: "VND-5011",
        vendor: "Caterpillar Inc.",
        equipmentType: "Generator",
        serialNo: "GEN-3MW-9912",
        status: "In Quality Review",
        arrivedToday: false,
    },
    {
        id: "VND-1845",
        vendor: "Eaton Power",
        equipmentType: "UPS System",
        serialNo: "UPS-500KVA-881",
        status: "Arrived",
        arrivedToday: true,
    },
    {
        id: "VND-9102",
        vendor: "Siemens AG",
        equipmentType: "PDU Unit",
        serialNo: "PDU-400A-901-B",
        status: "Arrived",
        arrivedToday: true,
    },
    {
        id: "VND-6612",
        vendor: "Tesla Commercial",
        equipmentType: "Battery System",
        serialNo: "BATT-MEGAPACK-55",
        status: "Pending Inspection",
        arrivedToday: false,
    }
];

export const systemPerformanceStats = {
    safetyRating: "98.4%",
    pendingAlerts: [
        { id: "A1", msg: "Calibration window of Eaton UPS monitoring expires in 48h", type: "warning" },
        { id: "A2", msg: "Zone C static air pressure sensor reports offline (Switchgear Room)", type: "info" },
        { id: "A3", msg: "Vendor battery submittal revision 2 lacks thermal barrier calculations", type: "error" }
    ]
};


// 3. WORKFORCE MANAGER DASHBOARD DATA
export const workforceKPIs = {
    dailyHeadcount: 384,
    efficiencyRating: "92.6%",
    efficiencySubtext: "Optimal target is >90% for Stage 2",
    attendanceRate: "97.2%"
};

export const headcountTrend = [
    { day: "Mon", headcount: 310, target: 350, safetyScore: 99 },
    { day: "Tue", headcount: 345, target: 350, safetyScore: 98 },
    { day: "Wed", headcount: 360, target: 350, safetyScore: 100 },
    { day: "Thu", headcount: 384, target: 360, safetyScore: 98 },
    { day: "Fri", headcount: 375, target: 360, safetyScore: 97 },
    { day: "Sat", headcount: 220, target: 200, safetyScore: 99 },
    { day: "Sun", headcount: 180, target: 150, safetyScore: 99 }
];

export const contractorBreakdowns = [
    {
        company: "Apex Electrical EPC",
        zoneAccess: "Zone 1 (Substation & Switchgear)",
        headcount: 145,
        status: "active"
    },
    {
        company: "Trane Cooling Systems",
        zoneAccess: "Zone 2 (Chilled Water Loop)",
        headcount: 98,
        status: "active"
    },
    {
        company: "PowerGrid Civils Services",
        zoneAccess: "Zone 0 (Site Perimeter & Generators)",
        headcount: 72,
        status: "active"
    },
    {
        company: "Dynamic Battery Systems",
        zoneAccess: "Zone 3 (UPS & Lithium Power Room)",
        headcount: 48,
        status: "active"
    },
    {
        company: "SafeGuard Fire Protection",
        zoneAccess: "All Zones (VESDA Systems)",
        headcount: 21,
        status: "standby"
    }
];


// 4. AI CHAT INTERFACE DATA
export const recentChats = [
    { id: "chat1", title: "UPS compliance check", date: "Today" },
    { id: "chat2", title: "Site B structural load", date: "Yesterday" },
    { id: "chat3", title: "Schneider Switchgear submittal", date: "Jul 14" },
    { id: "chat4", title: "ESG water stress verification", date: "Jul 11" }
];

export const fullChatExchange = [
    {
        id: "exc1",
        sender: "user",
        message: "What's the compliance status of the UPS systems for Site B?",
        time: "10:32 AM"
    },
    {
        id: "exc2",
        sender: "ai",
        message: "Site B has 4 UPS systems scheduled. Currently, 3 systems (UPS-1, UPS-2, UPS-3) are rated as COMPLIANT, boasting identical submittals that match the 500kVA spec. However, UPS-14 (Zone 3) presents a Critical Capacity Mismatch: site submittals show a rating of 450kVA, which fails the redundancy spec requirement of 500kVA under standard atmospheric temperatures. If deployed, this restricts maximum mechanical IT load configurations by 10%.",
        time: "10:33 AM",
        citations: [
            { label: "UPS_SPEC_SECTION_4.2", id: "CIT-UPS-4.2" },
            { label: "UPS-U-14_VND_SUBMITTED_REV1", id: "CIT-SUB-U14" }
        ]
    },
    {
        id: "exc3",
        sender: "user",
        message: "How does the UPS-14 issue affect the overall timeline? Is it a gating item for the commissioning stage?",
        time: "10:35 AM"
    },
    {
        id: "exc4",
        sender: "ai",
        message: "Yes, this capacity rating discrepancy is a gating item for Commissioning Phase 2. Level 3 startup tests require full-load simulation (N+1 failure mode). The 450kVA unit cannot support the simulated load step, meaning we cannot obtain electrical safety sign-offs from the authority having jurisdiction. Action is required before the scheduled commissioning date of August 24 under threat of critical-path delay.",
        time: "10:36 AM",
        citations: [
            { label: "COMMISSIONING_PLAN_V2.1", id: "CIT-COMM-PLAN" },
            { label: "RFI-UPS-104_RESPONSE", id: "CIT-RFI-104" }
        ]
    }
];

export const aiChatContextStats = {
    projectProgress: "82.4%",
    milestoneName: "M3: Substation Energization",
    daysToMilestone: 18,
    equipmentIntegrityScore: "94.8%"
};


// 5. REPORTS / EXEC SUMMARY DATA
export const execSummaryStats = {
    safetyScore: "99.8%",
    costVariance: "-$220k (Under Budget)",
    activeRisks: 4,
    timelineStatus: "AHEAD OF TARGET",
    quarterLabel: "Q3 2026"
};

export const recommendationsList = [
    "Fast-track RFI-SWG-090 response signature to release Schneider Electric shipment for Zone 1.",
    "Instruct Eaton Power to re-verify the nameplate capacity rating of UPS-14 in factory-witness tests.",
    "Shift 15 electricians from the auxiliary power build (Zone 0) to Zone 3 to support battery rack grounding installations.",
    "Schedule water recycling system validation audits by end of next week to verify cooling tower closed-loop configuration compliance for the environmental permit.",
    "Implement automated daily sensor calibration sweeps on Vertiv CRAC unit air control valves to mitigate minor documentation penalties."
];
